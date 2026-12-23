"""Independent explicit task machine and flattened linear head predicates."""
def run(d,ignore_schedule=False):
 defs=d['program']['definitions'];sc={} if ignore_schedule else d['context']['schedule']
 B=[d['grant'][k] for k in ('W','C')];initial=B[:];vis={};used=[];paid=0;serial=1;lines=[];samples=[];value_stack=[];todo=[];counter=0
 pool={}
 def read(k):
  if k not in pool:
   x=d['pool'][k]
   if isinstance(x,int):pool[k]=x
   elif x[0]=='case':pool[k]=['case',x[1],x[3],read(x[4])]
   else:pool[k]=['tuple',[read(z) for z in x[1]]]
  return pool[k]
 def tick(f,o):
  key=f,o;vis[key]=1+vis.get(key,0);return vis[key]
 def mark(f,o,v,a,context,kind,phase=None,out=None,rel=None,**kw):
  if kind in ['interrupt','work','construction']:
   for frame in context[::-1]:
    if frame[0]=='subject':lines.append(['subject-cut']+frame[1:])
  Z=dict(kind=kind,site=[f,o,v,a],paid=paid,available=B[:],committed_pair=[initial[0]-B[0],initial[1]-B[1]],abstract_close=context[::-1],**kw)
  if kind!='failure':Z.update(after=phase,outstanding=out or [0,0],released=rel or [])
  return Z
 def found(f,o,v,phase):return isinstance(sc,dict) and sc.get('selection')==[f,o,v] and sc.get('after')==phase
 def debit(f,o,v,a,depth,k,vs,os,context,target=None):
  nonlocal paid
  widths=[1 if not isinstance(x,int) else len(bin(x))-2 for x in vs]
  q=[1,0]
  if k=='case':q=[2+widths[0],2];row='case.form'
  elif k=='tuple':q=[sum(widths)+len(vs)+1,len(vs)+1];row='tuple.form'
  else:row={'entry':'top.entry','local':'local.read','literal':'literal.read','call':'call.ordinary'}[k]
  if found(f,o,v,'before-quote'):
   lines.append(['event',f,o,v,a,depth,row,None,[0,0],B[:],paid,[],vs,'before-quote',None,[]])
   return mark(f,o,v,a,context,'interrupt','before-quote',cause=sc['cause'])
  origin=os if k=='call' else []
  for x in origin:assert x>0 and x<=paid and x not in used;used.append(x)
  errors=[max(q[i]-B[i],0) for i in (0,1)]
  if sum(errors):
   axis='work' if errors[0] else 'construction';lines.append(['event',f,o,v,a,depth,row,q,[0,0],B[:],paid,origin,vs,axis,errors,[]])
   if target and 'rules' in defs[target]:lines.append(['match',f,o,v,a,depth,target,'unreached',vs,[],None,paid])
   return mark(f,o,v,a,context,axis,deficits=errors)
  if found(f,o,v,'hold'):
   lines.append(['event',f,o,v,a,depth,row,q,[0,0],B[:],paid,origin,vs,'hold',None,[q]])
   return mark(f,o,v,a,context,'interrupt','hold',q,[q],cause=sc['cause'])
  B[0]-=q[0];B[1]-=q[1];flag=found(f,o,v,'commit')
  lines.append(['event',f,o,v,a,depth,row,q,q,B[:],paid,origin,vs,'commit' if flag else 'paid',None,[]]);paid+=1
  if [f,o,v]==d['selection']:samples.append([q,B[:]])
  if flag:return mark(f,o,v,a,context,'interrupt','commit',cause=sc['cause'])
  return None
 def flatten(p):
  out=[]
  while p[0]=='con':
   out.append(('tag',p[1],p[2]))
   if len(p[3])==0:out.append(('empty',));return out
   p=p[3][0]
  out.append(('bind',p[1]));return out
 def choose(spec,vs):
  tried=[]
  for ri,rule in enumerate(spec['rules']):
   binds=[];error=None
   for pi,(p,x) in enumerate(zip(rule['patterns'],vs),1):
    dep=0
    for step in flatten(p):
     if step[0]=='bind':binds.append([step[1],x]);break
     if step[0]=='empty':
      if x!=['tuple',[]]:error=[pi,dep-1,'nonempty-payload']
      break
     if not isinstance(x,list) or x[0]!='case' or tuple(x[1:3])!=step[1:]:
      error=[pi,dep,'tag-or-kind'];break
     x=x[3];dep+=1
    if error:break
   tried.append([ri,error,binds])
   if not error:return tried,ri,binds
  return tried,None,[]
 inp=read(d['admissions'][d['offered'][0]])
 z=debit('main','entry',tick('main','entry'),1,1,'entry',[inp],[],[])
 if z:return dict(rows=lines,terminal=z,linked=samples[-1] if samples else [[0,0],B[:]])
 todo.append(('eval','main',defs['main']['root'],1,1,{'main.a':inp},[['activation','main',1,1]],True))
 while todo:
  counter+=1
  if counter>5000:raise RuntimeError('CAPPED')
  task=todo.pop();op=task[0];z=None
  if op=='eval':
   _,f,o,a,depth,env,ctx,tail=task;n=defs[f]['sites'][o];k=n[0];v=tick(f,o)
   if k in ('local','literal'):
    x=env[n[1]] if k=='local' else read(n[1]);z=debit(f,o,v,a,depth,k,[x],[],ctx)
    if not z:value_stack.append((x,paid))
   elif k=='case_of':
    lines.append(['analysis-enter',f,o,v,a,depth,paid]);todo.append(('branch',f,o,v,a,depth,env,ctx,tail,n));todo.append(('eval',f,n[1],a,depth,env,ctx+[['subject',f,o,v,a]],False))
   else:
    children=n[2] if k=='call' else n[1] if k=='tuple' else [n[3]]
    todo.append(('arg',f,o,v,a,depth,env,ctx,tail,n,children,[],[],None))
  elif op=='branch':
   _,f,o,v,a,depth,env,ctx,tail,n=task;x,orig=value_stack.pop()
   assert x[0]=='case' and x[1]==n[2]
   arms={b[0]:(i,b[1]) for i,b in enumerate(n[3])};i,child=arms[x[2]]
   lines.append(['analysis-select',f,o,v,a,depth,i,x,orig,paid])
   todo.append(('eval',f,child,a,depth,dict(env,**{f'{f}.{o}.b{i}':x[3]}),ctx+[['branch',f,o,v,a,i]],tail))
  elif op=='origin':_,count=task;x,_=value_stack.pop();value_stack.append((x,count))
  elif op=='arg':
   _,f,o,v,a,depth,env,ctx,tail,n,children,vals,orig,previous=task;k=n[0]
   if previous is not None:
    x,ori=value_stack.pop();vals=vals+[x];orig=orig+[ori]
   cur=ctx+[['operands',f,o,v,a,k,len(vals)]]
   if len(vals)<len(children):
    todo.append(('arg',f,o,v,a,depth,env,ctx,tail,n,children,vals,orig,True))
    todo.append(('eval',f,children[len(vals)],a,depth,env,cur,False));continue
   target=n[1] if k=='call' else None
   z=debit(f,o,v,a,depth,k,vals,orig,cur,target)
   if not z:
    if not target:value_stack.append((['tuple',vals] if k=='tuple' else ['case',n[1],n[2],vals[0]],paid))
    else:
     spec=defs[target];serial+=1;fresh=serial;jump=tail and target==f;nd=depth if jump else depth+1
     if 'rules' in spec:
      attempts,win,binds=choose(spec,vals)
      lines.append(['match',f,o,v,a,depth,target,[fresh,nd,'jump' if jump else 'call'],vals,attempts,win,paid])
      if win is None:z=mark(f,o,v,a,ctx,'failure',definition=target,arguments=vals,held=[])
      else:env2={f'{target}.r{win}.{k}':x for k,x in binds};body=spec['rules'][win]['body']
     else:env2=dict(zip([target+'.'+x for x in spec['parameters']],vals));body=spec['root']
     if not z:
      todo.append(('origin',paid))
      todo.append(('eval',target,body,fresh,nd,env2,(ctx[:-1] if jump else ctx)+[['activation',target,fresh,nd]],True))
  else:raise ValueError(op)
  if z:return dict(rows=lines,terminal=z,linked=samples[-1] if samples else [[0,0],B[:]])
 assert len(value_stack)==1
 end=dict(kind='return',result=value_stack[0][0],paid=paid,available=B[:],committed_pair=[initial[0]-B[0],initial[1]-B[1]],abstract_close=[])
 return dict(rows=lines,terminal=end,linked=samples[-1] if samples else [[0,0],B[:]])
