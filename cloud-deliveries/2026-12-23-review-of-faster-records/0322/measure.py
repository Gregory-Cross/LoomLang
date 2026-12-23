"""python3 -B measure.py SCRATCH old|new panel|edges [COMPILER...] : frames of every design with every compiler. SCRATCH holds old/ and new/, each a `git archive` of `compiler`.
One line of JSON per design and compiler in SCRATCH/frames-<version>-<part>.jsonl. Edges: the largest size that passes `frame < 4000` and the first refused one."""
import json, shutil, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; S = Path(sys.argv[1]); V, PART = sys.argv[2:4]; sys.dont_write_bytecode = True
sys.path[:0] = [str(S / V / "compiler/m2/machine"), str(S / V / "compiler/m2"), str(HERE)]
import a1_bundle, frames, panel
INC = HERE.parent / "shared/include"; out = open(S / ("frames-%s-%s%s.jsonl" % (V, PART, "-some" if sys.argv[4:] else "")), "w"); kept = {}
def emitted(fam, a):
    if (fam, a) not in kept:
        raw = panel.raw(getattr(panel, fam)(*a)); u, m = a1_bundle.bundle(raw, "production", None, 0); d = S / "c" / V / PART / ("%s-%s" % (fam, "-".join(map(str, a))))
        shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True); [(d / n).write_bytes(b) for n, b in u.items()]
        kept[fam, a] = raw, d, {k: b["cells"] for k, b in m["bounds"].items()}, a1_bundle.generated(raw)
    return kept[fam, a]
def longest(frame, graph):
    """B by an own recurrence, top down over the frames that are left"""
    best = {f: 0 for f in graph}
    for _ in range(64): best = {f: frame[f] + max((best[g] for g in graph[f]), default=0) for f in graph}
    return best["root"]
def one(fam, a, config):
    raw, d, cells, graph = emitted(fam, a); su, own, bad = frames.compile(d, config, INC); assert not bad, (V, fam, a, config, bad)
    top = {}; code = {}
    for n, v in su.items(): k = n.split(".")[0]; top[k] = max(top.get(k, 0), v); code[k] = max(code.get(k, 0), own[n][1])
    assert set(top) == set(graph), (set(top) ^ set(graph), config)
    refused = [f for f in top if top[f] >= 4000]; B = None
    if not refused:
        B = a1_bundle.stack_walk(top, graph)[0]; assert B == longest(top, graph)
        if len(raw) < 60000: assert a1_bundle.finish(raw, "production", None, top, 0)[1]["B"] == B
    else:
        try: a1_bundle.finish(raw, "production", None, top, 0); raise SystemExit("not refused")
        except ValueError as e: assert "reaches stack probe boundary" in str(e)
    notes = sorted({x for v in own.values() for x in v[2]})
    r = dict(v=V, fam=fam, a=a, config=config, cells=cells, su=top, code=code, B=B, codeB=longest(code, graph), notes=notes, refused=bool(refused)); out.write(json.dumps(r) + "\n"); out.flush(); return r
A = sys.argv[4:] or list(frames.CONFIGS); FEW = ["gcc-13 plain", "gcc-14 plain", "clang-18", "mingw gcc-13"]
t = time.time()
if PART == "panel":
    for fam, a in (("flat", (2,)), ("flat", (52,)), ("flat", (53,)), ("calls", (2,)), ("calls", (27,)), ("calls", (28,)), ("calls", (40, 0, 1)), ("calls", (12, 0, 9)), ("subject", (52,)), ("subject", (53,)),
                   ("subject", (79,)), ("subject", (80,)), ("unequal", (140,)), ("unequal", (157,)), ("unequal", (158,)), ("chain", (3,)), ("chain", (63,)), ("chain", (66, 0, 9)), ("loop", (2,)), ("loop", (8,))):
        for c in A: one(fam, a, c)
    for fam in ("flat", "calls"):
        for c in [] if sys.argv[4:] else FEW + (["gcc-13 -O2 plain", "gcc-13 as shipped"] if V == "new" else []): one(fam, (1000,), c)
else:
    for c in A:
        for fam, guess, cap in (("flat", 52, 300), ("calls", 27, 300), ("subject", 79 if V == "new" else 52, 300), ("unequal", 157 if V == "new" else 141, 300)):
            if V == "new" and fam == "flat": continue
            ok = lambda n: not one(fam, (n,), c)["refused"]
            lo = hi = None; n = guess; step = 1
            while lo is None or hi is None or hi - lo > 1:
                if n >= cap: hi = None; break
                if ok(n): lo = n
                else: hi = n
                if hi is None: n = min(cap, lo + step); step *= 2
                elif lo is None: n = max(1, hi - step); step *= 2
                else: n = (lo + hi) // 2
            out.write(json.dumps(dict(edge=fam, v=V, config=c, largest=lo, refused=hi)) + "\n"); out.flush()
print(V, PART, round(time.time() - t), "s")
