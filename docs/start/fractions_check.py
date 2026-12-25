#!/usr/bin/env python3
"""python3 docs/start/fractions_check.py [QUESTIONS]: do the definitions of fractions.json give what Python's fractions give?
In the folder LoomLang, with the evaluator that RUN.md builds in ../loom-linux. Asks the seven of the page in each of 200 questions, zero, small
and long numbers first, then drawn ones of up to 200 binary digits, half of them not in lowest terms; then the examples of FRACTIONS.md."""
import collections, json, pathlib, random, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction as F
HERE = pathlib.Path(__file__).resolve().parent; EV = HERE.parents[1].parent / "loom-linux/evaluator"
SEVEN = {"fromTwo": "ss", "fracAdd": "ff", "fracSub": "ff", "fracMul": "ff", "fracDiv": "ff", "fracCmp": "ff", "wholeRest": "f"}


def number(z): return ["case", "signed", 2, int(z < 0), abs(z)]
def written(x, times=1): return ["tuple", [number(x.numerator * times), x.denominator * times]]
def show(x): return f"signed.{int(x < 0)}({abs(x)})" if isinstance(x, int) else f"⟨{show(x.numerator)},{x.denominator}⟩"


def python(name, x, y=None):
    if name == "wholeRest": return f"⟨{show(x // 1)},{show(x % 1)}⟩"
    if name == "fracCmp": return f"order.{(x > y) + (x >= y)}(⟨⟩)"
    if name in ("fromTwo", "fracDiv"): return f"option.1({show(F(x) / y)})" if y else "option.0(⟨⟩)"
    return show({"fracAdd": x + y, "fracSub": x - y, "fracMul": x * y}[name])


def ask(calls):
    """The answers of one run, whose main makes all these calls: [(name, value, ...)]."""
    doc = json.loads((HERE / "fractions.json").read_text(encoding="utf-8")); pool, sites = doc["pool"], {}
    def spelled(k): v = pool[k]; return v if isinstance(v, int) else ["tuple", [spelled(a) for a in v[1]]] if v[0] == "tuple" else [*v[:4], spelled(v[4])]
    label = {json.dumps(spelled(k)): k for k in pool}
    def put(v):
        at = json.dumps(v)
        if at not in label:
            v = v if isinstance(v, int) else ["tuple", [put(a) for a in v[1]]] if v[0] == "tuple" else [*v[:4], put(v[4])]
            label[at] = k = f"p{len(pool)}"; pool[k] = v
        return label[at]
    def site(e): sites[f"q{len(sites)}"] = e; return f"q{len(sites) - 1}"
    root = [site(["call", name, [site(["literal", put(v)]) for v in values]]) for name, *values in calls]
    doc["program"]["definitions"]["main"] = {"parameters": ["x"], "root": site(["tuple", root]), "sites": sites}
    doc["selection"] = ["main", "entry", 1]; doc["grant"] = {"W": 10**9, "C": 10**8}
    b = json.dumps(doc).encode()
    p = subprocess.run([EV, "mine/fractions", "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True, timeout=60)
    if p.returncode: sys.exit(f"the evaluator refuses: {p.stderr.decode(errors='replace')}")
    said, out, depth = json.loads(p.stdout.splitlines()[-1])["projection"]["result"], [""], 0
    for c in said[1:-1]:                              # the fields of the tuple
        depth += (c in "⟨(") - (c in "⟩)")
        if c == "," and not depth: out.append("")
        else: out[-1] += c
    return out


def main():
    many = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    if not EV.is_file(): sys.exit(f"there is no evaluator at {EV}: build it first, see RUN.md")
    draw = random.Random(20261224); small = [F(0), F(1), F(-1), F(1, 2), F(-2, 3), F(7, 3), F(-(10**40), 10**40 - 1)]
    pairs = [(x, y) for x in small for y in small][:many]
    def some(): b = draw.choice((1, 4, 17, 64, 200)); return F(draw.choice((1, -1)) * draw.getrandbits(b), draw.getrandbits(b) + 1)
    while len(pairs) < many: x = some(); pairs.append((x, draw.choice((some(), some(), x, -x, F(0)))))
    asked, good, bad = [], collections.Counter(), []
    for x, y in pairs:
        k = draw.choice((1, 1, 2, 6, 35)); n, d = x.numerator * k, y.numerator * k
        asked.append([((name, number(n), number(d)), python(name, n, d)) if kinds == "ss" else ((name, *(written(v, k) for v in (x, y)[:len(kinds)])), python(name, x, y)) for name, kinds in SEVEN.items()])
    minus = ["tuple", [["case", "signed", 2, 1, 0], 1]]; half = written(F(1, 2))      # a numerator 0 with a minus is 0 too
    asked.append([(("fracAdd", half, minus), show(F(1, 2))), (("fracDiv", half, minus), "option.0(⟨⟩)"), (("fracCmp", minus, written(F(0))), "order.1(⟨⟩)"), (("fromTwo", number(1), minus[1][0]), "option.0(⟨⟩)")])
    page = (HERE / "FRACTIONS.md").read_text(encoding="utf-8").replace("−", "-"); rows = re.findall(r"\| `(\w+)\((.*?)\) = (.*?)` \|", page)
    for name, args, says in rows:
        v = [int(a) if SEVEN[name] == "ss" else F(a) for a in args.split(",")]; plain = lambda t: re.sub(r"(-?\d+)/1\b", r"\1", re.sub(r"⟨(-?\d+),(\d+)⟩", r"\1/\2", re.sub(r"signed\.(\d)\((\d+)\)", lambda m: "-" * int(m[1]) + m[2], t)))
        if re.sub(r"option\.1\((.*)\)", r"\1", plain(python(name, *v))).replace("(⟨⟩)", "").replace(",", ", ") != says: bad.append(f"FRACTIONS.md says {name}({args}) = {says}")
        asked.append([((name, *(number(a) if SEVEN[name] == "ss" else written(a) for a in v)), python(name, *v))])
    with ThreadPoolExecutor(4) as pool: answers = list(pool.map(lambda q: ask([c for c, _ in q]), asked))
    for q, out in zip(asked, answers):
        if len(q) != len(out): bad.append(f"{len(q)} calls, {len(out)} answers")
        for (call, want), got in zip(q, out):
            if got == want: good[call[0]] += 1
            else: bad.append(f"{call}: {got}, and Python says {want}")
    if [r[0] for r in rows] != list(SEVEN): bad.append("FRACTIONS.md hasn't got one example for each of the seven")
    if ask([("fracDiv", half, 3)]) != ["option.0(⟨⟩)"]: bad.append("fracDiv by a plain 3 no longer looks like a division by 0, as FRACTIONS.md says")
    print("\n".join(bad[:20])); print(", ".join(f"{n} {good[n]}" for n in SEVEN)); print(f"{sum(good.values())} as Python says, {len(bad)} not")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); sys.exit(main())
