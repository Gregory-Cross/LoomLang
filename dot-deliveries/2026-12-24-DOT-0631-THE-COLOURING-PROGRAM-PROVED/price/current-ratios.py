import json,pathlib,fractions
import price as m
d=pathlib.Path(__file__).resolve().parent.parent
rows=json.load(open(d/'native'/'PLAN.json'));packed=json.load(open(d/'packed.json'))
out=[]
for r in rows:
 x=r['data'];v,price,counts=m.run(packed,x)
 assert (v,price)==(r['expected'],r['price'])
 if m.domain(x):
  n,k,*_=x;grant=m.allowance(n,k)
  assert all(a<=b for a,b in zip(price,grant))
  assert all(counts[t]<=m.counts(n,k)[t] for t in m.CATS)
  if v==1:out.append(dict(name=r['name'],n=n,k=k,paid=price,grant=grant,ratio=[str(fractions.Fraction(a,b))for a,b in zip(grant,price)]))
print(json.dumps(out,indent=2))
