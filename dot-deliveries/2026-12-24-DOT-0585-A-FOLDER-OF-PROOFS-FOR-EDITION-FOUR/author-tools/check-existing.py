"""Author-side checks on newly compiled empty-directory closure, not a claim of a second fresh invocation."""
from pathlib import Path
import sys,os,time
q=Path('q0585');root=q/'stage/reference/lean/E4-shelf'
sys.path.insert(0,str(root/'checks'))
import check
from faults import faults
check.pins()
for f in [root/'Shelf4.lean',*root.glob('Shelf4/**/*.lean')]:
 assert not check.bad_proof(f.read_text()),f
# Direct closure build from empty object directory already performed; do not use older-card cache.
b=object.__new__(check.Build)
b.lean=Path('q0327/toolchain/lean-4.34.0-linux/bin/lean').resolve()
b.work=(q/'fresh').resolve();b.obj=b.work/'olean';b.lock=Path('loom-workshop-r5/build.lock').resolve()
b.env={**os.environ,'LEAN_PATH':str(b.obj),'PATH':str(b.lean.parent)+os.pathsep+os.environ['PATH'],'LEAN_NUM_THREADS':'1'}
b.done=set();b.order=[]
for f in b.obj.rglob('*.olean'):
 m='.'.join(f.relative_to(b.obj).with_suffix('').parts);b.done.add(m);b.order.append(m)
# Use exact final checker audit, program equality and kernel recheck. Record existing fresh object reuse explicitly.
print("reuse only objects of this fresh build:",len(b.done),flush=True)
failed=False
try:b.check()
except Exception as e:
 print("check failed",repr(e),flush=True);failed=True
faults(b)
if failed:sys.exit(1)
