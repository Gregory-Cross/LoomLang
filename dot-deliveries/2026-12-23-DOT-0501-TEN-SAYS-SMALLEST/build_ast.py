import os,re,subprocess,pathlib,sys
root=pathlib.Path('q0501/inputs/reference/lean/E3')
out=pathlib.Path('q0501/oleans');out.mkdir(exist_ok=True)
lean=pathlib.Path('q0327/toolchain/lean-4.34.0-linux/bin/lean').resolve()
env={**os.environ,'LEAN_PATH':str(out.resolve())}
done=set()
def build(m):
 if m in done:return
 if not m.startswith('LoomE3'):return
 rel=pathlib.Path(m.replace('.','/')+'.lean')
 source=root/rel
 for dep in re.findall(r'^import ([\w.]+)',source.read_text(),re.M):build(dep)
 target=out/rel.with_suffix('.olean');target.parent.mkdir(parents=True,exist_ok=True)
 print(m,flush=True)
 subprocess.run([str(lean),'-j1','-s131072','-o',str(target.resolve()),str(source.relative_to(root))],cwd=root,env=env,check=True)
 done.add(m)
build('LoomE3.Decode')
build('LoomE3.Programs.Loop')
for filename in ['Shelf10']:
 p=pathlib.Path('q0501/delivery')/(filename+'.lean')
 subprocess.run([str(lean),'-j1','-s131072','-o',str((out/(filename+'.olean')).resolve()),str(p.resolve())],cwd=p.parent,env=env,check=True)
subprocess.run([str(lean),'-j1','-s131072','--run',str(pathlib.Path('q0501/delivery/Audit.lean').resolve()),str(pathlib.Path('q0501/inputs/examples/10-pell-least-solution/program.json').resolve())],cwd=root,env=env,check=True)
