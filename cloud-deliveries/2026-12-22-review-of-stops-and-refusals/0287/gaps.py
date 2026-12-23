"""gaps.py REF [--write] : the smallest documents for the author's two gaps, and stops at a ready call without a matching rule.
Expected numbers are the ones written by hand in EXPECTED.md (OPEN4 and the two priority rows with a subject were added later, also by hand before their first run)."""
import copy, json, os, sys
from collections import Counter
from walk import replay, ref, plain, Fault
REF = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); POINTS = ("before-quote", "hold", "commit"); CAUSE = "host-stop(memory)"
POOL = {"z": 0, "one": 1, "two": 2, "e": ["tuple", []], "u": ["tuple", ["e"]]}
def doc(name, defs, x, grant=(1000, 100), stop=None, select=None, profile="a3b-pair"):
    used = {x} | {n[1] for d in defs.values() for n in d["sites"].values() if n[0] == "literal"} | ({"e"} if x == "u" else set())
    return {"batch": "R0287", "start": name, "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile}, "export": "b", "program": "P",
            "schedule": {"selection": stop[:3], "after": stop[3], "cause": CAUSE} if stop else "no-external-interruption", "scope": "serial-root"},
            "pool": {k: v for k, v in POOL.items() if k in used}, "admissions": {"h": x}, "offered": ["h"], "grant": {"W": grant[0], "C": grant[1]}, "declarations": [],
            "program": {"entry": "main", "definitions": defs}, "selection": (stop or select or ["main", "entry", 1])[:3], "builtin_pool": []}
def fn(root, **sites): return {"parameters": ["x"], "root": root, "sites": sites}
X = ["local", "main.x"]; Y = ["local", "f.x"]
def twice(**sites): return {"main": fn("l", x1=X, c1=["call", "f", ["x1"]], x2=X, c2=["call", "f", ["x2"]], l=["let", "c1", "c2"]), "f": fn("op", **sites)}
prim = lambda op: twice(a=Y, op=["prim", op, ["a", "a"]])
# class: definitions, x, prefix, pair before, target, all at visit 2
LATER = {"add.wrong-kind": (prim("add"), "e", 10, [12, 0], [3, 0]), "sub.wrong-kind": (prim("sub"), "e", 10, [12, 0], [3, 0]), "compare.wrong-kind": (prim("compare"), "e", 10, [12, 0], [3, 0]),
 "case.form": (twice(a=Y, op=["case", "option", 1, "a"]), "one", 8, [10, 2], [3, 2]), "tuple.form": (twice(a=Y, op=["tuple", ["a"]]), "one", 8, [10, 2], [3, 2]),
 "get.inside": (twice(a=Y, i=["literal", "z"], op=["get", "a", "i"]), "u", 10, [12, 0], [3, 0]), "get.outside": (twice(a=Y, i=["literal", "z"], op=["get", "a", "i"]), "e", 10, [12, 0], [3, 0]),
 "get.wrong-kind": (twice(a=Y, i=Y, op=["get", "a", "i"]), "two", 10, [14, 0], [5, 0]), "length.tuple": (twice(a=Y, op=["length", "a"]), "e", 8, [9, 1], [2, 1]), "length.wrong-kind": (twice(a=Y, op=["length", "a"]), "two", 8, [10, 0], [3, 0])}
def analyses(d, callee, **more): return fn("an", a=["local", d + ".x"], c=["call", callee, ["a"]], an=["case_of", "c", "option", [[1, "b"]], "o"], b=["local", d + ".an.b0"], o=["local", d + ".x"], **more)
G = lambda d: fn("op", a=["local", d + ".x"], op=["case", "option", 1, "a"])
down = dict(n1=Y, z1=["literal", "z"], cmp=["prim", "compare", ["n1", "z1"]], n2=Y, k=["literal", "one"], sub=["prim", "sub", ["n2", "k"]], rec=["call", "f", ["sub"]], n3=Y, op=["case", "option", 1, "n3"])
REC = {"main": fn("c", a=X, c=["call", "f", ["a"]]), "f": fn("t", t=["case_of", "cmp", "order", [[1, "op"]], "an"], an=["case_of", "rec", "option", [[1, "b"]], "o"], b=["local", "f.an.b0"], o=Y, **down)}
JUMP = {"main": analyses("main", "f"), "f": fn("t", t=["case_of", "cmp", "order", [[1, "op"]], "rec"], **down)}
OPEN = {"OPEN1": ({"main": analyses("main", "f"), "f": G("f")}, "one", ["f", "op", 1], 4, [4, 0], [["main", "an", 1, 1]]),
 "OPEN2": ({"main": analyses("main", "f"), "f": analyses("f", "g"), "g": G("g")}, "one", ["g", "op", 1], 6, [6, 0], [["f", "an", 1, 2], ["main", "an", 1, 1]]),
 "OPEN3": (REC, "two", ["f", "op", 1], 21, [137, 8], [["f", "an", 2, 3], ["f", "an", 1, 2]]),
 "OPEN4": (JUMP, "one", ["f", "op", 1], 14, [82, 5], [["main", "an", 1, 1]])}
R1 = {"parameters": ["x"], "sites": {"t": ["literal", "one"]}, "rules": [{"patterns": [["con", "option", 1, []]], "body": "t"}]}
CALL = {"main": fn("c", a=X, c=["call", "r", ["a"]]), "r": R1}; SUBJ = {"main": analyses("main", "r"), "r": R1}

