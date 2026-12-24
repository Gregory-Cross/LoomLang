"""shapes.py EVALUATOR: what program 14 does outside its table and on tables of a wrong shape. The last two runs start `read` and `change` themselves."""
import copy, json, subprocess, sys
from pathlib import Path
P = json.loads((Path(__file__).resolve().parents[3] / "examples/14-changing-table/program.json").read_text(encoding="utf-8"))
def way(ds):
    v = ("way", 0, [])
    for d in reversed(ds): v = ("way", d + 1, v)
    return v
def lst(xs):
    v = ("list", 0, [])
    for x in reversed(xs): v = ("list", 1, [*x, v])
    return v
leaf = lambda v: ("leaf", 0, v)
def run(x, entry="main", grant=20000):
    t = copy.deepcopy(P); pool = t["pool"]; n = {c: k for c, k in t["declarations"]}
    def put(v):
        k = f"i{len(pool)}"; node = v if isinstance(v, int) else ["case", v[0], n[v[0]], v[1], put(v[2])] if isinstance(v, tuple) else ["tuple", [put(w) for w in v]]
        same = next((q for q, w in pool.items() if w == node), None)
        if same is None: same = f"i{len(pool)}"; pool[same] = node
        return same
    if entry != "main":          # a program of one's own: gets its arguments out of a tuple and calls the definition
        ar = len(P["program"]["definitions"][entry]["parameters"]); s = {"go": ["call", entry, [f"a{i}" for i in range(ar)]]}
        for i in range(ar): s |= {f"a{i}": ["get", f"o{i}", f"n{i}"], f"o{i}": ["local", "own.x"], f"n{i}": ["literal", ("zero", "one", "two")[i]]}
        t["program"]["definitions"] = {"own": {"parameters": ["x"], "root": "go", "sites": s}, entry: t["program"]["definitions"][entry]}; t["program"]["entry"] = "own"
    ref = put(x); e = t["program"]["entry"]
    t.update(batch="R", start="r", admissions={"h0": ref}, offered=["h0"], grant={"W": grant, "C": grant}, selection=[e, t["program"]["definitions"][e]["root"], 1],
             context={"admission": "A0", "admission_map": "M0", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"}, "export": "b", "program": "P0", "schedule": "no-external-interruption", "scope": "serial-root"})
    b = json.dumps(t, ensure_ascii=False).encode()
    p = subprocess.run([sys.argv[1], "R/r", "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True)
    last = [json.loads(l) for l in p.stdout.splitlines()][-1:]
    return json.dumps(last[0].get("projection", last[0]), ensure_ascii=False)[:230] if last else p.stderr.decode()[:300]
print("two levels, place 7 of a table for n = 5 read:", run([2, lst([]), lst([[way([1, 3])]])]))
print("way too short, read:", run([2, lst([]), lst([[way([1])]])]))
print("way too long, read:", run([2, lst([]), lst([[way([1, 3, 0])]])]))
print("way too short, changed:", run([2, lst([[way([1]), 5]]), lst([])]))
print("way too long, changed:", run([2, lst([[way([1, 3, 0]), 5]]), lst([])]))
five = [leaf(1), leaf(2), leaf(3), leaf(4), leaf(5)]
print("a fork of five, read:", run([five, way([1])], "read"))
print("a fork of five, changed:", run([five, way([1]), 9], "change"))
print("a fork of one, changed:", run([[leaf(1)], way([0]), 9], "change"))
