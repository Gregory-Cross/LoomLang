"""unpaid.py EVALUATOR : no work that isn't paid. Two operands of N binary digits, an allowance far below the price: how long, against the same start that only reads them?"""
import sys, json, subprocess, time
sys.set_int_max_str_digits(0); EXE = sys.argv[1]; N = 30000
def run(op, C=10, W=5000):
    n = lambda k: ["natural", N, "01" * (N // 2 - 1) + ("0" if k else "1") + "1"]
    sites = dict(a=["local", "d.p"], b=["literal", "y"]); sites["r"] = ["prim", op, ["a", "b"]] if op else ["let", "a", "b"]
    d = dict(batch="R", start="u", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a4-pair"), export="b", program="P", schedule="no-external-interruption", scope="serial-root"),
             pool=dict(x=n(0), y=n(1)), admissions=dict(h="x"), offered=["h"], builtin_pool=[], grant=dict(W=W, C=C), declarations=[], program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], root="r", sites=sites))), selection=["d", "r" if op else "a", 1])
    b = json.dumps(d, separators=(",", ":")).encode(); best = 9e9
    for _ in range(3):
        t = time.time(); p = subprocess.run([EXE, "R/u", "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True, timeout=60); best = min(best, time.time() - t)
    L = [json.loads(x) for x in p.stdout.splitlines()]; e = [x for x in L if op and x.get("event") == op]
    return p.returncode, (e[0]["terminal"]["stop"].get("axis"), e[0]["requested"][0]) if e else p.stderr[:80], best
base = run(None); print("only read", base); bad = 0
for op in ("add", "mul", "divmod", "shl", "shr", "and", "or", "xor"):
    r = run(op); slow = r[2] > base[2] + .25; bad += slow or r[1][0] != "work"; print("%-7s" % op, r[0], r[1], "%.3f s" % r[2], "SLOW" if slow else "")
sys.exit(bool(bad))
