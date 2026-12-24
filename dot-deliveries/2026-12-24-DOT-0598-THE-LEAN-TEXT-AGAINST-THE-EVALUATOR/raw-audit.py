import json,subprocess,sys,os,collections,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from compare import child_limit,native_digest,diff,OBS
r=Path('/tmp/loom-q0598');names=sorted((r/'raw').glob('*.raw'));fs=list(map(str,names))
p=subprocess.run([sys.argv[1],'-j1','-s65536','--run','Raw598.lean',*fs],cwd=r/'reference/lean/E4',env={**os.environ,'LEAN_PATH':str(r/'olean')},capture_output=True,timeout=60,check=True)
m=subprocess.run(['node',str(r/'model-raw.mjs'),*fs],capture_output=True,timeout=60,preexec_fn=child_limit,check=True)
a=list(map(json.loads,p.stdout.splitlines()));b=list(map(json.loads,m.stdout.splitlines()));assert len(a)==len(b)==13
results=collections.Counter()
for i,(f,x,y) in enumerate(zip(names,a,b)):
 d=f.read_bytes();assert y['start_sha256']==hashlib.sha256(d).hexdigest()
 for obs in OBS:
  q=y[obs];res=diff(x[obs],q['projection'],obs)
  status,rc,n,h=native_digest([str(r/'evaluator'),'dot589/raw',obs,'program-stdin',str(len(d))],d)
  native='exact' if not status and h==q['sha256'] and ((rc==0 and q['status']=='complete')or(rc==2 and q['status']=='refused' and n==0)) else 'different'
  results[res]+=1;results['native-'+native]+=1
  if native!='exact' or not res.startswith('agree'):print('difference',i,obs,res,native,hashlib.sha256(d).hexdigest())
print(dict(results))
