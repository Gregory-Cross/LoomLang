"""Independent sample x+1 (not a hidden task) for evaluator-diagnostic second-attempt control."""
from pathlib import Path
import sys,json,hashlib,subprocess,resource,fcntl
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent));import notation as N
exe=Path(sys.argv[2]).resolve();lock=Path(sys.argv[3]).resolve();assert hashlib.sha256(exe.read_bytes()).hexdigest()==N.EV_SHA
g,mp,data=N.parse(Path(sys.argv[1]).read_text())
d=N.start(g,data,2,100,10);raw=N.canonical(d)
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(64*2**20,64*2**20))
with lock.open('ab') as l:
 fcntl.flock(l,fcntl.LOCK_EX)
 a=subprocess.run([str(exe),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(raw))],input=raw,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=4.8,preexec_fn=cap)
print(json.dumps(dict(rc=a.returncode,stderr=a.stderr.decode(),bytes=len(a.stdout),stdout_sha256=hashlib.sha256(a.stdout).hexdigest(),projections=[r['projection'] for r in map(json.loads,a.stdout.splitlines()) if r['kind']=='public-projection'],input_sha256=hashlib.sha256(raw).hexdigest()),ensure_ascii=False))
