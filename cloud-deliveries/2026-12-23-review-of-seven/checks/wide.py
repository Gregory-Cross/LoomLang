"""wide.py EVALUATOR [write] : wide operands, checked against Python's integers and the prices in cross.py. 'write' saves the starts of wide/."""
import json, random, sys, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from cross import row, bits, ask
rnd = random.Random("wide"); ones = lambda n: 2 ** n - 1
P = [("mul", ones(n), ones(n) - k) for n in (16, 32, 64, 65, 66, 67, 68, 100, 200, 300) for k in (0, 2)] + [("divmod", ones(a), ones(b) - k) for a, b in ((200, 100), (300, 7), (130, 129), (300, 299), (257, 64)) for k in (0, 1, 2 ** (b - 2))]
P += [("divmod", rnd.getrandbits(300), rnd.getrandbits(rnd.randrange(2, 300)) + 1) for _ in range(30)] + [("mul", rnd.getrandbits(260), rnd.getrandbits(250)) for _ in range(10)]
P += [(op, rnd.getrandbits(300), rnd.getrandbits(n)) for op in ("and", "or", "xor") for n in (300, 299, 150, 70)] + [("shl", rnd.getrandbits(300), s) for s in (63, 64, 65, 1000)] + [("shr", rnd.getrandbits(300), s) for s in (1, 62, 63, 64, 200, 299, 300, 511)]
def doc(n, op, x, y):
    pool = {"x": x} if x == y else {"x": x, "y": y}
    return dict(batch="WIDE", start="%s-%d" % (op, n), context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a4-pair"), export="b", program="P", schedule="no-external-interruption", scope="serial-root"), pool=pool, admissions={"h": "x"}, offered=["h"],
      grant=dict(W=10 ** 7, C=10 ** 4), declarations=[], program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], root="r", sites=dict(a=["local", "d.p"], b=["literal", "x" if x == y else "y"], r=["prim", op, ["a", "b"]])))), selection=["d", "r", 1], builtin_pool=[])
def one(a):
    n, (op, x, y) = a; d = doc(n, op, x, y); code, out, err = ask(sys.argv[1], d, "ordinary")
    if code: return "%s exit %d %s" % (d["start"], code, err[:80])
    e = json.loads(out.splitlines()[-2]); w, c, v, k = row(op, x, y, 10 ** 7 - 3); st = e["fragments"][-2]
    nums = [st] if op != "divmod" or "natural_stages" not in st else st["natural_stages"]; want = [v] if isinstance(v, int) else list(v[1:])
    if e["attempted_debit"] != [w, c] or ("natural" in nums[0] and [(s["natural"], s["binary_digits"], s["width"]) for s in nums] != [(z, bin(z)[2:], bits(z)) for z in want]): return "%s DIFFERENT %d x %d digits" % (d["start"], bits(x), bits(y))
if __name__ == "__main__":
    if sys.argv[2:] == ["write"]: (Path(__file__).resolve().parent.parent / "wide/starts.jsonl").write_text("".join(json.dumps(doc(n, *p), sort_keys=True, separators=(",", ":")) + "\n" for n, p in enumerate(P)))
    with ThreadPoolExecutor(4) as t: bad = [r for r in t.map(one, enumerate(P)) if r]
    print("wide starts", len(P), "wrong", len(bad), bad[:4]); sys.exit(bool(bad))
