"""seven.py CLONE EVALUATOR OUT: 200 inputs of program 07 drawn with a fixed seed; the reference evaluator's ending and price for each,
beside those of a formula written from docs/start/SHEET.md. Writes OUT.tsv and OUT.lean (the same inputs as Lean values).
--fault N plants one error in the formula: it must then report differences."""
import importlib.util, random, sys, hashlib, tempfile, json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
clone, ev, out = map(Path, sys.argv[1:4]); fault = int(sys.argv[5]) if sys.argv[4:5] == ["--fault"] else 0
spec = importlib.util.spec_from_file_location("run", clone / "examples/run.py"); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
t, _ = R.read(clone / "examples/07-exact-difference/program.json")
rnd = random.Random(20261224)
num = lambda: rnd.choice([0, 1, 2, 3, rnd.randrange(16), rnd.randrange(256), rnd.randrange(2**32), 2**rnd.randrange(200), 2**rnd.randrange(1, 200) - 1, rnd.getrandbits(300)])
def case(d): c, k = rnd.choice([("option", 2), ("order", 3), ("truth", 2)]); return {"case": c, "number": rnd.randrange(k), "payload": value(d - 1) if rnd.random() < .5 else []}
def value(d):
    r = rnd.random()
    return num() if d <= 0 or r < .4 else case(d) if r < .7 else [value(d - 1) for _ in range(rnd.randrange(4))]
other = lambda: case(2) if rnd.random() < .5 else [value(1) for _ in range(rnd.randrange(4))]
inputs = []
def add(kind, make, n):
    k = 0
    while k < n:
        x = make()
        if not any(R.raw(x) == R.raw(y) for _, y in inputs): inputs.append((kind, x)); k += 1
def pair(rel):
    a, b = num(), num()
    if rel == "=": return [a, a]
    while a == b: b = num()
    return [max(a, b), min(a, b)] if rel == ">" else [min(a, b), max(a, b)]
add("a > b", lambda: pair(">"), 30); add("a = b", lambda: pair("="), 12); add("a < b", lambda: pair("<"), 20)
add("two numbers and more", lambda: pair(rnd.choice("<=>")) + [value(2) for _ in range(rnd.randrange(1, 3))], 18)
add("number, other", lambda: [num(), other()], 25); add("other, number", lambda: [other(), num()], 25); add("other, other", lambda: [other(), other()], 20)
add("one field", lambda: [value(2)], 15); add("no tuple: number", num, 14); add("no tuple: case", lambda: case(2), 20); add("no field", lambda: [], 1)
assert len(inputs) == 200
bits = lambda n: max(1, n.bit_length()); isn = lambda v: type(v) is int; h = lambda v: bits(v) if isn(v) else 1
NONE = {"case": "option", "number": 0, "payload": []}
def get(x, i): return (x[i], 2 + bits(i)) if type(x) is list and i < len(x) else (NONE, h(x) + bits(i) + (2 if fault == 1 else 1))
def show(v):
    if isn(v): return str(v)
    if type(v) is dict: return f"{v['case']}.{v['number']}({show(v['payload'])})"
    return "⟨" + ",".join(map(show, v)) + "⟩"
js = lambda v: v if isn(v) else show(v)
def formula(x):
    a, w0 = get(x, 0); b, w1 = get(x, 1); W, C = 10 + w0 + w1, 0
    if isn(a) and isn(b):
        c, d = bits(a), bits(b); p = bits(2 * (c + d + 2)); W += c + d + 4 + 4 * p + (2 * max(c, d) if c == d else 0); C += 2; q = (a > b) - (a < b) + 1
        if q == 1 and fault != 2: W += 1
        if q == 2: W += 2 + 2 * c + d + 2 * (max(c, d) + 1) + 4 * p; C += bits(a - b)
        if q: return {"result": a - b}, [W, C]
        o = {"case": "order", "number": 0, "payload": []}
    else: W += h(a) + h(b) + (1 if fault != 3 else 0); o = NONE
    return {"failure": {"held": [], "payload": {"arguments": [js(o), js(a), js(b)], "definition": "minus"}}}, [W, C]
image = hashlib.sha256(ev.read_bytes()).hexdigest()
def ask(i):
    doc, b, _ = R.make_start(t, "value", {"data": inputs[i][1], "grant": {"W": 100000, "C": 10000}})
    o, e, rc, caps, _ = R.acquire(ev, image, Path(tempfile.gettempdir()) / f"loom-seven-{i % 4}.lock", doc, b)
    assert rc == 0 and not caps and not e, (inputs[i], rc, caps, e[:200])
    end, paid, _ = R.observe(o, doc); return end, paid
def lean(v):
    if isn(v): return f".nat {v}"
    if type(v) is dict: k = {"option": 2, "order": 3, "truth": 2}[v["case"]]; return f".case ⟨\"{v['case']}\", {k}⟩ {v['number']} ({lean(v['payload'])})"
    return ".tuple [" + ", ".join(map(lean, v)) + "]"
def lend(e):
    if "result" in e: return f"R {e['result']}"
    return "F " + ";".join(map(str, e["failure"]["payload"]["arguments"]))
with ThreadPoolExecutor(4) as pool: got = list(pool.map(ask, range(200)))
bad = Counter(); kinds = Counter(); rows = []
for (kind, x), (end, paid) in zip(inputs, got):
    e, p = formula(x); same = R.raw(e) == R.raw(end) and p == paid
    kinds[(kind, "result" if "result" in end else "failure")] += 1; bad[kind] += not same
    rows.append(f"{kind}\t{show(x)}\t{lend(end)}\t{paid[0]}\t{paid[1]}\t{'same' if same else 'OTHER ' + lend(e) + ' ' + str(p)}")
if not fault:
    out.with_suffix(".tsv").write_text("kind\tinput\tending of the evaluator\twork\tconstruction\tformula\n" + "\n".join(rows) + "\n", encoding="utf-8")
    # The Lean side: its own `answer` and `price` must give the evaluator's lines.
    L = ["import Shelf.Difference", "open LoomE3 ShelfDifference", "partial def sh : Value → String", "  | .nat n => toString n", "  | .tuple vs => \"⟨\" ++ \",\".intercalate (vs.map sh) ++ \"⟩\"",
         "  | .case c j v => s!\"{c.name}.{j}({sh v})\"", "def line (x : Value) : String := (match answer x with | .returned v => \"R \" ++ sh v | .failed 1 vs => \"F \" ++ \";\".intercalate (vs.map sh) | _ => \"?\") ++ s!\"\\t{(price x).W}\\t{(price x).C}\"",
         "def inputs : List Value := ["] + [f"  {lean(x)}," for _, x in inputs[:-1]] + [f"  {lean(inputs[-1][1])}]"] + ["#eval inputs.forM fun x => IO.println (\"> \" ++ line x)"]
    out.with_suffix(".lean").write_text("\n".join(L) + "\n", encoding="utf-8")
for k, n in sorted(kinds.items()): print(n, *k, sep="\t")
print(f"{200 - sum(bad.values())} of 200 the same: ending and price"); sys.exit(bool(sum(bad.values())))
