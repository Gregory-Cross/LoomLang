"""My own repetition of decisive rows of the other readers. usage: spot.py REF BRANCHES(folder with 0374, 0379, ...)"""
import importlib.util, json, sys, glob
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R / "0378"), str(R / "shared")]; import corners, ref
REF, B = sys.argv[1:3]
def mod(p, n): s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def paid(d):
    c, o, e = ref.run(REF, d); L = [json.loads(l) for l in o.splitlines()]; ev = [x for x in L if x["kind"] == "private-event"]; p = L[-1].get("projection", {}) if L else {}
    return c, ev and ev[-1]["committed_pair"], len(ev), p.get("result", p.get("stop", p.get("failure"))) if not c else e[-120:]
L = lambda k="k1": ["literal", k]; D = corners.D
S = {"r": ["prim", "add", ["s1", "s1"]]}
for n in range(1, 12): S["s%d" % n] = ["prim", "add", ["s%d" % (n + 1)] * 2]
S["s12"] = L("k1"); print("0379: twelve nested shared additions:", paid(corners.doc({"d": D("r", S)}, grant=(10**6, 10**6))))
# 0382: one value tested 1 to 3 deep, by branches in the entry and by rules in a helper
def deep(n):
    v = {"v0": 5}
    for j in range(1, n + 1): v["v%d" % j] = ["case", "a", 2, 1, "v%d" % (j - 1)]
    s = {"in": ["local", "d.p"]}
    for j in range(n): s["c%d" % j] = ["case_of", "in" if j == 0 else "x%d" % j, "a", [[1, "c%d" % (j + 1) if j < n - 1 else "z"]], "o%d" % j]; s["o%d" % j] = L("k0"); s.update({"x%d" % j: ["local", "d.c%d.b0" % (j - 1)]} if j else {})
    s["z"] = ["local", "d.c%d.b0" % (n - 1)]
    pat = ["var", "x"]
    for _ in range(n): pat = ["con", "a", 1, [pat]]
    b = corners.doc({"d": D("c0", s)}, v); r = corners.doc({"d": D("r", {"r": ["call", "f", ["in"]], "in": ["local", "d.p"]}), "f": dict(parameters=["q"], rules=[dict(patterns=[pat], body="u"), dict(patterns=[["var", "y"]], body="w")], sites={"u": ["local", "f.r0.x"], "w": L("k0")})}, v)
    for d in (b, r): d["admissions"] = {"h": "v%d" % n}
    return paid(b), paid(r)
for n in (1, 2, 3, 6): print("0382: tested %d deep, branches and rules:" % n, *deep(n))
N = mod(glob.glob(B + "/0374/dot-deliveries/*0374*/notation.py")[0], "n"); C = mod(glob.glob(B + "/0379/dot-deliveries/*0379*/notation.py")[0], "c")
def rt(w, r, g):
    try: b = r(w(g)); return "same" if b == g else "CHANGED"
    except Exception as e: return "refused: " + str(e)[:70]
one = lambda s: {"entry": "m", "definitions": {"m": {"parameters": ["x"], "root": s, "sites": {s: ["local", "m.x"]}}}}
two = {"entry": "m", "definitions": {"m": {"parameters": ["x"], "root": "r", "sites": {"r": ["call", "f", ["a"]], "a": ["local", "m.x"]}}, "f": {"parameters": ["q"], "rules": [{"patterns": [["con", "option", 1, [["var", "x"], ["var", "y"]]]], "body": "u"}], "sites": {"u": ["literal", "k"]}}}}
for what, g in [("site named " + ascii(s), one(s)) for s in ("ok", "end", "rule", "a\u2028b")] + [("pattern with two subpatterns", two)]:
    print(what, "| 0374:", rt(N.inverse, lambda t: N.parse(t, graph_only=True)[0], g), *("| 0379 %s: %s" % (f, rt(getattr(C, "emit_" + f), getattr(C, "parse_" + f), g)) for f in ("compact", "nested")))
