import pathlib,json,random,math,itertools,sys,hashlib,subprocess
from runpy import run_path
sys.set_int_max_str_digits(0)
w=pathlib.Path(sys.argv[1]);tree=w/'tree';out=w/'starts';out.mkdir();inputs=w/'public-data';inputs.mkdir()
rng=random.Random(64320261224);H=lambda b:hashlib.sha256(b).hexdigest()
mk=run_path(str(tree/'examples/run.py'))['make_start']
plan=[]
def read(path):return json.loads((tree/path).read_text())
def write(name,doc,data,pair,group,size,arm,expected,drawn=True):
 # Fresh start label to avoid ambiguity; all ordinary selections are not used in meaning
 doc['batch']='price643';doc['start']=name;doc['selection']=[doc['program']['entry'],'entry',1]
 b=(json.dumps(doc,separators=(',',':'),ensure_ascii=False)+'\n').encode();(out/(name+'.json')).write_bytes(b)
 plan.append(dict(name=name,pair=pair,group=group,size=size,arm=arm,expected=expected,drawn=drawn,start_sha=H(b),start_bytes=len(b)))
def start_at(path,kind,x,profile,name,pair,group,size,arm,expected,drawn=True):
 _,b,_=mk(read(path),kind,x,profile);write(name,json.loads(b),x,pair,group,size,arm,expected,drawn)
def rival(script,x,name,pair,group,size,arm,expected,drawn=True):
 p=inputs/(pair+'.json');p.write_text(json.dumps(x,separators=(',',':')))
 dest=w/'rival-temp.json'
 r=subprocess.run([sys.executable,'-B',str(tree/script),str(p),str(dest)],capture_output=True,timeout=10)
 if r.returncode:raise RuntimeError((name,r.stderr.decode()[:300]))
 write(name,json.loads(dest.read_bytes()),x,pair,group,size,arm,expected,drawn)
def prime(n):return n>=2 and all(n%d for d in range(2,math.isqrt(n)+1))
def count(n):return sum(prime(i) for i in range(n))
def primecase(n,idx,drawn):
 pair='prime-'+str(idx);x={'data':n,'grant':{'W':10**7,'C':10**7}};e=count(n)
 for arm,path,profile in [('E4','examples/19-primes-below/program.json','a4-pair'),('E3','examples/19-primes-below/edition-3/program.json','a3b-pair')]:
  start_at(path,'value',x,profile,pair+'-'+arm,pair,'prime',n,arm,e,drawn)
 # Proposed bounded answers table is a genuinely different rival, size data counted separately.
 if n<=102:
  start_at('examples/19-primes-below/table643.json','value',x,'a3b-pair',pair+'-TABLE',pair,'prime',n,'TABLE',e,drawn)
# new small bounded table, one literal read, index lookup. Only 0..102 domain; actual program data retained.
vals=[count(n)for n in range(103)];pool={f'n{i}':i for i in sorted(set(vals))};pool['table']=['tuple',[f'n{i}'for i in vals]]
table=dict(program=dict(entry='main',definitions={'main':{'parameters':['n'],'root':'at','sites':{'at':['get','tab','pos'],'tab':['literal','table'],'pos':['local','main.n']}}}),pool=pool,declarations=[],builtin_pool=[])
# write own new scratch file only; no source changes in staged files
(tree/'examples/19-primes-below/table643.json').write_text(json.dumps(table,separators=(',',':'))+'\n')
ns=[]
for j,rr in enumerate([range(0,34),range(34,68),range(68,102)]):
 ns+=rng.sample(list(rr),34 if j==0 else 33)
for i,n in enumerate(ns):primecase(n,f'{i:03d}',True)
for i,n in enumerate([15,16,17,29,30,31,32,33,47,48,49,50,300]):primecase(n,f'control{i:02d}',False)
# SAT/UNSAT independently constructed exact certificates.
def eqcase(n,rows,claim,digits,i,drawn):
 group='eq-'+('sat' if claim=='solution' else 'unsat');pair=group+'-'+i
 x={'data':{'question':{'unknowns':n,'equations':rows,'claim':claim},'evidence':{'digits':digits}},'grant':{'W':10**7,'C':10**7}}
 e='linear.0(⟨⟩)' if claim=='solution' else 'linear.1(⟨⟩)'
 start_at('examples/17-binary-equations/program.json','bits',x,'a4-pair',pair+'-E4',pair,group,n,'E4',e,drawn)
 rival('examples/17-binary-equations/one-by-one.py',x,pair+'-E3',pair,group,n,'E3',e,drawn)
