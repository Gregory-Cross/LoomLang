"""The caps as checks/proved.py and run.py work them out, against Lean's own evaluation of the `cap` in the theorems.

    python -B same.py TREE [--fault]       TREE: with the patches in, and reference/lean/E4-shelf built. --fault: one of the numbers is changed; it must be noticed"""
import json, random, re, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; tree = Path(sys.argv[1]); shelf = tree/'reference/lean/E4-shelf'
sys.path[:0] = [str(HERE), str(tree/'examples')]
sys.argv = ['panel.py', str(tree), '/dev/null', '']
source = (HERE/'panel.py').read_text(); makers = source[source.index('def pell(d)'):source.index('assert len(sixty)')]
import math; from collections import defaultdict
import proved, run
listed = lambda xs: '['+', '.join(xs)+']'
poly = lambda p: listed(f'({a}, {b}, {listed(map(str, e))})' for a, b, e in p)
def lean(kind, v):
    if kind == 'pell': return f'PellCap.cap {v[0]} {v[1]} {v[2]} {v[3]} {v[4]} '+listed(f'({m}, {q}, {a})' for m, q, a in v[5])
    if kind == 'refutation': m, T = v; return 'RefuteCap.cap '+listed(f'({p}, {q})' for p, q in T[:m])+' '+listed(f'(({r[0]}, {r[1]}), {listed(map(str, r[2:]))})' for r in T[m:])
    h, s, P, W = v; return f'SquaresCap.cap {h} {s} {poly(P)} '+listed(f'({a}, {b}, {poly(p)})' for a, b, p in W)
text, want = 'import Shelf4.Pell.Cap.Whole\nimport Shelf4.Refute.Cap.Whole\nimport Shelf4.Squares.Cap.Whole\nopen LoomE4\nset_option maxRecDepth 100000\n', []
for kind, folder in (('pell', '10-pell-least-solution'), ('refutation', '23-refutation'), ('squares', '25-never-negative')):
    space = dict(R=random.Random(24), math=math, defaultdict=defaultdict, run=run, kind=kind, json=json, tree=tree, name=folder)
    exec(makers, space)
    for d in space['sixty']+[space['some']() for _ in range(60)]:
        v = run.adapt(kind, d)[0]
        if kind == 'pell' and any(len(r) != 3 for r in v[5]): continue
        c = getattr(proved, kind)(v); want.append((kind, c)); text += f'#eval let c := {lean(kind, v)}; (c.W, c.C)\n'
        if hasattr(run, 'cap'): assert run.cap(folder+'/edition-4'*(kind == 'pell'), v) == c, (kind, v)
f = shelf/'.lake/same.lean'; f.write_text(text)
out = subprocess.run(['lake', 'env', 'lean', str(f)], cwd=shelf, capture_output=True, text=True).stdout
got = [tuple(map(int, m)) for m in re.findall(r'\((\d+), (\d+)\)', out)]
if '--fault' in sys.orig_argv: got[7] = got[7][0]+1, got[7][1]
wrong = [i for i, (g, (_, w)) in enumerate(zip(got, want)) if g != w]
print(f'{len(got)} of {len(want)} caps evaluated by Lean, {len(wrong)} differ'+(' (run.py too)' if hasattr(run, 'cap') else '')); sys.exit(bool(wrong) or len(got) != len(want))
