import json,time,itertools,collections,hashlib
from POLY import *
def main():
 start=time.monotonic(); separate={}
 # Cross-check both exact methods on every finite field residue, not just
 # residues appearing in integer input. Count factorizations multiplicity.
 checks=0; par={}
 for p in P:
  for n in range(1,6):
   t=product_masks(p,n)
   for a,m in t.items():
    assert mask_factor(a,p)==m
   checks+=len(t)
 print(json.dumps({'finite_field_checks':checks,'elapsed_s':time.monotonic()-start}),flush=True)
 for n in range(1,6):
  c=collections.Counter(); overlap=collections.Counter()
  for aa in product(range(-5,6),repeat=n):
   a=aa+(1,)
   e0=any(eisen(a,p,0) for p in P)
   e1=any(eisen(a,p,1) for p in P)
   e=e0 or e1
   ms=[product_masks(p,n)[residues(a,p)] for p in P]
   m1=0 in ms;m2=m1 or any(x&y==0 for x,y in combinations(ms,2))
   c['total']+=1;c['E0']+=e0;c['E1']+=e1;c['E1_only']+=e1 and not e0;c['E']+=e
   c['M1']+=m1;c['M2_incl_M1']+=m2;c['M2_only']+=m2 and not m1
   c['both']+=e and m2;c['E_only']+=e and not m2;c['M_only']+=m2 and not e;c['neither']+=not(e or m2)
  separate[n]=dict(c);print(json.dumps({'degree':n,**c}),flush=True)
 total=collections.Counter()
 for r in separate.values():total.update(r)
 print(json.dumps({'all':dict(total),'elapsed_s':time.monotonic()-start}),flush=True)
if __name__=='__main__':main()
