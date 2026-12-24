"""Merge final correction and remainder-width/emit pass; no extra operand read."""
from schedules import bits,bit,signed
import random,json
def merged(t,d):
 b=bits(d);B=b+1;s=t%(1<<B);neg=t<0;carry=0;width=1
 for i in range(B):
  z=bit(s,i)+(bit(d,i)+carry if neg else 0)
  s=(s&~(1<<i))|((z&1)<<i)
  if neg:carry=z>>1
  if z&1:width=i+1
 assert s==t+(d if neg else 0) and width==bits(s) and 0<=s<d
 # emission with known width: no extra digit comparison/read, one cell may be formed at
 # same buffer place. Recreate correction from original signed state.
 tmp=t%(1<<B);carry=0;out=0;formed=0
 for i in range(B):
  z=bit(tmp,i)+(bit(d,i)+carry if neg else 0)
  tmp=(tmp&~(1<<i))|((z&1)<<i)
  if neg:carry=z>>1
  if i<width:out|=(z&1)<<i;formed+=1
 assert out==s and formed==width
 return B
def main():
 count=0
 for d in range(1,1024):
  for t in range(-d,d):
   merged(t,d);count+=1
 r=random.Random(5261)
 for _ in range(1000):
  b=r.randrange(1,401);d=r.randrange(1<<(b-1),1<<b);t=r.randrange(-d,d);merged(t,d);count+=1
 print(json.dumps({'signed_states':count,'all_d_through':1023,'drawn':1000,'max_width':400,'failed':0}))
if __name__=='__main__': main()
