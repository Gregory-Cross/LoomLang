"""PROPOSED variant without both floor tests, tested; least solutions against direct search; the gap in the stated price ceiling."""
from common import *
from attack import attack, text
from price import bound, lean, ocaml
def without(doc, tests):
    f = doc["program"]["definitions"]["loop"]; s = f["sites"]; c = 0
    for t in tests:
        for k in [k for k, n in s.items() if n[0] == "case_of" and text(f, n[1]) == t]:
            to = dict(map(tuple, s[k][3]))[0]; c += 1
            for n in s.values():
                if n[0] == "case_of": n[3] = [[i, to if b == k else b] for i, b in n[3]]
                if n[0] == "let": n[1:] = [to if b == k else b for b in n[1:]]
    live = set()
    def go(k):
        live.add(k); n = s[k]
        for j in ([b for _, b in n[3]] + [n[1]] if n[0] == "case_of" else n[2] if n[0] in ("prim", "call") else n[1] if n[0] == "tuple" else [] if n[0] in ("local", "literal") else [x for x in n[1:] if type(x) is str and x in s]): go(j)
    go(f["root"]); f["sites"] = {k: n for k, n in s.items() if k in live}; return c, len(live)
def main():
    n = 0; count = 0; best = (0, 0)
    for d in range(2, 1000):
        if isqrt(d) ** 2 == d: continue
        P, M = plus(d), minus(d); count += 1; lim = min(P[1], 20000)
        for y in range(1, lim + 1):
            t = d * y * y
            if isqrt(t + 1) ** 2 == t + 1: assert (isqrt(t + 1), y) == P; n += 1; break
        for y in range(1, lim + 1):
            t = d * y * y - 1
            if isqrt(t) ** 2 == t: assert (isqrt(t), y) == M; break
        else: assert M is None or M[1] > lim
        assert (len(evidence(d)[1]) % 2 == 1) == (M is not None)
        if d <= 200: best = max(best, (P[0], d))
    print("nonsquare d < 1000:", count, "; least +1 pair found also by direct search y <= 20000:", n, "; largest x for d <= 200:", best)
    a, b = load(), load()
    print("floor tests removed, sites left", without(b, ["compare(mul(s22,s18),add(a0,s14))", "compare(add(a0,s14),mul(add(s22,one),s18))"]))
    tally, wrong, ex = attack(b); print("variant without both floor tests:", sum(tally.values()), "documents, wrong", dict(wrong), ex)
    ma, mb = Machine(a), Machine(b)
    for d in (2, 13, 61, 181):
        v = certs(d)[0]; assert ma.run(v) == mb.run(v) == Tag("pell", 0, ()); x = document(b, v, mb.W, mb.C)
        print("  d", d, "W C", (ma.W, ma.C), "->", (mb.W, mb.C), f"{1 - mb.W / ma.W:.1%} less work; Lean", next(lean([x])), "reference", ocaml(x) if d < 20 else "-")
    v = certs(2)[0]; w = v[:3] + (1 << 240000,) + v[4:]; r = show(ma.run(w)); x = document(a, w, ma.W, ma.C)
    print("mode = 2^240000, d = 2:", r, "W", ma.W, "stated ceiling", bound(w, ma)[0], "; Lean", next(lean([x])), "; reference", ocaml(x), "; one unit less", ocaml(document(a, w, ma.W - 1, ma.C)))
if __name__ == "__main__": big(main)
