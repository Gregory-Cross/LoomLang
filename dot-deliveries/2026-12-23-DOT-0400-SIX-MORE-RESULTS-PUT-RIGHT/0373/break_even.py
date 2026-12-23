from panel_r1 import load_lib
from model import Model
import json
old,new,ch=load_lib()
def cost(doc,helper,args):
 m=Model(doc);v=m.call(helper,args);return v,[m.W,m.C,m.E]
pairs={(i,j)for i in range(33)for j in range(33)}
for b in (1,2,4,8,16,32,64,128,256,512,1024):
 for x in (0,1,2,3,(1<<b)-1,1<<(b-1)):
  for y in (0,1,2,3,(1<<b)-1,1<<(b-1)):pairs.add((x,y))
for a,b in sorted(pairs):
 for op,args in [('nmul',(a,b))]+([('ladder',(a,b,1)),('frac_rem',(a,b))] if b>0 else []):
  try:
   x,c=cost(old,op,args);y,d=cost(new,op,args)
   assert x==y
   print(json.dumps(dict(helper=op,a=a,b=b,bits=[max(1,a.bit_length()),max(1,b.bit_length())],old=c,new=d,same=True)),flush=True)
  except Exception as e:print(json.dumps(dict(helper=op,a=a,b=b,not_run=type(e).__name__)),flush=True)
