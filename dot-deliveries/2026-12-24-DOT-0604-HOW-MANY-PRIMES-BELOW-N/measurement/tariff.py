"""Frozen hand-tariff arithmetic, no evaluator. Counts numeric primitives only."""
from math import isqrt
def bits(x):return max(1,x.bit_length())
def quote(op,a,b,c,amount=None,zero=False):
 m=max(a,b);p=bits(2*(a+b+2))
 if op=='mul':R=a+b;w=a+b+R+(R+8*p)+a*b+2*R
 elif op=='divmod':
  R=a+4;B=b+1;K=max(1,a-b+1)
  w=a+b+R+8*p+R if a<b else a+b+R+B+K+8*p+B+K*(B+1)+b+R
 elif op=='shl':
  if zero:R=1;w=a+b+R+4*bits(2*(R+2))+1
  else:R=a+(1<<b)-1;w=a+b+R+4*bits(2*(R+2))+b+R
 elif op=='shr':
  if b>bits(a):R=1;w=a+b+R+4*bits(2*(a+2))+1
  else:l=0 if b==1 else 1<<(b-1);R=max(1,a-l);w=a+b+R+4*bits(2*(a+2))+b+R
 elif op in ('and','or','xor'):R=min(a,b) if op=='and' else m;w=a+b+2*R+4*p+1
 elif op=='add':w=a+b+3*(m+1)+4*p
 elif op=='sub':w=a+b+a+4*p+2*(m+1)
 elif op=='cmp':w=a+b+4+4*p+(2*m if a==b else 0);c=2
 else:raise ValueError(op)
 return w,c
class T:
 def __init__(self):self.W=self.C=self.count=self.printbits=0
 def widths(self,op,a,b,c,**kw):
  w,k=quote(op,a,b,c,**kw);self.W+=w;self.C+=k;self.count+=1;self.printbits+=a+b+c
 def val(self,op,x,y):
  if op=='cmp':z=0 if x<y else 1 if x==y else 2
  elif op=='mul':z=x*y
  elif op=='shl':z=x<<y
  elif op=='shr':z=x>>y
  elif op=='add':z=x+y
  elif op=='sub':z=max(0,x-y)
  elif op=='or':z=x|y
  elif op=='and':z=x&y
  elif op=='xor':z=x^y
  else:raise ValueError(op)
  self.widths(op,bits(x),bits(y),bits(z),zero=(op=='shl' and x==0))
  return z
 def extend(self,t):
  self.W+=t.W;self.C+=t.C;self.count+=t.count;self.printbits+=t.printbits
 def estimate(self):
  # 4 decimal value copies at 0.301 digits/bit plus ~3.5KiB × 7
  # full-event-equivalent overhead per numeric primitive.
  return self.printbits*1204//1000 + self.count*7*3584
def repeat(t,v,s,n):
 while True:
  t.val('cmp',s,n)
  if s>=n:return v
  v=t.val('or',v,t.val('shl',v,s));s=t.val('add',s,s)
def mask_div(t,p,n):
 count=(n+p-1)//p;Tn=p*count
 # cost of deriving ceil(N/p) from (N+p-1) divmod p, then mul.
 # Numeric only: get index overhead omitted for parity with others.
 m=t.val('sub',t.val('add',n,p),1)
 q,r=divmod(m,p);t.widths('divmod',bits(m),bits(p),3+bits(q)+bits(r));assert q==count
 Tn=t.val('mul',p,q)
 x=t.val('sub',t.val('shl',1,Tn),1)
 y=t.val('sub',t.val('shl',1,p),1)
 # q = geometric progression. Avoid huge division in host forecast by width.
 zbits=Tn-p+1
 t.widths('divmod',bits(x),bits(y),3+zbits+1)
 return (1<<Tn)-1
def mask_shifts(t,p,n):
 # Accumulate single-position bits with exact operand widths; no big-int repeated OR in host.
 pos=0;a=1
 while True:
  t.val('cmp',pos,n)
  if pos>=n:break
  t.widths('shl',1,bits(pos),pos+1)
  t.widths('or',a,pos+1,pos+1)
  a=pos+1;pos=t.val('add',pos,p)
def trial_upper(N):
 d=bits(N);j=isqrt(max(0,N-1));M=max(0,N-2)
 # Each test compare k against p*p, mul p*p, divmod k,p, compare remainder 0, increment p.
 # j+1 includes final test; all k,p,p*p here <=(sqrt N+1)^2<=4N.
 d+=2
 q=bits(4*d+4);per=20*d*d+100*d+100*q+100
 return M*(j+1)*per+M*10*per
def row(N):
 base=T();alln=base.val('sub',base.val('shl',1,N),1);alive=base.val('sub',alln,3)
 d=T();s=T();b=T();common=T();p=2
 while True:
  common.val('cmp',common.val('mul',p,p),N)
  if p*p>=N:break
  mask=repeat(b,1,p,N)
  mask_div(d,p,N);mask_shifts(s,p,N)
  alive=common.val('and',alive,common.val('xor',alln,common.val('and',common.val('shl',mask,common.val('add',p,p)),alln)))
  p=common.val('add',p,1)
 h=1
 while True:
  common.val('cmp',h,N)
  if h>=N:break
  low=repeat(common,common.val('sub',common.val('shl',1,h),1),common.val('add',h,h),N)
  alive=common.val('add',common.val('and',alive,low),common.val('and',common.val('shr',alive,h),low))
  h=common.val('add',h,h)
 # Difference: A/C stop at exact ceil coverage rather than B power2; common shifted-mask quote below uses B's width.
 # This yields an upper envelope for A/C's final mask-related operations, because A/C pre-shift width not larger.
 for t in (d,b,s):t.extend(base);t.extend(common)
 return N,alive,*[x for t in (d,b,s) for x in (t.W,t.C,t.count,t.estimate())],trial_upper(N)
if __name__=='__main__':
 print('N\tanswer_model\tdivision_W_upper_common\tdivision_C_upper_common\tdivision_primitive_count\tdivision_byte_proxy\tdoubling_W\tdoubling_C\tdoubling_primitive_count\tdoubling_byte_proxy\tshift_each_W_upper_common\tshift_each_C_upper_common\tshift_each_primitive_count\tshift_each_byte_proxy\ttrial_W_loose_upper')
 for n in [100,1000,10000,100000,1000000]:print(*row(n),sep='\t',flush=True)
