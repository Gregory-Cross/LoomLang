"""The authors' forms of the same questions."""
import json, os
S = os.environ["S"]
prog = lambda f: json.load(open(S + f))
refA, sosB = prog("/A/checker.json"), prog("/B/reference-runs/program.json")
def enc(l): return 2 * (abs(l) - 1) + int(l < 0)
def inA(F, steps):
    cl = lambda c: tuple(enc(l) for l in dict.fromkeys(c)); n = max([abs(l) for c in F for l in c] or [0])
    return (n, len(F), tuple(map(cl, F)) + tuple(cl(c) for c, _ in steps), tuple(tuple(h) for _, h in steps))
def inB(p, W, n):
    pad = lambda e: tuple(e) + (0,) * (n - len(e)); row = lambda p: tuple((pad(e), (max(c, 0), max(-c, 0))) for e, c in sorted((pad(e), c) for c, e in p))
    K = {pad(e) for _, e in p}
    for _, q in W: K |= {tuple(a + b for a, b in zip(pad(e), pad(f))) for _, e in q for _, f in q}
    return (n, 1, row(p), tuple((w, row(q)) for w, q in W), tuple(sorted(K)))
