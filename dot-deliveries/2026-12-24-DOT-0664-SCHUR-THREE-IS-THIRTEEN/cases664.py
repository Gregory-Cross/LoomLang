"""Fixed case split of Schur colourings; no general solver or method search."""
import json,pathlib,sys
D=pathlib.Path(__file__).parent

def originals(n,c):
 v=lambda i,t:(i-1)*c+t+1
 cs=[[v(i,t)for t in range(c)]for i in range(1,n+1)]
 for i in range(1,n+1):
  for t in range(c):
   for u in range(t+1,c):cs.append([-v(i,t),-v(i,u)])
 ids=[]
 for a in range(1,n+1):
  for b in range(a,n-a+1):
   for t in range(c):
    ids.append((a,b,t,len(cs)));cs.append([-v(a,t),-v(b,t),-v(a+b,t)]if a!=b else [-v(a,t),-v(a+b,t)])
 return cs,ids

def packet(n,c):
 v=lambda i,t:(i-1)*c+t+1
 cs,ids=originals(n,c);tab=list(cs);derived=[];branches=0
 def norm(xs):return sorted(set(xs),key=abs)
 def add(cl,h):
  i=len(tab);assert all(0<=j<i for j in h);cl=norm(cl);tab.append(cl);derived.append([cl,h]);return i
 def res(i,j,p):
  a,b=tab[i],tab[j];assert p in a and -p in b;cl=norm([x for x in a if x!=p]+[x for x in b if x!=-p]);assert not any(-x in cl for x in cl);return add(cl,[i,j])
 def visit(prefix):
  nonlocal branches;branches+=1
  target=[-v(i+1,t)for i,t in enumerate(prefix)]
  for a,b,t,idx in ids:
   if a+b<=len(prefix) and prefix[a-1]==prefix[b-1]==prefix[a+b-1]==t:
    assert set(tab[idx])<=set(target);return idx if norm(tab[idx])==norm(target)else add(target,[idx])
  i=len(prefix)+1
  if i>n:raise ValueError(('colouring exists',prefix))
  ch=[visit(prefix+[t])for t in range(c)];cur=i-1
  for t,j in enumerate(ch):cur=res(cur,j,v(i,t))
  assert tab[cur]==norm(target);return cur
 visit([]);assert tab[-1]==[];return dict(n=n,c=c,initial=cs,derived=derived,case_nodes=branches)

def audit(p):
 tab=list(p['initial']);n=p['n']*p['c'];assert p['derived'] and p['derived'][-1][0]==[]
 for target,hints in p['derived']:
  known={-x for x in target};assert all(0<abs(x)<=n for x in target);ok=False
  for j,i in enumerate(hints):
   assert 0<=i<len(tab);c=tab[i];assert all(x not in known for x in c)
   u=[x for x in c if -x not in known]
   if not u:assert j==len(hints)-1;ok=True;break
   assert len(u)==1;known.add(u[0])
  assert ok;tab.append(target)
 return True
if __name__=='__main__':
 for n,c in [(5,2),(14,3)]:
  p=packet(n,c);audit(p);raw=json.dumps(p,separators=(',',':'))+'\n';(D/f'CERT-{n}-{c}.json').write_text(raw);print(n,c,len(p['initial']),len(p['derived']),p['case_nodes'],len(raw))
