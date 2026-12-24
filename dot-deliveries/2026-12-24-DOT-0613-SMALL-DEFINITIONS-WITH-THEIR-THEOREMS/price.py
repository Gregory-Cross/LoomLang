"""Independent uncut paper formula for the frozen natural/tuple tests."""
import json
from pathlib import Path
def width(x):return max(1,x.bit_length()) if type(x)==int else 1
def pw(a,b):return width(2*(a+b+2))
def cmp(x,y):
 a,b=width(x),width(y)
 return (a+b+1,0) if type(x)!=int or type(y)!=int else (a+b+4+4*pw(a,b)+(2*a if a==b else 0),2)
def q(op,x,y):
 a,b=width(x),width(y);p=pw(a,b)
 if op=='compare':return cmp(x,y)
 if op=='mul':return (5*(a+b)+8*p+a*b,width(x*y))
 if op=='and':
  r=min(a,b);return (a+b+2*r+4*p+1,width(x&y))
 if op=='shr':
  if b<=width(a):
   L=0 if b==1 else 1<<(b-1);r=max(1,a-L);g=b+r
  else:r=1;g=1
  return (a+b+r+4*width(2*(a+2))+g,width(x>>y))
 if op=='shl':
  if x==0:return (a+b+1+4*width(6)+1,1)
  r=a+(1<<b)-1
  return (a+b+r+4*width(2*(r+2))+b+r,width(x<<y))
 if op=='sub':return (a+b+a+4*p+2*(max(a,b)+1),width(max(0,x-y)))
 if op=='divmod':
  R=a+4
  if a<b:return (a+b+R+8*p+R,a+4)
  B=b+1;K=a-b+1
  return (a+b+R+B+K+8*p+B+K*(B+1)+b+R,3+width(x//y)+width(x%y))
 raise ValueError(op)
def add(*p):return [sum(v[0] for v in p),sum(v[1] for v in p)]
def case(v):return (width(v)+2,2)
def body(k,x,y=None):
 if k=='mask':y=x
 base=add((2,0),cmp(x,y))
 if type(x)!=int or type(y)!=int:return base
 if k in ('eq','lt','le','min','max'):
  v={'eq':int(x==y),'lt':int(x<y),'le':int(x<=y),'min':min(x,y),'max':max(x,y)}[k]
  return add(base,(1,0),case(v))
 if k=='mul':return add(base,(2,0),q('mul',x,y),case(x*y))
 if k=='bit':return add(base,(3,0),q('shr',x,y),q('and',x>>y,1),case((x>>y)&1))
 if k=='mask':return add(base,(3,0),q('shl',1,x),q('sub',1<<x,1),case((1<<x)-1))
 base=add(base,(2,0),cmp(0,y))
 if y==0:return add(base,(1,0))
 j=0 if k=='quotient' else 1
 return add(base,(3,0),q('divmod',x,y),(2+width(j),0),case(x//y if j==0 else x%y))
if __name__=='__main__':
 for s in Path(__file__).with_name('NATIVE.log').read_text().splitlines():
  r=json.loads(s);v=r['args'];k=r['name']
  # harness: entry1 + caller1 + 5 per tuple get (index 0,1 widths1)
  expected=add(body(k,*v),(2+5*len(v),0));print(k,v,expected,r['paid'],expected==r['paid'])
