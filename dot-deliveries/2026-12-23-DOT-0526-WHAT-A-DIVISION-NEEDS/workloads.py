"""Arithmetic-only charge ledger. Algorithm choices do not depend on tariff."""
import schedules as s
import json,math
ARMS=['old','A','B','AB','B-independent','C']
class Trace:
 def __init__(self):self.ops=[] 
 def div(self,n,d):
  self.ops.append(('divmod',n,d));return divmod(n,d)
 def mul(self,n,d):
  self.ops.append(('mul',n,d));return n*d
 def add(self,n,d):
  self.ops.append(('add',n,d));return n+d
 def gcd(self,n,d):
  while d:n,d=d,self.div(n,d)[1]
  return n
 def price(self,arm):
  w=c=0
  for op,n,d in self.ops:
   if op=='add':
    a,b=s.bits(n),s.bits(d);p=s.bits(2*(a+b+2));R=max(a,b)+1
    x,y=a+b+3*R+4*p,s.bits(n+d)
   else:x,y=s.price(op,n,d,arm)
   w+=x;c+=y
  return w,c
 def row(self,name,result):
  return {'workload':name,'result':result,'operations':len(self.ops),'by_operation':{x:sum(o==x for o,_,_ in self.ops) for x in ('divmod','mul','add')},'arm_totals':{a:{'work':self.price(a)[0],'construction':self.price(a)[1]} for a in ARMS}}
def main():
 f,g=0,1
 for _ in range(150):f,g=g,f+g
 t=Trace();r=t.gcd(g,f);assert r==1;print(json.dumps(t.row('gcd consecutive Fibonacci 150/151',str(r))))
 t=Trace();n=1009
 for d in range(2,math.isqrt(n)+1):assert t.div(n,d)[1]!=0
 print(json.dumps(t.row('trial division prime 1009 all d=2..31','prime')))
 t=Trace();m=65537;x=7;e=257;r=1
 for i in range(e.bit_length()):
  if e>>i&1:r=t.div(t.mul(r,x),m)[1]
  if i+1<e.bit_length():x=t.div(t.mul(x,x),m)[1]
 assert r==pow(7,e,m);print(json.dumps(t.row('modular power 7^257 mod65537',str(r))))
 from fractions import Fraction
 t=Trace();n,d=0,1
 for k in range(1,41):
  n=t.add(t.mul(n,k),t.mul(d,1));d=t.mul(d,k);g=t.gcd(n,d)
  n,r=t.div(n,g);assert r==0
  d,r=t.div(d,g);assert r==0
 assert Fraction(n,d)==sum(Fraction(1,k) for k in range(1,41))
 print(json.dumps(t.row('sum reciprocal fractions 1..40, reduce each',f'{n}/{d}')))
if __name__=='__main__':main()
