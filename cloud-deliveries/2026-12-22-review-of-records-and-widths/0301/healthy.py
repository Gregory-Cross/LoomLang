"""Healthy runs with and without the check: streams, exits, stderr and live lines must be equal, and equal to the evaluator's.

usage: python3 -B healthy.py REPOSITORY EVALUATOR TOOLS SHIM SCRATCH PATCH GROUP     GROUP: E3, E2, E1, panel, stops
panel: my own starts at the word boundaries, five grants each. stops: a scheduled stop at every reached Add and Sub, all three places.
A last line counts the outcomes by the exit of the run and by what an arithmetic event did."""
import collections, json, pathlib, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import widths as K
repo, exe, tools, shim, scratch, patch, group = sys.argv[1:]
T = K.tools(tools); C = T.Compiler(repo, shim, pathlib.Path(scratch) / ("h-" + group))
copy = pathlib.Path(scratch) / ("copy-" + group)
if not copy.exists(): shutil.copytree(pathlib.Path(repo) / "compiler/m2/runtime", copy / "compiler/m2/runtime")
subprocess.run(["git", "init", "-q"], cwd=copy, check=True)
old = (pathlib.Path(repo) / "compiler/m2/runtime/a1_runtime.c").read_text(); f = copy / "compiler/m2/runtime/a1_runtime.c"; f.write_text(old)
subprocess.run(["git", "apply", str(pathlib.Path(patch).resolve())], cwd=copy, check=True)
assert f.read_text() == old.replace(K.FILL, K.FILL + K.LINE) != old; print("git apply gives the bytes of the edit")

def panel():
    vs = [0, 1, 2, 3] + [v for n in (31, 32, 33, 63, 64, 65, 96, 128) for v in ((1 << n) - 1, 1 << n, (1 << n) + 1)]
    big = [(1 << 96) - 1, 1 << 96, 1 << 64, (1 << 64) - 1, 1 << 32, (1 << 32) - 1, 0, 1]
    pairs = [(x, y) for x in vs for y in (0, 1, x)] + [(x, x + 1) for x in vs] + [(x, y) for x in big for y in big if x != y]
    for op in ("add", "sub"):
        for x, y in dict.fromkeys(pairs):
            yield "%s %x %x" % (op, x, y), op, x, y
def grants(op, x, y, shared):
    """Exact price by the page (E3-b): reads and entry cost 1 each."""
    a, b = max(1, x.bit_length()), max(1, y.bit_length()); m = max(a, b); p = (2 * (a + b + 2)).bit_length()
    w = a + b + (m + 1 if op == "add" else a) + 4 * p + 2 * (m + 1) + 3
    c = max(1, (x + y if op == "add" else max(0, x - y)).bit_length())
    return [(w, c), (w, c - 1), (w - 1, c), (w - 1, 0), (10**30, 10**30)]
def jobs():
    if group == "panel":
        for n, op, x, y in panel():
            for shared in ((False, True) if x == y else (False,)):
                yield n + " shared" * shared, [K.text(K.pair(op, x, y, w, c, shared=shared)) for w, c in grants(op, x, y, shared)]
        pool = {"x": 7, "y": 1 << 64, "z": 8, "t": ["tuple", ["x", "y"]]}   # hits, a chain, wrong kinds, a formed value again
        s = {"n1": ["literal", "x"], "n2": ["literal", "x"], "a": ["prim", "add", ["n1", "n2"]], "n3": ["literal", "x"], "n4": ["literal", "x"],
             "b": ["prim", "add", ["n3", "n4"]], "c": ["prim", "sub", ["a", "b"]], "n5": ["literal", "t"], "n6": ["literal", "y"], "k": ["prim", "sub", ["n5", "n6"]],
             "n7": ["literal", "y"], "n8": ["literal", "t"], "l": ["prim", "add", ["n7", "n8"]], "r": ["tuple", ["c", "k", "l"]]}
        yield "chain", [K.text(K.start(pool, s, "r", w, c)) for w in (10**6, 100, 60) for c in (10**6, 9, 5, 1, 0)]
    elif group == "stops":
        for n, raw in K.repository(repo, "E3"):
            d = json.loads(raw)
            if d["context"]["descriptors"]["profile"] != "a3a-pair" or d["context"]["schedule"] != "no-external-interruption": continue
            rows = [json.loads(x) for x in K.reference(exe, raw, "ordinary")[1].splitlines()]
            at = [(r["definition"], r["occurrence"], r["visit"]) for r in rows if r.get("event") in ("add", "sub")]
            if at: yield n, [K.text(dict(d, context=dict(d["context"], schedule=dict(selection=list(a), after=b, cause="timer")))) for a in at for b in ("before-quote", "hold", "commit")]
    else:
        for n, raw in K.repository(repo, group): yield n, [raw]
def one(job):
    n, raws = job; res = []
    def bad(why): res.append((why, n))
    try: p, q = C.build(raws[0]), C.build(raws[0], edits=(K.CHECK,))
    except Exception as e: return [("not compiled: " + str(e).strip().splitlines()[-1][:60], n)]
    for raw in raws:
        try: C.wire(raw, "ordinary")
        except Exception as e: bad("not offered: " + str(e)); continue
        a, b = K.seen(T, p, C, raw), K.seen(T, q, C, raw)
        for o, u, v in zip(K.OBSERVERS, a, b):
            r = K.reference(exe, raw, o)
            if u != v: bad("CHANGED by the check: %s" % v[2].strip())
            elif not K.same(u, r): bad("equal, but not the evaluator's (exit %s, %s)" % (u[0], r[0]))
            else:
                ev = [json.loads(x) for x in u[1].splitlines()]; kinds = collections.Counter()
                for e in ev:
                    if e.get("event") in ("add", "sub"):
                        s = next((f for f in e["fragments"] if f["phase"] == "Stage"), None)
                        kinds["staged" + (" hit" if s.get("interned") else "") if s and s.get("natural") is not None else "stop " + str((e.get("terminal") or {}).get("stop", {}).get("axis", e["phase"])) if e["phase"] != "Commit" else "wrong kind"] += 1
                res.append(("same", kinds))
    p.unlink(missing_ok=True); q.unlink(missing_ok=True); return res
count, events = collections.Counter(), collections.Counter()
with ThreadPoolExecutor(2) as pool:
    for rows in pool.map(one, jobs()):
        for what, k in rows:
            count[what] += 1
            if what == "same": events.update(k)
            elif not what.startswith("not "): print(what, "|", k)
print(group, "runs:", dict(count)); print(group, "Add and Sub events in the equal runs:", dict(events))
