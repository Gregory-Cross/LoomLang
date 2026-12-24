"""Independent integer mathematics, digit-step checks (not evaluator source)."""
from itertools import product
from collections import Counter
def bits(x):return max(1,abs(x).bit_length())
def digits(x,i):return (x>>i)&1
def borrow_pair(a,b):
 m=max(bits(a),bits(b));ba=bb=0;d1=d2=0;count=0
 for i in range(m):
  x,y=digits(a,i),digits(b,i);u=x-y-ba;v=y-x-bb
  d1|=(u&1)<<i;d2|=(v&1)<<i;ba=int(u<0);bb=int(v<0);count+=1
 assert not (ba and bb)
 val=d2 if ba else d1;assert val==abs(a-b)
 # second full m-column pass replays the chosen difference and checks emission
 m2=max(bits(a),bits(b));s,t=(b,a) if ba else (a,b);borrow=0;em=0
 for i in range(m2):
  u=digits(s,i)-digits(t,i)-borrow;em|=(u&1)<<i;borrow=int(u<0);count+=1
 assert not borrow and em==val and count==2*m
 return count
def restoring(A,D):
 # Magnitude Euclidean division by shifted divisor, one quotient bit per round.
 # High-level digit counts; comparison and subtraction each bounded by B=b+1.
 assert A>=0 and D>0
 a,b=bits(A),bits(D);K=max(0,a-b+1);B=b+1;rem=A;Q=0
 for j in range(K-1,-1,-1):
  t=D<<j
  if rem>=t:rem-=t;Q|=1<<j
 assert A==D*Q+rem and 0<=rem<D
 # Track quotient carry position and remainder complement via actual digits.
 t=next((i for i in range(K) if not digits(Q,i)),K)
 if rem:
  r2=0;borrow=0
  for i in range(b):
   z=digits(D,i)-digits(rem,i)-borrow;borrow=int(z<0);r2|=(z&1)<<i
  assert borrow==0 and r2==D-rem
  assert Q+1==(Q>>(t+1)<<(t+1))+(1<<t)
 else:r2=0
 return Q,rem,r2
diffs=0
for a,b in product(range(256),repeat=2):borrow_pair(a,b);diffs+=1
law=Counter()
for x,y in product(range(-256,257),repeat=2):
 if y:
  D=abs(y);Q,s,r2=restoring(abs(x),D);q=Q if x>=0 else -Q if s==0 else -(Q+1);q=q if y>0 else -q;r=s if x>=0 else r2
  assert (q,r)==(x//D*(1 if y>0 else -1),x%D)
  assert x==y*q+r and 0<=r<D;law['division']+=1
 assert (-(-x)==x) and abs(x)>=0 and abs(x)==(x if x>=0 else -x)
 assert x+(-x)==0
 assert (x<y)+(x==y)+(x>y)==1
 assert (x+y)-y==x
 law['integer/order/sum']+=1
print({'dual_borrow_pairs':diffs,'laws':dict(law)})
