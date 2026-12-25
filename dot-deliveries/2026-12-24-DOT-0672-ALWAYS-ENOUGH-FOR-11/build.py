"""Build exact source dependencies into a new olean directory, single shared slot per module."""
import pathlib,sys,os,re,hashlib,subprocess
w,lean,lock=map(pathlib.Path,sys.argv[1:4]);dirs=[w/'code',w/'E3',w/'E3-shelf'];out=w/'olean'
env=dict(os.environ,LEAN_PATH=':'.join(map(str,[out,*dirs])),LEAN_NUM_THREADS='1')
done=set()
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def build(name):
 if name in done:return
 rel=name.replace('.','/')+'.lean'
 r=next((r for r in dirs if (r/rel).is_file()),None)
 if r is None:
  if name in ('Lean','Init','Std') or name.startswith(('Lean.','Init.','Std.')):return
  raise ValueError(name)
 p=r/rel
 for n in re.findall(r'(?m)^import ([A-Za-z0-9_.]+)',p.read_text()):build(n)
 f=out/(name.replace('.','/')+'.olean');f.parent.mkdir(parents=True,exist_ok=True)
 if not f.exists():
  print('BUILD',name,H(p),flush=True)
  subprocess.run(['flock','-w','600',str(lock),'bash','-c','ulimit -v 8388608;exec timeout 300 "$@"','_',str(lean),'-j1','-s65536','-o',str(f),str(p)],cwd=r,env=env,check=True)
  print('PASS',name,H(f),flush=True)
 done.add(name)
for n in sys.argv[4:]:build(n)
