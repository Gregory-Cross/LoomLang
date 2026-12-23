"""Independent concrete construction of successor on labeled orbit points.
Checks the explicit signed order and exact inverse/reverse-complement identity
against actual Lean outputs, as frozen. No use of previous certificate code.
"""
import ast,sys
from test_witness import cycles,inv,maj
# Sort keys implemented by nested group iteration, not Lean's merge sort.
def order(parts):
 N=sum(parts);groups={m:[j for j,v in enumerate(parts) if v==m] for m in set(parts)}
 fixed=[('F',1,i,0) for i in groups.get(1,[])]
 zero=[('Z',m,i,r) for r in range(N-2,0,-1) for m in range(N,2,-1) if r<=m-2 for i in groups.get(m,[])]
 a=[('A',m,i,0) for m in range(N,2,-1) for i in groups.get(m,[])]
 two=[('T',2,i,r) for i in groups.get(2,[]) for r in (0,1)]
 b=[('B',m,i,0) for m in range(3,N+1) for i in reversed(groups.get(m,[]))]
 points=fixed+zero+a+two+b;pos=len(fixed)+len(zero);assert len(points)==len(set(points))==N
 def successor(p):
  k,m,i,r=p
  if k=='F':return p
  if k=='Z':return ('Z',m,i,r-1) if r>1 else ('A',m,i,0)
  if k=='A':return ('B',m,i,0)
  if k=='B':return ('Z',m,i,m-2)
  assert k=='T';return two[len(two)-1-two.index(p)]
 rank={p:i+1 for i,p in enumerate(points)};p=[rank[successor(v)] for v in points];assert cycles(p)==tuple(parts)
 assert all(p[i]<p[i+1] for i in range(max(0,pos-1)))
 assert all(p[i]>p[i+1] for i in range(pos,len(p)-1))
 # At the boundary either side can be peak; no need for imposed inequality.
 ip={y:i+1 for i,y in enumerate(p)};w=[N+1-ip[N+1-i] for i in range(1,N+1)]
 assert cycles(w)==tuple(parts) and inv(w)==maj(w)
 return w,p,pos
if __name__=='__main__':
 n=0;peak_left=peak_right=0
 for line in open(sys.argv[1]):
  lam,actual=map(ast.literal_eval,line.split('\t'));w,p,pos=order(lam);assert w==actual,(lam,w,actual)
  if 0<pos<len(p):
   if p[pos-1]>p[pos]:peak_left+=1
   else:peak_right+=1
  n+=1
 print('signed successor / direct inverse-complement match all Lean outputs:',n)
 print('cross-block peak on left:',peak_left,'right:',peak_right,'degenerate one block:',n-peak_left-peak_right)
