"""Compile once from no preexisting local artefact, in exact import order."""
import os,re,sys,subprocess,pathlib,time
root=pathlib.Path('reference/lean/E3').resolve()
out=root/'olean'
out.mkdir(exist_ok=True)
resume="--extend-new-baseline" in sys.argv
built=set()
if not resume: assert not list(out.rglob('*.olean'))
else:
 for f in out.rglob("*.olean"):
  m=".".join(f.relative_to(out).with_suffix("").parts)
  if m not in ("LoomE3","Main") and not m.startswith("LoomE3.Programs.Shortest."): built.add(m)
 print("Same-card freshly compiled baseline dependencies:",len(built),flush=True)
def run(x):
 t=time.monotonic(); r=subprocess.run(x,cwd=root,env={**os.environ,'LEAN_PATH':str(out),'LEAN_NUM_THREADS':'1'},capture_output=True,text=True,timeout=180)
 print(' '.join(x[1:]),'seconds',round(time.monotonic()-t,2),'exit',r.returncode,flush=True)
 print(r.stdout+r.stderr,flush=True)
 if r.returncode or ("--strict" in sys.argv and "warning:" in r.stdout+r.stderr):raise SystemExit(1)
def build(m):
 if m in built:return
 f=root.joinpath(*m.split('.')).with_suffix('.lean')
 for x in re.findall(r'^import (LoomE3\S*)',f.read_text(),re.M):build(x)
 o=out.joinpath(*m.split('.')).with_suffix('.olean');o.parent.mkdir(parents=True,exist_ok=True)
 run(['lean','-j1','-s131072','-o',str(o.relative_to(root)),str(f.relative_to(root))]);built.add(m)
build('LoomE3')
build('Main')
run(['lean','-j1','-s131072','checks/Audit.lean'])
if pathlib.Path('reference/lean/E3/checks/ShelfFull.lean').is_file():run(['lean','-j1','-s131072','checks/ShelfFull.lean'])
print('MODULES',len(built))
