"""Old shelf programs on edition 3 against the four written anew on edition 4. usage: pairs.py BASE C_PROGRAMS EVALUATOR OUT NN..."""
import importlib.util, json, math, sys, copy
from pathlib import Path
from loomkit import Case, start, run
B, C = Path(sys.argv[1]), Path(sys.argv[2]); ev, out = sys.argv[3:5]
sp = importlib.util.spec_from_file_location("shelf", B/"examples/run.py"); shelf = importlib.util.module_from_spec(sp); sp.loader.exec_module(shelf)
def conv(x): return x if type(x) is int else Case(x[1], x[2], conv(x[3])) if x and x[0] == "case" else tuple(map(conv, x))
NAME = {"03": ("03-recursive-sum", "value"), "08": ("08-prime-proof-tree", "prime"), "10": ("10-pell-least-solution", "pell"), "12": ("12-irreducible-polynomial", "polynomial")}
def factor(n):
    f, p = [], 2
    while p * p <= n:
        k = 0
        while n % p == 0: n //= p; k += 1
        if k: f.append((p, k))
        p += 1
    return f + ([(n, 1)] if n > 1 else [])
def cert(n):
    if n == 2: return {"leaf": True}
    fs = factor(n - 1); g = next(g for g in range(2, n) if all(pow(g, (n - 1) // q, n) != 1 for q, _ in fs))
    return {"g": g, "factors": [{"q": q, "k": k, "t": (n - 1) // q, "proof": cert(q)} for q, k in fs]}
def prime(n, bad=False):
    c = cert(n)
    if bad: c["g"] = 1 + (c["g"] * c["g"]) % n if False else pow(c["g"], 2, n)   # a square never has full order
    return {"question": {"n": n, "claim": "prime"}, "evidence": {"proof": c}}
def pell(d, bad=False):
    a0 = math.isqrt(d); m, q, a = 0, 1, a0; rows = []; h, h1, k, k1 = a0, 1, 1, 0
    while True:
        m = a * q - m; q = (d - m * m) // q; a = (a0 + m) // q; rows.append([m, q, a])
        if q == 1: break
        h, h1, k, k1 = a * h + h1, h, a * k + k1, k
    x, y = (h, k) if len(rows) % 2 == 0 else (2 * h * h + 1, 2 * h * k)
    assert x * x == d * y * y + 1
    if bad: x, y = x * x + d * y * y, 2 * x * y      # a solution, but not the least
    return {"question": {"d": d, "claim": "plus", "x": x, "y": y}, "evidence": {"a0": a0, "period": rows}}
def poly(shift):
    d = json.load(open(B/"examples/12-irreducible-polynomial/input-2.json"))["data"]; d = copy.deepcopy(d)
    m = math.prod(r["prime"] for r in d["evidence"]["rows"]); f = d["question"]["coefficients"]
    d["question"]["coefficients"] = [c + (m << shift if shift and i < len(f) - 1 else 0) for i, c in enumerate(f)]; return d
def eisen(w, bad=False):   # x^5 + 3·w x^2 + 3 (or 9: then the square of 3 divides the last one)
    return {"question": {"coefficients": [9 if bad else 3, 0, 3 * w, 0, 0, 1], "claim": "eisenstein"}, "evidence": {"prime": 3, "shift": 0}}
CASES = {"03": [("n = 0", 0), ("n = 1", 1), ("n = 3", 3), ("n = 200", 200)],
         "08": [("n = 7", prime(7)), ("n = 251", prime(251)), ("n = 251, wrong g", prime(251, True)), ("n = 10007", prime(10007))],
         "10": [("d = 7", pell(7)), ("d = 109", pell(109)), ("d = 109, not the least", pell(109, True))],
         "12": [("shelf's second", poly(0)), ("the same, coefficients 40 digits longer", poly(40)), ("x^5+3x^2+3", eisen(1)), ("x^5+3·2^40x^2+3", eisen(1 << 40)), ("x^5+3x^2+9, wrong", eisen(1, True))]}
for nn in sys.argv[5:]:
    nm, kind = NAME[nn]; old = json.load(open(B/"examples"/nm/"program.json")); new = json.load(open(C/f"{nm}.json"))
    for title, data in CASES[nn]:
        v = conv(shelf.adapt(kind, data)[0]); r = [run(ev, start(copy.deepcopy(p), v, prof), 110) for p, prof in ((old, "a3b-pair"), (new, "a4-pair"))]
        row = {"program": nn, "case": title, "same_answer": r[0]["answer"] == r[1]["answer"], "old": r[0], "new": r[1]}
        open(out, "a").write(json.dumps(row, ensure_ascii=False) + "\n")
        print(nn, title, "|", r[0]["answer"], r[0].get("work"), r[0].get("construction"), r[0].get("lines"), r[0].get("bytes"), r[0].get("seconds"), "|", r[1]["answer"], r[1].get("work"), r[1].get("construction"), r[1].get("lines"), r[1].get("bytes"), r[1].get("seconds"), flush=True)
