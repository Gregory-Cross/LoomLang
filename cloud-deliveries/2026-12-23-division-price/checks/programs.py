"""Whole programs of edition 4, run on the draft's evaluator. For each event of the seven the price is worked out again under each change.
usage: programs.py EVALUATOR   The recomputed draft price must equal what the evaluator paid, event by event."""
import random, sys, collections, math
from loom import Prog
from prices import SETS
import programs_core as pc
ev = sys.argv[1]
R = random.Random(424242)
rows = []
def report(name, docs):
    tot, share, n = collections.Counter(), collections.Counter(), 0
    for doc, want in docs:
        t, s, k, _ = pc.measure(ev, doc, want); tot += t; share += s; n += k
    d = tot["draft"]; big = ", ".join(f"{k.replace('.natural','')} {100*v//d}%" for k, v in share.most_common(3))
    rows.append((name, len(docs), n, d, [tot[k] for k, _ in SETS[1:]], big))
    print(f"| {name} | {len(docs)} | {n} | {d} | " + " | ".join(f"{100*(d-tot[k])/d:.1f}" for k, _ in SETS[1:]) + f" | {big} |", flush=True)
T = lambda *x: ["t", list(x)]
# --- modular power, right to left, exponent read by divmod or by shr/and
def modpow(style):
    low, rest = (("get", ("divmod", "e", 2), 1), ("get", ("divmod", "e", 2), 0)) if style == "divmod" else (("and", "e", 1), ("shr", "e", 1))
    if style == "divmod":
        step = ("let", "h", ("divmod", "e", 2), ("call", "pow", ("get", ("divmod", ("mul", "x", "x"), "m"), 1), ("get", "h", 0), "m",
               ("if", ("compare", ("get", "h", 1), 0), "order", [(1, "z", "acc")], ("get", ("divmod", ("mul", "acc", "x"), "m"), 1))))
    else:
        step = ("call", "pow", ("get", ("divmod", ("mul", "x", "x"), "m"), 1), rest, "m",
               ("if", ("compare", low, 0), "order", [(1, "z", "acc")], ("get", ("divmod", ("mul", "acc", "x"), "m"), 1)))
    return {"main": (["p"], ("call", "pow", ("get", "p", 0), ("get", "p", 1), ("get", "p", 2), 1)),
            "pow": (["x", "e", "m", "acc"], ("if", ("compare", "e", 0), "order", [(1, "z", "acc")], step))}
