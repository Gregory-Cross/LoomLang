"""Fixed mathematical constructions of seven named refutations. No general SAT solver."""
from itertools import combinations,product

def norm(c):return sorted(set(c),key=lambda x:(abs(x),x))
class Packet:
 def __init__(self,n,initial):self.n=n;self.initial=[norm(c)for c in initial];self.table=list(self.initial);self.derived=[]
 def add(self,c,h):
  c=norm(c);i=len(self.table);assert all(0<=j<i for j in h);self.table.append(c);self.derived.append([c,h]);return i
 def weaken(self,c,i):
  c=norm(c);assert set(self.table[i])<=set(c)
  return i if self.table[i]==c else self.add(c,[i])
 def res(self,i,j,p):
  a,b=self.table[i],self.table[j];assert p in a and -p in b
  c=norm([x for x in a if x!=p]+[x for x in b if x!=-p]);assert not any(-x in c for x in c)
  return self.add(c,[i,j])
 def record(self,name):assert self.derived and self.table[-1]==[];return dict(name=name,n=self.n,initial=self.initial,derived=self.derived)

def pigeon(p,h):
 v=lambda i,j:i*h+j+1
 ini=[[v(i,j)for j in range(h)]for i in range(p)];coll={}
 for i,k in combinations(range(p),2):
  for j in range(h):coll[i,k,j]=len(ini);ini.append([-v(i,j),-v(k,j)])
 q=Packet(p*h,ini)
 def branch(prefix):
  target=[-v(i,j)for i,j in enumerate(prefix)]
  for i,k in combinations(range(len(prefix)),2):
   if prefix[i]==prefix[k]:return q.weaken(target,coll[i,k,prefix[i]])
  i=len(prefix);assert i<p
  children=[branch(prefix+[j])for j in range(h)];cur=i
  for j,child in enumerate(children):cur=q.res(cur,child,v(i,j))
  assert q.table[cur]==norm(target);return cur
 branch([]);return q.record(f'pigeon-{p}-in-{h}')

def ramsey6():
 edges={e:i+1 for i,e in enumerate(combinations(range(6),2))};edge=lambda i,j:edges[tuple(sorted((i,j)))];ini=[];tri={}
 for u in combinations(range(6),3):
  es=[edge(i,j)for i,j in combinations(u,2)]
  for color in [1,-1]:tri[u,color]=len(ini);ini.append([-color*l for l in es])
 q=Packet(15,ini);star={}
 # Three equal incident edges would force the opposite color on the internal triangle.
 for u in combinations(range(1,6),3):
  for color in [1,-1]:
   cur=tri[u,-color]
   for i,j in combinations(u,2):cur=q.res(cur,tri[(0,i,j),color],color*edge(i,j))
   target=norm([-color*edge(0,j)for j in u]);assert q.table[cur]==target;star[u,color]=cur
 # Fixed five-star Boolean expansion with explicitly derived forbidden triples.
 def branch(prefix):
  target=[-color*edge(0,i+1)for i,color in enumerate(prefix)]
  for u in combinations(range(1,len(prefix)+1),3):
   if len({prefix[i-1]for i in u})==1:return q.weaken(target,star[u,prefix[u[0]-1]])
  i=len(prefix)+1;assert i<=5
  pos=branch(prefix+[1]);neg=branch(prefix+[-1]);cur=q.res(neg,pos,edge(0,i));assert q.table[cur]==norm(target);return cur
 branch([]);return q.record('ramsey-6-two-colours')

def small():
 q=Packet(1,[[1],[-1]]);q.res(0,1,1);yield q.record('opposing-units')
 q=Packet(2,[[1,2],[-1],[-2]]);i=q.res(0,1,1);q.res(i,2,2);yield q.record('two-literal-disjunction')
 q=Packet(2,[[1,2],[-1,2],[1,-2],[-1,-2]]);i=q.res(0,1,1);j=q.res(2,3,1);q.res(i,j,2);yield q.record('all-two-bit-clauses')
 # Proper 2-colouring of the triangle: x!=y, y!=z, z!=x.
 q=Packet(3,[[1,2],[-1,-2],[2,3],[-2,-3],[1,3],[-1,-3]])
 i=q.res(0,3,2);j=q.res(2,1,2);a=q.res(i,4,-3);b=q.res(j,5,3);q.res(a,b,1);yield q.record('odd-triangle-two-colour')

def chain(n):
 # x1; each implication x_i→x_(i+1); not x_n. Add each forced unit, then empty.
 ini=[[1]]+[[-i,i+1]for i in range(1,n)]+[[-n]];q=Packet(n,ini);cur=0
 for i in range(1,n):cur=q.res(cur,i,i)
 q.res(cur,n,n);return q.record(f'chain-{n}')

if __name__=='__main__':
 import pathlib,json
 D=pathlib.Path(__file__).parent;rows=[pigeon(3,2),pigeon(4,3),ramsey6(),*small()];(D/'EXAMPLES.json').write_text(json.dumps(rows,separators=(',',':'))+'\n');(D/'PRICE-CASES.json').write_text(json.dumps([chain(n)for n in (4,8,16)],separators=(',',':'))+'\n');print([(r['name'],len(r['initial']),len(r['derived']))for r in rows])
