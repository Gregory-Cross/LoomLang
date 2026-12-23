"""Explicit continuation stack with independent finite pattern-path matcher."""
import json
def render(value):
 if type(value)==int:return value
 k,*p=value
 if k=='case':return '{}.{}({})'.format(p[0],p[1],render(p[2]))
 return '⟨'+','.join(str(render(v)) for v in p)+'⟩'
def compile_pattern(p):
 steps=[]
 while p[0]!='var':
  _,name,alt,children=p;steps.append(('check',name,alt))
  if children:p=children[0]
  else:return steps+[('empty',)]
 return steps+[('bind',p[1])]
def heads(rules,values):
 output=[]
 for ix,rule in enumerate(rules):
  bindings=[];miss=None
  for pos,pat in enumerate(rule['patterns'],1):
   value=values[pos-1];level=0
   for op,*args in compile_pattern(pat):
    if op=='bind':bindings.append([args[0],value])
    elif op=='empty':
     if value!=('tuple',):miss=[pos,level-1,'nonempty-payload']
    else:
     if type(value)==int or value[0]!='case':miss=[pos,level,'not-case']
     elif (value[1],value[2])!=(args[0],args[1]):
      miss=[pos,level,'other-choice' if value[1]!=args[0] else 'other-alternative']
     else:value=value[3];level+=1
    if miss is not None:break
   if miss is not None:break
  output.append([ix,miss,bindings])
  if miss is None:return ix,output
 return None,output
def run(doc):
 defs=doc['program']['definitions']
 def decode(k):
  x=doc['pool'][k]
  if type(x)==int:return x
  if x[0]=='case':return ('case',x[1],x[3],decode(x[4]))
  return ('tuple',)+tuple(decode(z) for z in x[1])
 init=[doc['grant'][x] for x in ('W','C')];bal=init[:];counts={};trace=[];visited={};assign={};commit=0;serial=1;values=[];terminal=None;steps=0
 def reach(d,s):
  key=d,s;visited[key]=visited.get(key,0)+1
  return visited[key]
 def charge(meta,row,w,c,args=(),origins=()):
  nonlocal commit
  d,s,n,act,depth=meta
  for i,p in enumerate(origins):
   assert p>0 and p<=commit and p not in assign
   assign[p]=(meta,i)
  a,b=bal;ok=a>=w and b>=c;ded=[w,c] if ok else [0,0];before=commit
  if ok:
   bal[0]-=w;bal[1]-=c;counts[row]=counts.get(row,0)+1;commit+=1
  trace.append(['E',d,s,n,act,depth,row,[w,c],ded,bal[:],before,list(origins),list(args)])
  return commit if ok else None
 top=doc['program']['entry']
 initial=decode(doc['admissions'][doc['offered'][0]])
 assert charge((top,'entry',reach(top,'entry'),1,1),'top.entry',1,0)==1
 tasks=[('eval',top,defs[top]['root'],{top+'.'+defs[top]['parameters'][0]:initial},1,1,True)]
 def push_eval(d,s,env,act,depth,tail):tasks.append(('eval',d,s,env,act,depth,tail))
 def popv(n):
  if n==0:return []
  a=values[-n:];del values[-n:];assert len(a)==n
  return a
 def h(v):return len(bin(v)[2:]) if type(v)==int else 1
 while tasks and terminal is None:
  steps+=1
  if steps>10000:raise RuntimeError('CAPPED')
  t=tasks.pop()
  if t[0]=='eval':
   _,d,s,env,act,depth,tail=t;n=reach(d,s);meta=(d,s,n,act,depth);node=defs[d]['sites'][s];kind=node[0]
   if kind in ('literal','local'):
    val=decode(node[1]) if kind=='literal' else env[node[1]]
    pay=charge(meta,kind+'.read',1,0)
    if pay is None:terminal={'stop':{'axis':'work'},'site':[d,s,n]}
    else:values.append((val,pay))
    continue
   if kind=='let':children=[node[1]]
   elif kind=='case_of':
    trace.append(['A-enter',d,s,n,act,depth,commit]);children=[node[1]]
   elif kind=='tuple':children=node[1]
   elif kind=='case':children=[node[3]]
   elif kind=='call':children=node[2]
   else:raise AssertionError(kind)
   tasks.append(('finish',meta,node,env,tail,len(children)))
   for u in reversed(children):push_eval(d,u,env,act,depth,False)
  elif t[0]=='ret':
   _,origin=t;ans,_=values.pop();values.append((ans,origin))
  else:
   _,meta,node,env,tail,k=t;d,s,n,act,depth=meta;parts=popv(k);kind=node[0]
   vals=[v for v,p in parts];origins=[p for v,p in parts]
   if kind=='let':
    trace.append(['L',d,s,n,act,depth,vals[0],origins[0],commit]);push_eval(d,node[2],{**env,d+'.'+s:vals[0]},act,depth,tail);continue
   if kind=='case_of':
    a=vals[0];p=origins[0];assert a[:2]==('case',node[2])
    opts={j:(i,b) for i,(j,b) in enumerate(node[3])}
    if a[2] not in opts:
     branch='else';body=node[4];extended=env
    else:
     branch,body=opts[a[2]];extended={**env,d+'.'+s+'.b'+str(branch):a[3]}
    trace.append(['A-select',d,s,n,act,depth,branch,a,p,commit]);push_eval(d,body,extended,act,depth,tail);continue
   if kind in ('tuple','case'):
    if kind=='tuple':val=('tuple',)+tuple(vals);q=(1+len(vals)+sum(h(x) for x in vals),1+len(vals));row='tuple.form'
    else:val=('case',node[1],node[2],vals[0]);q=(h(vals[0])+2,2);row='case.form'
    pay=charge(meta,row,*q)
    if pay is None:terminal={'stop':{'axis':'work' if bal[0]<q[0] else 'construction'},'site':[d,s,n]}
    else:values.append((val,pay))
    continue
   target=node[1];callee=defs[target]
   call=charge(meta,'call.ordinary',1,0,vals,origins)
   if call is None:
    if 'rules' in callee:trace.append(['M',d,s,n,act,depth,target,'unreached',vals,[],None,commit])
    terminal={'stop':{'axis':'work'},'site':[d,s,n]};continue
   isjump=(target==d and tail);dep=depth+int(not isjump);serial+=1
   if 'rules' in callee:
    ix,rec=heads(callee['rules'],vals)
    trace.append(['M',d,s,n,act,depth,target,[serial,dep,'jump' if isjump else 'call'],vals,rec,ix,commit])
    if ix is None:
     terminal={'failure':{'payload':{'definition':target,'arguments':[render(a) for a in vals]},'held':[]},'site':[d,s,n]};continue
    rule=callee['rules'][ix];scope={target+'.r'+str(ix)+'.'+v:x for v,x in rec[-1][2]};body=rule['body']
   else:
    body=callee['root'];scope=dict(zip([target+'.'+p for p in callee['parameters']],vals))
   tasks.append(('ret',call));push_eval(target,body,scope,serial,dep,True)
 if terminal is None:
  assert len(values)==1;terminal={'result':render(values[0][0])}
 proj={k:v for k,v in terminal.items() if k!='site'};proj.update(public_actions=[],later_readable_state={})
 out=dict(start=doc['start'],terminal=terminal,ordinary=proj,linked_exact=dict(proj,selected_debit=[1,0],available=[init[0]-1,init[1]]),paid=[a-b for a,b in zip(init,bal)],balance=bal,events_paid=commit,counts=counts,trace=trace)
 return json.loads(json.dumps(out,ensure_ascii=False))
