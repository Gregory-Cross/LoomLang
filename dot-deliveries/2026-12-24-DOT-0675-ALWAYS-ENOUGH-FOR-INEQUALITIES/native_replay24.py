"""Replay y-2 examples on the bound base's Linux reference build.

The y-2 context includes other draft shelf changes not on our base; stage only
its named inequalities branch unchanged into the base's adapt() function.
Use that function and the unmodified base make_start/acquire/observe.
"""
import argparse,hashlib,json,runpy,sys
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('input_dir',type=Path)
p.add_argument('program',type=Path)
p.add_argument('evaluator',type=Path)
p.add_argument('offers',nargs='+',type=Path)
a=p.parse_args()
sha=lambda b:hashlib.sha256(b).hexdigest()
q=a.input_dir/'cloud-deliveries/2026-12-24-three-for-math/patches/y-2-inequalities.patch'
patch=q.read_text()
start=patch.index("+    if kind == 'inequalities':")
end=patch.index("\n     raise ValueError('unknown example kind')",start)
lines=patch[start:end].splitlines()
assert all(l.startswith('+') for l in lines)
hunk='\n'.join(l[1:] for l in lines)+'\n'
launcher=a.input_dir/'examples/run.py'
base=launcher.read_text()
anchor="    raise ValueError('unknown example kind')"
assert base.count(anchor)==1
path=Path('replay-24-shelf-run.py')
with path.open('x') as f:
    f.write("from fractions import Fraction\nfrom math import lcm\n"+base.replace(anchor,hunk+anchor,1))
r=runpy.run_path(str(path))
print(json.dumps(dict(base_run_py=sha(launcher.read_bytes()),adapter_hunk=sha(hunk.encode()),
                      replay_run_py=sha(path.read_bytes()),program=sha(a.program.read_bytes()),
                      evaluator=sha(a.evaluator.read_bytes()))),flush=True)
T=json.loads(a.program.read_bytes())
for offer in a.offers:
    raw=offer.read_bytes()
    doc,b,claim=r['make_start'](T,'inequalities',json.loads(raw),'a4-pair')
    out,err,rc,caps,secs=r['acquire'](a.evaluator,sha(a.evaluator.read_bytes()),Path('own-shelf.lock'),doc,b)
    summary=dict(offer=offer.name,offer_sha256=sha(raw),start_sha256=sha(b),grant=doc['grant'],claim=claim,exit=rc,caps=caps,seconds=secs,
                 stdout_sha256=sha(out),stdout_bytes=len(out),stderr_sha256=sha(err),stderr_bytes=len(err))
    if rc or caps or err:
        print(json.dumps(summary|dict(status='NOT COMPLETED',diagnostic=err.decode(errors='replace')[:300]),sort_keys=True))
        sys.exit(1)
    ending,paid,events=r['observe'](out,doc)
    print(json.dumps(summary|dict(ending=ending,paid=paid,events=events,meaning=r['meaning'](ending,claim)),sort_keys=True),flush=True)
