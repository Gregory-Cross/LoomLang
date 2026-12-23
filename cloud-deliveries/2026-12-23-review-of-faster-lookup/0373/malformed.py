"""Own malformed inputs: a good certificate or argument list with one to three places replaced, dropped, doubled or swapped.
Counts the outcomes by kind on each side. argv: mutations per case, seed, optional 'plant' (swaps the arguments' guard away)."""
import sys, random, collections, copy
from common0373 import *; import certs as c, ten
N, seed = int(sys.argv[1]), int(sys.argv[2]); plant = len(sys.argv) > 3
BAD = [E, Case("option", 0, E), 0, 1, 2, 5, 2**70, (1, 2), (E,), ((1, 1), 0), Case("zrow", 0, E), Case("zrow", 1, 0), Case("zrow", 0, 3), Case("zrow", 1, (1,)), Case("option", 1, 4), Case("truth", 1, E), Case("order", 1, E)]
def paths(v, p=()):
    yield p
    if isinstance(v, Case): yield from paths(v.v, p + ("v",))
    elif isinstance(v, tuple):
        for i, x in enumerate(v): yield from paths(x, p + (i,))
def edit(v, p, f):
    if not p: return f(v)
    if p[0] == "v": return Case(v.ch, v.j, edit(v.v, p[1:], f))
    return v[:p[0]] + (edit(v[p[0]], p[1:], f),) + v[p[0] + 1:]
def holds(v, ok): return (v.ch in ok and holds(v.v, ok)) if isinstance(v, Case) else all(holds(x, ok) for x in v) if isinstance(v, tuple) else True
def mutate(v, r, BAD):
    for _ in range(r.choice((1, 1, 1, 2, 3))):
        p = r.choice(list(paths(v))[1:] or [()]); k = r.random()
        def f(x):
            if k < .6 or isinstance(x, (int, Case)): return r.choice(BAD) if k < .8 or not isinstance(x, int) else max(0, x + r.choice((-1, 1)))
            x = list(x)
            if x and k < .7: x.pop(r.randrange(len(x)))
            elif x and k < .8: x.append(r.choice(x))
            else: r.shuffle(x)
            return tuple(x)
        v = edit(v, p, f)
    return v
F = lambda *q: tuple(c.fr(*x) for x in q)
CASES = [("pell", None, c.pell(13, 0)), ("pell", None, c.pell(10, 1)), ("pell", None, c.pell(3, 2)), ("snf", None, c.snf(1, 2, 2, 2, 2, 1)), ("ob", None, c.ob(2, 2, 2, 5)),
 ("poly", None, c.factor([2, 1], [3, 1])), ("poly", None, c.eisen([2, 2, 1], 2, 0)), ("poly", None, c.eisen([1, 1, 1], 3, 1)), ("poly", None, c.modrows([1, 1, 1], [(2, [[1, 1, 1]])])),
 ("prime", None, c.prime(7)), ("prime", None, c.prime(23)), ("prime", None, c.composite(15, 3, 5))]
LIB = [("mul", (c.z(6), c.z(-7))), ("div", (c.z(-17), c.z(5))), ("add", (c.z(3), c.z(-9))), ("sub", (c.z(3), c.z(9))), ("cmp", (c.z(3), c.z(-9))), ("neg", (c.z(4),)), ("size", (c.z(-4),)), ("fromnat", (4,)),
 ("check", (c.z(17), c.z(5), c.z(3), c.z(2))), ("frac_add", F((1, 2), (-2, 3))), ("frac_sub", F((1, 2), (-2, 3))), ("frac_mul", F((3, 2), (-2, 9))), ("frac_div", F((3, 2), (-2, 9))), ("frac_cmp", F((3, 2), (-2, 9))),
 ("frac_inv", F((3, 2))), ("frac_neg", F((3, 2))), ("frac_read", ((c.z(6), 4),)), ("frac_fromint", (c.z(6),)), ("frac_gcdpublic", (12, 18)), ("frac_solve", F((1, 1), (1, 2), (0, 1), (1, 1), (1, 3), (2, 1))),
 ("frac_harmeach", (3,)), ("frac_harmfinal", (3,)), ("frac_checkadd", F((1, 2), (1, 3)) + ((c.z(5), 6), c.z(-1), c.z(1))), ("frac_checkmul", F((1, 2), (1, 3)) + ((c.z(1), 6), c.z(1), c.z(0)))]
CASES += [("library", o, v) for o, v in LIB]
tot = collections.Counter(); docs = {}
for i, (f, op, v) in enumerate(CASES):
    a, b = old(f), new(f)
    if plant:
        for d in (a, b):
            for g in ("z_isint", "frac_isint", "isnat", "z_isnat"):
                q = d["program"]["definitions"].get(g)
                if q: d["program"]["definitions"][g] = dict(parameters=q["parameters"], root="r", sites=dict(r=["literal", "one"]))
    if op: a, b = at(a, op), at(b, op)
    ok = {q[0] for q in a["declarations"]} | {"option", "truth", "order"}; bads = [q for q in BAD if holds(q, ok)]
    r = random.Random("%d-%d" % (seed, i)); cnt = collections.Counter(); dif = 0; done = set()
    for j in range(N + 1):
        w = v if j == 0 else mutate(v, r, bads)
        if op and not (isinstance(w, tuple) and len(w) == len(v)): w = v[:-1] + (E,)
        x, y = run(BASE, start(a, w, "a3b-pair", 400000, 60000)), run(DRAFT, start(b, w, "a4-pair", 400000, 60000))
        k = lambda q: q["kind"] if q["kind"] != "return" else "return " + (str(q["value"]) if not op else "value" if "option" not in str(q["value"]) else "holds none")
        cnt[k(x), k(y)] += 1; tot[k(x) if not op else "library " + k(x), "same" if (x["kind"], x["value"]) == (y["kind"], y["value"]) else "DIFFERENT"] += 1
        if (x["kind"], x["value"]) != (y["kind"], y["value"]):
            dif += 1
            if dif < 3: print("  DIFFERENT", f, op, w, "| old", x["kind"], str(x["value"])[:80], x["W"], "| new", y["kind"], str(y["value"])[:80], y["W"], flush=True)
    print(f, op or "", "runs", N + 1, "different", dif, dict(("%s / %s" % q, m) for q, m in cnt.items()), flush=True)
print("TOTAL"); [print("  ", *q, m) for q, m in sorted(tot.items())]
