"""Mechanical proof re-elaboration; only use the staged exact source tree.
Build each module from source in dependency order with an empty olean dir.
No Git writes, no imported prior compiled object."""
import os,sys,pathlib,re,subprocess,hashlib
w,lean,lock=map(pathlib.Path,sys.argv[1:4]);target=sys.argv[4:];root=w/'tree/reference/lean'
e4=root/'E4';sh=root/'E4-shelf'; old=root/'E3-shelf'
car=sh/'Carried';car.mkdir(exist_ok=True)
def translate(name):
 p=old/(name.replace('.','/')+'.lean')
 assert p.exists(),name
 dst=sh/(name.replace('Shelf.','Carried.',1).replace('.','/')+'.lean')
 dst.parent.mkdir(parents=True,exist_ok=True)
 s=p.read_text().replace('LoomE3','LoomE4')
 # Old shelf module names are local copies of exact old proof text, imported E4 core.
 s=re.sub(r'(?m)^import Shelf\.', 'import Carried.', s)
 # Existing bound E4 text for the generic logical-value layer used by changed programs.
 s=s.replace('import Carried.Meaning','import Shelf4.Meaning').replace('import Carried.Reading','import Shelf4.Reading').replace('import Carried.Loops','import Shelf4.Loops')
 dst.write_text(s)
 print('TRANSLATE',name,hashlib.sha256(p.read_bytes()).hexdigest(),hashlib.sha256(dst.read_bytes()).hexdigest(),flush=True)
 return dst
ole=w/'olean';ole.mkdir(exist_ok=True)
env=dict(os.environ,LEAN_PATH=':'.join(map(str,[ole,e4,sh,root/'E3',old])),LEAN_NUM_THREADS='1')
seen=set()
def build(name):
 if name in seen:return
 p=next((r/(name.replace('.','/')+'.lean') for r in [e4,sh,root/'E3',old] if (r/(name.replace('.','/')+'.lean')).exists()),None)
 if p is None and name.startswith('Carried.'):p=translate(name.replace('Carried.','Shelf.',1))
 if p is None:
  # core Lean built-ins
  if name=='Lean' or name=='Init' or name.startswith(('Lean.','Init.','Std.')):return
  raise ValueError(name)
 for dep in re.findall(r'(?m)^import ([A-Za-z0-9_.]+)',p.read_text()):build(dep)
 out=ole/(name.replace('.','/')+'.olean');out.parent.mkdir(parents=True,exist_ok=True)
 if out.exists():
  print('LOCAL-ALREADY-BUILT',name,flush=True);seen.add(name);return
 print('BUILD',name,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)
 # fresh local olean directory, exact Lean version and bound source; lock released per child
 subprocess.run(['flock','-w','180',str(lock),'bash','-c','ulimit -v 8388608; exec timeout 150 "$@"','_',str(lean),'-j1','-s65536','-o',str(out),str(p)],cwd=next(r for r in [e4,sh,root/'E3',old] if p.is_relative_to(r)),env=env,check=True)
 seen.add(name)
for n in target:build(n)
