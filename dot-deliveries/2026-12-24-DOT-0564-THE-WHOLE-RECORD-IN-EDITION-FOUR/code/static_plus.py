"""Checks absent from 0553; derived from decoded rows and written source.
No emitter imports. Canonical dimensions are stronger than mere safe oversizing.
"""
class Reject(ValueError):pass
def need(ok,msg):
 if not ok:raise Reject(msg)
def check(m,d):
 rows=m['rows'];first={};by={}
 for i,r in enumerate(rows):first.setdefault(r['site'],i);by.setdefault((r['definition'],r['occ']),i)
 need(m['first']==[first[r['site']] for r in rows],'canonical FIRST mapping')
 expected=[by[n,s] for n,df in d['program']['definitions'].items() for s,v in df['sites'].items() if v[0]=='literal']
 need(m['written']==expected,'ordered literal first roots')
 names=m['ids'];weights={};edges={};frames={}
 for i,n in names.items():
  b='root' if i==0 else 'definition_'+str(i);F=m['bodies'][b][0];own=[r for r in rows if r['definition']==n];used=[m['params'][n]-1]+[z for r in own for z in [r['dest'],r['binding'],*[c for _,c,_ in r['arms']]]]
  need(F==max(used)+1,'canonical frame length');frames[n]=F
  if i==0 and 'definition_0' in m['bodies']:need(m['bodies']['definition_0'][0]==F,'wrapper frame length')
  targets=set()
  def walk(j,last):
   r=rows[j];op=r['op'];ch=r['children'];g=[walk(k,last and op in ('LET','ANALYSIS') and p>0) for p,k in enumerate(ch)]
   s=max((a for a,b,c in g),default=0);p=max((b for a,b,c in g),default=0);q=max((c+int(op=='ANALYSIS' and z==0) for z,(a,b,c) in enumerate(g)),default=0)
   if op=='CALL':
    s+=1;p+=len(ch)
    if not(last and r['callee']==n):targets.add(r['callee'])
   return s,p,q
  weights[n]=(F,*walk(m['roots'][n],True));edges[n]=targets
 chain=weights.copy()
 for _ in range(63):
  nxt={n:tuple(w+max((chain[g][j] for g in edges[n]),default=0) for j,w in enumerate(ww)) for n,ww in weights.items()}
  if nxt==chain:break
  chain=nxt
 T,S,P,Q=chain[m['entry']]
 if not m.get('groups'):need(m['caps']==(T+1,S,P,Q),'canonical table capacities')
 else:need(m['caps'][0]>=max(frames.values())+1,'minimum group frame capacity')
 return m
