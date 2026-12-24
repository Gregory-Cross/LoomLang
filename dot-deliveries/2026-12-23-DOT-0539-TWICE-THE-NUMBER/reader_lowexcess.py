"""Enumerate all chains whose cost above first-width lower bound ≤ e.
No target-specific data or author numbers; increasing maximum width and extra
low-width formations are allowed in arbitrary relative order.
"""
import sys,json,time
def bits(x):return max(1,x.bit_length())
def sums_subs(S):
 for j,a in enumerate(S):
  for b in S[:j+1]:
   yield a+b
   yield a-b
def run(E,W):
 # states at each maximum width, map available tuple -> used extra cost;
 # transitions to a larger width are mandatory and cost 0 excess.
 states={(1,):0}
 targets={1:0}
 for L in range(1,W+1):
  m=time.monotonic(); count=0
  # process low-width additions with bounded extra cost, until no more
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
     if l> L+1:raise AssertionError('width jump')
     if l==L+1:
      if L==W:continue
      T=S+(z,)
      if nxt.get(T,E+1)>e:nxt[T]=e
      targets[z]=min(e,targets.get(z,E+1))
     elif e+l<=E:
      T=tuple(sorted((*S,z))); e2=e+l
      if D.get(T,E+1)>e2:D[T]=e2;bucket[e2].append(T)
      targets[z]=min(e2,targets.get(z,E+1)) if l==L else targets.get(z,E+1)
  # All paths to width L targets with excess ≤E covered by states at L;
  # overshoot from width L+1 impossible for L≥E, since first larger costs L+1>E.
  failures=[]
  if L>=E+1:
   for n in range(1<<(L-2),1<<(L-1)) if L>=2 else []:
    if bits(n)>=E and targets.get(2*n,E+1)<targets.get(n,E+1):
     failures.append((n,targets.get(n,E+1),targets[2*n]))
  print(json.dumps(dict(E=E,width=L,states=len(D),visited=count,nextlen=len(nxt),seconds=round(time.monotonic()-m,6),failures=failures,targets={n:e for n,e in targets.items() if bits(n)==L and e<=E})),flush=True)
  states=nxt
if __name__=='__main__':run(int(sys.argv[1]),int(sys.argv[2]))
