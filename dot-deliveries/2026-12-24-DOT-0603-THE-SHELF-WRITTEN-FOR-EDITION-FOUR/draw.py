"""Frozen generated data; same shelf host adapter, no learned selection."""
import pathlib,json,sys,copy,random,math,collections,hashlib
r=pathlib.Path(sys.argv[1]);dst=pathlib.Path(sys.argv[2]);dst.mkdir(parents=True,exist_ok=True)
rng=random.Random(60320261224)
G={'W':10_000_000,'C':10_000_000}
def case(d):return {'data':d,'grant':G.copy()}
def read(n,k):return json.loads(next((r/'inputs/examples').glob(n+'*/input-'+str(k)+'.json')).read_text())['data']
def fac(n):
 out=[];q=2
 while q*q<=n:
  k=0
  while n%q==0:n//=q;k+=1
  if k:out.append((q,k))
  q+=1
 if n>1:out.append((n,1))
 return out
def prime(n):return n>=2 and all(n%q for q in range(2,math.isqrt(n)+1))
def proof(p,choose=0):
 if p==2:return {'leaf':True}
 fs=fac(p-1);gs=[g for g in range(1,p) if pow(g,p-1,p)==1 and all(pow(g,(p-1)//q,p)!=1 for q,k in fs)]
 g=gs[choose%len(gs)]
 return {'g':g,'factors':[{'q':q,'k':k,'t':(p-1)//q,'proof':proof(q,choose)}for q,k in fs]}
def primecase(p,choose=0):return {'question':{'n':p,'claim':'prime'},'evidence':{'proof':proof(p,choose)}}
def pell(d):
 a0=math.isqrt(d);m=0;den=1;a=a0;period=[]
 while True:
  m=den*a-m;den=(d-m*m)//den;a=(a0+m)//den;period.append([m,den,a])
  if den==1 and a==2*a0:break
 L=len(period);take=L if L%2==0 else 2*L
 x0,x1=0,1;y0,y1=1,0
 for ai in [a0]+[period[i%L][2]for i in range(take-1)]:
  x0,x1=x1,ai*x1+x0;y0,y1=y1,ai*y1+y0
 assert x1*x1-d*y1*y1==1
 return {'question':{'d':d,'claim':'plus','x':x1,'y':y1},'evidence':{'a0':a0,'period':period}}
def eis(p,coeff,shift=0):return {'question':{'coefficients':coeff,'claim':'eisenstein'},'evidence':{'prime':p,'shift':shift}}
modbase=read('12',2);modulus=math.prod(x['prime'] for x in modbase['evidence']['rows'])
def modwide(w):
 d=copy.deepcopy(modbase);f=d['question']['coefficients']
 d['question']['coefficients']=[a+((-1)**i)*modulus*(1<<w) for i,a in enumerate(f[:-1])]+[1]
 return d
larger={'03':[8,32,128],'08':[primecase(p) for p in (13,31,61)],'10':[pell(d) for d in (3,13,61)],'12':[modwide(w) for w in (4,8,12)]}
def draw(n,i):
 if n=='03':return rng.randrange(64),'natural'
 if n=='08':
  p=rng.choice([p for p in range(2,32) if prime(p)])
  d=primecase(p,rng.randrange(128));pr=d['evidence']['proof'];mode=i%4
  if mode==0:return d,'valid'
  if p==2:
   d['question']['n']=rng.randrange(4,50)*2;return d,'wrong-leaf'
  if mode==1:pr['g']=p+rng.randrange(0,100);return d,'wrong-g'
  if mode==2:pr['factors'][0]['t']+=rng.randrange(1,100);return d,'wrong-factor'
  pr['factors'][0]['k']+=rng.randrange(1,100);return d,'wrong-exponent'
 if n=='10':
  q=rng.choice([x for x in range(2,21) if math.isqrt(x)**2!=x]);d=pell(q);mode=i%4
  if mode==0:return d,'valid'
  if mode==1:d['question']['x']+=rng.randrange(1,200);return d,'wrong-solution'
  if mode==2:d['evidence']['a0']+=rng.randrange(1,20);return d,'wrong-period-root'
  d['evidence']['period'][0][rng.randrange(3)]+=rng.randrange(1,20);return d,'wrong-period-row'
 if n=='12':
  p=rng.choice((2,3,5,7));d=rng.randrange(1,4)
  constant=p*rng.choice([x for x in range(-9,10) if x%p])
  coeff=[constant]+[p*rng.randrange(-9,10)for _ in range(d-1)]+[1]
  mode=i%5
  if mode==0:return eis(p,coeff),'valid-eisenstein'
  if mode==1:coeff[0]*=p;return eis(p,coeff),'wrong-div-square'
  if mode==2:return eis(p,coeff,2),'wrong-shift'
  if mode==3:return eis(4,coeff),'wrong-prime'
  q=copy.deepcopy(modbase);q['evidence']['rows'][0]['factors'][0][0]+=rng.randrange(1,20);return q,'mutated-mod'
 raise ValueError(n)
for n in larger:
 with (dst/(n+'-larger.jsonl')).open('w')as f:
  for i,d in enumerate(larger[n]):f.write(json.dumps({'id':i,'kind':'larger','value':case(d)},separators=(',',':'))+'\n')
 with (dst/(n+'-draw.jsonl')).open('w')as f:
  for i in range(1000):
   d,k=draw(n,i);f.write(json.dumps({'id':i,'kind':k,'value':case(d)},separators=(',',':'))+'\n')
