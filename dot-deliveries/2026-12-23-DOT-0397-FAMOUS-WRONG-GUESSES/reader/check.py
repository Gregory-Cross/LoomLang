import resource,itertools,math
from fractions import Fraction
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
F=2**(2**5)+1
assert 1<641<F and 1<6700417<F and 641*6700417==F
assert 641*6700416==F-641 and 1*F==F
print('F5',F,'factorization',641*6700417,'near miss',641*6700416)
for ds,valid,wanted in [([2,3,3,4]+[11]*6,True,False),([2,3,3,4]+[11]*5+[12],True,True),([2,3,3,4,10]+[11]*5,False,None)]:
 L=math.lcm(*ds);ws=[L//d for d in ds];s=sum(ws)
 assert (Fraction(s,L)<Fraction(59,30))==valid
 can=[]
 for m in range(1<<len(ds)):
  a=sum(w for i,w in enumerate(ws)if m>>i&1)
  if s-L<=a<=L:can.append(m)
 print(ds,'sum',Fraction(s,L),'indexed subsets',1<<len(ds),'feasible',len(can),'first',([d for i,d in enumerate(ds)if can[0]>>i&1]if can else None))
 if wanted is not None:assert bool(can)==wanted
print('PASS hand control only')
