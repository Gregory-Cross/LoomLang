from pathlib import Path
import re,hashlib,subprocess,os,sys
p=Path(sys.argv[1]).resolve()
r=Path(sys.argv[2]).resolve()
lean=sys.argv[3];lock=sys.argv[4]
roots=[p/'lean',p/'patch/reference/lean/E3-shelf',p/'patch/reference/lean/E4-shelf',r/'reference/lean/E3-shelf',r/'reference/lean/E3',r/'reference/lean/E4']
o=p/'olean'; seen=set()
env=dict(os.environ,LEAN_PATH=':'.join(map(str,[o,*roots])),LEAN_NUM_THREADS='1')
def H(x):return hashlib.sha256(x.read_bytes()).hexdigest()
def build(n):
 if n in seen:return
 rel=n.replace('.','/')+'.lean'
 root=next((q for q in roots if (q/rel).is_file()),None)
 if root is None:
  if n in ('Lean','Init','Std') or n.startswith(('Lean.','Init.','Std.')):return
  raise ValueError(n)
 src=root/rel
 for dep in re.findall(r'(?m)^import ([A-Za-z0-9_.]+)',src.read_text()):build(dep)
 f=o/(n.replace('.','/')+'.olean');f.parent.mkdir(parents=True,exist_ok=True)
 if not f.exists():
  print('BUILD',n,H(src),flush=True)
  subprocess.run(['flock','-w','600',lock,'bash','-c','ulimit -v 8388608; ulimit -t 180; exec timeout 240s "$@"','_',lean,'-j1','-s65536','-o',str(f),str(src)],cwd=root,env=env,check=True)
  print('PASS',n,H(f),flush=True)
 seen.add(n)
for n in sys.argv[5:]:build(n)
