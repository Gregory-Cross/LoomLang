"""The table as a tree with b branches; the way to a place is a chain of cases: way.0(empty) is the end, way.j(rest) goes to branch j-1.
table.py EVALUATOR RUST SHELF-PROGRAM.json  measures it beside the received program 14."""
import json, random, subprocess, sys, threading, concurrent.futures as cf, pathlib
sys.setrecursionlimit(100000); threading.stack_size(1 << 28)
def program(b):
    """Definitions written as nested lists; names of sites are given by the writer: ("name", form...)"""
    pool = {"empty": ["tuple", []], "zero": 0, "one": 1, "two": 2, "three": 3}
    for k in range(4, b): pool[f"n{k}"] = k
    num = ["zero", "one", "two", "three"] + [f"n{k}" for k in range(4, b)]
    pool["blank"] = ["case", "leaf", 1, 0, "zero"]
    defs = {}
    def flat(name, params, body=None, rules=None):
        sites = {}
        def go(e):
            s, k, *r = e; assert s not in sites, s; sites[s] = None
            if k in ("local", "literal"): sites[s] = [k, *r]
            elif k == "call": sites[s] = [k, r[0], [go(x) for x in r[1]]]
            elif k == "tuple": sites[s] = [k, [go(x) for x in r[0]]]
            elif k == "case": sites[s] = [k, r[0], r[1], go(r[2])]
            elif k == "prim": sites[s] = [k, r[0], [go(x) for x in r[1]]]
            elif k == "get": sites[s] = [k, go(r[0]), go(r[1])]
            elif k == "case_of": sites[s] = [k, go(r[0]), r[1], [[j, go(x)] for j, x in r[2]], go(r[3]) if r[3] else None]
            return s
        d = {"parameters": params}
        if rules is None: d["root"] = go(body)
        else: d["rules"] = [{"patterns": p, "body": go(x)} for p, x in rules]
        d["sites"] = sites; defs[name] = d
    var = lambda v: ["var", v]; con = lambda c, j, *p: ["con", c, j, list(p)]
    part = lambda s, x, i: (s, "get", (s + "_of", "local", x), (s + "_at", "literal", num[i]))
    flat("main", ["input"], ("go", "call", "reads", [("changed", "call", "writes", [("new", "call", "zeros", [part("levels", "main.input", 0), ("blank", "literal", "blank")]),
         part("changes", "main.input", 1)]), part("places", "main.input", 2), ("start", "literal", "zero")]))
    flat("zeros", ["levels", "tree"], ("look", "case_of", ("test", "prim", "compare", [("levels1", "local", "zeros.levels"), ("none_left", "literal", "zero")]), "order",
         [(1, ("done", "local", "zeros.tree"))], ("again", "call", "zeros", [("fewer", "prim", "sub", [("levels2", "local", "zeros.levels"), ("by_one", "literal", "one")]),
          ("fork", "tuple", [(f"tree{j}", "local", "zeros.tree") for j in range(b)])])))
    flat("writes", ["tree", "changes"], rules=[
        ([var("tree"), con("list", 0)], ("done", "local", "writes.r0.tree")),
        ([var("tree"), con("list", 1, var("cell"))], ("again", "call", "writes", [("next", "call", "change", [("tree1", "local", "writes.r1.tree"),
            part("way", "writes.r1.cell", 0), part("number", "writes.r1.cell", 1)]), part("rest", "writes.r1.cell", 2)]))])
    flat("reads", ["tree", "places", "sum"], rules=[
        ([var("tree"), con("list", 0), var("sum")], ("done", "local", "reads.r0.sum")),
        ([var("tree"), con("list", 1, var("cell")), var("sum")], ("again", "call", "reads", [("tree1", "local", "reads.r1.tree"), part("rest", "reads.r1.cell", 1),
            ("more", "prim", "add", [("sum1", "local", "reads.r1.sum"), ("found", "call", "read", [("tree2", "local", "reads.r1.tree"), part("way", "reads.r1.cell", 0)])])]))])
    flat("read", ["tree", "way"], rules=[([con("leaf", 0, var("number")), con("way", 0)], ("found", "local", "read.r0.number"))] +
        [([var("tree"), con("way", j + 1, var("rest"))], (f"go{j}", "call", "read", [part(f"branch{j}", f"read.r{j+1}.tree", j), (f"rest{j}", "local", f"read.r{j+1}.rest")])) for j in range(b)])
    flat("change", ["tree", "way", "number"], rules=[([con("leaf", 0, var("old")), con("way", 0), var("number")], ("leaf", "case", "leaf", 0, ("new_number", "local", "change.r0.number")))] +
        [([var("tree"), con("way", j + 1, var("rest")), var("number")], (f"fork{j}", "tuple", [
            (f"new{j}", "call", "change", [part(f"old{j}", f"change.r{j+1}.tree", j), (f"rest{j}", "local", f"change.r{j+1}.rest"), (f"number{j}", "local", f"change.r{j+1}.number")])
            if i == j else part(f"keep{j}_{i}", f"change.r{j+1}.tree", i) for i in range(b)])) for j in range(b)])
    return {"program": {"entry": "main", "definitions": defs}, "declarations": [["leaf", 1], ["way", b + 1], ["list", 2]], "builtin_pool": [], "pool": pool}
