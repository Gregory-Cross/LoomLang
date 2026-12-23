"""The bound that no document of the set reaches: 100,000 different labels among the reserved roots (contract 36). Too long for the set (over 1 MB),
so it is asked once.  python3 -B big_bound.py EVALUATOR [REPOSITORY]"""
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "set")); import run
def document(labels):
    """A tuple of labels-1 different naturals and itself: `labels` labels below the reserved root."""
    pool = {"n": 1, "t": ["tuple", ["k%d" % i for i in range(labels - 1)]], **{"k%d" % i: i + 2 for i in range(labels - 1)}}
    return json.dumps(dict(batch="freeze", start="big", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"), export="b", program="P", schedule="no-external-interruption", scope="serial-root"),
        pool=pool, admissions=dict(h="n"), offered=["h"], grant=dict(W=2, C=0), declarations=[], program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], sites=dict(x=["local", "d.p"]), root="x"))), selection=["d", "entry", 1], builtin_pool=["t"]), separators=(",", ":")).encode()
for n in (100000, 100001):
    raw = document(n)
    for o in run.OBSERVERS: a = run.ask_evaluator(sys.argv[1], raw, o); print("evaluator", n, "labels,", len(raw), "bytes,", o, "->", run.ending(*a), a[2])
    if len(sys.argv) > 2:
        if n == 100000: folder = tempfile.TemporaryDirectory(); c = run.Compiled(sys.argv[2], folder.name)
        a = c.answers("big%d" % n, raw)
        for o in run.OBSERVERS: print("compiled ", n, o, "->", a if isinstance(a, str) else (run.ending(*a[o]), a[o][2][:200]))
