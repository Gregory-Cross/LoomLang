from pathlib import Path
import subprocess,sys,os,re,time
q=Path('q0585'); src=q/'stage/reference/lean'; out=q/'fresh/olean';out.mkdir(exist_ok=True,parents=True)
lean=Path('q0327/toolchain/lean-4.34.0-linux/bin/lean').resolve()
roots=[src/x for x in ['E3','E3-shelf','E4','E4-shelf']]
lock=Path('loom-workshop-r5/build.lock').resolve()
done=set();order=[]
def run(f,m=None):
 cmd=[str(lean),'-j1','-s65536',str(f.resolve())]
 if m:
  obj=out/(m.replace('.','/')+'.olean');obj.parent.mkdir(exist_ok=True,parents=True);cmd+=['-o',str(obj.resolve())]
 start=time.monotonic()
 env={**os.environ,'LEAN_PATH':str(out.resolve()),'PATH':str(lean.parent)+os.pathsep+os.environ['PATH']}
 p=subprocess.run(['flock','-w180',str(lock),'bash','-c','ulimit -v 8388608; timeout 120s "$@"','_',*cmd],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=env,text=True)
 print(m or f.name, 'exit',p.returncode, 'seconds',round(time.monotonic()-start,3),flush=True)
 print(p.stdout,flush=True)
 if p.returncode:raise SystemExit(p.returncode)
def find(m):
 files=[p/(m.replace('.','/')+'.lean') for p in roots]
 matches=[f for f in files if f.exists()]
 if len(matches)>1:raise ValueError(m,matches)
 if not matches:
  if m.split('.')[0] in ['Init','Lean','Std']:return None
  raise ValueError('missing module '+m)
 return matches[0]
def visit(m):
 if m in done:return
 f=find(m)
 if f is None:return
 for line in f.read_text().splitlines():
  if line.startswith('import '):
   for n in line.split()[1:]:visit(n)
 if not (out/(m.replace('.','/')+'.olean')).exists():run(f,m)
 done.add(m);order.append(m)
start=time.monotonic();visit('Shelf4')
for f in ['Statements.lean','Audit.lean']:run(src/'E4-shelf/checks'/f)
(q/'work/module-order.json').write_text(__import__('json').dumps(order,indent=2)+'\n')
print('build elapsed',round(time.monotonic()-start,3),'modules',len(order),'olean bytes',sum(f.stat().st_size for f in out.rglob('*.olean')))
