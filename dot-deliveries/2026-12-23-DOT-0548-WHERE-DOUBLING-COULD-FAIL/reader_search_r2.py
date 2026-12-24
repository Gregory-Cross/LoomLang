"""Independent low-excess level-set enumeration; no earlier search imported."""
import sys,time,json
from bisect import bisect_left,bisect_right
CAP=2_000_000
def F(k):return k*(k+1)//2-1
def lower_candidates(S,maxz):
 z=set()
 for i,a in enumerate(S):
  if a+1>maxz:break
  for b in S[:bisect_right(S,maxz-a,0,i+1)]:z.add(a+b)
 for i,a in enumerate(S):
  for b in S[bisect_left(S,a-maxz,0,i):i]:z.add(a-b)
 return z
def higher_candidates(S,L,unique):
 threshold=1<<L
 if unique:
  a=S[-1]
  return {a+b for b in S[bisect_left(S,threshold-a):]}
 ans=set()
 for i in range(len(S)-1,-1,-1):
  a=S[i]
  if 2*a<threshold:break
  for b in S[bisect_left(S,threshold-a,0,i+1):i+1]:ans.add(a+b)
 return ans
def run(E,W):
 current=[set() for _ in range(E+1)];current[0].add((1,)); targets={1:0}
 for L in range(1,W+1):
  t=time.monotonic();ncur=sum(map(len,current));nnext=0;vis=0;stop=None
  nxt=[set() for _ in range(E+1)]
  for e,states in enumerate(current):
   for S in states:
    vis+=1
    if L<=E+1 and E-e>=2:
     lim=min((1<<(E-e))-1,(1<<L)-1)
     for z in lower_candidates(S,lim).difference(S):
      if z<=1:continue
      w=z.bit_length();e2=e+w
      assert e2<=E and w<=L
      T=tuple(sorted(S+(z,)))
      if T not in current[e2]:
       current[e2].add(T);ncur+=1
       if ncur>CAP:stop='current state limit';break
      ez=F(L)+e2-F(w)
      if ez<=E and ez<targets.get(z,E+1):targets[z]=ez
     if stop:break
    if L<W:
     for z in higher_candidates(S,L,L>=E+1):
      T=S+(z,)
      if T not in nxt[e]:
       nxt[e].add(T);nnext+=1
       if nnext>CAP:stop='next state limit';break
      if e<targets.get(z,E+1):targets[z]=e
     if stop:break
   if stop:break
  if stop:
   print(json.dumps(dict(E=E,complete_through=L-1,blocked_width=L,reason=stop,states=ncur,next_states=nnext,visited_partial=vis,seconds=round(time.monotonic()-t,6))),flush=True)
   return
  print(json.dumps(dict(E=E,complete_through=L,states=ncur,next_states=nnext,visited=vis,seconds=round(time.monotonic()-t,6))),flush=True)
  current=nxt
 failures=[(m//2,targets.get(m//2,E+1),e) for m,e in targets.items() if m>1 and m%2==0 and e<targets.get(m//2,E+1)]
 print(json.dumps(dict(E=E,complete_through=W,target_count=len(targets),even_count=sum(m%2==0 for m in targets),failures=failures,targets=targets),sort_keys=True),flush=True)
if __name__=='__main__':run(int(sys.argv[1]),int(sys.argv[2]))
