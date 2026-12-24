"""Borrow exact bound E3-shelf proof text into an ephemeral E4 build tree.
Hashes bind originals. No edits to E3 source or production checkers."""
import hashlib,json,os,pathlib,re,subprocess,sys
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
w,lean,lock,manifest=map(pathlib.Path,sys.argv[1:5])
root=w/'tree/reference/lean'; old=root/'E3-shelf'; e4=root/'E4'; sh=root/'E4-shelf'
expected=json.loads(manifest.read_text())
def verify():
 for name,sha in expected.items():
  p=old/name
  if not p.is_file() or H(p)!=sha: raise ValueError('changed original: '+name)
verify()
if sys.argv[5:]==['--check']: print('originals match',len(expected));sys.exit()
ole=w/'olean';ole.mkdir(exist_ok=True); car=sh/'Carried';car.mkdir(exist_ok=True)
env=dict(os.environ,LEAN_PATH=':'.join(map(str,[ole,e4,sh,root/'E3',old])),LEAN_NUM_THREADS='1')
seen=set()
def source(name):
 rel=name.replace('.','/')+'.lean'
 for r in [e4,sh,root/'E3',old]:
  p=r/rel
  if p.is_file():return p,r
 if not name.startswith('Carried.'):return None,None
 orig=rel.replace('Carried/','Shelf/',1);p=old/orig
 if orig not in expected or H(p)!=expected[orig]:raise ValueError('unbound original: '+orig)
 s=p.read_text().replace('LoomE3','LoomE4')
 s=re.sub(r'(?m)^import Shelf\.', 'import Carried.', s)
 s=s.replace('import Carried.Meaning','import Shelf4.Meaning').replace('import Carried.Reading','import Shelf4.Reading')
 out=sh/rel;out.parent.mkdir(parents=True,exist_ok=True);out.write_text(s)
 print('BORROW',name,expected[orig],H(out),flush=True)
 return out,sh
def build(name):
 if name in seen:return
 p,r=source(name)
 if p is None:
  if name in ('Lean','Init','Std') or name.startswith(('Lean.','Init.','Std.')):return
  raise ValueError('missing module '+name)
 for dep in re.findall(r'(?m)^import ([A-Za-z0-9_.]+)',p.read_text()):build(dep)
 out=ole/(name.replace('.','/')+'.olean');out.parent.mkdir(parents=True,exist_ok=True)
 if not out.exists():
  print('BUILD',name,H(p),flush=True)
  subprocess.run(['flock','-w','600',str(lock),'bash','-c','ulimit -v 8388608; exec timeout 300 "$@"','_',str(lean),'-j1','-s65536','-o',str(out),str(p)],cwd=r,env=env,check=True)
  print('PASS',name,H(out),flush=True)
 seen.add(name)
for name in sys.argv[5:]:build(name)