def after(point, prefix, before, target, grant=(1000, 100)):
    done = point == "commit"; pair = [before[i] + target[i] * done for i in (0, 1)]; left = [grant[i] - pair[i] for i in (0, 1)]
    return dict(phase=point, prefix=prefix + done, pair=pair, out=target if point == "hold" else [0, 0], sample=[target if done else [0, 0], left])
def cases():
    for k, (defs, x, n, b, t) in LATER.items():
        for p in POINTS: yield k, doc("LATER-%s-%s" % (k, p), defs, x, stop=["f", "op", 2, p], profile="a3a-pair"), dict(after(p, n, b, t), cuts=[], row=k)
    for k, (defs, x, site, n, b, cuts) in OPEN.items():
        for p in POINTS: yield k, doc("%s-%s" % (k, p), defs, x, stop=site + [p]), dict(after(p, n, b, [3, 2]), cuts=cuts, row="case.form")
    for k, defs, cuts in (("NORULE", CALL, []), ("NORULE-SUBJECT", SUBJ, [["main", "an", 1, 1]])):
        for p in POINTS: yield k, doc("%s-%s" % (k, p), defs, "one", stop=["main", "c", 1, p]), dict(after(p, 2, [2, 0], [1, 0]), cuts=cuts, row="call.ordinary")
        yield k, doc(k + "-unscheduled", defs, "one", select=["main", "c", 1]), dict(phase="failure", prefix=3, pair=[3, 0], cuts=[], sample=[[1, 0], [997, 100]])
        for p in POINTS:
            e = dict(after(p, 2, [2, 0], [1, 0], (2, 0)), cuts=cuts) if p == "before-quote" else dict(phase="cut", prefix=2, pair=[2, 0], cuts=cuts, sample=[[0, 0], [0, 0]], unreached=1)
            yield k, doc("%s-short-%s" % (k, p), defs, "one", (2, 0), ["main", "c", 1, p]), e
        yield k, doc(k + "-last-commit", defs, "one", (3, 0), ["main", "c", 1, "commit"]), dict(after("commit", 2, [2, 0], [1, 0], (3, 0)), cuts=cuts)
def observe(d, change=None):
    out = []
    for o in ("ordinary", "linked-exact"):
        c, b, e = ref.run(REF, d, o)
        if c: return dict(fault="exit %s %s" % (c, e.strip()))
        out.append(ref.records(b))
    if change: change(out[1])
    try: g = replay(d, out[1]); replay(d, out[0])
    except Fault as x: return dict(fault=str(x))
    if plain(out[0]) != plain(out[1]) and not change: return dict(fault="observers differ")
    last = g["events"][-1]; pr = g["projection"]; s = g["stop"] or {}
    r = dict(phase="failure" if g["unmatched"] else last["phase"] if g["stop"] else "return", prefix=g["prefix"], pair=g["paid"], cuts=g["cuts"], sample=[pr["selected_debit"], pr["available"]])
    if s.get("phase") == "HostStop": r["out"] = s["outstanding_at_stop"]; assert [s["definition"], s["occurrence"], s["visit"]] == d["context"]["schedule"]["selection"]
    if s.get("phase") != "HostStop" and s: r["axis"] = pr["stop"]
    if g["unreached"]: r["unreached"] = 1
    if g["unmatched"]: r["failure"] = pr["failure"]
    if last["phase"] == "commit": r["row"] = last["planned_row"]
    return r
def judge(d, e, change=None):
    g = observe(d, change); return g, {k: (v, g.get(k)) for k, v in e.items() if g.get(k) != v and not (k == "row" and "row" not in g)}
if __name__ == "__main__":
    count = Counter(); bad = 0; keep = []
    for k, d, e in cases():
        g, diff = judge(d, e); bad += bool(diff); count[g.get("phase", "fault")] += 1; keep.append((k, d, e, g))
        print("OK  " if not diff else "DIFF", d["start"], json.dumps({x: y for x, y in g.items()}, separators=(",", ":")), diff or "")
    print("documents", len(keep), dict(count), "differences", bad)
    by = {d["start"]: (d, e) for k, d, e, g in keep}; missed = 0
    def plant(name, what, f=None, change=None):
        global missed
        d, e = copy.deepcopy(by[name]); 
        if f: f(d, e)
        g, diff = judge(d, e, change); missed += not diff; print("plant", "seen" if diff else "MISSED", name, "|", what, "|", g.get("fault") or diff)
    plant("LATER-get.inside-hold", "the first visit in place of the second", lambda d, e: d["context"]["schedule"]["selection"].__setitem__(2, 1))
    plant("LATER-case.form-commit", "another expected amount", lambda d, e: e["pair"].__setitem__(1, 5))
    plant("OPEN2-hold", "the two cuts exchanged in the record", change=lambda r: r.__setitem__(slice(-3, -1), r[-3:-1][::-1]))
    plant("OPEN3-commit", "a cut lost in the record", change=lambda r: r.pop(-2))
    plant("OPEN4-commit", "a cut in the activation of the callee", change=lambda r: r[-2].update(activation=3))
    plant("NORULE-commit", "a stop taken for a failure", lambda d, e: e.update(phase="failure"))
    plant("NORULE-commit", "the schedule left out", lambda d, e: d["context"].update(schedule="no-external-interruption"))
    plant("NORULE-short-hold", "the unreached line lost", change=lambda r: r.pop(-2))
    print("missed", missed)
    if "--write" in sys.argv:
        with open(os.path.join(HERE, "GAP-DOCS.jsonl"), "wb") as f:
            for k, d, e, g in keep: f.write(ref.raw(d) + b"\n")
