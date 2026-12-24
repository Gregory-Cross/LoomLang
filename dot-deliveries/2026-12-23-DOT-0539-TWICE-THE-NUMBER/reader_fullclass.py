"""Corrected globally tracked minimal excess classes; exhaustive at fixed e/width."""
import sys,json,time
def bits(x):return max(1,x.bit_length())
def F(L):return L*(L+1)//2-1
def sums_subs(S):
 for j,a in enumerate(S):
  for b in S[:j+1]:yield a+b;yield a-b
def run(E,W):
 states={(1,):0};targets={1:0}
 for L in range(1,W+1):
  m=time.monotonic();count=0
  bucket=[[] for _ in range(E+1)]
  D=states
  for S,e in states.items():bucket[e].append(S)
  nxt={}
  for e,items in enumerate(bucket):
   for S in items:
    if D[S]!=e:continue
    count+=1
    ss=set(S)
    for z in set(sums_subs(S)):
     if z<=1 or z in ss:continue
     l=bits(z)
     assert l<=L+1
     if l==L+1:
      if L==W:continue
      T=S+(z,)
      if nxt.get(T,E+1)>e:nxt[T]=e
      targets[z]=min(e,targets.get(z,E+1))
     elif e+l<=E:
      T=tuple(sorted((*S,z)));e2=e+l
      if D.get(T,E+1)>e2:D[T]=e2;bucket[e2].append(T)
      # target was formed possibly after overshooting; use its own width.
      ez=F(L)+e2-F(l)
      if ez<=E:targets[z]=min(ez,targets.get(z,E+1))
  print(json.dumps(dict(E=E,width=L,states=len(D),visited=count,nextlen=len(nxt),seconds=round(time.monotonic()-m,6))),flush=True)
  states=nxt
 # W>=2E+4 when used as full class; target widths> E cannot overshoot
 # at excess E, and any small target overshoot fits in W.
 failures=[]
 for z,ez in targets.items():
  if z>1 and z%2==0 and ez<targets.get(z//2,E+1):
   failures.append((z//2,targets.get(z//2,E+1),ez))
 print(json.dumps(dict(E=E,final_width=W,target_count=len(targets),failures=failures,targets=targets)),flush=True)
if __name__=='__main__':run(int(sys.argv[1]),int(sys.argv[2]))
