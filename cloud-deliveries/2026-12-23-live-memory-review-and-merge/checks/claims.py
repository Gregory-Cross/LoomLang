"""claims.py FROM TO [--ops ...] : a search for a breach of each claim of PROOFS.md inside own.py, at every step and not only at checks."""
import random, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / "own")]
import own, draw
if "--ops" in sys.argv: import seven
n = Counter()
def claim(name, ok): n[name] += 1; n["BREACH " + name] += not ok
class M(own.Machine):
    cap = 0; open_ = 0; inside = False
    def A(m): return m.V() + m.R
    def look(m, name):
        if m.R:
            claim(name + "0 nothing grows between events", m.A() <= m.cap)
            claim("4 one place more than R - n is enough within a step", len(m.cells) <= m.R - m.open_ + 1)
    def hold(m, v): k = super().hold(v); m.look(""); return k
    def drop(m, k): super().drop(k); m.look("")
    def event(m, d, e, kind, w, c, g, make, sized=None):
        V = m.V(); claim("4 between steps at most R - n holders", not m.R or len(m.cells) <= m.R - m.open_)
        m.paid = getattr(m, "paid", [0, 0])
        r = super().event(d, e, kind, w, c, g, make, sized); m.paid[0] += w; m.paid[1] += c
        claim("w >= c for every formation", w >= c)
        m.cap = V + m.R + g; now = m.cap; claim("1a never above L", now <= m.L)
        claim("1b V <= c paid", now - m.R - (g if not c else 0) <= m.paid[1])
        rho = max(t.room for t in m.defs.values()); W, C = m.paid; k = (W + 1) // 2
        claim("1c A <= C + rho W", now <= C + rho * W); claim("1c sharper", now <= rho * k + min(C, W - k)); n["1c sharper reached"] += now == rho * k + min(C, W - k)
        return r
    def activation(m, T, cells):
        m.open_ += 1; r = super().activation(T, cells); m.open_ -= 1; return r
    def ev(m, T, env, e, after):
        if m.last: claim("6 (i) held at the start of a site: read there or later", set(env) == (T.reads(e) | after) & scopes(T)[e])
        r = super().ev(T, env, e, after)
        if m.last: claim("6 (b) nothing held at a jump" if isinstance(r, tuple) else "6 (ii) held at the end of a site: what can be read later", not env if isinstance(r, tuple) else set(env) == after & scopes(T)[e])
        return r
def scopes(T):
    if hasattr(T, "sc"): return T.sc
    T.sc = {}
    def walk(e, sc):
        T.sc[e] = sc; f = T.sites[e]
        if f[0] == "let": walk(f[1], sc); walk(f[2], sc | {T.name + "." + e})
        elif f[0] == "case_of":
            walk(f[1], sc); [walk(b, sc | {"%s.%s.b%d" % (T.name, e, i)}) for i, (_, b) in enumerate(f[3])]
            if f[4] is not None: walk(f[4], sc)
        else: [walk(c, sc) for c in T.kids(e)]
    if "root" in T.d: walk(T.d["root"], frozenset(T.name + "." + p for p in T.d["parameters"]))
    else: [walk(r["body"], frozenset("%s.r%d.%s" % (T.name, i, v) for v in T.vars(r))) for i, r in enumerate(T.d["rules"])]
    return T.sc
def go(p, g, rule, sch=None):
    m = M(draw.document(p, g, sch), rule); return m.run()
def one(a):
    seed, ops = a; n.clear(); p = draw.draw(seed, ops); r = random.Random(seed); g = {"W": 1200, "C": 4000, "L": 10**9}
    s, l = go(p, g, "scope"), go(p, g, "last"); key = lambda o: [(e["site"], e["visit"], e["price"], e["formed"], e["live"] and e["live"][1:3]) for e in o["events"]]
    claim("6 same run under both rules", key(s) == key(l) and s["end"] == l["end"])
    for a_, b in zip(s["events"], l["events"]):
        if a_["live"]: claim("6 V under last read <= V under scope", b["live"][0] <= a_["live"][0]); n["6 strictly less"] += b["live"][0] < a_["live"][0]
    for rule, o in (("scope", s), ("last", l)):
        N = o["largest"]
        for L in {N, N + 1, max(0, N - 1), r.randint(0, N), r.randint(0, N)}:
            q = go(p, {**g, "L": L}, rule); k = len(q["events"])
            if L >= N: claim("3 the same run from N on", key(q) == key(o) and q["end"] == o["end"])
            else: claim("3, 5 below N: the same up to the first check above L, and refused there", q["end"][:2] == ["refused", "live"] and key(q)[:k - 1] == key(o)[:k - 1] and next(i for i, e in enumerate(o["events"]) if e["live"] and sum(e["live"][:3]) > L) == k - 1)
        if o["end"][0] in ("returned", "unmatched"):
            w, c = (sum(e["price"][i] for e in o["events"]) for i in (0, 1)); claim("3 complete at (w,c,N)", go(p, {"W": w, "C": c, "L": N}, rule)["end"] == o["end"])
            for d in ("W", "C"):
                h = {"W": w, "C": c, "L": N}
                if h[d]: h[d] -= 1; claim("3 not complete with one less", go(p, h, rule)["end"][0] == "refused")
    return Counter(n)
def ring(rho, W, C):
    """The witness of the sharper bound: k definitions in a ring."""
    k = (W + 1) // 2; s = draw.D(0); s.defs = {}; s.pool = {"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "1": 1}
    for i in range(k):
        z = ("tuple", []) if i < min(C, k - 1) or i == k - 1 and C >= k else ("x", "p"); c = ("call", "d%d" % ((i + 1) % k) if k > 1 else "o", [z])
        b = ("x", "p") if rho == 4 else ("tuple", [("x", "p")] + [("lit", "1")] * (rho - 4)); s.define("d%d" % i, ["p"], c if rho == 3 else ("let", "y", c, b))
    if k == 1: s.define("o", ["p"], ("x", "p"))
    o = {}
    for rule in ("scope", "last"):
        m = own.Machine(draw.document((s.pool, [], "1", {"entry": "d0", "definitions": s.defs}), {"W": W, "C": C, "L": 10**9}), rule); m.doc["selection"] = ["d0", "entry", 1]
        o[rule] = m.run()["largest"] == rho * k + min(C, W - k)
    return o
if __name__ == "__main__":
    ops = tuple(sys.argv[sys.argv.index("--ops") + 1].split(",")) if "--ops" in sys.argv else (); t = Counter()
    with ProcessPoolExecutor(2) as p:
        for c in p.map(one, [(s, ops) for s in range(int(sys.argv[1]), int(sys.argv[2]))], chunksize=5): t += c
    for rho in (3, 4, 5, 8):
        for W in range(1, 9):
            for C in range(0, 6):
                for rule, ok in ring(rho, W, C).items(): t["1c witness, room %d, %s: %s" % (rho, rule, "reached" if ok else "not reached")] += 1
    for k, v in sorted(t.items()): print("%-86s %d" % (k, v))
    print("breaches:", sum(v for k, v in t.items() if k.startswith("BREACH")))
