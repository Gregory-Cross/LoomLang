from prices_r1 import *
import collections,json,itertools,resource
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
counts=collections.Counter();maxima={}
for op in OPS:
 cells={}
 for x in range(256):
  for y in range(128 if op=='shl' else 256):
   a,b=bits(x),bits(y);v,c,g,u=schedule(op,x,y)
   assert v==value(op,x,y) and c==bits(v)
   for arm in ('old','tight','simple','reviewer'):
    q=fields(op,a,b,arm)
    assert c<=q['R'] and g<=q['gamma'] and u<=q['alpha'],(op,x,y,arm,q,g,u)
    if arm=='reviewer':assert q['W']>=a+b+1
   q=fields(op,a,b,'reviewer')
   cells[a,b]=max(cells.get((a,b),0),g);counts[op]+=1
 for (a,b),g in cells.items():
  if op in ('and','or','xor'):assert g==fields(op,a,b,'reviewer')['gamma']
 widths=list(range(1,17))+[32,64,128,256,512,1024,2048,4096]
 for a,b in itertools.product(widths,repeat=2):
  q={k:fields(op,a,b,k)for k in ('old','tight','simple','reviewer')}
  assert q['reviewer']['W']<=q['old']['W'] and q['reviewer']['W']>=a+b+1
  print(json.dumps(dict(op=op,a=a,b=b,**{k:v['W']for k,v in q.items()}),separators=(',',':')))
 print(json.dumps(dict(op=op,checked=counts[op],width_cells=len(cells))))
# Short division: a<b yields q0 and remainder exactly x, R=a+4 reserved grouped steps.
n=0
for x,y in itertools.product(range(256),repeat=2):
 a,b=bits(x),bits(y)
 if a>=b or y==0:continue
 q=div_short(a,b,True);z=0
 for i in range(a):z|=((x>>i)&1)<<i
 assert z==x and divmod(x,y)==(0,x) and a+4==q['gamma'] and q['W']>=a+b+1
 assert div_short(a,b,False)['W']-q['W']==a+4;n+=1
print(json.dumps(dict(short_checked=n,all_exact=True)))
