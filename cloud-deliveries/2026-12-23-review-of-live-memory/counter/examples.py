"""Small starts by hand: image, replay and the five ways of counting. Author: the reviewer."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_replay import run, envelope, IMG
from replay import replay
from counter import Machine
nat = lambda n: ["natural", max(1, n.bit_length()), bin(n)[2:][::-1]]
def start(defs, inp="two", L=1000, **pool):
    p = {"zero": nat(0), "one": nat(1), "two": nat(2), "e": ["tuple", []]}; p.update(pool)
    return envelope({"pool": p, "declarations": [], "admissions": {"h": inp}, "offered": ["h"], "grant": {"W": 100000, "C": 100000, "L": L}, "program": {"entry": "main", "definitions": defs}})
class B:                                    # writes sites from nested Python tuples
    def __init__(s, name, params, body): s.n, s.k, s.sites, s.p = name, 0, {}, params; s.root = s.at(body, {q: "%s.%s" % (name, q) for q in params})
    def at(s, f, env):
        me = "s%d" % s.k; s.k += 1; s.sites[me] = 0; a = lambda x: s.at(x, env)
        if isinstance(f, str): r = ["local", env[f]] if f in env else ["literal", f]
        elif f[0] == "let": r = ["let", a(f[2]), s.at(f[3], {**env, f[1]: s.n + "." + me})]
        elif f[0] == "of": r = ["case_of", a(f[1]), f[2], [[j, s.at(b, {**env, x: "%s.%s.b%d" % (s.n, me, n)})] for n, (j, x, b) in enumerate(f[3])], a(f[4]) if f[4] else None]
        elif f[0] in ("add", "sub", "compare"): r = ["prim", f[0], [a(f[1]), a(f[2])]]
        elif f[0] == "tuple": r = ["tuple", [a(x) for x in f[1:]]]
        elif f[0] == "call": r = ["call", f[1], [a(x) for x in f[2:]]]
        elif f[0] == "case": r = ["case", f[1], f[2], a(f[3])]
        else: r = [f[0]] + [a(x) for x in f[1:]]
        s.sites[me] = r; return me
    def out(s): return {"parameters": s.p, "root": s.root, "sites": s.sites}
def defs(*ds): return {n: B(n, p, b).out() for n, p, b in ds}
loop = lambda *args: ("of", ("compare", "n", "zero"), "order", [(1, "k", "t")], ("call", "f", ("sub", "n", "one"), *args))
E = {
 "one value in two slots, twice: a=(x), b=(a,a), (b,b)": start(defs(("main", ["x"], ("let", "a", ("tuple", "x"), ("let", "b", ("tuple", "a", "a"), ("tuple", "b", "b")))))),
 "t := (t,t) in a loop, 5 times": start(defs(("main", ["x"], ("call", "f", "five", ("tuple", "x"))), ("f", ["n", "t"], loop(("tuple", "t", "t")))), five=nat(5)),
 "a loop hands t on unchanged": start(defs(("main", ["x"], ("call", "f", "five", ("tuple", "x"))), ("f", ["n", "t"], loop("t"))), five=nat(5)),
 "a cascade of 20 parts between two events": start(defs(("main", ["x"], ("let", "a", ("length", ("call", "f", "n20", ("tuple", "x"))), ("add", "a", "a"))), ("f", ["n", "t"], loop(("tuple", "t")))), n20=nat(20)),
 "the field outlives its tuple: get(((x),x),0) then one number": start(defs(("main", ["x"], ("let", "a", ("get", ("tuple", ("tuple", "x"), "x"), "zero"), ("add", "x", "x"))))),
 "equal contents twice: a=(x), b=(x), (a,b)": start(defs(("main", ["x"], ("let", "a", ("tuple", "x"), ("let", "b", ("tuple", "x"), ("tuple", "a", "b")))))),
}
def main():
    for n, d in E.items():
        code, lines, err = run(IMG, d); rec, top = replay(d, lines)
        ms = {w: Machine(d, w).run() for w in ("count", "walk", "borrow", "lazy", "share")}
        print(n); print("   V,R,g at each check:", " ".join("%d,%d,%d" % c for c in rec), " largest", top)
        for w, m in ms.items():
            print("   %-7s %s  owners made %d ended %d, longest cascade %d%s" % (w, "equal" if (m.checks, m.largest) == (rec, top) else "largest equal %s" % (m.largest == top) if w == "lazy" else "DIFFERENT: largest %d" % m.largest, m.ups, m.downs, m.longest, ", list worked off at %d of %d checks" % (m.flushes, len(rec)) if w == "lazy" else ""))
        x = Machine(d, "borrow", "borrowed at a jump").run()
        print("   planted, no owner for what a jump hands on:", "seen" if x.checks != rec else "not seen")
if __name__ == "__main__": main()
