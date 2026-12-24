"""Starts of part 5 in a compiled program: on_linux2.py odd_image.py NEW_FOLDER   (as guards.py)"""
import os, sys
from pathlib import Path
sys.path.insert(0, os.environ["LOOM_TREE"] + "/compiler/m2/development"); sys.path.insert(0, str(Path(__file__).parent))
import a1_offer, a1_emit, odd
out = Path(sys.argv[1]); out.mkdir(); build, _ = a1_offer.workshop(out); e = ["tuple", []]
two = dict(q=7, e=e, x=["case", "option", 2, 0, "e"], y=["case", "option", 3, 0, "e"])
for name, d in (("count alone, unused", odd.doc(pool=two)), ("count alone, in builtin_pool", odd.doc(pool=two, builtin_pool=["y"])), ("equal, as a control", odd.doc(pool=dict(two, y=["case", "option", 2, 0, "e"])))):
    try: c = a1_offer.child(build(name, d, "production", []), a1_emit.prepare(a1_offer.raw(d), "ordinary")[1]); print("image |", name, "| exit", c[0], c[1].count("\n"), "lines", c[2].strip()[:100], c[1][-120:].strip() if c[0] == 0 else "")
    except BaseException as x: print("image |", name, "| not made:", type(x).__name__, str(x)[:120])
    sys.argv[1] = os.environ["LOOM_EVALUATOR"]; r = odd.go(d); print("evaluator |", name, "| exit", r[0], len(r[1]), "lines", r[2])
