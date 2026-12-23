"""Question d, second round: which part is the certificate and which the multiplication helper.
Run: python3 -B cost_d3.py PROGRAM.json sweep BITS SAMPLES        (meter)
     python3 -B cost_d3.py PROGRAM.json confirm BITS REF FAMILIES (evaluator = meter required; wrong claims must answer 0)
     python3 -B cost_d3.py PROGRAM.json smallest MAX REF          (smallest operands, by exhaustive search, where a checker wins both axes)"""
import sys, json, random, math
from fractions import Fraction as F
from e3model import *
from calls10 import CTX
import variants
from cost_d import family, claim, frc
from rand_diff import zr, int_of
def setup():
    t = json.load(open(sys.argv[1])); t["context"] = CTX; prog, decl = variants.build(t); return t, prog, decl, literal_pool(t)
def args(op, x, y):
    c, g, u, v = claim(op, x, y); a, b = frc(x), frc(y); qs = variants.quotients(int_of(c[0]), c[1])
    return {"calc": (a, b), "au": (a, b, c, u, v), "cg": (a, b, c, g, u, v), "cq": (a, b, c, g, qs)}
def nm(op, k, m=""): return {"calc": "q_" + op, "au": "q_check" + op, "cg": "q_cg" if op == "add" else "q_cgm", "cq": "q_cq" if op == "add" else "q_cqm"}[k] + m
def run(prog, pool, f, fields):
    m = Meter(prog); r = show(m.run("vmain", Case("vcmd", variants.INDEX[f], fields), pool)); return m.W, m.C, m.E, r
PAIRS = [("i  author_m : calc  ", ("au", "_m"), ("calc", "")), ("ii author_m : calc_m", ("au", "_m"), ("calc", "_m")), ("cg   : calc  ", ("cg", ""), ("calc", "")),
         ("cg   : calc_m", ("cg", ""), ("calc", "_m")), ("iii cg_m : calc_m", ("cg", "_m"), ("calc", "_m")), ("cq_m : calc  ", ("cq", "_m"), ("calc", "")), ("cq_m : calc_m", ("cq", "_m"), ("calc", "_m")), ("calc_m : calc", ("calc", "_m"), ("calc", ""))]
