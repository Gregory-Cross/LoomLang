"""Finite control for the primary cited prefix-interval class; no proof claim."""
from itertools import product
from check_original import cycle_lengths,inv,maj,parts
for n in range(1,13):
 types=set(); count=0
 for bits in product((0,1),repeat=n-1):
  lo=0;hi=n-1;rev=[]
  for b in bits:
   if b:rev.append(hi);hi-=1
   else:rev.append(lo);lo+=1
  w=(lo,)+tuple(reversed(rev));assert inv(w)==maj(w);types.add(cycle_lengths(w));count+=1
 expected=set(parts(n));missing=sorted(expected-types)
 print(n,count,len(types),len(expected),missing[:12],len(missing),flush=True)
