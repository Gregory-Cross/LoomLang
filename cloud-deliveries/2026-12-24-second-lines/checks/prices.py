"""python3 prices.py BUILT_E4_SHELF EVALUATOR   Answers and prices of 01 to 05 as the theorems have them, on drawn inputs of every kind, against the reference
evaluator on both editions: at exactly the price, with 1 work less, with 1 construction less."""
import json, random, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
shelf, ev = Path(sys.argv[1]).resolve(), sys.argv[2]; R = random.Random(2912)
def value(d=0):
    k = R.random()
    if k < .45 or d > 2: return R.choice([0, 1, 5, 6, 7, R.randrange(40), 2**R.randrange(70) - R.randrange(2)]) or 0
    if k < .8: return [value(d + 1) if R.random() < .3 else R.randrange(100) for _ in range(R.randrange(5))]
    c, n = R.choice([("option", 2), ("order", 3), ("truth", 2)]); return (c, n, R.randrange(n), value(d + 1))
lean = lambda v: f"(.nat {v})" if isinstance(v, int) else "(.tuple [" + ", ".join(map(lean, v)) + "])" if isinstance(v, list) else f'(.case ⟨"{v[0]}", {v[1]}⟩ {v[2]} {lean(v[3])})'
shown = lambda v: str(v) if isinstance(v, int) else "⟨" + ",".join(map(shown, v)) + "⟩" if isinstance(v, list) else f"{v[0]}.{v[2]}({shown(v[3])})"
names = ["01-add-and-budget", "02-larger-number", "03-recursive-sum", "04-tuple-sum", "05-first-rule"]; rows = []
for i, n in enumerate(names):
    for _ in range(24):
        v = value()
        if i == 2 and isinstance(v, int): v %= 40
        rows.append((n, i + 1, v))
code = "import Shelf.First\nopen LoomE3\npartial def sh : Value → String | .nat n => toString n | .tuple vs => \"⟨\" ++ \",\".intercalate (vs.map sh) ++ \"⟩\" | .case c j v => s!\"{c.name}.{j}({sh v})\"\n"
code += "".join(f"#eval IO.println s!\"R {{sh (First0{i}.answer {lean(v)})}} {{({p}).W}} {{({p}).C}}\"\n" for _, i, v in rows for p in ["(⟨4, 0⟩ : Pair)" if i == 5 else f"First0{i}.price {lean(v)}"])
p = subprocess.run(["lake", "env", "lean", "--stdin"], input=code, cwd=shelf, capture_output=True, text=True); out = [l.split() for l in p.stdout.splitlines() if l.startswith("R ")]
assert len(out) == len(rows), p.stdout[-800:]
def run(job):
    (n, i, v), (_, answer, w, c) = job; w, c = int(w), int(c); d = json.loads((shelf.parents[2] / f"examples/{n}/program.json").read_text()); d = d.get("start", d)
    pool, seen = d["pool"], {json.dumps(x): k for k, x in d["pool"].items()}
    def put(v):
        raw = v if isinstance(v, int) else ["tuple", [put(x) for x in v]] if isinstance(v, list) else ["case", v[0], v[1], v[2], put(v[3])]
        k = json.dumps(raw)
        if k not in seen: seen[k] = f"in{len(seen)}"; pool[seen[k]] = raw
        return seen[k]
    top = put(v); wrong = []; runs = 0
    ctx = {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0"}, "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"}
    for prof in ("a3b-pair", "a4-pair"):
        for W, C in [(w, c), (w - 1, c)] + ([(w, c - 1)] if c else []):
            ctx["descriptors"]["profile"] = prof; e = d["program"]["entry"]
            doc = {"batch": "p", "start": "s", "context": ctx, "pool": pool, "admissions": {"h": top}, "offered": ["h"], "builtin_pool": [], "grant": {"W": W, "C": C}, "declarations": d.get("declarations", []), "program": d["program"], "selection": [e, "entry", 1]}
            b = json.dumps(doc).encode(); q = subprocess.run([ev, "p/s", "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True); runs += 1
            if q.returncode: wrong.append((n, shown(v), q.stderr[-200:])); continue
            r = json.loads(q.stdout.splitlines()[-1])["projection"]
            want = {"result": int(answer) if answer.isdigit() else answer} if (W, C) == (w, c) else {"stop": {"axis": "work" if W < w else "construction"}}
            if any(r.get(k) != x for k, x in want.items()): wrong.append((n, shown(v), prof, W, C, want, str(r)[:200]))
    return runs, wrong
with ThreadPoolExecutor(2) as pool: res = list(pool.map(run, zip(rows, out)))
for _, w in res:
    for x in w[:1]: print("DIFFERENT", x)
print(f"{len(rows)} inputs, {sum(r for r, _ in res)} runs, {sum(len(w) for _, w in res)} different"); print({k: sum(isinstance(v, t) for _, _, v in rows) for k, t in (("numbers", int), ("tuples", list), ("cases", tuple))})
sys.exit(any(w for _, w in res))
