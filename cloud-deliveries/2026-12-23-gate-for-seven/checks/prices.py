"""`price` of plan_runs.py against the evaluator: work, construction and result of each of the seven operations. Mine, with other operands than the author's.
TREE=.. EV=.. python3 -B prices.py COUNT SEED"""
import json, random, sys
from concurrent.futures import ProcessPoolExecutor
import feed
import plan_runs as P


def ask(job):
    op, x, y = job
    lab = lambda v: v if type(v) is int else ["tuple", []]
    pool = dict(x=lab(x)); same = x == y
    if not same: pool["y"] = lab(y)
    d = dict(batch="R", start="r", pool=pool, builtin_pool=[], admissions=dict(h="x"), offered=["h"], grant=dict(W=10**7, C=10**6), declarations=[], selection=["d", "r", 1],
             program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], root="r", sites=dict(r=["prim", op, ["a", "b"]], a=["local", "d.p"], b=["literal", "x" if same else "y"])))),
             context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a4-pair"), export="b", program="P", schedule="no-external-interruption", scope="serial-root"))
    code, out, err = feed.evaluated(feed.a1_emit.written(d), "ordinary")
    rows = [json.loads(l) for l in out.splitlines()]; last = [r for r in rows if r["kind"] == "private-event"][-1]
    v = [P.EMPTY if type(z) is not int else z for z in (x, y)]
    w, c, r = P.price(op, v, None)
    if "stop" in last["terminal"]:
        return (op, x, y, "cut") if last["terminal"]["stop"]["axis"] == "work" and w > 10**7 - 3 else ("BAD", op, x, y, w)
    r = r() if callable(r) else r
    res = rows[-1]["projection"]["result"]
    plain = lambda z: z if type(z) is int else [plain(k) for k in z.parts]
    shown = json.dumps(res)
    good = last["event_debit"] == [w, c] and (all(str(z) in shown for z in ([r] if type(r) is int else r.parts)) if r is not P.NONE else "option" in shown)
    return (op, "equal") if good else ("BAD", op, x, y, last["event_debit"], [w, c], shown[:200])


if __name__ == "__main__":
    n, seed = map(int, sys.argv[1:]); r = random.Random(seed)
    edge = [0, 1, 2, 3, 7, 8, 31, 32, 33, 63, 64, 65, 255, 256, 2**31 - 1, 2**31, 2**32 + 1, 2**63, 2**64 - 1, 2**96, 2**128 - 1]
    number = lambda: r.choice(edge) if r.random() < .5 else r.getrandbits(r.choice((3, 9, 33, 70, 130)))
    jobs = [(r.choice(P.OF_E4), number(), number()) for _ in range(n)] + [(op, *xy) for op in P.OF_E4 for xy in (((), 3), (3, ()), ((), ()))]
    with ProcessPoolExecutor(3) as ex: got = list(ex.map(ask, jobs, chunksize=16))
    bad = [g for g in got if g[0] == "BAD"]
    print(len(got), "runs,", sum(g[-1] == "cut" for g in got), "cut for work on both sides, bad", len(bad), bad[:3])
