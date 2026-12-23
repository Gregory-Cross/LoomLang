import json,pathlib,subprocess,resource,fcntl,tempfile,hashlib,gzip,base64,time,copy,sys
P=pathlib.Path(__file__).resolve().parent
ev=pathlib.Path(sys.argv[1]).resolve();lock=pathlib.Path(sys.argv[2]).resolve()
def sha(x):return hashlib.sha256(x).hexdigest()
assert sha(ev.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(2**30,2**30));resource.setrlimit(resource.RLIMIT_FSIZE,(8000000,8000000))
old={r['start']:r for r in map(json.loads,(P/'RUNS.jsonl').read_text().splitlines())}
add={'e04-5':(5,[126,10]),'e06-5':(5,[4,0]),'e07-5-3':('truth.0(⟨⟩)',[80,5]),'e08-5-2':('truth.0(⟨⟩)',[114,8]),'e09-64-86':('truth.0(⟨⟩)',[188,19])}
out=P/'retest-captures';out.mkdir(exist_ok=True)
def store(name,b):
 z=gzip.compress(b,mtime=0);parts=[]
 for i in range(0,len(z),65000):
  f=out/f'{name}-{i//65000:02}.gz.b64';f.write_bytes(base64.b64encode(z[i:i+65000])+b'\n');parts.append(str(f.relative_to(P)))
 return dict(sha256=sha(b),bytes=len(b),gzip_sha256=sha(z),chunks=parts)
def run(n,b):
 d=json.loads(b); t=time.monotonic()
 with open(lock,'a') as l,tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
  fcntl.flock(l,fcntl.LOCK_EX)
  try:
   assert sha(ev.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
   try: rc=subprocess.run([str(ev),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],input=b,stdout=o,stderr=e,timeout=12,preexec_fn=cap).returncode
   except subprocess.TimeoutExpired:rc='TIMEOUT'
  finally:fcntl.flock(l,fcntl.LOCK_UN)
  o.seek(0);raw=o.read();e.seek(0);err=e.read()
 try:
  rows=list(map(json.loads,raw.splitlines()));p=rows[-1]['projection'];paid=next(x['committed_pair'] for x in rows[::-1] if x['kind']=='private-event')
 except (ValueError,KeyError,IndexError,StopIteration):p=None;paid=None
 return dict(start=n,exit=rc,seconds=time.monotonic()-t,projection=p,paid=paid,input_sha256=sha(b),stdout=store(n+'-stdout',raw),stderr=store(n+'-stderr',err))
with open(P/'RETEST.jsonl','w') as log:
 for n in list(old)+list(add):
  b=(P/'starts'/f'{n}.json').read_bytes();r=run(n,b)
  r['match']=r['exit']==0 and not r['stderr']['bytes'] and ((r['stdout']['sha256']==old[n]['sha256'] and r['projection']==old[n]['projection'] and r['paid']==old[n]['paid']) if n in old else (r['projection'].get('result'),r['paid'])==add[n] if r['projection'] else False)
  print(json.dumps(r,ensure_ascii=False),file=log,flush=True)
 for n in [x for x in list(old)+list(add) if x.startswith(('e07-','e08-'))]:
  d=json.loads((P/'starts'/f'{n}.json').read_bytes());s=d['program']['definitions']['main']['sites'];assert s['look'][0]=='case_of';s['look'][3]=[[0,'no']];s['look'][4]='yes'
  name='wrong-'+n;b=json.dumps(d,ensure_ascii=False).encode();(out/(name+'.json')).write_bytes(b);r=run(name,b)
  expect='truth.1(⟨⟩)' if n in add else old[n]['projection']['result'];r['match']=r['exit']==0 and r['projection'] is not None and r['projection'].get('result')==expect;print(json.dumps(r,ensure_ascii=False),file=log,flush=True)
