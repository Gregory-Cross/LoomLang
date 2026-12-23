"""Exact independent reader start replay, no model or proposer."""
import sys,pathlib,json,subprocess,tempfile,fcntl,resource,hashlib,time
p=pathlib.Path(__file__).resolve().parent;exe=pathlib.Path(sys.argv[1]).resolve();lock=pathlib.Path(sys.argv[2]).resolve();assert hashlib.sha256(exe.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
def cap():resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(128<<20,128<<20))
for r in json.loads((p/'FROZEN-INPUTS.json').read_text()):
 raw=(p/(r['name']+'.json')).read_bytes();assert hashlib.sha256(raw).hexdigest()==r['sha256'];d=json.loads(raw)
 with lock.open('ab') as l,tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as e:
  fcntl.flock(l,fcntl.LOCK_EX);t=time.monotonic()
  try:rc=subprocess.run([str(exe),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(raw))],input=raw,stdout=f,stderr=e,timeout=5,preexec_fn=cap).returncode
  except subprocess.TimeoutExpired:rc='timeout'
  f.seek(0);h=hashlib.sha256();size=0;last=b'';paid=None
  for line in f:
   h.update(line);size+=len(line);last=line
   try:
    v=json.loads(line)
    if v.get('kind')=='private-event':paid=v.get('committed_pair')
   except (ValueError,TypeError,KeyError):pass
  e.seek(0);err=e.read();fcntl.flock(l,fcntl.LOCK_UN)
 try:got=json.loads(last)['projection']['result']
 except (ValueError,TypeError,KeyError):got=None
 want=r['expected'];ok=rc==0 and not err and size<128<<20 and (got==want if want is not None else got=='truth.0(⟨⟩)');print(json.dumps(dict(name=r['name'],rc=rc,match=ok,result=got,paid=paid,bytes=size,sha=h.hexdigest(),seconds=time.monotonic()-t),ensure_ascii=False),flush=True);assert ok
