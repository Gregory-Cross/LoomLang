from pathlib import Path
import re,hashlib,subprocess,os,sys
p=Path(__file__).resolve().parent
r=Path(sys.argv[1]).resolve()
lean=sys.argv[2]; lock=sys.argv[3]
roots=[p/'lean',r/'reference/lean/E4',r/'reference/lean/E3']
out=p/'olean'; seen=set()
env=dict(os.environ,LEAN_PATH=':'.join(map(str,[out,*roots])),LEAN_NUM_THREADS='1')
def H(x):return hashlib.sha256(x.read_bytes()).hexdigest()
def build(n):
 if n in seen:return
 rel=n.replace('.','/')+'.lean'
 root=next((r for r in roots if (r/rel).is_file()),None)
 if root is None:
  if n in ('Lean','Init','Std') or n.startswith(('Lean.','Init.','Std.')):return
  raise ValueError(n)
 src=root/rel
 for dep in re.findall(r'(?m)^import ([A-Za-z0-9_.]+)',src.read_text()):build(dep)
 f=out/(n.replace('.','/')+'.olean')
 f.parent.mkdir(parents=True,exist_ok=True)
 if not f.exists():
  print('BUILD',n,H(src),flush=True)
  subprocess.run(['flock','-w','600',lock,'bash','-c','ulimit -v 8388608; ulimit -t 180; exec timeout 240s "$@"','_',lean,'-j1','-s65536','-o',str(f),str(src)],cwd=root,env=env,check=True)
  print('PASS',n,H(f),flush=True)
 seen.add(n)
for n in sys.argv[4:]:build(n)
