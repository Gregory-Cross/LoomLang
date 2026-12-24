"""Exact specified natural primitive charge equations, not evaluator replay."""
import random,json,sys,hashlib
from pathlib import Path
rng=random.Random(64320261224);bits=lambda n:max(1,n.bit_length())
def price(op,x,y):
 a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2))
 if op=='add':return [a+b+3*(m+1)+4*p,bits(x+y)]
 if op=='compare':return [a+b+4+4*p+(2*m if a==b else 0),2]
 raise ValueError(op)
out=[]
for op in ['add','compare']:
 for k,n in [(2,34),(8,33),(16,33)]:
  for i in range(n):
   x=rng.randrange(1<<(k-1),1<<k)
   y=rng.randrange(1<<(k-1),1<<k)
   z=rng.randrange(0,1<<(k-1))
   pa,pb=price(op,x,y),price(op,x,z)
   out.append(dict(op=op,width=k,x=x,y=y,z=z,same_width=pa,unequal_width=pb,kind='drawn'))
 for k in [2,4,8,16]:
  for x,y,z in [(1<<(k-1),(1<<k)-1,(1<<(k-1))-1),(1<<(k-1),1<<(k-1),0)]:
   out.append(dict(op=op,width=k,x=x,y=y,z=z,same_width=price(op,x,y),unequal_width=price(op,x,z),kind='constructed'))
Path(sys.argv[1]).write_text(json.dumps(out,separators=(',',':'))+'\n')
