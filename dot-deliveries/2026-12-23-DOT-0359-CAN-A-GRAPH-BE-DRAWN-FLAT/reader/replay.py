"""Portable replay for independently frozen root documents; both R0 and R1.
Usage: python -B reader/replay.py EVALUATOR LOCK [r0|r1]
"""
import sys,pathlib,json,subprocess,tempfile,fcntl,resource,hashlib,time
P=pathlib.Path(__file__).resolve().parent
exe=pathlib.Path(sys.argv[1]).resolve();lock=pathlib.Path(sys.argv[2]).resolve();phase=sys.argv[3]
assert phase in ('r0','r1')
assert hashlib.sha256(exe.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
p=P/'r0' if phase=='r0' else P
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(128<<20,128<<20))
for c in json.loads((P/'CASES.json').read_text()):
 name=c['name'];raw=(p/(name+'.json')).read_bytes();d=json.loads(raw);key=d['batch']+'/'+d['start']
 with lock.open('ab') as l,tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as e:
  fcntl.flock(l,fcntl.LOCK_EX);t=time.monotonic()
  rc=subprocess.run([str(exe),key,'ordinary','program-stdin',str(len(raw))],input=raw,stdout=f,stderr=e,timeout=5,preexec_fn=cap).returncode
  f.seek(0);h=hashlib.sha256();n=0;last=b''
  for line in f:h.update(line);n+=len(line);last=line
  e.seek(0);err=e.read();print(name,rc,n,h.hexdigest(),round(time.monotonic()-t,6),flush=True)
  if phase=='r0':assert rc==2 and not n and b'analysis as a live primitive operand' in err
  else:
   got=json.loads(last)['projection']['result'];expected=c['expected']
   assert rc==0 and not err and (got==f'planar.{expected}(⟨⟩)' if expected is not None else got in ('truth.0(⟨⟩)','option.0(⟨⟩)'))
