"""Hand price of exact one-shelf program 19 E4; naturals only."""
def bits(x): return max(1,x.bit_length())
def q(op,x,y):
 a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2))
 if op=='cmp':return (a+b+4+4*p+(2*m if a==b else 0),2)
 if op=='add':return (a+b+3*(m+1)+4*p,bits(x+y))
 if op=='sub':return (2*a+b+2*(m+1)+4*p,bits(max(0,x-y)))
 if op=='mul':return (5*(a+b)+8*p+a*b,bits(x*y))
 if op=='and':return (a+b+2*min(a,b)+4*p+1,bits(x&y))
 if op=='or':return (a+b+2*m+4*p+1,bits(x|y))
 if op=='xor':return (a+b+2*m+4*p+1,bits(x^y))
 if op=='shl':
  if x==0:return (b+15,1)
  R=a+2**b-1;return (a+2*b+2*R+4*bits(2*(R+2)),a+y)
 if op=='shr':
  near=b<=bits(a);l=0 if b==1 else 2**(b-1);R=max(1,a-l) if near else 1
  return (a+b+R+4*bits(2*(a+2))+(b+R if near else 1),max(1,a-y))
 raise ValueError(op)
def add(*ps): return tuple(map(sum,zip(*ps)))
def repeat(v,s,n):
 total=(0,0)
 while s<n:
  total=add(total,(9,0),q('cmp',s,n),q('shl',v,s),q('or',v,v<<s),q('add',s,s));v|=v<<s;s+=s
 return v,add(total,(3,0),q('cmp',s,n))
def strike(p,sq,n,a):
 m,t=repeat(1,p,max(0,n-sq));z=m<<sq
 return a^(a&z),add((8,0),q('sub',n,sq),t,q('shl',m,sq),q('and',a,z),q('xor',a,a&z))
def sieve(p,n,a):
 total=(0,0)
 while p*p<n:
  z=a&(1<<p)
  step=add((13,0),q('mul',p,p),q('cmp',p*p,n),q('add',p,1),q('shl',1,p),q('and',a,1<<p),q('cmp',z,0))
  if z:
   a,sp=strike(p,p*p,n,a);step=add(step,(4,0),sp)
  total=add(total,step);p+=1
 return a,add(total,(5,0),q('mul',p,p),q('cmp',p*p,n))
def fold(a,h,n):
 total=(0,0)
 while h<n:
  v=(1<<h)-1
  m,t=repeat(v,h+h,n)
  lo=a&m;hi=(a>>h)&m
  total=add(total,(18,0),q('cmp',h,n),q('shl',1,h),q('sub',1<<h,1),q('add',h,h),t,q('and',a,m),q('shr',a,h),q('and',a>>h,m),q('add',lo,hi),q('add',h,h));a=lo+hi;h+=h
 return a,add(total,(3,0),q('cmp',h,n))
def count(n):
 if type(n) is not int or n<0:raise ValueError('natural input')
 if n<=2:return 0,add((4,0),q('cmp',n,2))
 a,s=sieve(2,n,(1<<n)-4);z,f=fold(a,1,n)
 return z,add((12,0),q('cmp',n,2),q('shl',1,n),q('sub',1<<n,4),s,f)
if __name__=='__main__':
 import sys
 for n in map(int,sys.argv[1:]):print(n,*count(n))
