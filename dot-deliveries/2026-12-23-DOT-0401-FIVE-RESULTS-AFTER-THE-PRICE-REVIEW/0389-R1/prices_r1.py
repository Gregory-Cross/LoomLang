"""Exact header-only prices, integer widths, not CPU-time model."""
from fractions import Fraction
def bits(x):return max(1,x.bit_length())
OPS=('and','or','xor','shl','shr')
def fields(op,a,b,arm='tight'):
 assert a>=1 and b>=1
 m=max(a,b);t=min(a,b) if op=='and' else m
 if op in ('and','or','xor'):
  R=t if arm!='tight' or op!='xor' or a!=b else max(1,t-1)
  if arm=='old':alpha=a+b;p=bits(2*(a+b+2));gamma=2*(m+1)
  elif arm=='simple':alpha=2*t if op=='and' else a+b;p=bits(2*(t+2));gamma=2*(t+1)
  else:alpha=2*t if op=='and' else a+b;p=bits(t+1);gamma=t+1
 elif op=='shl':
  R=a+(1<<b)-1;alpha=a+b
  p=bits(2*(R+2)) if arm!='tight' else bits(max(R,b)+1)
  gamma=b+R+(1 if arm!='tight' or a==1 else 0)
 elif b>bits(a):
  R=1;alpha=a+b if arm=='old' else 0;p=bits(2*(a+2)) if arm!='tight' else 0;gamma=1
 else:
  L=0 if b==1 else 1<<(b-1);R=max(1,a-L)
  alpha=a+b if arm=='old' else b+max(0,a-L)
  p=bits(2*(a+2)) if arm!='tight' else bits(max(a,b,R)+1)
  gamma=b+R
 T=4*p
 return {'alpha':alpha,'R':R,'p':p,'T':T,'gamma':gamma,'W':alpha+R+T+gamma}
def value(op,x,y):
 if op=='and':return x&y
 if op=='or':return x|y
 if op=='xor':return x^y
 if op=='shl':return x<<y
 return x>>y
def schedule(op,x,y):
 """Independent operation schedule; action count and distinct operand digits."""
 a,b=bits(x),bits(y);A=set();B=set();steps=0
 def rd(k,i):
  assert 0<=i<(a if k==0 else b)
  (A if k==0 else B).add(i);return ((x if k==0 else y)>>i)&1
 if op in ('and','or','xor'):
  t=min(a,b) if op=='and' else max(a,b)
  def col(i):
   nonlocal steps
   steps+=1;l=rd(0,i) if i<a else 0;r=rd(1,i) if i<b else 0
   return (l&r if op=='and' else l|r if op=='or' else l^r)
  c=t
  while c>1:
   if col(c-1):break
   c-=1
  else:col(0)
  v=0
  for i in range(c):v|=col(i)<<i
 elif op=='shr' and b>bits(a):
  v=0;c=1;steps=1
 else:
  shift=0
  for i in range(b-1,-1,-1):shift|=rd(1,i)<<i;steps+=1
  assert shift==y
  if op=='shl':
   if a==1:zero=not rd(0,0);steps+=1
   else:zero=False
   c=1 if zero else a+y;v=0
   for i in range(c):
    steps+=1
    if not zero and i>=y:v|=rd(0,i-y)<<i
  else:
   c=max(1,a-y);v=0
   for i in range(c):
    steps+=1
    if i+y<a:v|=rd(0,i+y)<<i
 return v,c,steps,len(A)+len(B)

base_fields=fields
def fields(op,a,b,arm='tight'):
 if arm!='reviewer':return base_fields(op,a,b,arm)
 q=base_fields(op,a,b,'old')
 if op in ('and','or','xor'):
  q['gamma']=q['R']+1
  q['W']=q['alpha']+q['R']+q['T']+q['gamma']
 return q
def div_short(a,b,half=False):
 assert 1<=a<b
 R=a+4;p=bits(2*(a+b+2));g=R if half else 2*R
 return dict(alpha=a+b,R=R,p=p,T=8*p,gamma=g,W=a+b+R+8*p+g)
