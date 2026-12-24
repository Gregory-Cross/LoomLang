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

def plans(m):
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
  if idx[n]!=0 or called:
   hand[n]={j for j in tails(i) if rows[j]['callee']!=n}
 # Connected components of the undirected handover relation.
 links={n:set() for n in roots}
 for n,sites in hand.items():
  for i in sites:
   target=rows[i]['callee'];links[n].add(target);links[target].add(n)
 seen=set();groups={};allhand=set().union(*hand.values())
 for n in roots:
  if not links[n] or n in seen:continue
  part={n};todo=[n]
  while todo:
   for v in links[todo.pop()]-part:part.add(v);todo.append(v)
  seen|=part
  ways={i:'definition_'+str(idx[r['callee']]) for i,r in enumerate(rows) if r['op']=='CALL' and r['callee'] in part and i not in selftail and (i in allhand or hand[r['callee']])}
  groups['group_'+str(min(map(idx.__getitem__,part)))]=(max(rows[i]['arity'] for i in ways),ways)
 check(m['groups']==groups,'driver exact ways/width/groups')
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
  give=set() if k=='root' else {j for j in tails(roots[n]) if rows[j]['callee']!=n}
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
 F,S,P,Q=chain['root'];check(m['caps']==(F+1,S,P,Q),'canonical capacities')
 return m
