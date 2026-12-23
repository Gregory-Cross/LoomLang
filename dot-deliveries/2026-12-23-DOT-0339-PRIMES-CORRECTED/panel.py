"""Fixed educational data producer and independent certificate oracle, no general solver."""
import json,pathlib,sys,math,hashlib
from functools import lru_cache
from checker import *
sys.setrecursionlimit(10000)
Pth=pathlib.Path
BIG=[211,257,509,1021,2039,4093,8191,16381,32749,65521,65537,131071,262139]
def isprime(n):return n>=2 and all(n%d for d in range(2,math.isqrt(n)+1))
def factor(m):
 out=[]
 for q in range(2,math.isqrt(m)+1):
  if m%q:continue
  k=0
  while m%q==0:m//=q;k+=1
  out.append((q,k))
  if q*q>m:break
 if m>1:out.append((m,1))
 return out
@lru_cache(None)
def proof(n):
 assert isprime(n),n
 if n==2:return Case('pcert',0,())
 fs=factor(n-1)
 g=next(g for g in range(2,n) if pow(g,n-1,n)==1 and all(pow(g,(n-1)//q,n)!=1 for q,k in fs))
 return Case('pcert',1,(g,tuple((q,k,(n-1)//q,proof(q)) for q,k in fs)))
def claim(n):return (n,Case('claim',0,proof(n)))
def valid_prime(n,c):
 if type(n)!=int or n<2 or not isinstance(c,Case) or c.ch!='pcert':return False
 if c.j==0:return n==2 and c.v==()
 if c.j!=1 or n<=2 or type(c.v)!=tuple or len(c.v)!=2:return False
 g,fs=c.v
 if type(g)!=int or not 1<g<n or type(fs)!=tuple or not fs:return False
 p=1;prev=1
 for row in fs:
  if type(row)!=tuple or len(row)!=4:return False
  q,k,t,sub=row
  if not all(type(v)==int for v in (q,k,t)) or not prev<q<n or not 1<=k<=n-1 or not 1<=t<=n-1:return False
  if q*t!=n-1 or not valid_prime(q,sub) or pow(g,t,n)==1:return False
  for _ in range(k):
   p*=q
   if p>n-1:return False
  prev=q
 return p==n-1 and pow(g,n-1,n)==1
def oracle(x):
 if type(x)!=tuple or len(x)!=2 or type(x[0])!=int or not isinstance(x[1],Case) or x[1].ch!='claim':return 'refused'
 n,c=x
 if c.j==0:return 'prime' if valid_prime(n,c.v) else 'refused'
 if c.j==1:
  if type(c.v)!=tuple or len(c.v)!=2:return 'refused'
  a,b=c.v;return 'composite' if all(type(z)==int for z in (a,b)) and 1<a<n and 1<b<n and a*b==n else 'refused'
 if c.j==2:return 'unknown' if c.v==() else 'refused'
 return 'refused'
def jsonval(x):
 if type(x)==int:return x
 if isinstance(x,Case):return [x.ch,x.j,jsonval(x.v)]
 return [jsonval(y) for y in x]
def fromjson(x):
 if type(x)==int:return x
 if type(x)==list and len(x)==3 and isinstance(x[0],str):return Case(x[0],x[1],fromjson(x[2]))
 return tuple(map(fromjson,x))
def wrap(n,c):return (n,Case('claim',0,c))
def change(row,i,val):return tuple(val if j==i else x for j,x in enumerate(row))
def mutations(n):
 c=proof(n)
 if n==2:
  return [('leaf-payload',wrap(n,Case('pcert',0,1))),('wrong-step',wrap(n,Case('pcert',1,(1,()))))]
 g,fs=c.v;row=fs[0]
 def same(g,fs):return wrap(n,Case('pcert',1,(g,fs)))
 return [('g-one',same(1,fs)),('g-n',same(n,fs)),('zero-k',same(g,(change(row,1,0),)+fs[1:])),
  ('wrong-t',same(g,(change(row,2,row[2]+1),)+fs[1:])),('q-one',same(g,(change(row,0,1),)+fs[1:]))]
def panel():
 out=[]
 for n in range(2,201):
  if isprime(n):out.append((f'p{n}',claim(n),'small-prime','prime',n,'valid'))
 assert len(out)==46
 for n in BIG:
  if isprime(n):out.append((f'p{n}',claim(n),'frontier','prime',n,'valid'))
 for n in range(2,201):
  if isprime(n):
   for tag,v in mutations(n):out.append((f'p{n}-{tag}',v,'wrong','refused',n,tag))
 for n in (7,17,199):
  g,fs=proof(n).v
  def same(g,fs):return wrap(n,Case('pcert',1,(g,fs)))
  out += [(f'p{n}-missing-row',same(g,fs[:-1]),'wrong','refused',n,'drop last row'),
          (f'p{n}-duplicate-row',same(g,fs+(fs[-1],)),'wrong','refused',n,'append duplicate row'),
          (f'p{n}-bad-child',same(g,fs[:-1]+(change(fs[-1],3,Case('pcert',0,1)),)), 'wrong','refused',n,'replace last child'),
          (f'p{n}-extra-field',same(g,fs[:-1]+(fs[-1]+(0,),)),'wrong','refused',n,'append field')]
 out += [('p17-fermat-only',wrap(17,Case('pcert',1,(4,proof(17).v[1]))),'wrong','refused',17,'g=4 passes Fermat but has low order'),
         ('p17-short-product',wrap(17,Case('pcert',1,(3,(change(proof(17).v[1][0],1,3),)))),'wrong','refused',17,'exponent 3 instead of 4')]
 for name,v,expected in [('composite15',(15,Case('claim',1,(3,5))),'composite'),('bad-factor15',(15,Case('claim',1,(4,4))),'refused'),('zero-factor15',(15,Case('claim',1,(0,15))),'refused'),('unknown17',(17,Case('claim',2,())),'unknown'),('unknown1',(1,Case('claim',2,())),'unknown'),('prime0',wrap(0,Case('pcert',0,())),'refused'),('prime15',wrap(15,proof(17)),'refused')]:
  out.append((name,v,'control',expected,v[0],name))
 return out
def main():
 out=Pth(sys.argv[1]);out.mkdir(exist_ok=True)
 entries=panel();assert len(set(x[0] for x in entries))==len(entries)
 assert sum(x[2]=='wrong' for x in entries)>=200
 for name,x,group,want,n,why in entries:assert oracle(x)==want,(name,oracle(x),want)
 (out/'CERTIFICATES.json').write_text(json.dumps([dict(id=name,input=jsonval(x),group=group,expected=want,n=n,change=why) for name,x,group,want,n,why in entries],indent=2)+'\n')
 for edition in (3,4):
  (out/f'PROGRAM-E{edition}.json').write_text(json.dumps(compile_program(edition),indent=2)+'\n')
 predictions=[]
 for name,x,group,want,n,why in entries:
  for ed in (3,4):
   d=make_start(x,name,ed);r=PriceModel(d)
   try:v=r.run();status=v.ch if v in (PRIME,COMP,UNK) else 'refused'
   except Cut as f:status=str(f);v=None
   except RecursionError:status='model-stack-cap';v=None
   if status not in ('work','construction','event-cap','model-stack-cap'):assert status==want,(name,ed,status,want)
   predictions.append(dict(id=name,edition=ed,group=group,n=n,oracle=want,status=status,paid=[r.W,r.C],events=r.E,result=out_v(v),last=r.last))
 print('model cases',len(entries),'mutated',sum(x[2]=='wrong' for x in entries),'predictions',len(predictions),flush=True)
 (out/'PREDICTIONS.json').write_text(json.dumps(predictions,indent=2)+'\n')
 price=[]
 for n in (3,5,7,11,17):
  g=proof(n).v[0]
  for e in (n-1,(n-1)//2):
   for slow in (False,True):
    d=make_start((g,e,n),'demo',3,slow=slow,demo=True);m=PriceModel(d);v=m.run();assert v==pow(g,e,n)
    price.append(dict(n=n,g=g,e=e,variant='linear' if slow else 'binary',value=v,paid=[m.W,m.C],events=m.E))
 (out/'POWER-COMPARISON.json').write_text(json.dumps(price,indent=2)+'\n')
 for ed in (3,4):
  rr=[x for x in predictions if x['edition']==ed and x['group'] in ('small-prime','frontier')]
  print('E'+str(ed),[(x['n'],x['status'],x['paid'][0],x['events']) for x in rr],flush=True)
def out_v(v):return None if v is None else out(v)
if __name__=='__main__':main()
