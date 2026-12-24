"""Independent finite obligations on the parsed tree, not emitter calls."""
from rule_reader import check,Reject,Outside
CARRIERS={'LET','ANALYSIS','RULES'}

def local_shape(m,doc):
 rows=m['rows'];names=m['ids'];R=m['roots'];bodies=m['bodies'];formals=m['params']
 first={};by={}
 for i,r in enumerate(rows):
  first.setdefault(r['site'],i);by.setdefault((r['definition'],r['occ']),i)
 check(m['first']==[first[r['site']] for r in rows],'first representative')
 expect=[by[n,s] for n,d in doc['program']['definitions'].items() for s,v in d['sites'].items() if v[0]=='literal']
 check(m['written']==expect,'ordered literal roots')
 check(m['ruled']==[R[n] for n in names.values() if rows[R[n]]['op']=='RULES'],'ordered rule roots')
 # Frame slots: independent recursive count of lexical variables and value
 # positions. Alternatives reuse the same partition; sequential children
 # consume a new position, except the final result aliases its carrier.
 for f,n in names.items():
  P=formals[n];dest={};holders={};variables={};visited=[]
  def walk(i,v,t,owner):
   r=rows[i];op=r['op'];ch=r['children'];holders[i]=owner
   if op=='LET':
    v,t=walk(ch[0],v,t,ch[0]);variables[i]=P+v;v+=1
    v,t=walk(ch[1],v,t,owner)
   elif op=='ANALYSIS':
    baseT=t
    v,subT=walk(ch[0],v,t,ch[0])
    peakV,peakT=v,subT
    for j,a in enumerate(ch[1:]):
     V=v+int(j<len(r['arms']))
     if j<len(r['arms']):check(r['arms'][j][1]==P+v,'analysis binder cell')
     V,T=walk(a,V,baseT,owner);peakV=max(peakV,V);peakT=max(peakT,T)
    v,t=peakV,peakT
   elif op=='RULES':
    peakV,peakT=v,t
    for j,a in enumerate(ch):
     V=v
     for _,cell,label in r['heads'][j]:
      if label is not None:check(cell==P+V,'rule binder cell');V+=1
     V,T=walk(a,V,t,owner);peakV=max(peakV,V);peakT=max(peakT,T)
    v,t=peakV,peakT
   else:
    for a in ch:v,t=walk(a,v,t,a)
   if i==owner:dest[i]=t;t+=1
   visited.append(i);return v,t
  V,T=walk(R[n],0,0,R[n]);F=P+V+T
  check(visited==sorted(i for i,r in enumerate(rows) if i and r['definition']==n),'tree postorder')
  for i in visited:
   r=rows[i]
   check(r['dest']==P+V+dest[holders[i]],'canonical result position')
   if r['op']=='LET':check(r['binding']==variables[i],'canonical let cell')
  key='root' if f==0 else f'definition_{f}'
  check(bodies[key][0]==F and F>0,'frame width')
  if f==0 and 'definition_0' in bodies:check(bodies['definition_0'][0]==F,'entry wrapper width')
 return m

def plans(m,derive=False):
 rows=m['rows'];ids=m['ids'];roots=m['roots'];idx={v:k for k,v in ids.items()}
 selftail=set(); hand={n:set() for n in ids.values()}
 def tails(i):
  r=rows[i]
  if r['op'] in CARRIERS:
   for j in r['children'][0 if r['op']=='RULES' else 1:]:yield from tails(j)
  elif r['op']=='CALL':yield i
 for n,i in roots.items():
  selftail.update(j for j in tails(i) if rows[j]['callee']==n)
 called=any(r['op']=='CALL' and r['callee']==m['entry'] and i not in selftail for i,r in enumerate(rows))
 check(('definition_0' in m['bodies'])==called,'entry wrapper existence')
 for n,i in roots.items():
  if m['profile']=='a4-pair' and (idx[n]!=0 or called):
   hand[n]={j for j in tails(i) if rows[j]['callee']!=n}
 # Connected components of the undirected handover relation.
 links={n:set() for n in roots}
 for n,sites in hand.items():
  for i in sites:
   target=rows[i]['callee'];links[n].add(target);links[target].add(n)
 seen=set();groups={};into={};allhand=set().union(*hand.values())
 for n in roots:
  if not links[n] or n in seen:continue
  part={n};todo=[n]
  while todo:
   for v in links[todo.pop()]-part:part.add(v);todo.append(v)
  seen|=part
  ways={i:'definition_'+str(idx[r['callee']]) for i,r in enumerate(rows) if r['op']=='CALL' and r['callee'] in part and i not in selftail and (i in allhand or hand[r['callee']])}
  g='group_'+str(min(map(idx.__getitem__,part)));groups[g]=(max(rows[i]['arity'] for i in ways),ways)
  for v in part:
   if hand[v]:into[v]=g
 if derive:m['groups']=groups
 else:check(m['groups']==groups,'driver exact ways/width/groups')
 m['call_target']=into
 check(all(list(d)==sorted(d) for _,d in m['groups'].values()),'driver way order')
 # Max live frame chain. Represent root and ordinary entry separately.
 keys=['root']+[f'definition_{f}' for f in ids]
 owner={'root':m['entry'],**{f'definition_{i}':n for i,n in ids.items()}}
 weight={};waiting={};onward={}
 def nesting(i):
  r=rows[i];g=[nesting(k) for k in r['children']]
  s=max((a for a,b,c in g),default=0);p=max((b for a,b,c in g),default=0)
  q=max((c+int(r['op']=='ANALYSIS' and j==0) for j,(a,b,c) in enumerate(g)),default=0)
  if r['op']=='CALL':s+=1;p+=r['arity']
  return s,p,q
 for k in keys:
  n=owner[k];b='root' if k=='root' or n==m['entry'] else k
  F=m['bodies'][b][0];weight[k]=(F,*nesting(roots[n]))
  give=set() if k=='root' or m['profile']!='a4-pair' else {j for j in tails(roots[n]) if rows[j]['callee']!=n}
  waits={r['callee'] for i,r in enumerate(rows) if r['definition']==n and r['op']=='CALL' and i not in selftail|give}
  waiting[k]={f'definition_{idx[v]}' for v in waits}
  onward[k]={f'definition_{idx[rows[i]["callee"]]}' for i in give}
 after={}
 for k in keys:
  found={k};todo=[k]
  while todo:
   for v in onward[todo.pop()]-found:found.add(v);todo.append(v)
  after[k]=found
 def settle(w):return {k:tuple(max(w[v][j] for v in after[k]) for j in range(4)) for k in keys}
 chain=settle(weight)
 for _ in range(63):
  new=settle({k:tuple(a+max((chain[v][j] for v in waiting[k]),default=0) for j,a in enumerate(weight[k])) for k in keys})
  if new==chain:break
  chain=new
 F,S,P,Q=chain['root']
 if derive:m['caps']=(F+1,S,P,Q)
 else:check(m['caps']==(F+1,S,P,Q),'canonical capacities')
 return m

