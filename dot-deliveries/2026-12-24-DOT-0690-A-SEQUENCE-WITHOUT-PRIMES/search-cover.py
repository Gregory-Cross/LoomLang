from math import gcd,lcm,isqrt
import random
from collections import Counter
M=720
s=bytearray(b'\x01')*1000001;s[:2]=b'\x00\x00'
for i in range(2,isqrt(len(s)-1)+1):
 if s[i]:s[i*i::i]=b'\x00'*len(s[i*i::i])
ds=[i for i in range(1,M+1) if M%i==0]
def f(n,p):
 if not n:return 0,1
 x,y=f(n//2,p);u=x*((2*y-x)%p)%p;v=(x*x+y*y)%p
 return (v,(u+v)%p) if n&1 else (u,v)
P=[]
for p in range(2,len(s)):
 if s[p] and f(M,p)[0]==0:
  P.append((p,next(m for m in ds if f(m,p)[0]==0)))
print('P',P,flush=True)
print('counts',Counter(m for p,m in P),flush=True)
# greedily coordinate-descent each one-class row; exact bitset and deterministic seed
R=random.Random(690)
bits=[[(sum(1<<i for i in range(r,M,m))) for r in range(m)] for p,m in P]
best=0
# Remove high modulus rows from dense optimization, greedily fill holes after small ranks.
for t in range(20000):
 # initial random, greedy round after
 order=list(range(len(P)));R.shuffle(order)
 rs=[R.randrange(m) for p,m in P]
 for _ in range(12):
  R.shuffle(order)
  for i in order:
   others=0
   for j in order:
    if i!=j:others|=bits[j][rs[j]]
   nbs=[(v&~others).bit_count() for v in bits[i]]
   mx=max(nbs)
   rs[i]=R.choice([r for r,x in enumerate(nbs) if x==mx])
  whole=0
  for i,r in enumerate(rs):whole|=bits[i][r]
  c=whole.bit_count()
  if c>best:
   best=c;print('best',M,best,t,[(p,r,m) for (p,m),r in zip(P,rs)],flush=True)
  if c==M:raise SystemExit
