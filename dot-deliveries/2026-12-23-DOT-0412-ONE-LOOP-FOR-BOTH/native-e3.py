"""Historical E3 recursion-only comparison, exact starts and cap."""
from pathlib import Path
import subprocess,json,hashlib,fcntl,resource,time,tempfile,sys
P=Path(__file__).parent;exe=Path(sys.argv[1]).resolve();lock=Path(sys.argv[2]);assert hashlib.sha256(exe.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
pr={r['task']:r for r in map(json.loads,(P/'PREDICTIONS.jsonl').read_text().splitlines()) if r['mode']=='E3'}
def fmt(x):return str(x) if type(x)==int else '⟨'+','.join(fmt(v) for v in x)+'⟩'
def chain(x):
 v=[]
 for i in reversed(x):v=[i,v]
 return v
CAP=64*1024**2
def lim():resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP,CAP))
for f in sorted((P/'E3-STARTS').glob('*.json')):
 raw=f.read_bytes();d=json.loads(raw);r=pr[d['start']];w=r['result'];w=chain(w) if r['task'] in ('binomial','prefix','sieve','squares') else w;expected=w if type(w)==int else fmt(w)
 with lock.open('ab') as l,tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
  fcntl.flock(l,fcntl.LOCK_EX);t=time.monotonic();fault=None;rc=None
  try:rc=subprocess.run([str(exe),'DOT0412/'+d['start'],'ordinary','program-stdin',str(len(raw))],input=raw,stdout=o,stderr=e,timeout=4.8,preexec_fn=lim).returncode
  except subprocess.TimeoutExpired:fault='timeout'
  seconds=time.monotonic()-t;fcntl.flock(l,fcntl.LOCK_UN)
  if o.tell()>=CAP or e.tell()>=CAP:fault='stream-cap'
  if rc is not None and rc<0:fault='signal-'+str(-rc)
  size=o.tell();o.seek(0);e.seek(0);err=e.read();h=hashlib.sha256();paid=[0,0];E=0;projection=[];consistent=True;pre=[]
  for line in o:
   h.update(line)
   if fault:continue
   a=json.loads(line)
   if a['kind']=='private-event':
    consistent &= a['committed_prefix_before']==E;E=a['committed_prefix_after'];paid=[paid[i]+a['event_debit'][i] for i in (0,1)];consistent &= paid==a['committed_pair']
   if a['kind']=='public-projection':projection.append(a['projection'])
   if a['kind']=='pre-entry':pre.append(a)
  ok=rc==0 and not fault and not err and not pre and consistent and len(projection)==1 and projection[0].get('result')==expected and paid==[r['W'],r['C']] and E==r['E']
  print(json.dumps(dict(task=r['task'],rc=rc,cap=fault,stderr=err.decode(errors='replace'),stdout_bytes=size,stdout_sha256=h.hexdigest(),expected=expected,projection=projection,pre=pre,paid=paid,E=E,consistent=consistent,match=ok,input_sha256=hashlib.sha256(raw).hexdigest(),seconds=seconds),ensure_ascii=False),flush=True)
