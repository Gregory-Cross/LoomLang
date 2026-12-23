import json,random,sys,resource,hashlib
from PROGRAMS import build
from model_bits import Model,start,show,Cut
OPS=['and','or','xor','shl','shr']
def draw():
 r=random.Random(381)
 for task in range(6):
  seen=set();i=0
  while i<340:
   n=([4,6,8,12,16][i%5] if task in (0,1,4,5) else [3,4,5][i%3] if task==2 else [14,16,18,20,22][i%5])
   if task in (0,1,4):v=(r.randrange(1<<n),r.randrange(1<<n))
   elif task==2:v=(1<<r.randrange(n),*(r.randrange(1<<n) for _ in range(n)))
   elif task==3:v=(sum((r.randrange(2)<<j) for j in range(4,n+1) if any(j%k==0 for k in range(2,j))),)
   else:v=(r.randrange(1<<n),r.randrange(1,9))
   if (n,v) in seen:continue
   seen.add((n,v));yield task,i,n,v;i+=1
def oracle(t,n,v):
 if t==0:return (v[0]&v[1],v[0]|v[1],v[0]^v[1])
 if t==1:return (v[0]&v[1]).bit_count()%2
 if t==2:
  q=v[0]
  while True:
   p=q
   for i,row in enumerate(v[1:]):
    if p>>i&1:q|=row
   if p==q:return q
 if t==3:return sum(1<<j for j in range(2,n+1) if all(j%k for k in range(2,j)))
 if t==4:return v
 return (v[0]<<v[1],v[0],max(0,v[0].bit_length()-1))
def arms():
 yield 'full',set(OPS);yield 'none',set()
 for k in OPS:yield 'no-'+k,set(OPS)-{k}
def run(t,i,n,v,arm,en):
 d=build(t,en,n);m=Model(d);doc=start(d,v,f'{t}-{i}-{arm}',4);wanted=oracle(t,n,v)
 try:
  got=m.run(v);status='match' if got==wanted else 'difference'
 except Cut as e:got=None;status='model-cap'
 return doc,{'status':status,'result':str(got),'expected':str(wanted),'W':m.W,'C':m.C,'E':m.E,'rows':m.rows,'costs':m.costs}
if __name__=='__main__':
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
 for t,i,n,v in draw():
  if len(sys.argv)>1 and i>=int(sys.argv[1]):continue
  print(json.dumps({'task':t,'i':i,'n':n,'v':v,'arms':{arm:run(t,i,n,v,arm,en)[1] for arm,en in arms()}},separators=(',',':')),flush=True)