def diagnostics(m):
 """Derive exact diagnostic strings and coverage; consume closed tokens."""
 from rule_reader import tokens, string, nat
 rows=m['rows'];ids=m['ids'];idx={v:k for k,v in ids.items()}
 def cells(n,top):
  b='root' if top or n==m['entry'] else f'definition_{idx[n]}'
  F=m['bodies'][b][0];P=m['params'][n];names=[[] for _ in range(F)]
  pars=['root'] if top else m['formal'].get(n,[n+'.' + p for p in m['source_parameters'][n]])
  for i,p in enumerate(pars):names[i]=[p]
  own=[r for i,r in enumerate(rows) if i and r['definition']==n]
  for r in own:
   if r['op']=='LET':names[r['binding']].append(r['site'])
   for _,c,s in r['arms']:names[c].append(s)
   for hr in r.get('heads',[]):
    for _,c,s in hr:
     if s is not None:names[c].append(s)
  first=min(r['dest'] for r in own)
  for i in range(first,F):names[i]=[('' if top else n+'.')+'t'+str(i-first+1)]
  return [a[0] if len(a)==1 else n+'.cell.'+str(i) for i,a in enumerate(names)]
 calls={}
 for i,r in enumerate(rows):
  if r['op']=='CALL':calls.setdefault(r['callee'],[]).append(i)
 for x,k in zip(m['diagnostics'],range(4)):
  p=0;empty=k%2==0
  def take(s):
   nonlocal p;t=tokens(s);check(x[p:p+len(t)]==t,'diagnostic syntax');p+=len(t)
  def msg(s):
   nonlocal p;check(p<len(x) and string(x[p])==s,'diagnostic label');p+=1
  def returns(name):
   take('return read?' if empty else 'return')
   msg(('empty read source ' if empty else 'full destination ')+name)
   if empty:take(':');msg('empty '+name)
   take(';')
  def each(names):
   for i,n in enumerate(names):take(f'if(i=={i})');returns(n)
  take('{')
  if k<2:each(cells(m['entry'],True));returns('projection')
  else:
   kind='empty' if empty else 'full';suffix=',read' if empty else ''
   take(f'if(i==SIZE_MAX) return a1_{kind}(i{suffix}); switch(call){{')
   for n,sites in calls.items():
    for j in sites:take(f'case {j}:')
    each(cells(n,False));take('break;')
   take(f'}} return a1_{kind}(i{suffix});')
  take('}');check(p==len(x),'diagnostic extra tokens')
 return m
def unscreened(m):
 # Reachable by static call graph, conservatively including all alternatives
 # except rules after a wholly variable head. Source binding preceded this.
 rows=m['rows'];todo=[m['entry']];seen=set()
 prim={'ADD','SUB','COMPARE','MUL','DIVMOD','SHL','SHR','AND','OR','XOR','GET','LENGTH'}
 while todo:
  n=todo.pop()
  if n in seen:continue
  seen.add(n);i=m['roots'][n];r=rows[i]
  work=[]
  if r['op']=='RULES':
   for a,h in zip(r['children'],r['heads']):
    work.append(a)
    if all(not tags and label is not None for tags,_,label in h):break
  else:work.append(i)
  while work:
   j=work.pop();r=rows[j];work.extend(r['children'])
   if r['op']=='CALL':todo.append(r['callee'])
   elif r['op'] in prim:
    for a in r['children']:
     while rows[a]['op']=='LET':a=rows[a]['children'][1]
     check(rows[a]['op']!='ANALYSIS','live analysis operand outside domain')
 return m
