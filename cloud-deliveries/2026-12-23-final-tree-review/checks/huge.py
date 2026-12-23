"""huge.py OP A B SEED : one operation on long numbers with a long time for the evaluator, against the image, both by digests, and against Python's own arithmetic."""
import sys, os, time, json
sys.argv, args = [sys.argv[0], sys.argv[1]], sys.argv[1:]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "big.py")).read().split("for a,b in")[0]; exec(src)
a, b, seed = map(int, args[1:]); rng = random.Random(seed); x = rng.getrandbits(a) | 1 << a-1; y = rng.getrandbits(b) | 1 << b-1
d = doc(x, y, "huge%d" % seed); t = time.time(); e = both.evaluated(d, "ordinary", 1500); t1 = time.time() - t; c = both.compiled(both.image(d, "production"), d, "ordinary", 60)
last = [json.loads(l) for l in c[1].splitlines()]; ev = next(r for r in last if r.get("event") == op)["fragments"][-1]["publication"]
own = [divmod(x, y)] if op == "divmod" else [x * y]; got = [tuple(int(n["binary_digits"], 2) for n in ev["natural_stages"])] if op == "divmod" else [int(ev["binary_digits"], 2)]
print(op, a, b, "evaluator", e[0], "%.0f s" % t1, both.difference(e, c)[:200] or "equal", "Python agrees" if own == got else "PYTHON DIFFERS", flush=True)