def bits(x,n):return ''.join(str((x>>i)&1)for i in range(n))
for kind in ('sat','unsat'):
 count_i=0
 for j,n in enumerate([3,5,8]):
  for i in range(34 if j==0 else 33):
   if kind=='sat':
    v=rng.randrange(1<<n);coeff=[rng.randrange(1<<n)for _ in range(n)]
    rows=[bits(x,n)+'='+str((x&v).bit_count()%2)for x in coeff]
    eqcase(n,rows,'solution',bits(v,n),f'{count_i:03d}',True)
   else:
    k=rng.randrange(2,n+1);selected=sorted(rng.sample(range(n),k));coeff=[rng.randrange(1<<n)for _ in range(n)];rhs=[rng.randrange(2)for _ in range(n)]
    z=0;o=1
    for idx in selected[:-1]:z^=coeff[idx];o^=rhs[idx]
    coeff[selected[-1]]=z;rhs[selected[-1]]=o
    rows=[bits(x,n)+'='+str(t)for x,t in zip(coeff,rhs)];digits=''.join(str(int(t in selected))for t in range(n))
    eqcase(n,rows,'no solution',digits,f'{count_i:03d}',True)
   count_i+=1
 for n in [3,5,8]:
  if kind=='sat':
   eqcase(n,['0'*n+'=0']*n,'solution','1'*n,f'zeros{n}',False)
   eqcase(n,['1'*n+'='+str(n%2)]*n,'solution','1'*n,f'dense{n}',False)
  else:
   eqcase(n,['1'*n+'=0','1'*n+'=1']+['0'*n+'=0']*(n-2),'no solution','11'+'0'*(n-2),f'sparse{n}',False)
   eqcase(n,['0'*n+'=1']+['0'*n+'=0']*(n-1),'no solution','1'*n,f'dense{n}',False)
# Networks: generated small safe comparators, zero-one exact oracle for whole verdict.
def sorts(n,cs):
 for v in itertools.product((0,1),repeat=n):
  a=list(v)
  for i,j in cs:a[i],a[j]=min(a[i],a[j]),max(a[i],a[j])
  if a!=sorted(a):return False
 return True
def netcase(n,cs,i,drawn):
 ok=sorts(n,cs);group='net-'+('sort' if ok else 'bad');pair=group+'-'+i
 x={'data':[n,[list(c) for c in cs]],'grant':{'W':10**7,'C':10**7}};expected='sorting-yes' if ok else 'sorting-no'
 start_at('examples/18-sorting-network/program.json','value',x,'a4-pair',pair+'-E4',pair,group,n,'E4',expected,drawn)
 rival('examples/18-sorting-network/case-by-case.py',x,pair+'-E3',pair,group,n,'E3',expected,drawn)
