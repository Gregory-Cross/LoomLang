import os,sys,pathlib,re,hashlib,subprocess
w,lean,lock=map(pathlib.Path,sys.argv[1:4]); roots=[w/'code',w/'extension',*[w/'source/reference/lean'/x for x in ['E4-shelf','E4','E3-shelf','E3']]];out=w/'olean';seen=set()
env=dict(os.environ,LEAN_PATH=':'.join(map(str,[out,*roots])),LEAN_NUM_THREADS='1')
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def build(n):
 if n in seen:return
 rel=n.replace('.','/')+'.lean';r=next((r for r in roots if (r/rel).is_file()),None)
 if r is None:
  if n in ('Lean','Init','Std') or n.startswith(('Lean.','Init.','Std.')):return
  raise ValueError(n)
 p=r/rel;f=out/(n.replace('.','/')+'.olean');f.parent.mkdir(parents=True,exist_ok=True)
 for dep in re.findall(r'(?m)^import ([A-Za-z0-9_.]+)',p.read_text()):build(dep)
 if f.exists():
  print('CACHED',n,H(p),H(f),flush=True)
 else:
  print('BUILD',n,H(p),flush=True)
  subprocess.run(['flock','-w','180',str(lock),'bash','-c','ulimit -v 8388608;exec timeout 150 "$@"','_',str(lean),'-j1','-s65536','-o',str(f),str(p)],cwd=r,env=env,check=True)
  print('PASS',n,H(f),flush=True)
 seen.add(n)
for n in sys.argv[4:]:build(n)
