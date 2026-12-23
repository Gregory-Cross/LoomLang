"""Portable replay of four independently frozen reader starts (not original path wrapper).
Usage python -B reader/replay.py EVALUATOR LOCK
"""
import sys,pathlib,subprocess,hashlib,tempfile,fcntl,resource,time,json
P=pathlib.Path(__file__).resolve().parent
exe=pathlib.Path(sys.argv[1]).resolve();lock=pathlib.Path(sys.argv[2]).resolve()
assert hashlib.sha256(exe.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
cases=[('hand-positive','pell.0(⟨⟩)'),('hand-square','truth.0(⟨⟩)'),('hand-negative','pell.1(⟨⟩)'),('hand-false-none','truth.0(⟨⟩)')]
def caps():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
 resource.setrlimit(resource.RLIMIT_FSIZE,(128<<20,128<<20))
for name,expected in cases:
 raw=(P/(name+'.json')).read_bytes();d=json.loads(raw);key=d['batch']+'/'+d['start']
 with lock.open('ab') as l,tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as e:
  fcntl.flock(l,fcntl.LOCK_EX);t=time.monotonic()
  rc=subprocess.run([str(exe),key,'ordinary','program-stdin',str(len(raw))],input=raw,stdout=f,stderr=e,timeout=12,preexec_fn=caps).returncode
  f.seek(0);n=0;h=hashlib.sha256();last=b''
  for line in f:h.update(line);n+=len(line);last=line
  e.seek(0);err=e.read()
  print(name,rc,n,h.hexdigest(),round(time.monotonic()-t,4),flush=True)
  assert rc==0 and not err and json.loads(last)['projection']['result']==expected
