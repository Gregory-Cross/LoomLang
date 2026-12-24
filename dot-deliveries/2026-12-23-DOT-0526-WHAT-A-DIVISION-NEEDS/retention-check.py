"""Retained digit copies from exact oracle q,r; independent bound/emit check,
separate from nonrestoring digit-sweep experiment. Never forms named Loom values."""
import random,json
from schedules import bits,bit
def check(n,d):
 a,b=bits(n),bits(d)
 if a<b:return 0,0
 K=a-b+1;R=a+4;B=b+1;q,r=divmod(n,d)
 # Explicit retained K quotient and B buffer cells; normalize both.
 qdigits=[bit(q,i) for i in range(K)];rdigits=[bit(r,i) for i in range(B)]
 qwidth=1;rwidth=1
 for i,v in enumerate(qdigits):
  if v:qwidth=i+1
 for i,v in enumerate(rdigits[:b]):
  if v:rwidth=i+1
 assert qwidth==bits(q) and rwidth==bits(r)
 # Only after funded ConstructionCheck copy significant digits; reserve R slots.
 formed=0;qq=rr=0
 for i in reversed(range(K)):
  if i<qwidth:qq|=qdigits[i]<<i;formed+=1
 for i in reversed(range(b)):
  if i<rwidth:rr|=rdigits[i]<<i;formed+=1
 for _ in range(3):formed+=1
 assert (qq,rr)==(q,r) and formed==3+bits(q)+bits(r)<=R
 # If denied, zero logical formations. This is a model, not actual allocator fault behavior.
 return formed,R
r=random.Random(5262);cnt=0;skipped=0
for n in range(1024):
 for d in range(1,1024):
  c,R=check(n,d)
  if R:cnt+=1;skipped+=R-c
for _ in range(1000):
 a=r.randrange(1,401);b=r.randrange(1,401);n=r.randrange(1<<(a-1),1<<a);d=r.randrange(1<<(b-1),1<<b)
 c,R=check(n,d)
 if R:cnt+=1;skipped+=R-c
print(json.dumps({'funded_cases':cnt,'skipped_reserved_emission_slots':skipped}))
