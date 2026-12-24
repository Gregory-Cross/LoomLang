"""Frozen benign mathematical starts from named bound JSON programs."""
import sys,pathlib,json,copy,random,math,hashlib,importlib.util
Q=pathlib.Path(sys.argv[1]);T=pathlib.Path(sys.argv[2]);out=pathlib.Path(sys.argv[3]);out.mkdir(exist_ok=True)
H=lambda b:hashlib.sha256(b).hexdigest()
raw=lambda d:json.dumps(d,ensure_ascii=False,separators=(',',':')).encode()
def prior(n):return next((Q/'inputs/dot-deliveries').glob('*DOT-'+n+'-*'))
def load(p):return json.loads(p.read_bytes())
def program(p):return load(p)
rows=[]
def add(arm,id,d,expected,source):
 b=raw(d)
 (out/(id+'.json')).write_bytes(b)
 rows.append(dict(arm=arm,id=id,start_sha=H(b),start_bytes=len(b),program_sha=H(source.read_bytes()),program_path=str(source.relative_to(Q/'inputs')),expected=expected,forecast='TEXT'))
def custom(source,value,batch,start,grant=(10**15,10**15),entry_selection=True):
 p=copy.deepcopy(program(source));pool=p['pool']
 def put(x):
  if type(x) is list:x=['tuple',[put(y) for y in x]]
  for k,v in pool.items():
   if type(v)==type(x) and v==x:return k
  k='dot606_input'+str(len(pool));assert k not in pool;pool[k]=x;return k
 h=put(value);entry=p['program']['entry']
 return dict(batch=batch,start=start,context=dict(admission='shelf',admission_map='shelf-map',build='shelf-build',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program=batch,schedule='no-external-interruption',scope='serial-root'),pool=pool,admissions={'input':h},offered=['input'],grant=dict(W=grant[0],C=grant[1]),declarations=p['declarations'],program=p['program'],selection=[entry,'entry' if entry_selection else p['program']['definitions'][entry]['root'],1],builtin_pool=p['builtin_pool'])
