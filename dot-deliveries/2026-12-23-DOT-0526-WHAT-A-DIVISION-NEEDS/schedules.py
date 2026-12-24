"""Digit-column schedules. Count fixed reserved units; exact performed units tracked."""
from __future__ import annotations
import random,collections,json,time
def bits(n):return max(1,n.bit_length())
def bit(n,i):return n>>i&1
def signed(s,B):return s-(1<<B) if bit(s,B-1) else s
def nr(n,d):
 a,b=bits(n),bits(d);B=b+1;K=a-b+1
 assert d>0 and K>=1
 s=0;performed=0
 # load digit by digit; preload first dividend bit during high zero slot
 x=bit(n,K-1)
 for i in reversed(range(B)):
  if i<b-1:s|=bit(n,i+K)<<i
  performed+=1
 q=0;neg=False
 for k in reversed(range(K)):
  old=s;old_signed=signed(old,B);assert -d<=old_signed<d
  # calculate modulo 2^B; carry implements addition or borrow via complement.
  add=old_signed<0
  carry=0 if add else 1
  prev=x
  for i in range(B):
   old_digit=bit(old,i);dd=bit(d,i) if add else 1-bit(d,i)
   z=prev+dd+carry
   s=(s&~(1<<i))|((z&1)<<i);carry=z>>1;prev=old_digit
   performed+=1
  expect=2*old_signed+x+(d if add else -d)
  assert signed(s,B)==expect and -d<=expect<d
  q=q*2+(expect>=0)
  if k:x=bit(n,k-1)
  performed+=1
 neg=signed(s,B)<0
 if neg:
  carry=0
  for i in range(B):
   z=bit(s,i)+bit(d,i)+carry;s=(s&~(1<<i))|((z&1)<<i);carry=z>>1;performed+=1
 assert 0<=s<d and n==d*q+s
 # remainder width scan and reserved counts
 rwidth=1
 for i in reversed(range(b)):
  if bit(s,i):rwidth=max(rwidth,i+1)
  performed+=1
 assert rwidth==bits(s)
 assert performed==B+K*(B+1)+(B if neg else 0)+b
 return q,s,neg,performed,2*B+K*(B+1)+b
def retained_mul(x,y):
 a,b=bits(x),bits(y);R=a+b;carry=0;buf=0;count=0
 for k in range(R):
  for i in range(max(0,k-b+1),min(a-1,k)+1):
   carry+=bit(x,i)*bit(y,k-i);count+=1
  assert carry<2*(a+b+2)
  buf|=(carry&1)<<k;carry>>=1;count+=1
 assert carry==0 and buf==x*y and count==a*b+R
 # emission of width significant digits; R reserved
 return buf,count+bits(buf),a*b+2*R
def price(op,n,d,arm):
 a,b=bits(n),bits(d);R=a+4 if op=='divmod' else a+b;p=bits(2*(a+b+2))
 if op=='mul':
  T=8*p+(R if arm in ['B','AB','B-independent'] else 0)
  g=a*b+2*R if arm in ['B','AB','B-independent'] else 2*(a*b+R)
  return a+b+R+T+g,bits(n*d)
 if d==0:return a+b+4,3
 if a<b:return a+b+2*R+8*p,R
 B=b+1;K=a-b+1
 if arm in ('B','AB'):T=B+K+8*p;g=2*B+K*(B+1)+b+R
 elif arm=='B-independent':T=B+K+8*p;g=B+K*(3*B+1)+b+R
 elif arm=='A':T=B+8*p;g=4*B+2*K*(B+1)+2*b+3
 elif arm=='C':T=B+8*p;g=4*B+2*K*(B+1)+3
 else:T=B+8*p;g=2*B+2*K*(3*B+1)+2*b+3
 return a+b+R+T+g,3+bits(n//d)+bits(n%d)
def run():
 r=random.Random(526);cnt=collections.Counter();peak=collections.Counter();t=time.monotonic()
 def check(n,d,do_mul=True):
  a,b=bits(n),bits(d);cnt['pairs']+=1
  if d and a>=b:
   q,s,neg,actual,reserved=nr(n,d)
   assert (q,s)==divmod(n,d)
   assert bits(q)<=a-b+1 and bits(s)<=b
   assert reserved*2+3==4*(b+1)+2*(a-b+1)*(b+2)+2*b+3
   assert reserved+(a+4)==2*(b+1)+(a-b+1)*(b+2)+b+(a+4)
   cnt['funded']+=1;cnt['correction']+=neg
   # width of retained K quotient slots, B live signed bit cells, and C<=R
   assert 3+bits(q)+bits(s)<=a+4
  elif d:
   assert divmod(n,d)==(0,n) and 3+1+a==a+4;cnt['short']+=1
  else:cnt['zero']+=1
  if do_mul:
   z,actual,res=retained_mul(n,d);assert z==n*d;cnt['products']+=1
 for n in range(1024):
  for d in range(1024):check(n,d)
 for _ in range(1000):
  a=r.randrange(1,401);b=r.randrange(1,401)
  n=(1<<(a-1))|r.getrandbits(a-1);d=(1<<(b-1))|r.getrandbits(b-1);check(n,d)
 print(json.dumps(dict(counts=cnt,seconds=round(time.monotonic()-t,3)),indent=2))
if __name__=='__main__':run()
