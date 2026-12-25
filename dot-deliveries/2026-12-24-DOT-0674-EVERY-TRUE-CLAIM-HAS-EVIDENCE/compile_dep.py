import pathlib,sys,re,subprocess,os
W=pathlib.Path(sys.argv[1]);CACHE=pathlib.Path(sys.argv[2]);lean=sys.argv[3];lock=sys.argv[4];targets=sys.argv[5:];O=W/'olean';O.mkdir(exist_ok=True);known={};vis=set();todo=[]
def src(mod):
 rel=pathlib.Path(*mod.split('.')).with_suffix('.lean')
 for root in ['E3','E3-shelf']:
  p=W/root/rel
  if p.exists():return p
 p=W/rel
 return p if p.exists()else None

def visit(mod):
 if mod in vis:return
 vis.add(mod);f=src(mod)
 if f is None:return
 for l in f.read_text().splitlines():
  if l.startswith('import '):
   for m in l.split()[1:]:visit(m)
 rel=pathlib.Path(*mod.split('.')).with_suffix('.olean');cache=CACHE/'olean'/rel
 old=CACHE/f.relative_to(W)
 if cache.exists() and old.exists() and old.read_bytes()==f.read_bytes():
  dest=O/rel;dest.parent.mkdir(parents=True,exist_ok=True)
  if not dest.exists():dest.symlink_to(cache)
  print('reuse',mod,flush=True);return
 if (O/rel).exists():return
 todo.append((mod,f,O/rel))
for m in targets:visit(m)
print('new modules',len(todo),flush=True)
env={**os.environ,'LEAN_PATH':str(O)+':'+str(CACHE/'olean')+':'+str(W),'LEAN_NUM_THREADS':'1'}
for mod,f,o in todo:
 o.parent.mkdir(parents=True,exist_ok=True);print('compile',mod,flush=True)
 r=subprocess.run(['flock','-w180',lock,'bash','-c','ulimit -v 8388608; exec timeout 150 "$@"','_',lean,'-j1','-s65536','-o',str(o),str(f)],cwd=str(W),env=env)
 if r.returncode:sys.exit(r.returncode)
