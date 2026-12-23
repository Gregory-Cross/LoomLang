"""Serial historical evaluator capture, 1GiB, 128MiB per stream, 4.8s per child."""
from pathlib import Path
import json,hashlib,subprocess,sys,tempfile,resource,fcntl,time
P=Path(__file__).resolve().parent
def sha(a):return hashlib.sha256(a).hexdigest()
exe=Path(sys.argv[1]).resolve(); lock=Path(sys.argv[2]).resolve()
assert sha(exe.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
CAP=128*1024**2
def limit():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
 resource.setrlimit(resource.RLIMIT_FSIZE,(CAP,CAP))
for r in json.loads((P/'PLAN.json').read_text()):
 raw=(P/(r['key']+'.start.json')).read_bytes();assert sha(raw)==r['sha256'] and len(raw)==r['bytes'];d=json.loads(raw)
 with lock.open('ab') as l,tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
  fcntl.flock(l,fcntl.LOCK_EX);t=time.monotonic();rc=None;cap=None
  cmd=[str(exe),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(raw))]
  try:rc=subprocess.run(cmd,input=raw,stdout=o,stderr=e,timeout=4.8,preexec_fn=limit).returncode
  except subprocess.TimeoutExpired:cap='timeout'
  child_s=time.monotonic()-t;size=o.tell();es=e.tell()
  fcntl.flock(l,fcntl.LOCK_UN)
  if size>=CAP or es>=CAP:cap='stream-cap'
  if rc is not None and rc<0:cap='signal-'+str(-rc)
  o.seek(0);e.seek(0);err=e.read();digest=hashlib.sha256();paid=[0,0];E=0;proj=[];consistent=True;pre=[]
  for line in o:
   digest.update(line)
   if cap:continue
   v=json.loads(line)
   if v['kind']=='private-event':
    consistent &= v['committed_prefix_before']==E
    paid=[paid[i]+v['event_debit'][i] for i in (0,1)];E=v['committed_prefix_after']
    consistent &= paid==v['committed_pair']
   elif v['kind']=='public-projection':proj.append(v['projection'])
   elif v['kind']=='pre-entry':pre.append(v)
  result=proj[0].get('result') if len(proj)==1 else None
  ok=rc==0 and cap is None and not es and not pre and consistent and len(proj)==1 and result==r['expected_result'] and paid==[r['W'],r['C']] and E==r['E']
  print(json.dumps(dict(key=r['key'],input_sha256=r['sha256'],input_bytes=len(raw),command_args=cmd[1:],rc=rc,cap=cap,stdout_bytes=size,stdout_sha256=digest.hexdigest(),stderr_bytes=es,stderr_sha256=sha(err),stderr_head=err[:300].decode(errors='replace'),child_s=child_s,paid=paid,E=E,pre_entry=pre,projection_count=len(proj),projection=proj[0] if len(proj)==1 else None,consistent=consistent,match=ok),ensure_ascii=False),flush=True)