def install(t, v):
    pool = dict(t["pool"]); names = {}
    def key(e): return e if isinstance(e, int) else (("tuple",) + tuple(e[1]) if e[0] == "tuple" else tuple(e))
    for k, e in pool.items(): names[key(e)] = k
    def put(e):
        k = key(e)
        if k not in names: names[k] = f"in{len(pool)}"; pool[names[k]] = e
        return names[k]
    cnt = {**dict(t["declarations"]), "option": 2}
    def go(v):
        if isinstance(v, int): return put(v)
        if isinstance(v, tuple) and v and isinstance(v[0], str): return put(["case", v[0], cnt[v[0]], v[1], go(v[2])])
        return put(["tuple", [go(x) for x in v]])
    return pool, go(v)
def levels(b, n):
    k = 0
    while b ** k < n: k += 1
    return k
def way(b, k, i):
    w = ("way", 0, ())
    for _ in range(k): w = ("way", i % b + 1, w); i //= b
    return w
def chain(rows):
    out = ("list", 0, ())
    for r in reversed(rows): out = ("list", 1, tuple(r) + (out,))
    return out
def start(t, v, W=10**12, C=10**12):
    pool, ref = install(t, v)
    return {"batch": "shelf", "start": "t", "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"}, "export": "b", "program": "P",
        "schedule": "no-external-interruption", "scope": "serial-root"}, "pool": pool, "admissions": {"input": ref}, "offered": ["input"], "grant": {"W": W, "C": C}, "declarations": t["declarations"],
        "program": t["program"], "selection": ["main", "go", 1], "builtin_pool": []}
def inputs(n):                       # the measuring input of the received report: n changes in mixed order, then n reads
    r = random.Random(n); w = list(range(n)); r.shuffle(w); q = list(range(n)); r.shuffle(q)
    return [(p, k + 1) for k, p in enumerate(w)], q
def mine(b, n): ws, qs = inputs(n); k = levels(b, n); return start(program(b), (k, chain([(way(b, k, p), v) for p, v in ws]), chain([(way(b, k, q),) for q in qs])))
def raw(d): return json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
def rust(exe, d):
    p = subprocess.run([exe], input=raw(d), capture_output=True); assert p.returncode == 0, p.stderr[:300]
    return json.loads(p.stdout)
def reference(exe, d):
    data = raw(d); p = subprocess.Popen([exe, "shelf/t", "ordinary", "program-stdin", str(len(data))], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    threading.Thread(target=lambda: (p.stdin.write(data), p.stdin.close()), daemon=True).start(); size = lines = 0
    for l in p.stdout:
        size += len(l); lines += 1; last = l
        if b'"committed_pair"' in l: paid = l
    p.wait(); return json.loads(last)["projection"].get("result"), json.loads(paid)["committed_pair"], lines, size
def main():
    ref, ru, old = sys.argv[1:4]; old = json.loads(pathlib.Path(old).read_text())
    def oldstart(n): ws, qs = inputs(n); return start(old, (n, tuple(ws), tuple(qs)))
    jobs = [(f"b={b}", n, mine(b, n)) for b in (2, 3, 4, 5, 8, 16) for n in (4, 16, 64, 256, 1024)] + [("received", n, oldstart(n)) for n in (4, 16, 64, 256, 1024)]
    def one(j):
        name, n, d = j; r = rust(ru, d); p = r["paid"]; p = [p["work"], p["construction"]]; assert r["result"] == n * (n + 1) // 2, (name, n, r)
        big = n > 256 or (name == "received" and n > 64) or name not in ("b=4", "received"); q = None if big else reference(ref, d)
        assert q is None or (q[0], q[1]) == (r["result"], p); return name, n, *p, "" if q is None else f"{q[2]} lines, {q[3]} bytes, same in both evaluators"
    with cf.ThreadPoolExecutor(4) as ex:
        for r in ex.map(one, jobs): print(*r, flush=True)
if __name__ == "__main__": t = threading.Thread(target=main); t.start(); t.join()
