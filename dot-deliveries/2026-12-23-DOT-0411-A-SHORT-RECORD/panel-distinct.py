"""New historical-reference starts; no current evaluator claim."""
import pathlib,json,copy,subprocess,tempfile,resource,fcntl,hashlib,time
P=pathlib.Path('q0411')
def base(i,sites,root='r',pool=None):
 return dict(batch='SR1',start=i,context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a3b-pair'),export='b',program='P',schedule='no-external-interruption',scope='serial-root'),pool=pool or {'one':1,'zero':0,'two':2},admissions={'input':'one'},offered=['input'],grant={'W':100000,'C':100000},declarations={},program={'entry':'d','definitions':{'d':{'parameters':['p'],'sites':sites,'root':root}}},selection=['d','entry',1],builtin_pool=[])
def local():return {'r':['local','d.p']}
cases=[]
def add(x):cases.append(x)
for i,w in enumerate((0,1,2,3,4,5)):
 d=base('grant-'+str(w),{'r':['prim','add',['x','y']],'x':['local','d.p'],'y':['literal','two']});d['grant']['W']=w;add(d)
for op in ('add','sub','compare'):
 add(base(op,{'r':['prim',op,['x','y']],'x':['local','d.p'],'y':['literal','two']}))
for n in (1,4,16):
 add(base('tuple-'+str(n),{'r':['tuple',['x'+str(i)for i in range(n)]],**{'x'+str(i):['local','d.p']for i in range(n)}}))
for n in (0,1,3):
 d=base('length-'+str(n),{'r':['length','t'],'t':['tuple',['x'+str(i)for i in range(n)]],**{'x'+str(i):['local','d.p']for i in range(n)}});add(d)
for n in (8,64,1000):
 d=base('name-'+str(n),local());d['context']['program']='a'*n;d['context']['admission_map']='m'*n;add(d)
for n in (4,16,32):
 d=base('calls-'+str(n),{'r':['call','f0',['x']],'x':['local','d.p']})
 for i in range(n):
  name='f'+str(i);sites={'r':['local',name+'.p']} if i==n-1 else {'r':['call','f'+str(i+1),['x']],'x':['local',name+'.p']}
  d['program']['definitions'][name]={'parameters':['p'],'sites':sites,'root':'r'}
 add(d)
for n in (4,8,12,14):
 pool={'one':1}
 for j in range(n):pool['t'+str(j)]=['tuple',[('one' if j==0 else 't'+str(j-1))]*2]
 d=base('shared-'+str(n),local(),pool=pool);d['admissions']['input']='t'+str(n-1);add(d)
def limits():
 resource.setrlimit(resource.RLIMIT_AS,(2**30,2**30));resource.setrlimit(resource.RLIMIT_FSIZE,(16*2**20,16*2**20));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def sha(b):return hashlib.sha256(b).hexdigest()
if __name__=='__main__':
 out=P/'native-distinct';out.mkdir(exist_ok=False);cases=[]; [add(base('different-tuple-'+str(n),{'r':['tuple',['x'+str(i)for i in range(n)]],**{'x'+str(i):['local','d.p']for i in range(n)}})) for n in range(20,41)]
 with open('loom-workshop-r5/build.lock','a')as lk:
  fcntl.flock(lk,fcntl.LOCK_EX)
  for d in cases:
   name=d['start'];b=(json.dumps(d,separators=(',',':'))+'\n').encode();(out/(name+'.json')).write_bytes(b)
   for obs in ('ordinary','linked-exact'):
    f=out/(name+'-'+obs+'.jsonl');t=time.monotonic()
    with f.open('wb')as o,tempfile.TemporaryFile()as e:
     try:r=subprocess.run(['workshop-base356/build/evaluator','SR1/'+name,obs,'program-stdin',str(len(b))],input=b,stdout=o,stderr=e,timeout=15,preexec_fn=limits);rc=r.returncode
     except subprocess.TimeoutExpired:rc='timeout'
     e.seek(0);err=e.read()
    raw=f.read_bytes()
    print(json.dumps(dict(name=name,observer=obs,exit=rc,stderr=err.decode('utf8','replace'),input_sha=sha(b),raw_sha=sha(raw),bytes=len(raw),seconds=time.monotonic()-t,complete=rc==0 and bool(raw) and raw.endswith(b'\n'))),flush=True)