KEYS = [("calc", ""), ("calc", "_m"), ("au", "_m"), ("cg", ""), ("cg", "_m"), ("cq", "_m")]
def sweep():
    t, prog, decl, pool = setup(); n8 = int(sys.argv[4]); r = random.Random(3103)
    print("wins W/C/both of n, [median ratio W C]:", "; ".join(p[0].strip() for p in PAIRS))
    for op, fams in (("add", ("rand", "samed", "bigg", "fib")), ("mul", ("rand", "samed", "biggm", "fib"))):
        for fam in fams:
            for bitsn in map(int, sys.argv[3].split(",")):
                N = 1 if fam == "fib" else n8; res = []
                for _ in range(N):
                    x, y = family(fam, bitsn, r); A = args(op, x, y); o = {k: run(prog, pool, nm(op, *k), A[k[0]]) for k in KEYS}
                    assert all(o[k][3] == ("1" if k[0] != "calc" else o[("calc", "")][3]) for k in KEYS); res.append(o)
                out = []
                for _, p, q in PAIRS:
                    w = sum(o[p][0] < o[q][0] for o in res); c = sum(o[p][1] < o[q][1] for o in res); b = sum(o[p][0] < o[q][0] and o[p][1] < o[q][1] for o in res)
                    med = [sorted(o[p][i] / o[q][i] for o in res)[N // 2] for i in (0, 1)]
                    out.append("%d/%d/%d [%.2f %.2f]" % (w, c, b, *med))
                print("%s %-5s %3d n=%d | %s" % (op, fam, bitsn, N, " | ".join(out)), flush=True)
def confirm_one(t, prog, decl, pool, ref, f, fields, tag):
    m = run(prog, pool, f, fields)
    rc, res, pair, n, e = run_ref(ref, doc(t, Case("vcmd", variants.INDEX[f], fields), tag, program=prog, declarations=decl))
    assert rc == 0 and (pair[0], pair[1], n, str(res)) == m, (tag, rc, res, pair, n, m, e); return m
def confirm():
    t, prog, decl, pool = setup(); ref = sys.argv[4]; r = random.Random(77); k = 0
    for bitsn in map(int, sys.argv[3].split(",")):
        for fam in sys.argv[5].split(","):
            for op in ("add", "mul"):
                if (op, fam) in (("add", "biggm"), ("mul", "bigg")): continue
                x, y = family(fam, bitsn, r); A = args(op, x, y); C = lambda f, fl: confirm_one(t, prog, decl, pool, ref, f, fl, "v")
                o = {q: C(nm(op, *q), A[q[0]]) for q in KEYS}; k += len(o)
                a, b, c, g, u, v = A["cg"]; qs = A["cq"][4]; n, d = int_of(c[0]), c[1]
                dbl = (zr(2 * n), 2 * d); off = (zr(n + d), d); q1 = Case("option", 1, (qs.payload[0] + 1, qs.payload[1])); f = lambda K: nm(op, K, "_m")
                bad = [C(f("au"), (a, b, dbl, u, v)), C(f("au"), (a, b, c, zr(int_of(u) + 1), v)), C(f("cg"), (a, b, c, g + 1, u, v)), C(f("cg"), (a, b, dbl, g, u, v)),
                       C(f("cq"), (a, b, c, g + 1, qs)), C(f("cq"), (a, b, dbl, g, qs)), C(f("cq"), (a, b, off, g, variants.quotients(n + d, d))),
                       C(f("cq"), (a, b, c, g, q1)), C(f("cq"), (a, b, c, g, Case("option", 1, ((), qs)))), C(f("cq"), (a, b, c, g, 7))]; k += len(bad)
                assert all(z[3] == "0" for z in bad), [z[3] for z in bad]
                print("%s %s %d:" % (op, fam, bitsn), "; ".join("%s%s %d,%d" % (q[0], q[1], *o[q][:2]) for q in KEYS), "; 10 wrong claims refused", flush=True)
    print("evaluator starts, all equal to the meter:", k)
def smallest():
    t, prog, decl, pool = setup(); mx = int(sys.argv[3]); ref = sys.argv[4]; found = set(); want = [(o, k) for o in ("add", "mul") for k in ("cg:", "cg:_m", "cg_m:_m", "cq_m:", "cq_m:_m")]
    size = lambda q: max(abs(q.numerator), q.denominator)
    for lim in range(1, mx + 1):
        fr = sorted({F(s * n, d) for n in range(lim + 1) for d in range(1, lim + 1) for s in (1, -1)})
        for op in ("add", "mul"):
            for x in fr:
                for y in fr:
                    if max(size(x), size(y)) != lim or all((op, k) in found for _, k in want): continue
                    A = args(op, x, y); o = {}
                    G = lambda k, m: o.setdefault((k, m), run(prog, pool, nm(op, k, m), A[k]))
                    for _, k in want:
                        if (op, k) in found: continue
                        l, m = k.split(":"); p = G(l[:2], l[2:]); q = G("calc", m)
                        if p[0] < q[0] and p[1] < q[1]:
                            found.add((op, k)); z = confirm_one(t, prog, decl, pool, ref, nm(op, l[:2], l[2:]), A[l[:2]], "s"); w = confirm_one(t, prog, decl, pool, ref, nm(op, "calc", m), A["calc"], "s")
                            print("%s %s vs calc%s: x=%s y=%s g=%s checker %d,%d calculator %d,%d (evaluator)" % (op, l, m, x, y, A["cg"][3], *z[:2], *w[:2]), flush=True)
    print("searched all operands with |numerator|, denominator <=", mx, "; not found:", [w for w in want if w not in found])
if __name__ == "__main__": {"sweep": sweep, "confirm": confirm, "smallest": smallest}[sys.argv[2]]()
