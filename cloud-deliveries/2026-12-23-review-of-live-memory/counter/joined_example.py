"""A division under a limit, on the trial join of the two patches (merge/bld/evaluator), and by the reviewer's own count."""
import os, sys, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from examples import start, defs, B
from run_replay import run
from counter import Machine
B_at = B.at
def at(s, f, env):
    if isinstance(f, tuple) and f[0] == "divmod":
        me = "s%d" % s.k; s.k += 1; s.sites[me] = 0; s.sites[me] = ["prim", "divmod", [s.at(f[1], env), s.at(f[2], env)]]; return me
    return B_at(s, f, env)
B.at = at
IMG = H + "/merge/bld/evaluator"
seven = ["natural", 3, "111"]
cases = {
 "let d = divmod(x, two) in add(x, x)": ("let", "d", ("divmod", "x", "two"), ("add", "x", "x")),
 "let q = get(divmod(x, two), 0) in add(x, x)": ("let", "q", ("get", ("divmod", "x", "two"), "zero"), ("add", "x", "x")),
 "three = 3 / 2, quotient and remainder equal: let d = divmod(three, two) in add(x, x)": ("let", "d", ("divmod", "three", "two"), ("add", "x", "x")),
 "short, 7 / 8: let q = get(divmod(x, eight), 1) in add(x, x)": ("let", "q", ("get", ("divmod", "x", "eight"), "one"), ("add", "x", "x")),
 "let q = get(divmod(x, zero), 1) in add(x, x)": ("let", "q", ("get", ("divmod", "x", "zero"), "one"), ("add", "x", "x")),
 "let y = add(x, zero) in let q = get(divmod(y, zero), 1) in add(x, x)": ("let", "y", ("add", "x", "zero"), ("let", "q", ("get", ("divmod", "y", "zero"), "one"), ("add", "x", "x"))),
}
for n, body in cases.items():
    d = start(defs(("main", ["x"], body)), inp="seven", seven=seven, three=["natural", 2, "11"], eight=["natural", 4, "0001"])
    code, lines, err = run(IMG, d)
    print(n, "exit", code, err.strip()[:200])
    for l in lines:
        for f in l.get("fragments", []):
            if f["phase"] == "LiveCheck": print("   %-10s %-8s V=%d R=%d g=%d" % (l["site"], l["event"], f["values"], f["rooms"], f["growth"]))
            if f["phase"] == "Stage" and l["event"] == "divmod": print("       forms", json.dumps({k: v for k, v in f.items() if k in ("reference", "slots", "natural_stages")}))
    for way, plant in (("count", None), ("walk", None), ("count", "parts without a body")):
        m = Machine(d, way, plant).run(); print("   mine, %-5s %s: %s largest %d" % (way, plant or "", " ".join("%d,%d,%d" % c for c in m.checks), m.largest))
    if lines: print("   largest", lines[-1].get("largest_alive"), lines[-1].get("projection", {}).get("result"))

d = start(defs(("main", ["x"], cases["let q = get(divmod(x, two), 0) in add(x, x)"])), inp="seven", seven=seven, L=10)
code, lines, err = run(IMG, d); m = Machine(d, "count").run()
print("the second start with L = 10: joined image", lines[-1]["projection"], "; mine", m.end)
