"""Every operation on every pair of the edge numbers, at every way out: images against the evaluator, whole records. grid.py MODE SHARD/SHARDS [OPS]"""
import collections, json, random, sys, rc
from price import *
sys.set_int_max_str_digits(0)
R = random.Random(20261223)
E = [0, 1, 2, 3, 5, 8, 29, 30, 31, 32, 33, 60, 61, 63, 64, 65, 100, 2**30 - 1, 2**30, 2**30 + 1, 2**31 - 1, 2**31, 2**32 - 1, 2**32, 2**32 + 1, 2**60 - 1, 2**60, 2**60 + 1,
     2**61 - 1, 2**63, 2**64 - 1, 2**64, 2**64 + 1, 2**96 - 1, 2**128 - 2**32, 2**128 + 1, R.getrandbits(200) | 1 << 199, R.getrandbits(1000) | 1 << 999, (2**32 - 1) << 65 | 7]
TUP = ["tuple", []]
def start(op, x, y, W, C, schedule="no-external-interruption"):
    """d(p) = op(get(p,0), get(p,1)). Six payments of 11 work before the operation, 3 for a tuple's header each."""
    pool, name = {}, {}
    for v in (0, 1):  pool[f"k{v}"] = v; name[v] = f"k{v}"
    for v in (x, y):
        if v not in name: name[v] = f"v{len(name)}"; pool[name[v]] = v
    pool["in"] = ["tuple", [name[x], name[y]]]
    sites = dict(n=["prim", op, ["g0", "g1"]], g0=["get", "p0", "i0"], p0=["local", "d.p"], i0=["literal", "k0"], g1=["get", "p1", "i1"], p1=["local", "d.p"], i1=["literal", "k1"])
    return json.dumps(dict(batch="RG", start="s", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a4-pair"), export="b", program="P", schedule=schedule, scope="serial-root"),
        pool=pool, admissions=dict(h="in"), offered=["h"], builtin_pool=[], grant=dict(W=W, C=C), declarations=[], program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], root="n", sites=sites))), selection=["d", "n", 1]), separators=(",", ":")).encode()
BASE = 11
def ways(op, x, y):
    row, w, c = price(op, x, y)
    stop = lambda after: dict(selection=["d", "n", 1], after=after, cause="t")
    W, C = BASE + w, c
    if c <= 3000:
        yield "exact", W, C, None
        yield "commit", W, C, stop("commit")
        if (x + y) % 3 == 0: yield "more", W + 5, C + 5, None
    if w < 2**200:
        yield "work", W - 1, C, None
        yield "both", W - 1, C - 1, None
        yield "work, C 0", W - 1, 0, None
        yield "hold, refused", W - 1, C, stop("hold")
        if op != "shl" or bits(y) <= 200:
            yield "construction", W, C - 1, None
            yield "C 0", W, 0, None
            yield "hold", W, C, stop("hold")
    yield "before", W if w < 2**200 else 50, C, stop("before-quote")
    if op == "shl" and x and bits(y) >= 3:
        a, b = bits(x), bits(y)
        if b <= 210:
            for d in (-1, 0):
                for C in (0, 1, a + 2**(b-1) - 1, a + 2**(b-1), a + 2**b - 2, a + 2**b - 1, 2**b): yield f"threshold {d}", BASE + 2**(b-2) + d, C, None
        yield "certified", BASE, 7, None
    yield "price of nothing", BASE, 0, None
def judge(image, raw, observer):
    code, out, err, live, _ = rc.run(image, rc.offer(raw, observer))
    ec, eo, ee = rc.evaluator(raw, observer)
    bad = rc.clean(live)
    if ec: return "evaluator " + str(ec), [ee[:200], code]
    if code == 0 and out == eo:
        end = json.loads(out.splitlines()[-1])["projection"]
        return "match, " + ("result" if "result" in end else end["stop"].get("axis") or "interrupted"), bad
    if code == 3 and eo.startswith(out) and (out.endswith(b"\n") or not out): return "incomplete: " + err.splitlines()[0].split(" at ")[0], bad
    return "DIFFERENT", [code, err[:200], rc.first_difference(out, eo)]
if __name__ == "__main__":
    mode, (k, n), ops = sys.argv[1], map(int, sys.argv[2].split("/")), sys.argv[3].split(",") if len(sys.argv) > 3 else OPS
    count, ends = collections.Counter(), collections.Counter(); i = 0
    for op in ops:
        image, _ = rc.build(start(op, 1, 1, 1, 1), mode)
        for x in E:
            for y in E:
                i += 1
                if i % n != k: continue
                for name, W, C, stop in ways(op, x, y):
                    raw = start(op, x, y, W, max(C, 0), stop or "no-external-interruption")
                    said, bad = judge(image, raw, "ordinary" if (i + W) % 2 else "linked-exact")
                    due = {"exact": "result", "commit": "interrupted", "more": "result", "work": "work", "both": "work", "work, C 0": "work", "hold, refused": "work", "construction": "construction", "C 0": "construction", "hold": "interrupted", "before": "interrupted",
                           "certified": "work", "price of nothing": "work"}.get(name)
                    if due and said.startswith("match") and said != "match, " + due: bad = [*bad, "the reviewer expected " + due]
                    if said.startswith("incomplete") and not (said.endswith("quote capacity") and op == "shl" and bits(y) > 62): bad = [*bad, "the reviewer expected no such limit"]
                    count[op, said] += 1; ends[name.split(" ")[0], said] += 1
                    if bad: print("BAD", op, hex(x), hex(y), name, said, bad, flush=True)
    for key, v in sorted(count.items()): print("op", *key, v)
    for key, v in sorted(ends.items()): print("way", *key, v)
