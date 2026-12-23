"""run.py TREE CASES.jsonl RESULT.jsonl PART PARTS LEVEL: what the tree's own writer does with each document.

LEVEL prepare: prepare with both observers, and mixed. LEVEL all: also emit and what a1_bundle does without a compiler."""
import hashlib, json, sys, traceback
from pathlib import Path
tree, cases, out, part, parts, level = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
sys.path.insert(0, str(tree / "compiler/m2/machine"))
import a1_emit, a1_bundle
assert Path(a1_emit.__file__).is_relative_to(tree)
def pure(x):
    if isinstance(x, bytes): return "B" + hashlib.sha256(x).hexdigest()
    if isinstance(x, dict): return ["D"] + [[pure(k), pure(v)] for k, v in x.items()] # in written order
    if isinstance(x, (list, tuple)): return [type(x).__name__] + [pure(y) for y in x]
    return repr(x)
def once(f, *a):
    try: r = f(*a)
    except Exception as e:
        last = [t for t in traceback.extract_tb(e.__traceback__) if Path(t.filename).is_relative_to(tree)][-1]
        return dict(kind=type(e).__name__, text=str(e), at="%s:%s" % (Path(last.filename).name, last.name), line=last.line)
    return dict(kind="accepted", digest=hashlib.sha256(json.dumps(pure(r)).encode()).hexdigest())
def frames(raw, mode):
    called = a1_bundle.generated(raw)
    return a1_bundle.finish(raw, mode, None, {f: 200 for f in called}, 200 if mode == "development" else 0)
with open(cases, encoding="utf-8") as f, open(out, "w") as g:
    for i, line in enumerate(f):
        if i % parts != part: continue
        c = json.loads(line); raw = c["doc"].encode("utf-8", "surrogatepass")
        r = {"prepare " + o: once(a1_emit.prepare, raw, o) for o in ("ordinary", "linked-exact")}
        r["prepare mixed"] = once(a1_emit.prepare, raw, "ordinary", True)
        if level == "all":
            for m in ("production", "development"):
                kept = []
                r["emit " + m] = once(lambda: (a1_emit.emit(raw, m, None, kept.append), kept))
                r["bundle " + m] = once(a1_bundle.bundle, raw, m, None, int(m == "development"))
                r["finish " + m] = once(frames, raw, m)
            for n in ("generated", "jumping", "call_sites"): r[n] = once(getattr(a1_bundle, n), raw)
        g.write(json.dumps(dict(id=c["id"], r=r)) + "\n")