def num(w): return R.getrandbits(w) | 1 << w-1
print("| Program | runs | events | work, draft | saved % by 1r | 1 | 2 | 1+2 | 4 | 5 | all | where the draft's work goes |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
for w in 8, 32, 128, 256:
    for st in ("divmod", "shift"):
        docs = []
        for i in range(3):
            m, x, e = num(w), num(w), num(min(w, 48)); docs.append((Prog(modpow(st)).start(T(x % m, e, m)), pow(x, e, m)))
        report(f"modular power, {w} digits, exponent by {st}", docs)
trial = {"main": (["n"], ("call", "t", "n", 2)),
  "t": (["n", "d"], ("let", "q", ("divmod", "n", "d"), ("if", ("compare", ("get", "q", 1), 0), "order", [(1, "z", "d")],
        ("if", ("compare", ("get", "q", 0), "d"), "order", [(0, "z", "n")], ("call", "t", "n", ("add", "d", 1))))))}
def least(n): return next((d for d in range(2, math.isqrt(n)+1) if n % d == 0), n)
report("trial division, primes near 10^4 and 10^5", [(Prog(trial).start(n), least(n)) for n in (10007, 99991, 9409)])
def G(a, b): return ("call", "gcd", a, b)
gcd = {"gcd": (["a", "b"], ("if", ("compare", "b", 0), "order", [(1, "z", "a")], G("b", ("get", ("divmod", "a", "b"), 1))))}
g1 = {"main": (["p"], G(("get", "p", 0), ("get", "p", 1))), **gcd}
low = {"main": (["p"], ("let", "g", G(("get", "p", 0), ("get", "p", 1)), ("tup", ("get", ("divmod", ("get", "p", 0), "g"), 0), ("get", ("divmod", ("get", "p", 1), "g"), 0)))), **gcd}
for w in 16, 64, 256:
    P = [(num(w), num(w)) for _ in range(4)]; report(f"gcd, {w} digits", [(Prog(g1).start(T(*p)), math.gcd(*p)) for p in P])
    P = [(num(w//2)*g, num(w//2)*g) for g in (num(w//2) for _ in range(4))]
    report(f"fraction in lowest terms, {w} digits", [(Prog(low).start(T(*p)), f"⟨{p[0]//math.gcd(*p)},{p[1]//math.gcd(*p)}⟩") for p in P])
# --- cutting planes over the naturals: rows sum a_j x_j <= a_n; a step is (c, multipliers): the new row is floor(sum of the rows / c)
NIL = ["case", "list", 2, 0, ["t", []]]
def cons(xs):
    r = NIL
    for x in reversed(xs): r = ["case", "list", 2, 1, T(x, r)]
    return r
nil, C = ("lit", NIL), lambda h, t: ("case", "list", 1, ("tup", h, t))
def ma(l, body, end): return ("if", l, "list", [(0, "_", end), (1, "c", body)])
H, L = lambda x: ("get", x, 0), lambda x: ("get", x, 1)
cut = {"main": (["p"], ("call", "steps", ("get", "p", 0), ("get", "p", 1), ("get", "p", 2))),
 # p = (rows known, steps, zero row). The answer is the last row
 "steps": (["rows", "todo", "zero"], ("if", "todo", "list", [(0, "_", H(("call", "un", "rows"))), (1, "c",
     ("call", "steps", C(("call", "div", ("call", "sum", "rows", ("get", H("c"), 1), "zero"), ("get", H("c"), 0)), "rows"), L("c"), "zero"))])),
 "un": (["l"], ma("l", "c", ("lit", T(0, 0)))),
 "sum": (["rows", "mult", "acc"], ("if", "mult", "list", [(0, "_", "acc"), (1, "m", ("let", "r", ("call", "un", "rows"),
     ("call", "sum", L("r"), L("m"), ("if", ("compare", H("m"), 0), "order", [(1, "_", "acc")], ("call", "axpy", H("m"), H("r"), "acc")))))])),
 "axpy": (["k", "r", "acc"], ("if", "r", "list", [(0, "_", nil), (1, "x", ("let", "y", ("call", "un", "acc"), C(("add", ("mul", "k", H("x")), H("y")), ("call", "axpy", "k", L("x"), L("y")))))])),
 "div": (["r", "c"], ("if", "r", "list", [(0, "_", nil), (1, "x", C(H(("divmod", H("x"), "c")), ("call", "div", L("x"), "c")))]))}
def show(xs):
    r = "list.0(⟨⟩)"
    for x in reversed(xs): r = f"list.1(⟨{x},{r}⟩)"
    return r
def cutting(rows, steps):
    known = [list(r) for r in rows]; n = len(rows[0])
    for c, m in steps:
        s = [sum(k*r[j] for k, r in zip(m, known)) // c for j in range(n)]; known.insert(0, s)
    doc = Prog(cut, [("list", 2)]).start(T(cons([cons(r) for r in rows]), cons([T(c, cons(m)) for c, m in steps]), cons([0]*n)))
    return doc, show(known[0]), known[0]
def cliques(n):
    import itertools
    sets = [frozenset(s) for s in itertools.combinations(range(n), 2)]; rows = [[int(j in s) for j in range(n)]+[1] for s in sets]; steps, known = [], list(sets)
    for k in range(3, n+1):
        for t in map(frozenset, itertools.combinations(range(n), k)):
            need = [t-{i} for i in t]; steps.append((k-1, [int(s in need) for s in known])); known.insert(0, t)
    return rows, steps
for n in 4, 5:
    doc, want, last = cutting(*cliques(n)); assert last == [1]*(n+1); report(f"cutting planes: at most one of {n} (clique)", [(doc, want)])
def odd(n): return [[int(j in (i, (i+1) % n)) for j in range(n)]+[1] for i in range(n)], [(2, [1]*n)]
doc, want, last = cutting(*odd(15)); assert last == [1]*15+[7]; report("cutting planes: odd cycle of 15", [(doc, want)])
def dense(w, n=6, m=5, s=4):
    rows = [[num(w) for _ in range(n+1)] for _ in range(m)]; steps = []
    for i in range(s): steps.append((num(w), [num(w) for _ in range(m+i)]))
    return rows, steps
for w in 16, 64:
    doc, want, _ = cutting(*dense(w)); report(f"cutting planes: coefficients of {w} digits, drawn", [(doc, want)])
# --- two programs that favour changes 4 and 5
pop = {"main": (["n"], ("call", "c", "n", 0)), "c": (["n", "k"], ("if", ("compare", "n", 0), "order", [(1, "z", "k")], ("call", "c", ("shr", "n", 1), ("add", "k", ("and", "n", 1)))))}
for w in 64, 512:
    x = num(w); report(f"ones of a number of {w} digits, by and, shr", [(Prog(pop).start(x), bin(x).count("1"))])
pack = {"main": (["l"], ("call", "f", "l", 0, 0)), "f": (["l", "at", "acc"], ("if", "l", "list", [(0, "_", "acc"), (1, "c", ("call", "f", L("c"), ("add", "at", 8), ("or", "acc", ("shl", H("c"), "at"))))]))}
xs = [R.randrange(256) if i % 2 else 0 for i in range(32)]
report("32 bytes packed into one number, half of them 0, by shl, or", [(Prog(pack, [("list", 2)]).start(cons(xs)), sum(v << 8*i for i, v in enumerate(xs)))])