for kind in ['sort','bad']:
 ix=0
 for j,n in enumerate([3,4,5]):
  pairs=list(itertools.combinations(range(n),2));sorter=[(k,k+1)for i in range(1,n)for k in range(i-1,-1,-1)];assert sorts(n,sorter)
  for i in range(34 if j==0 else 33):
   if kind=='sort':cs=[rng.choice(pairs)for _ in range(rng.randrange(0,n+1))]+sorter+[rng.choice(pairs)for _ in range(rng.randrange(0,n+1))]
   else:
    while True:
     cs=[rng.choice(pairs)for _ in range(rng.randrange(0,n*(n-1)//2+1))]
     if not sorts(n,cs):break
   netcase(n,cs,f'{ix:03d}',True);ix+=1
  if kind=='sort':netcase(n,sorter,f'short{n}',False);netcase(n,sorter*3,f'redundant{n}',False)
  else:netcase(n,[],f'empty{n}',False)
# Pell carry exact continued fraction period; reject spoiled positive x.
def pell(d):
 a0=math.isqrt(d);m=0;q=1;a=a0;period=[]
 while True:
  m=q*a-m;q=(d-m*m)//q;a=(a0+m)//q;period.append([m,q,a])
  if a==2*a0:break
 pp,p=0,1;qq,t=1,0
 for ai in [a0]+[row[2]for row in period[:-1]]:
  pp,p=p,ai*p+pp;qq,t=t,ai*t+qq
 if len(period)%2:p,t=2*p*p+1,2*p*t
 assert p*p-d*t*t==1
 return p,t,a0,period
def pellcase(d,x,y,a0,period,id,valid,drawn):
 pair='pell-'+id;data={'question':{'d':d,'claim':'plus','x':x,'y':y},'evidence':{'a0':a0,'period':period}}
 u={'data':data,'grant':{'W':10**7,'C':10**7}};e='pell.0(⟨⟩)' if valid else 'truth.0(⟨⟩)'
 for arm,suffix,profile in [('E3','program.json','a3b-pair'),('FAST','edition-3-faster/program.json','a3b-pair'),('E4','edition-4/program.json','a4-pair')]:
  start_at('examples/10-pell-least-solution/'+suffix,'pell',u,profile,pair+'-'+arm,pair,'pell',d,arm,e,drawn)
ix=0
for j,(lo,hi) in enumerate([(2,12),(13,30),(31,55)]):
 ds=[d for d in range(lo,hi+1)if math.isqrt(d)**2!=d and pell(d)[0]<=100000]
 for i in range(34 if j==0 else 33):
  d=rng.choice(ds);x,y,a0,period=pell(d);valid=bool(i%2);x=x if valid else x+rng.randrange(1,8)
  pellcase(d,x,y,a0,period,f'{ix:03d}',valid,True);ix+=1
for d in [2,13,109]:
 x,y,a0,period=pell(d);pellcase(d,x,y,a0,period,f'control{d}',True,False)
# Loop exact tail and existing shelf pending (same ordered tuple sum); original historical pending/tuple-state code not bound.
tail=json.loads((tree/'docs/start/sum-4.json').read_text());tail={k:tail[k]for k in ('pool','program','declarations','builtin_pool') if k in tail};tail.setdefault('builtin_pool',[])
(tree/'examples/04-tuple-sum/tail643.json').write_text(json.dumps(tail,separators=(',',':')))
# New tuple-state arm, generated manually from known tail graph with separate state get and tuple formation.
state_program={'program':{'entry':'main','definitions':{
'main':{'parameters':['list'],'root':'go','sites':{'go':['call','walk',['state','l','n']],'state':['tuple',['z0','z1']],'z0':['literal','zero'],'z1':['literal','zero'],'l':['local','main.list'],'n':['length','ln'],'ln':['local','main.list']}},
'walk':{'parameters':['state','list','n'],'root':'i','sites':{
'i':['let','geti','s'],'geti':['get','st0','zi'],'st0':['local','walk.state'],'zi':['literal','zero'],
's':['let','gets','look'],'gets':['get','st1','oi'],'st1':['local','walk.state'],'oi':['literal','one'],
'look':['case_of','test','order',[[0,'again']],'done'],'test':['prim','compare',['i0','n0']],'i0':['local','walk.i'],'n0':['local','walk.n'],'done':['local','walk.s'],
'again':['call','walk',['new','l2','n2']],'new':['tuple',['next','sum']],'next':['prim','add',['i1','one0']],'i1':['local','walk.i'],'one0':['literal','one'],
'sum':['prim','add',['s0','field']],'s0':['local','walk.s'],'field':['get','l0','i2'],'l0':['local','walk.list'],'i2':['local','walk.i'],'l2':['local','walk.list'],'n2':['local','walk.n']}}
}},'pool':{'zero':0,'one':1},'declarations':[],'builtin_pool':[]}
(tree/'examples/04-tuple-sum/state643.json').write_text(json.dumps(state_program,separators=(',',':')))
def loopcase(xs,i,drawn):
 pair='loop-'+i;n=len(xs);u={'data':xs,'grant':{'W':10**7,'C':10**7}}
 for arm,path in [('TAIL','tail643.json'),('PENDING','program.json'),('STATE','state643.json')]:start_at('examples/04-tuple-sum/'+path,'value',u,'a3b-pair',pair+'-'+arm,pair,'loop',n,arm,sum(xs),drawn)
ix=0
for j,n in enumerate([4,8,16]):
 for k in range(34 if j==0 else 33):
  width=rng.choice([1,4,8,16]);xs=[rng.randrange(1<<width)for _ in range(n)]
  loopcase(xs,f'{ix:03d}',True);ix+=1
 for title,x in [('zero',[0]*n),('one',[1]*n),('wide',[2**15]*n),('alternate',[0,2**15]*(n//2))]:loopcase(x,f'{n}-{title}',False)
for n in [7,9,15,17]:loopcase([1]*n,f'bound{n}',False)
(w/'PLAN.json').write_text(json.dumps(plan,separators=(',',':'))+'\n')
print('plans',len(plan),'pairs',len(set(x['pair']for x in plan)),sep=' ')
