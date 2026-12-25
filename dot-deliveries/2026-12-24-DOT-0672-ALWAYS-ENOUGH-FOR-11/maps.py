"""Ten ordinary planar rotation maps (not adversarial inputs), and source-known wrong evidence as separate control."""
from collections import deque
from pathlib import Path
import json,sys
def M(v):return max(10,v) if type(v)==int else max([10,len(v)]+[M(x) for x in v])
def bound(m):
 B=(4*m+4).bit_length();c=(4*B+4).bit_length();K=233*m*m+1037*m+977
 return [K*(5*B+4*c+3),K*(B+1)]
def map_certificate(n,E,R=None):
 E=[list(e) for e in E]
 if R is None:
  R=[[] for i in range(n)]
  for e,(u,v) in enumerate(E):R[u].append(2*e);R[v].append(2*e+1)
 H=[]; D=[None]*(2*len(E))
 def src(d):return E[d//2][d%2]
 seen=set()
 for d in range(len(D)):
  if d in seen:continue
  H.append([]); j=d
  while j not in seen:
   seen.add(j);u=src(j);h=len(H)-1;p=len(H[h]);H[h].append(j)
   D[j]=[u,R[u].index(j),h,p,j^1]
   o=j^1; row=R[src(o)];j=row[(row.index(o)+1)%len(row)]
  assert j==d
 A=[None]*n;m=len(E)
 for v in range(n):
  if A[v] is not None:continue
  A[v]=[v,0,m];Q=deque([v])
  while Q:
   u=Q.popleft()
   for d in R[u]:
    w=src(d^1)
    if A[w] is None:A[w]=[v,A[u][1]+1,d//2];Q.append(w)
 # Independent check Euler count for all connected components
 for root in range(n):
  if A[root][0]!=root:continue
  nv=sum(x[0]==root for x in A);ne=sum(A[u][0]==root for u,v in E);nf=sum(A[src(f[0])][0]==root for f in H)
  assert ne==0 or nv-ne+nf==2,(n,E,R,H,A)
 return [n,E,0,[R,D,H,A]]
def cycle(n):return map_certificate(n,[(i,(i+1)%n) for i in range(n)])
def path(n):return map_certificate(n,[(i,i+1) for i in range(n-1)])
def star(n):return map_certificate(n,[(0,i) for i in range(1,n)])
def run(out):
 p=[]
 def add(name,x):m=M(x);p.append(dict(name=name,input=x,expected="planar.0",M=m,grant=bound(m)))
 add("triangle",cycle(3));add("square",cycle(4));add("cycle7",cycle(7));add("cycle10",cycle(10))
 add("path4",path(4));add("path8",path(8));add("star5",star(5));add("star9",star(9))
 add("two-triangles-and-isolate",map_certificate(7,[(0,1),(1,2),(2,0),(3,4),(4,5),(5,3)]))
 add("branched-tree",map_certificate(9,[(0,1),(0,2),(0,3),(1,4),(1,5),(2,6),(3,7),(3,8)]))
 out.write_text(json.dumps(p,separators=(',',':'))+'\n')
if __name__=='__main__':run(Path(sys.argv[1]))