p=prior('0595')/'program.json'
for name,v in [('17',[17,1,4,3]),('97',[97,3,5,5])]:
 assert pow(v[3],(v[0]-1)//2,v[0])==v[0]-1
 id='proth-'+name;add('proth',id,custom(p,v,'dot606-proth',id),1,p)
for z in map(json.loads,(prior('0595')/'PRIMES.jsonl').read_text().splitlines()):
 if z['digits'] in (50,100,200):
  id='proth-'+str(z['digits'])+'digit';v=[z[k] for k in ('n','k','e','a')]
  assert pow(v[3],(v[0]-1)//2,v[0])==v[0]-1
  add('proth',id,custom(p,v,'dot606-proth',id),1,p)
p=prior('0596')/'measurement/fold-e4.json'
for n,mode in [(4,'SAT'),(4,'UNSAT'),(64,'SAT'),(512,'SAT')]:
 r=random.Random(59220261224+n);x=r.getrandbits(n);cs=[r.getrandbits(n) for _ in range(n)];sat=[c|(((c&x).bit_count()&1)<<n) for c in cs]
 if mode=='SAT':v=[n,sat,0,x]
 else:
  y=r.getrandbits(n-1)|(1<<(n-1));acc=0
  for i in range(n-1):
   if y>>i&1:acc^=sat[i]
  v=[n,sat[:-1]+[acc^(1<<n)],1,y]
 id='binary-'+str(n)+'-'+mode.lower();add('binary',id,custom(p,v,'dot606-binary',id,entry_selection=False),'linear.'+('0' if mode=='SAT' else '1')+'(⟨⟩)',p)
p=prior('0596')/'measurement/p13fold-e4.json'
for n in (4,8,128,512):
 r=random.Random(592132026+n);G=[r.getrandbits(n) for _ in range(3)];G[0]|=1;W=[]
 for i in range(8):
  z=0
  for k,v in enumerate(G):
   if i>>k&1:z^=v
  W.append(z)
 d,i=min((v.bit_count(),i) for i,v in enumerate(W) if v);id='p13-'+str(n)
 add('p13',id,custom(p,[n,G,d,0,[i,W[i]],W],'dot606-p13',id,entry_selection=False),'code.0(⟨⟩)',p)
def network(n):
 c=[]
 def merge(lo,num,r):
  step=2*r
  if step<num:
   merge(lo,num,step);merge(lo+r,num,step)
   for i in range(lo+r,lo+num-r,step):c.append([i,i+r])
  else:c.append([lo,lo+r])
 def sort(lo,num):
  if num>1:
   h=num//2;sort(lo,h);sort(lo+h,h);merge(lo,num,1)
 sort(0,1<<(n-1).bit_length());return [v for v in c if max(v)<n]
p=prior('0600')/'measurement/program.json'
for n,drop in ((4,False),(4,True),(8,False),(15,False)):
 c=network(n);c=c[1:] if drop else c;id='sort-'+str(n)+('-drop' if drop else '-full')
 add('sorting',id,custom(p,[n,c],'dot606-sort',id),'sorting.1(1)' if drop else 'sorting.0(⟨⟩)',p)
# Shelf adapter exact final public source. It binds the complete program and input.
spec=importlib.util.spec_from_file_location('shelf',T/'examples/run.py');sh=importlib.util.module_from_spec(spec);spec.loader.exec_module(sh)
catalogue=load(T/'examples/catalogue.json')
def shelf(n,id,v,want):
 row=next(x for x in catalogue if x['name'].startswith(n+'-'));p=prior('0603')/'programs'/(row['name']+'.json');t=load(p)
 d,_,_=sh.make_start(t,row['kind'],v,'a4-pair')
 add('shelf'+n,id,d,want,p)
def shelf_data(n,k):return load(next((Q/'inputs/examples').glob(n+'-*'))/f'input-{k}.json')
def wrap(v):return dict(data=v,grant=dict(W=10_000_000,C=10_000_000))
for n in ('03','08','10','12'):
 a=load(next((Q/'inputs/examples').glob(n+'-*'))/'answers.json')
 for k in (1,2):shelf(n,'p'+n+'-small'+str(k),shelf_data(n,k),a[k-1]['ending']['result'])
def proof(p):
 if p==2:return {'leaf':True}
 n=p-1;q=2;fs=[]
 while q*q<=n:
  k=0
  while n%q==0:n//=q;k+=1
  if k:fs.append((q,k))
  q+=1
 if n>1:fs.append((n,1))
 g=next(g for g in range(1,p) if pow(g,p-1,p)==1 and all(pow(g,(p-1)//q,p)!=1 for q,k in fs))
 return {'g':g,'factors':[{'q':q,'k':k,'t':(p-1)//q,'proof':proof(q)}for q,k in fs]}
def primecase(p):return dict(question=dict(n=p,claim='prime'),evidence=dict(proof=proof(p)))
def pell(d):
 a0=math.isqrt(d);m=0;den=1;a=a0;period=[]
 while True:
  m=den*a-m;den=(d-m*m)//den;a=(a0+m)//den;period.append([m,den,a])
  if den==1 and a==2*a0:break
 L=len(period);take=L if L%2==0 else 2*L;x0,x1=0,1;y0,y1=1,0
 for ai in [a0]+[period[i%L][2]for i in range(take-1)]:
  x0,x1=x1,ai*x1+x0;y0,y1=y1,ai*y1+y0
 assert x1*x1-d*y1*y1==1
 return dict(question=dict(d=d,claim='plus',x=x1,y=y1),evidence=dict(a0=a0,period=period))
def modwide(w):
 z=copy.deepcopy(shelf_data('12',2)['data']);f=z['question']['coefficients'];m=math.prod(x['prime'] for x in z['evidence']['rows'])
 z['question']['coefficients']=[a+(-1)**i*m*(1<<w) for i,a in enumerate(f[:-1])]+[1]
 return z
shelf('03','p03-128',wrap(128),128*129//2)
p=prior('0603')/'programs/03-recursive-sum.json';n=10**1000;id='p03-1001digit';add('shelf03',id,custom(p,n,'dot606-p03',id),n*(n+1)//2,p)
for p in (61,65537):shelf('08','p08-'+str(p),wrap(primecase(p)),'prime.0(⟨⟩)')
for d in (61,661):shelf('10','p10-'+str(d),wrap(pell(d)),'pell.0(⟨⟩)')
for w in (12,128):shelf('12','p12-wide'+str(w),wrap(modwide(w)),'answer.2(⟨⟩)')
p=prior('0604')/'measurement/program.json'
for n in (3,30,1000,10000,16384,65536):
 a=bytearray(b'\1')*n
 if n>0:a[0]=0
 if n>1:a[1]=0
 for i in range(2,math.isqrt(n)+1):
  if a[i]:a[i*i:n:i]=bytes(len(a[i*i:n:i]))
 id='sieve-'+str(n);add('sieve',id,custom(p,n,'dot606-sieve',id),sum(a),p)
# Record exactly the six small starts for second-observer and durable tests.
tests=['proth-17','binary-4-sat','sort-4-drop','p03-small2','p12-small1','sieve-30']
for r in rows:r['observers']=['ordinary','linked-exact'] if r['id'] in tests else ['ordinary']
(out/'PLAN.json').write_bytes(raw(rows)+b'\n')
print(len(rows),sum(len(r['observers']) for r in rows),H((out/'PLAN.json').read_bytes()))
