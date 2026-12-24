#!/usr/bin/env python3
"""frac.py EVALUATOR LIBRARY-0647-FOLDER [N]: the seven public definitions of 0647's library.json against Python's Fraction, N drawn questions
(zero, signs, large numbers first), each in one run of all seven; then inputs that the page forbids; `--plant NAME` spoils one definition."""
import collections, copy, json, pathlib, random, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction as F
EV = sys.argv[1]; D = pathlib.Path(sys.argv[2]); N = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
LIB = json.loads((D / "library.json").read_text()); START = json.loads((D / "source-assist/LibraryStart647.json").read_text())
PLANTS = {"rest": ("normalizeFrac", "s10", ["literal", "v4"]), "sign": ("fracDiv", None, None), "gcd": ("gcdNat", "s4", ["literal", "v4"]), "cross": ("rawAddFrac", None, None), "zero": ("fromTwo", None, None)}
if "--plant" in sys.argv:
    n, s, e = PLANTS[sys.argv[sys.argv.index("--plant") + 1]]; t = LIB["program"]["definitions"][n]["sites"]
    if s: t[s] = e
    elif n == "fracDiv": s = next(k for k, v in t.items() if v[:2] == ["call", "negate"]); t[s] = t.pop(t[s][2][0])                        # n in place of negate(n)
    elif n == "rawAddFrac": s = next(k for k, v in t.items() if v[:2] == ["call", "add"]); t[s][1] = "subtract"
    else: s = next(k for k, v in t.items() if v[0] == "case_of" and v[3][0][0] == 1); t[s][3][0][0] = 2                                     # the case 0 is missing
def sg(n): return ["case", "signed", 2, int(n < 0), abs(n)]
def fr(x): return ["tuple", [sg(x.numerator), x.denominator]]
def ss(n): return f"signed.{int(n < 0)}({abs(n)})"
def sf(x): return f"⟨{ss(x.numerator)},{x.denominator}⟩"
def opt(x): return "option.0(⟨⟩)" if x is None else f"option.1({sf(x)})"
def run(calls):
    d = copy.deepcopy(START); d["pool"] = copy.deepcopy(LIB["pool"]); pool, sites, seen = d["pool"], {}, {}
    def put(v):
        k = json.dumps(v)
        if k in seen: return seen[k]
        if isinstance(v, list): v = ["tuple", [put(x) for x in v[1]]] if v[0] == "tuple" else v[:4] + [put(v[4])]
        for n, w in pool.items():
            if w == v and type(w) is type(v): seen[k] = n; return n
        pool[f"q{len(pool)}"] = v; seen[k] = f"q{len(pool) - 1}"; return seen[k]
    def site(e): sites[f"s{len(sites)}"] = e; return f"s{len(sites) - 1}"
    root = site(["tuple", [site(["call", n, [site(["literal", put(v)]) for v in a]]) for n, *a in calls]])
    d["program"] = {**d["program"], "entry": "main", "definitions": {**LIB["program"]["definitions"], "main": {"parameters": ["x"], "root": root, "sites": sites}}}
    d["selection"] = ["main", "entry", 1]; d["grant"] = {"W": 10**9, "C": 10**8}
    b = json.dumps(d).encode(); p = subprocess.run([EV, "fraction647/source-library", "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True, timeout=60)
    if p.returncode: return [("refused " + p.stderr.decode(errors="replace"))[:200]]
    last = json.loads(p.stdout.splitlines()[-1])["projection"]; said = last["result"] if "result" in last else json.dumps(last)
    if not isinstance(said, str) or not said.startswith("⟨"): return [str(said)]
    out, depth = [""], 0
    for c in said[1:-1]:
        depth += (c in "⟨(") - (c in "⟩)")
        if c == "," and not depth: out.append("")
        else: out[-1] += c
    return out
def ask(x, y):
    n, m = x.numerator, y.numerator * x.denominator
    calls = [("fromTwo", sg(n * 6), sg(m)), *((o, fr(x), fr(y)) for o in ("fracAdd", "fracSub", "fracMul", "fracDiv", "fracCmp")), ("wholeRest", fr(x))]
    q = x.numerator // x.denominator
    return calls, [opt(F(n * 6, m) if m else None), sf(x + y), sf(x - y), sf(x * y), opt(x / y if y else None), f"order.{(x > y) + (x >= y)}(⟨⟩)", f"⟨{ss(q)},{sf(x - q)}⟩"]
def main():
    r = random.Random(16420261224); small = [F(0), F(1), F(-1), F(1, 2), F(-1, 2), F(2, 3), F(-7, 3), F(7), F(-8, 5), F(10**40, 10**40 - 1), F(-(2**200), 3)]
    pairs = [(x, y) for x in small for y in small]
    def draw():
        b = r.choice((2, 5, 16, 33, 64, 65, 150, 300)); return F(r.choice((1, -1)) * r.getrandbits(b), r.getrandbits(r.choice((1, b))) + 1)
    while len(pairs) < N:
        x, y = draw(), draw(); pairs.append((x, r.choice((y, y, y, x, -x, x + F(1, 7), F(0), 1 / x if x else y))))
    asked = [ask(*p) for p in pairs[:N]]; good, bad = collections.Counter(), []
    with ThreadPoolExecutor(3) as ex: got = list(ex.map(lambda a: run(a[0]), asked))
    for (calls, want), out in zip(asked, got):
        if len(out) != 7: bad.append(out[0]); continue
        for c, w, g in zip(calls, want, out):
            if w == g: good[c[0]] += 1; good["none"] += g == "option.0(⟨⟩)"
            else: bad.append(f"{c}: {g}, Python {w}")
    print(dict(good)); print("\n".join(x[:260] for x in bad[:4])); print(f"{sum(good.values()) - good['none']} as Python says, {len(bad)} not, in {len(pairs[:N])} questions")
    if "--plant" in sys.argv: return
    raw = lambda n, d: ["tuple", [n if isinstance(n, list) else sg(n), d]]; mz = ["case", "signed", 2, 1, 0]
    print("\nWhat the page forbids:")
    for name, x in (("2/4", raw(2, 4)), ("0/5", raw(0, 5)), ("-0/1", raw(mz, 1)), ("1/0", raw(1, 0)), ("0/0", raw(0, 0)), ("plain 3", 3), ("signed 3", sg(3)), ("3/1 with a plain 3", ["tuple", [3, 1]])):
        h = fr(F(1, 2)); c = [("fracAdd", x, h), ("fracMul", x, h), ("fracDiv", h, x), ("fracCmp", x, h), ("fracCmp", h, x), ("fracCmp", x, fr(F(0))), ("wholeRest", x)]
        print(f"  {name}:", "; ".join(f"{o[0]}={run([o])[0]}" for o in c))
    for name, d in (("fromTwo(1, minus zero)", mz), ("fromTwo(1, plain 2)", 2)): print(f"  {name}:", run([("fromTwo", sg(1), d)]))
if __name__ == "__main__": main()
