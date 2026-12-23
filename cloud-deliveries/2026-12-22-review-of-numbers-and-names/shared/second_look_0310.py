"""Second look at 0310 by the coordinator, all on the reference evaluator.  python3 -B second_look_0310.py REF AUTHOR_FOLDER PART   (PART 1, 2, 3, 4 = planted fault for 2; can run side by side)
1. the author's own program on 300 random pairs against Python fractions. 2. the reader's quotient checker (0310/variants.py): is a wrong claim ever accepted?
3. prices of calculator and quotient checker on random coprime sums of 64 bits."""
import concurrent.futures as cf, itertools, json, math, os, random, sys
from fractions import Fraction as Q
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + "/../0310"]
import ref, variants
R, F, PART = sys.argv[1:4]; A = json.load(open(F + "/EXAMPLE-add.json")); P, D = variants.build(A)
Z = lambda z: ("c", "zrow", 0, z) if z >= 0 else ("c", "zrow", 1, -z - 1)
SIZE = dict(map(tuple, D)); SIZE["option"] = 2
def start(prog, decl, value):
    pool = {k: v for k, v in A["pool"].items() if k in ("zero", "one", "two", "three", "four", "five", "empty")}; have = {json.dumps(v): k for k, v in pool.items()}
    def put(v):
        if isinstance(v, int): e = v if v < 2**53 else ["natural", v.bit_length(), bin(v)[:1:-1]]
        elif v and v[0] == "c": e = ["case", v[1], SIZE[v[1]], v[2], put(v[3])]
        else: e = ["tuple", [put(x) for x in v]]
        name = have.setdefault(json.dumps(e), "x%d" % len(have)); pool[name] = e; return name
    top = put(value); d = dict(A, program=prog, declarations=decl, pool=pool, admissions={"input": top}, grant={"W": 10**13, "C": 10**13})
    x, out, err = ref.run(R, d); assert x == 0, err
    e, last = (json.loads(l) for l in out.rstrip().rsplit(b"\n", 2)[-2:]); assert e["kind"] == "private-event"  # these programs end with a paid event
    return last["projection"]["result"], tuple(e["committed_pair"])
fr = lambda q: (Z(q.numerator), q.denominator)
text = lambda q: "qout.0(⟨zrow.%d(%d),%d⟩)" % (*Z(q.numerator)[2:], q.denominator)
def qlist(qs):
    l = ("c", "option", 0, ())
    for v in qs: l = ("c", "option", 1, (v, l))
    return l
def euclid(n, d):
    q = []
    while d: q.append(n // d); n, d = d, n % d
    return q
def fold(qs):
    x, y = 1, 0
    for v in reversed(qs): x, y = v * x + y, x
    return x, y
cmd = lambda f, *a: ("c", "vcmd", variants.INDEX[f], tuple(a))
top = A["pool"][A["admissions"]["input"]]
if __name__ == "__main__":
    r = random.Random(11); W = cf.ThreadPoolExecutor(2)
    if PART == "1":
        rq = lambda w: Q(r.randint(-2**w, 2**w), r.randint(1, 2**w)); pairs = [(rq(w), rq(w)) for w in (2, 6, 20) for _ in range(100)]
        got = list(W.map(lambda p: start(A["program"], A["declarations"], ("c", "qcmd", top[3], (fr(p[0]), fr(p[1]))))[0], pairs))
        print("author's sum, 300 pairs, different:", sum(g != text(a + b) for g, (a, b) in zip(got, pairs)), "| planted (difference expected instead):", sum(g != text(a - b) for g, (a, b) in zip(got, pairs)))
        x = Q(-5, 4), Q(-5, 6); print("author's sum -5/4 + -5/6:", start(A["program"], A["declarations"], ("c", "qcmd", top[3], (fr(x[0]), fr(x[1])))))
    if PART in "24":
        jobs = []
        for a, b in ((Q(1, 2), Q(1, 2)), (Q(-1, 2), Q(1, 6)), (Q(1, 2), Q(-1, 2)), (Q(3, 4), Q(5, 4)), (Q(1, 3), Q(1, 2))):
            rn, rd = a.numerator * b.denominator + b.numerator * a.denominator, a.denominator * b.denominator
            for n, d, g in itertools.product(range(-5, 6), range(0, 7), (0, 1, 2, 4, 6, 12, 16)):
                near = a + b == (Q(n, d) if d else None) or (rn, rd) == (g * n, g * d)
                if not near and r.random() > .12: continue
                for qs in {tuple(euclid(abs(n), d)), tuple(euclid(abs(a + b).numerator, (a + b).denominator)), (abs(n),), (0, 1, 1)}:
                    want = int(d > 0 and Q(n, d) == a + b and math.gcd(n, d) == 1 and (rn, rd) == (g * n, g * d) and fold(qs) == (abs(n), d)); jobs.append((a, b, n, d, g, qs, want))
        if PART == "2": ans = list(W.map(lambda j: start(P, D, cmd("q_cq_m", fr(j[0]), fr(j[1]), (Z(j[2]), j[3]), j[4], qlist(j[5])))[0], jobs))
        if PART == "2": sys.exit(print("quotient checker:", len(jobs), "claims,", sum(j[6] for j in jobs), "right; wrongly accepted", sum(a == 1 and not j[6] for a, j in zip(ans, jobs)), "wrongly refused", sum(a != 1 and j[6] for a, j in zip(ans, jobs))))
        B = json.loads(json.dumps(P)); G = B["definitions"]["q_cq_m"]["sites"]; k = next(k for k, v in G.items() if v[0] == "call" and v[1].startswith("q_fold"))  # planted: no fold, c is believed
        for q in G[k][2]: del G[q]
        G.update({k: ["tuple", ["pa", "pb"]], "pa": ["call", "size", ["pc"]], "pc": ["get", "pd", "pe"], "pd": ["local", "q_cq_m.c"], "pe": ["literal", "zero"], "pb": ["get", "pf", "pg"], "pf": ["local", "q_cq_m.c"], "pg": ["literal", "one"]})
        some = [j for j in jobs if j[3] and Q(j[2], j[3]) == j[0] + j[1] and not j[6]]
        print("planted (quotients not looked at):", len(some), "wrong claims of the right value, wrongly accepted", sum(a == 1 for a in W.map(lambda j: start(B, D, cmd("q_cq_m", fr(j[0]), fr(j[1]), (Z(j[2]), j[3]), j[4], qlist(j[5])))[0], some)))
    if PART == "3":
        wins = []
        while len(wins) < 12:
            a, b = (Q(r.getrandbits(64) - 2**63, r.getrandbits(64) | 1) for _ in "ab")
            if math.gcd(a.denominator, b.denominator) > 1: continue
            s = a + b; k = start(P, D, cmd("q_cq_m", fr(a), fr(b), fr(s), 1, qlist(euclid(abs(s.numerator), s.denominator)))); c = start(A["program"], A["declarations"], ("c", "qcmd", top[3], (fr(a), fr(b))))
            assert k[0] == 1 and c[0] == text(s); wins.append((k[1][0] / c[1][0], k[1][1] / c[1][1]))
        print("64 bits, g=1, 12 sums: checker/calculator W %.2f..%.2f  C %.2f..%.2f" % (min(wins)[0], max(wins)[0], min(w[1] for w in wins), max(w[1] for w in wins)))
