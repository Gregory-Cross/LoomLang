"""Ordinary mathematical certificate purchases on the Linux evaluator.
Stream hash records; no private records written or returned. Each run holds lock separately.
"""
import pathlib,json,hashlib,sys,subprocess,tempfile,resource,fcntl,signal,time
q=pathlib.Path(sys.argv[1]); w=pathlib.Path(sys.argv[2]); lock=pathlib.Path(sys.argv[3])
mode_choice=sys.argv[4] if len(sys.argv)>4 else ''
reader_mode=mode_choice.startswith('reader')
out=q/'author'; rows=json.loads((out/('READER-FORECAST.json' if reader_mode else 'TEST-FORECAST.json')).read_text())
def tag(c,i,p=()):return ('case',c,i,p)
def signed(a):return tag('zrow',0,a) if a>=0 else tag('zrow',1,-a-1)
def linked(xs):
 result=()
 for a in reversed(tuple(xs)):result=(a,result)
 return result
def intpoly(a):return linked(map(signed,a))
def offer(r):
 t=r['certificate'];f=intpoly(r['coefficients'])
 if t['claim']=='eisenstein':cert=tag('claim',1,(t['prime'],t['shift']))
 elif t['claim']=='mod':cert=tag('claim',2,linked((v['prime'],linked(linked(a) for a in v['factors'])) for v in t['rows']))
 else:cert=tag('claim',0,(intpoly(t['left']),intpoly(t['right'])))
 return f,cert
def make_start(program,value,label):
 pool=program['pool'].copy();counts=dict(program['declarations']);counts.update(option=2,order=3,truth=2)
 def unpack(k):
  v=pool[k]
  if type(v)is int:return v
  if v[0]=='tuple':return tuple(unpack(x) for x in v[1])
  return tag(v[1],v[3],unpack(v[4]))
 by={unpack(k):k for k in pool}
 def install(v):
  if v in by:return by[v]
  if type(v)is int:node=v
  elif len(v)==4 and v[0]=='case':node=['case',v[1],counts[v[1]],v[2],install(v[3])]
  else:node=['tuple',[install(x) for x in v]]
  key=f'p{len(pool)}';pool[key]=node;by[v]=key;return key
 ref=install(value);entry=program['program']['entry']
 d={'batch':'poly654','start':label,'context':{'admission':'poly','admission_map':'map','build':'linux-dot',
    'descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'poly','schedule':'no-external-interruption','scope':'serial-root'},
    'pool':pool,'admissions':{'offer':ref},'offered':['offer'],'grant':{'W':1000000,'C':1000000},
    'declarations':program['declarations'],'program':program['program'],'selection':[entry,'entry',1],'builtin_pool':program['builtin_pool']}
 return json.dumps(d,separators=(',',':'),ensure_ascii=False).encode()
program=json.loads((out/'CHECKER.json').read_text()); rival=json.loads((out/'RIVAL.json').read_text())
plan=[]
for r in rows:plan.append(('check',r['name'],0 if r['expected']=='0' else r['expected'],program,offer(r)))
for r in rows:
 if r['name'] in {'e01-x2+2','e02-x2-2','e03-x3+2','e06-cyclo3','m02-x2+1','m05-x3+x+1','f01-difference-squares','f03-x3-x'}:
  plan.append(('rival',r['name'],0 if r['known']=='reducible' else 1,rival,intpoly(r['coefficients'])))
frozen=[]
pdir=w/'docs';pdir.mkdir(exist_ok=True)
for mode,name,expect,prog,value in plan:
 label=f'{mode}-{name.replace(" ","-")}'
 b=make_start(prog,value,label)
 p=pdir/(label+'.json');p.write_bytes(b)
 frozen.append({'mode':mode,'name':name,'expect':expect,'path':p.name,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
(out/('READER-PLAN.json' if reader_mode else 'NATIVE-PLAN.json')).write_text(json.dumps(frozen,ensure_ascii=False,indent=2)+'\n')
if mode_choice in ('plan','reader-plan'):sys.exit(0)
def limits():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
 resource.setrlimit(resource.RLIMIT_FSIZE,(64_000_000,64_000_000))
def alarm(*_):raise TimeoutError('lock acquisition')
def run(row):
 p=pdir/row['path'];b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==row['sha256']
 d=json.loads(b); cmd=[str(w/'native/evaluator'),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))]
 sha=hashlib.sha256();nbytes=nlines=0;paid=None;result=None
 with lock.open('a+b') as lk:
  signal.signal(signal.SIGALRM,alarm);signal.alarm(180)
  try:fcntl.flock(lk,fcntl.LOCK_EX)
  finally:signal.alarm(0)
  started=time.monotonic()
  with tempfile.TemporaryFile() as err:
   proc=subprocess.Popen(['timeout','35',*cmd],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,preexec_fn=limits)
   try:
    proc.stdin.write(b);proc.stdin.close()
    for line in proc.stdout:
     sha.update(line);nbytes+=len(line);nlines+=1
     if nbytes>256_000_000:proc.kill();break
     try:x=json.loads(line)
     except ValueError:continue
     if 'committed_pair'in x:paid=x['committed_pair']
     if x.get('kind')=='public-projection':result=x.get('projection',{}).get('result')
   except BrokenPipeError:pass
   code=proc.wait(); err.seek(0);stderr=err.read()
  elapsed=round(time.monotonic()-started,3);fcntl.flock(lk,fcntl.LOCK_UN)
 # Keep only public result, total debit, digest, length, generic incomplete category.
 if code==0 and result is not None:status='complete'
 elif nbytes>256_000_000:status='stream cap'
 elif code==124:status='time cap'
 else:status='no complete projection'
 outrow={'mode':row['mode'],'name':row['name'],'expected':row['expect'],'result':result,'paid':paid,'exit':code,'status':status,'match':status=='complete' and result==row['expect'],'stdout_sha256':sha.hexdigest(),'bytes':nbytes,'lines':nlines,'seconds':elapsed,'stderr_bytes':len(stderr),'stderr_sha256':hashlib.sha256(stderr).hexdigest()}
 return outrow
for row in frozen:
 try:r=run(row)
 except TimeoutError:r={'mode':row['mode'],'name':row['name'],'status':'shared slot acquisition timed out','match':False}
 print(json.dumps(r,ensure_ascii=False),flush=True)
