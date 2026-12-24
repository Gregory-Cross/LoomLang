"""What an addition of two numbers with signs costs today, with the definitions add and mixed of shelf program 12
(row 0 holds 0,1,2.., row 1 holds -1,-2,-3.. as 0,1,2..), run in the reference evaluator, against the draft's row iadd.
usage: python3 today.py EVALUATOR_BUILD SHELF"""
import json, pathlib, subprocess, sys
D = json.loads((pathlib.Path(sys.argv[2]) / "12-irreducible-polynomial" / "program.json").read_text(encoding="utf-8"))
bits = lambda n: max(1, abs(n).bit_length())
def draft(x, y):
    a, b = bits(x), bits(y); m = max(a, b); p = bits(4 * (a + b + 2))
    return [a + b + (m + 2) + 8 * p + 4 * (m + 1) + 2, bits(x + y) + 1]
def run(x, y):
    pool = dict(D["pool"]); inv = {json.dumps(v): k for k, v in pool.items()}
    def put(v):
        k = json.dumps(v)
        if k not in inv: inv[k] = f"in{len(pool)}"; pool[inv[k]] = v
        return inv[k]
    row = lambda n: put(["case", "zrow", 2, 0 if n >= 0 else 1, put(n if n >= 0 else -n - 1)])
    at = put(["tuple", [row(x), row(y)]]); defs = {k: D["program"]["definitions"][k] for k in ("add", "mixed")}
    defs["main"] = dict(parameters=["p"], root="c", sites=dict(c=["call", "add", ["l", "r"]], l=["get", "p1", "i"], r=["get", "p2", "j"],
        p1=["local", "main.p"], p2=["local", "main.p"], i=["literal", put(0)], j=["literal", put(1)]))
    doc = dict(batch="signs", start="s", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a4-pair"),
        export="b", program="P", schedule="no-external-interruption", scope="serial-root"), pool=pool, admissions=dict(h=at), offered=["h"], builtin_pool=[],
        grant=dict(W=10**6, C=10**6), declarations=[["zrow", 2]], program=dict(entry="main", definitions=defs), selection=["main", "c", 1])
    b = json.dumps(doc).encode()
    p = subprocess.run([sys.argv[1] + "/evaluator", "signs/s", "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True)
    assert p.returncode == 0, p.stderr
    rows = [json.loads(q) for q in p.stdout.splitlines()]; ev = [q for q in rows if q["kind"] == "private-event"]
    call = next(q for q in ev if q["site"] == "main.c")           # the price of the call and of all that it does
    return [ev[-1]["committed_pair"][i] - call["committed_pair"][i] + (1 if i == 0 else 0) for i in (0, 1)], rows[-1]["projection"]["result"]
for x, y in ((3, 4), (3, -4), (-3, -4), (4, -4), (-255, 255), (2**99, -(2**99) + 1), (2**99, 2**99), (-(2**99), -(2**99))):
    now, res = run(x, y); print(f"{x} + {y}: today {now}, draft {draft(x, y)}", (json.dumps(res) if abs(x) < 300 else "")[:150])
