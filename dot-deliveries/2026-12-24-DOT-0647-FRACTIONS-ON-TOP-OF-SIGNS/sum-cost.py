"""Author exact arithmetic model of the two identical-loop sum implementations.
This sum-specific bill is desk-derived; the library's inner tariffs are proved.
"""
from fraccost import normcost,raw,body,plus,U
import signed_formulas644 as s
from fractions import Fraction as F
import json,pathlib
D=pathlib.Path(__file__).parent
for early in (True,False):
 n,d=0,1
 # entry1, driver unit reads/calls and initial tuple formation, 17/5 total.
 price=(17,5);hist=[]
 for i,k in enumerate(range(1,21)):
  old=(n,d);(rn,rd),rprice=raw((n,d),(1,k))
  if early:
   a=F(n,d);b=F(1,k);p=body('fracAdd',a,b);v=a+b;n,d=v.numerator,v.denominator
  else:
   p=rprice;n,d=rn,rd
  price=plus(price,U(13+s.b(i)),s.cmp(i,20),s.add(i,1),p)
  hist.append(dict(step=k,raw_num_bits=s.b(abs(rn)),raw_den_bits=s.b(rd),stored_num_bits=s.b(abs(n)),stored_den_bits=s.b(d)))
 if early:price=plus(price,U(3),s.cmp(20,20))
 else:price=plus(price,U(13),s.cmp(20,20),normcost(n,d))
 out=F(n,d);print(json.dumps(dict(arm='sum-early'if early else 'sum-late',price=price,exact=str(out),history=hist)))
