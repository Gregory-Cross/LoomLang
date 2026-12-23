import pathlib,re,subprocess,os,sys,shutil
root=pathlib.Path('q0504/scratch/reference/lean/E3').resolve()
out=root/'.lake/build/lib/lean';out.mkdir(parents=True,exist_ok=True)
lean=pathlib.Path('q0327/toolchain/lean-4.34.0-linux/bin/lean').resolve()
env={**os.environ,'LEAN_PATH':str(out),'LEAN_NUM_THREADS':'1'}
done=set()
def build(m):
 if m in done:return
 if not m.startswith('LoomE3'):return
 rel=pathlib.Path(m.replace('.','/')+'.lean');src=root/rel
 for dep in re.findall(r'^import ([\w.]+)',src.read_text(),re.M):build(dep)
 target=out/rel.with_suffix('.olean');target.parent.mkdir(parents=True,exist_ok=True)
 print('compile',m,flush=True)
 if shutil.disk_usage(out).free<35*1024*1024:raise RuntimeError('disk guard')
 r=subprocess.run([str(lean),'-j1','-s131072','-o',str(target),str(rel)],cwd=root,env=env)
 if r.returncode:raise SystemExit(r.returncode)
 done.add(m)
build('LoomE3')
print('audit original script',flush=True)
r=subprocess.run([str(lean),'-j1','-s131072','checks/Audit.lean'],cwd=root,env=env)
print('audit exit',r.returncode,flush=True)
mods=sorted(str(f.relative_to(root).with_suffix('')).replace('/','.') for f in (root/'LoomE3').rglob('*.lean'))
r=subprocess.run([str(lean.parent/'leanchecker'),*mods],cwd=root,env=env)
print('kernel replay exit',r.returncode,flush=True)
# This wrapper uses the exact source Main through Lean interpreter, not linked e3run.
bin=root/'.lake/build/bin';bin.mkdir(parents=True,exist_ok=True)
wrap=bin/'e3run-model'
wrap.write_text('#!/bin/sh\nexport LEAN_PATH='+str(out)+'\nexec '+str(lean)+' -j1 -s131072 --run '+str(root/'Main.lean')+' "$@"\n')
wrap.chmod(0o755)
