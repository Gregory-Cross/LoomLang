#!/usr/bin/env python3
"""python3 docs/start/signed_check.py [QUESTIONS]: do the ten definitions of signed.json give what Python's whole numbers give?
In the folder LoomLang, with the evaluator that RUN.md builds in ../loom-linux. Asks all ten in each of 300 questions, small numbers and zero
first, then drawn ones of up to 200 binary digits; then the examples of NEGATIVE.md, and minus zero."""
import collections, json, pathlib, random, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).resolve().parent; EV = HERE.parents[1].parent / "loom-linux/evaluator"
TEN = {"fromNat": "n", "negative": "n", "negate": "s", "abs": "s", "difference": "nn", "add": "ss", "subtract": "ss", "multiply": "ss", "compare": "ss", "dividePositive": "sn"}
MINUS_ZERO = "minus zero"


def show(z): return f"signed.{int(z < 0)}({abs(z)})"


def python(name, a, b=None):
    a, b = (0 if v == MINUS_ZERO else v for v in (a, b))
    if name == "compare": return f"order.{(a > b) + (a >= b)}(⟨⟩)"
    if name == "abs": return str(abs(a))
    if name == "dividePositive": return f"⟨{show(a // b)},{a % b}⟩"
    return show({"fromNat": lambda: a, "negative": lambda: -a, "negate": lambda: -a, "difference": lambda: a - b, "add": lambda: a + b, "subtract": lambda: a - b, "multiply": lambda: a * b}[name]())


def ask(calls):
    """The answers of one run, whose main makes all these calls: [(name, argument, ...)]."""
    doc = json.loads((HERE / "signed.json").read_text(encoding="utf-8")); pool, sites, root = doc["pool"], {}, []
    label = {json.dumps(v): k for k, v in pool.items()}
    def put(v):
        if json.dumps(v) not in label: label[json.dumps(v)] = k = f"p{len(pool)}"; pool[k] = v
        return label[json.dumps(v)]
    def site(e): sites[f"q{len(sites)}"] = e; return f"q{len(sites) - 1}"
    for name, *args in calls:
        values = [put(["case", "signed", 2, int(v == MINUS_ZERO or v < 0), put(0 if v == MINUS_ZERO else abs(v))]) if kind == "s" else put(v) for v, kind in zip(args, TEN[name])]
        root.append(site(["call", name, [site(["literal", v]) for v in values]]))
    doc["program"]["definitions"]["main"] = {"parameters": ["x"], "root": site(["tuple", root]), "sites": sites}
    doc["selection"] = ["main", "entry", 1]; doc["grant"] = {"W": 10**8, "C": 10**7}
    b = json.dumps(doc).encode()
    p = subprocess.run([EV, "mine/signed", "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True, timeout=60)
    if p.returncode: sys.exit(f"the evaluator refuses: {p.stderr.decode(errors='replace')}")
    said, out, depth = json.loads(p.stdout.splitlines()[-1])["projection"]["result"], [""], 0
    for c in said[1:-1]:                              # the fields of the tuple
        depth += (c in "⟨(") - (c in "⟩)")
        if c == "," and not depth: out.append("")
        else: out[-1] += c
    return out


def main():
    many = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    if not EV.is_file(): sys.exit(f"there is no evaluator at {EV}: build it first, see RUN.md")
    draw = random.Random(20261224); small = [0, 1, -1, 2, -2, 3, -3, 7, -8]
    pairs = [(x, y) for x in small for y in small]
    while len(pairs) < many:
        x, y = (draw.choice((1, -1)) * draw.getrandbits(draw.choice((1, 3, 8, 33, 64, 200))) for _ in "xy")
        pairs.append((x, draw.choice((y, y, y, x, -x, x + 1))) if draw.random() < .8 else (y * draw.randint(-9, 9), y))      # also equal, opposite, and exact divisions
    def question(x, y):
        a, b = abs(x), abs(y); of = {"n": (a,), "s": (x,), "nn": (a, b), "ss": (x, y), "sn": (x, b)}
        return [(name, *of[kinds]) for name, kinds in TEN.items() if name != "dividePositive" or b]
    asked = [question(*p) for p in pairs[:many]]
    asked.append([(name, MINUS_ZERO, *rest) for name, *rest in (("negate",), ("abs",), ("add", 5), ("add", -5), ("subtract", 5), ("multiply", -5), ("dividePositive", 3))] + [("add", 5, MINUS_ZERO), ("subtract", -5, MINUS_ZERO), ("multiply", 5, MINUS_ZERO)])
    page = (HERE / "NEGATIVE.md").read_text(encoding="utf-8").replace("−", "-"); rows = re.findall(r"\| `(\w+)\((.*?)\) = (.*?)` \|", page)
    asked.append([(name, *(int(v) for v in args.split(","))) for name, args, _ in rows])
    good, bad = collections.Counter(), []
    with ThreadPoolExecutor(4) as pool: answers = list(pool.map(ask, asked))
    for calls, out in zip(asked, answers):
        if len(calls) != len(out): bad.append(f"{len(calls)} calls, {len(out)} answers")
        for call, got in zip(calls, out):
            if got == python(*call): good[call[0]] += 1
            else: bad.append(f"{call[0]}{call[1:]}: {got}, and Python says {python(*call)}")
    for (name, args, says), got in zip(rows, answers[-1]):
        plain = re.sub(r"signed\.0\((\d+)\)", r"\1", re.sub(r"signed\.1\((\d+)\)", r"-\1", got)).replace("(⟨⟩)", "").replace(",", ", ")
        if plain != says: bad.append(f"NEGATIVE.md says {name}({args}) = {says}, and it is {plain}")
    if [r[0] for r in rows] != list(TEN): bad.append("NEGATIVE.md hasn't got one example for each of the ten")
    if ask([("compare", MINUS_ZERO, 0)]) != ["order.0(⟨⟩)"]: bad.append("compare no longer calls minus zero less than 0, as NEGATIVE.md says")
    if ask([("compare", 0, 0)]) != ["order.1(⟨⟩)"]: bad.append("compare: 0 isn't equal to 0")
    print("\n".join(bad[:20])); print(", ".join(f"{n} {good[n]}" for n in TEN)); print(f"{sum(good.values())} as Python says, {len(bad)} not")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); sys.exit(main())
