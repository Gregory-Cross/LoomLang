from finder import find
from itertools import product
total=yes=no=0
for n in range(4):
 for m in range(4):
  for rows in product(range(1<<(n+1)),repeat=m):
   z=find(n,rows);mode,w=z[-2:]
   good=[x for x in range(1<<n) if all(((r&x).bit_count()&1)==r>>n for r in rows)]
   assert mode==int(not good)
   if mode==0:assert w in good;yes+=1
   else:
    acc=0
    for i,r in enumerate(rows):
     if w>>i&1:acc^=r
    assert w<1<<m and acc==1<<n;no+=1
   total+=1
print('PASS',total,'SAT',yes,'UNSAT',no)
