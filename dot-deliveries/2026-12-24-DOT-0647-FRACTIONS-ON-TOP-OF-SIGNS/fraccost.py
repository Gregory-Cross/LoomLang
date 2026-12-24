"""Exact body formula from FractionCore/FractionOps/FractionOption647.
Independent Python invoice, not a trace-derived cost. Canonical inputs only.
"""
import signed_formulas644 as s
from math import gcd
from fractions import Fraction as F
U=s.U;plus=s.plus
def gcdcost(a,b):
 p=U(0)
 while b:
  p=plus(p,U(10),s.cmp(b,0),s.div(a,b))
  a,b=b,a%b
 return plus(p,U(3),s.cmp(0,0))
def tq(d):return s.b(d)+4,3
def normcost(n,d):
 assert d>0;g=gcd(abs(n),d)
 return plus(U(17),U(2),gcdcost(abs(n),d),s.dividecost(n,g),s.div(d,g),tq(d//g))
def cp(n,d):return plus(U(12),s.fromcost(d),s.productcost(n,d))
def raw(x,y,sub=False):
 a,b=x;c,d=y;u,v=a*d,c*b;n=u-v if sub else u+v;den=b*d
 fee=s.body('subtract',u,v) if sub else s.sumcost(u,v)
 cost=plus(cp(a,d),cp(c,b),U(11),fee,s.mul(b,d),tq(den))
 return (n,den),cost
def body(op,x,y=None):
 if op=='fromTwo':
  n,d=int(x),int(y)
  if d==0:return plus(U(4),s.cmp(0,0))
  if d>0:return plus(U(6),s.cmp(d,0),normcost(n,d),(3,2))
  return plus(U(5),s.flipcost(n),normcost(-n,-d),(3,2))
 a,b=x.numerator,x.denominator
 if op=='wholeRest':
  q,r=divmod(a,b)
  return plus(U(28),s.dividecost(a,b),s.fromcost(r),normcost(r,b),(5,3))
 c,d=y.numerator,y.denominator
 if op=='fracAdd':
  (n,den),p=raw((a,b),(c,d));return plus(U(14),p,normcost(n,den))
 if op=='fracSub':
  (n,den),p=raw((a,b),(c,d),True);return plus(U(11),p,normcost(n,den))
 if op=='fracMul':return plus(U(22),s.productcost(a,c),s.mul(b,d),normcost(a*c,b*d))
 if op=='fracCmp':return plus(cp(a,d),cp(c,b),U(1),s.comparecost(a*d,c*b))
 if op=='fracDiv':
  n=a*d
  if c==0:return plus(cp(a,d),U(8),s.cmp(0,0))
  if c>0:return plus(cp(a,d),U(15),s.cmp(c,0),s.mul(b,c),normcost(n,b*c),(3,2))
  return plus(cp(a,d),U(14),s.flipcost(n),s.mul(b,-c),normcost(-n,b*(-c)),(3,2))
 raise ValueError(op)
def wholeprice(op,x,y):return plus(body(op,x,y),U(3 if op=='wholeRest'else 12))
if __name__=='__main__':
 import json,pathlib
 d=pathlib.Path(__file__).parent
 out=[]
 for file in ('PLAN-hand.json','PLAN-width.json'):
  for row in json.loads((d/file).read_text()):
   a,b=F(row['x']),F(row['y'])
   out.append(dict(name=row['name'],body=body(row['op'],a,b),price=wholeprice(row['op'],a,b)))
 (d/'PRICE-PREDICTIONS.json').write_text(json.dumps(out,indent=2)+'\n')
 print(len(out),'body and complete price arithmetic predictions')
