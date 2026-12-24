"""limits.py EVALUATOR : the evaluator's own limit of 8,000,000 binary digits, where a4_ends.py --reference doesn't look: before, at and after a planned stop, and
for each kind of row. Expected answers are from E4-e: the limit comes after a refusal, a stop before the quote and a stop at hold, and before one at commit."""
import sys, json, subprocess, time, resource
from concurrent.futures import ThreadPoolExecutor
sys.set_int_max_str_digits(0); EXE = sys.argv[1]; N = 8000000
def doc(op, x, y, sched=None, W=10**30, C=10**30):
    d = dict(batch="R", start="limit", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a4-pair"), export="b", program="P",
             schedule=dict(selection=["d", "r", 1], after=sched, cause="tea") if sched else "no-external-interruption", scope="serial-root"), pool=dict(x=x, y=y) if x != y else dict(x=x),
             admissions=dict(h="x"), offered=["h"], builtin_pool=[], grant=dict(W=W, C=C), declarations=[], program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], root="r",
             sites=dict(r=["prim", op, ["a", "b"]], a=["local", "d.p"], b=["literal", "y" if x != y else "x"])))), selection=["d", "r", 1])
    return json.dumps(d, separators=(",", ":")).encode()
wide = lambda n, low=1: ["natural", n, str(low) + "0" * (n - 2) + "1"]
CASES = [("shl, one digit over", doc("shl", 1, N), 4, 3), ("the same, planned stop before the quote", doc("shl", 1, N, "before-quote"), 0, 5), ("the same, planned stop at hold", doc("shl", 1, N, "hold"), 0, 5),
         ("the same, planned stop at commit", doc("shl", 1, N, "commit"), 4, 3), ("the same, no construction left", doc("shl", 1, N, None, 10**30, 10), 0, 5), ("the same, no work left", doc("shl", 1, N, None, 1000), 0, 5)]
WIDE = [("short division, remainder one over", doc("divmod", wide(3000), wide(4000)), 0, 5)]
def one(c):
    name, b, code, lines = c; t = time.time()
    try: p = subprocess.run([EXE, "R/limit", "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True, timeout=60); got = (p.returncode, p.stdout.count(b"\n")); w = p.stderr.decode()[:150].strip()
    except subprocess.TimeoutExpired: got, w = ("no end in 60 s", 0), ""
    return name, got, (code, lines), w, time.time() - t
bad = 0
with ThreadPoolExecutor(3) as ex:
    for name, got, due, w, t in ex.map(one, CASES + WIDE): bad += got != due; print("ok  " if got == due else "BAD ", name, got, "due", due, w, "%.1f s" % t)
sys.exit(bool(bad))
