#!/usr/bin/env python3
"""price.py EVALUATOR 0647-FOLDER LEAN_PATH: 105 drawn calls. The price that the evaluator takes for 0647's program-NAME.json against the number that Lean computes from
the proved cost functions (called_NAME in FractionCalls647.lean) plus the caller: 12 work for two arguments, 3 for one."""
import json, os, pathlib, random, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction as F
from math import gcd
EV, D, LP = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3]; START = json.loads((D / "source-assist/LibraryStart647.json").read_text())
COST = {"fromTwo": "makeCost", "fracAdd": "addFracCost", "fracSub": "subFracCost", "fracMul": "mulFracCost", "fracDiv": "divFracCost", "fracCmp": "cmpFracCost", "wholeRest": "wholeCost"}
r = random.Random(164); sizes = [2, 9, 30, 70, 150]
def num(b): return r.choice((1, -1)) * r.getrandbits(b)
def frac(b): return F(num(b), r.getrandbits(b) + 1)
rows = []
for i in range(15):
    b = sizes[i % 5]; x, y = (F(0), frac(b)) if i == 5 else (frac(b), F(0)) if i == 6 else (frac(b), frac(b))
    if i == 7: y = x
    if i == 8: y = -x
    rows += [(o, (F(num(b)), F(num(b) if i != 6 else 0)) if o == "fromTwo" else (x, y)) for o in COST]
S = lambda n: f"(.neg {-n})" if n < 0 else f"(.pos {n})"
lean = lambda o, a: f"{S(a[0].numerator)} {S(a[1].numerator)}" if o == "fromTwo" else " ".join(f"({S(v.numerator)}, {v.denominator})" for v in a[:1 if o == "wholeRest" else 2])
text = "import FractionCalls647\nopen LoomE4 LoomE4.Fraction647 LoomE4.FractionSigned647\n" + "".join(f"#eval ({COST[o]} {lean(o, a)}).W\n#eval ({COST[o]} {lean(o, a)}).C\n" for o, a in rows)
with tempfile.TemporaryDirectory() as t:
    (pathlib.Path(t) / "p.lean").write_text(text); out = subprocess.run(["lean", "p.lean"], cwd=t, env={**os.environ, "LEAN_PATH": LP}, capture_output=True, text=True).stdout
got = [int(m) for m in re.findall(r"^(\d+)$", out, re.M)]
if len(got) != 2 * len(rows): sys.exit("Lean said: " + out[:800])
def one(row):
    (o, a) = row; d = json.loads(json.dumps(START)); prog = json.loads((D / f"program-{o}.json").read_text()); d["pool"] = p = prog["pool"]; d["program"] = prog["program"]
    back = {json.dumps(v): k for k, v in p.items()}
    def nat(n):
        if json.dumps(n) not in back: p[f"n{n}"] = n; back[json.dumps(n)] = f"n{n}"
        return back[json.dumps(n)]
    def sg(n): p[f"g{n}"] = ["case", "signed", 2, int(n < 0), nat(abs(n))]; return f"g{n}"
    def fr(v, k): p[k] = ["tuple", [sg(v.numerator), nat(v.denominator)]]; return k
    if o == "fromTwo": p["in"] = ["tuple", [sg(a[0].numerator), sg(a[1].numerator)]]
    elif o == "wholeRest": fr(a[0], "in")
    else: p["in"] = ["tuple", [fr(a[0], "fx"), "fx" if a[1] == a[0] else fr(a[1], "fy")]]
    d["admissions"], d["offered"], d["selection"] = {"input": "in"}, ["input"], ["main", "entry", 1]
    def paid(W, C):
        d["grant"] = {"W": W, "C": C}; b = json.dumps(d).encode(); q = subprocess.run([EV, "fraction647/source-library", "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True)
        if q.returncode: sys.exit(q.stderr.decode()[:500])
        return json.loads(q.stdout.splitlines()[-1])["projection"]
    return paid
def test(t):
    row, W, C = t; W += 3 if row[0] == "wholeRest" else 12; run = one(row)
    return run(W, C), run(W - 1, C), run(W, C - 1) if C else None
with ThreadPoolExecutor(3) as ex: res = list(ex.map(test, [(row, got[2 * i], got[2 * i + 1]) for i, row in enumerate(rows)]))
if "--show" in sys.argv: print(rows[0], res[0])
ended = lambda p: "result" in p
stops = lambda p, axis: p is None or p.get("stop") == {"axis": axis}
ok = sum(ended(w) and stops(a, 'work') and stops(b, 'construction') for w, a, b in res)
print(f"{ok} of {len(rows)}: exactly the proved price is enough, and one unit less of work, or of construction, isn't")
