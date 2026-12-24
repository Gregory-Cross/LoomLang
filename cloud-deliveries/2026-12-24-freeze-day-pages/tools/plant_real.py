"""a4_real.py, taken from the tree, with one fault planted in the runtime's own files at a time. usage: plant_real.py TREE WORK SECOND.json"""
import json, pathlib, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
T, W, F = map(pathlib.Path, sys.argv[1:]); W.mkdir()
A = {"none": ["a1_runtime.c", "", ""], "theirs: wide": ["a4_nat.c","high+=low<v;","high=(high+(low<v))&15;"], "theirs: sites": ["a1_runtime.c","r->called=e->i;","r->called=(uint8_t)e->i;"],
 "theirs: parameters": ["a1_runtime.c","bool a1_receive(run *r,activation *f,size_t j,const cell *pass) {\n    cell *dest=f->cells+j;","bool a1_receive(run *r,activation *f,size_t j,const cell *pass) {\n    cell *dest=f->cells+(j&7);"],
 "theirs: activations": ["a1_runtime.c","++r->activation;","r->activation=(uint8_t)(r->activation+1);"], "a block kept": ["live.c","void live_freed(void) { inc(&c.freed); }","void live_freed(void) { if (c.freed<c.allocated-1) inc(&c.freed); if (c.freed==9) c.freed=8; }"]}
for k, v in json.loads(F.read_text()).items():
    if k in ("limbs","arity","ticket","jump","commits"): A["mine: "+k] = [{"m1_admission.c":"a4_nat.c","m1_runtime.c":"a1_runtime.c"}[v[0]], *v[1:]]
def one(x):
    i, (name, (file, old, new)) = x; t = W/str(i); shutil.copytree(T/"compiler/m2", t/"compiler/m2", ignore=shutil.ignore_patterns("frozen", "*.xz", "__pycache__")); p = t/"compiler/m2/runtime"/file; s = p.read_text()
    assert old in s, name; p.write_text(s.replace(old, new) if old else s)
    r = subprocess.run([sys.executable, "-B", str(t/"compiler/m2/development/a4_real.py"), str(t/"out")], capture_output=True, text=True); shutil.rmtree(t)
    return f"{name:22} exit {r.returncode} {(r.stdout.splitlines() or [r.stderr[-300:]])[-1]} | " + ", ".join(sorted({l.split()[1] for l in r.stdout.splitlines() if l.startswith('FAILED ') and 'runs' not in l}))
with ThreadPoolExecutor(3) as q: print("\n".join(q.map(one, enumerate(A.items()))))
