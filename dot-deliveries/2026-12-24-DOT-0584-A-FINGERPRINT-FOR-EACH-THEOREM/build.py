import os, pathlib, re, subprocess, sys
root=pathlib.Path(sys.argv[1]).resolve()
out=pathlib.Path(sys.argv[2]).resolve();out.mkdir(parents=True,exist_ok=True)
lean=pathlib.Path(sys.argv[3]).resolve()
src={'.'.join(p.relative_to(d).with_suffix('').parts):p for d in [root/'E3',root/'E3-shelf'] for p in d.rglob('*.lean') if 'checks' not in p.relative_to(d).parts}
deps={n:[x for x in re.findall(r'^import ([\w.]+)',p.read_text(),re.M) if x in src] for n,p in src.items()}
todo=set(src)
env={**os.environ,'LEAN_PATH':str(out),'LEAN_NUM_THREADS':'1'}
while todo:
 ready=sorted((n for n in todo if not set(deps[n])&todo),reverse='reverse' in sys.argv)
 if not ready: raise Exception(todo)
 for n in ready:
  p=out/pathlib.Path(*n.split('.')).with_suffix('.olean');p.parent.mkdir(parents=True,exist_ok=True)
  # module name is source-directory relative
  d=root/('E3-shelf' if n.startswith('Shelf') else 'E3')
  r=subprocess.run(['flock','-w','180',str(pathlib.Path('loom-workshop-r5/build.lock').resolve()),'bash','-c','ulimit -v 8388608; exec timeout 180 "$@"','_',str(lean),'-j1','-s65536','--root='+str(d),'-o',str(p),str(src[n])],env=env)
  print(n,r.returncode,flush=True)
  if r.returncode:sys.exit(r.returncode)
  todo.remove(n)
