"""cases.py REF SHARED [AUTHOR_DELIVERY]: small named programs. Each is run by the evaluator and by the machine; then the store numbers of the three arms."""
import sys, json; sys.dont_write_bytecode = True
sys.path[:0] = [sys.argv[2], __file__.rsplit("/", 1)[0]]; import ref; from turns import *
def doc(defs, n=6, W=100000, C=100000, stop=None):
    out = {}
    for name, (ps, root) in defs.items():
        S = {}
        def put(e):
            s = "s%d" % (len(S) + 1); S[s] = None; o = e[0]
            if o in ("local", "literal"): v = [o, name + "." + e[1] if o == "local" else e[1]]
            elif o == "let": v = [o, put(e[1]), None]; S[s] = v; v[2] = put(sub(e[3], e[2], name + "." + s))
            elif o == "call": v = [o, e[1], [put(x) for x in e[2:]]]
            elif o == "tuple": v = [o, [put(x) for x in e[1:]]]
            elif o in ("add", "sub", "compare"): v = ["prim", o, [put(x) for x in e[1:]]]
            elif o == "case_of": v = [o, put(e[1]), e[2], [[j, put(b)] for j, b in e[3]], None if e[4] is None else put(e[4])]
            else: v = [o] + [put(x) for x in e[1:]]
            S[s] = v; return s
        def sub(e, x, full): return ["local", full.split(".", 1)[1]] if e == ["local", x] else [sub(q, x, full) if isinstance(q, list) else q for q in e]
        if isinstance(ps, str): ps, rules = ps.split(), root; out[name] = dict(parameters=ps, rules=[dict(patterns=p, body=put(b)) for p, b in rules], sites=S)
        else: r = put(root); out[name] = dict(parameters=ps, root=r, sites=S)
    return dict(batch="T", start="case", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"), export="b", program="P", schedule=stop or "no-external-interruption", scope="serial-root"),
        pool={"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "z": 0, "one": 1, "n": n}, admissions={"h": "n"}, offered=["h"], grant=dict(W=W, C=C), declarations=[], program=dict(entry="main", definitions=out), selection=["main", "entry", 1], builtin_pool=["e", "none"])
l = lambda x: ["local", x]; k = lambda x: ["literal", x]
down = lambda x: ["sub", l(x), k("one")]
def turn(go, done, x="n"): return ["case_of", ["compare", l(x), k("z")], "order", [[2, go]], done]   # order.2 is greater
main = lambda *a: (["p"], ["call", "f", *a])
def show_(name, make, sizes=(6,), note=""):
    print("\n" + name + ("  " + note if note else ""))
    for n in sizes:
        d = make(n); x = ref.run(sys.argv[1], d); assert x[0] == 0, x[2]; w, e = ref_trace(ref.records(x[1])); z = differ(Machine(d, "all", "last").run(), w, e)
        row = []
        for hold in ("scope", "last"):
            for a in ("none", "scc", "all"): m = Machine(d, a, hold).run(); row.append("%s/%s R%d V%d peak%d" % (hold, a, m.maxR, m.maxV, m.peak))
        print("  n=%d records %s, end %s, events %d | %s" % (n, "same" if z is None else z, str(e)[:60], len(w), "; ".join(row)))
swap = lambda n: doc({"main": main(l("p"), ["tuple", l("p")], k("one")), "f": (["n", "a", "b"], turn(["call", "g", down("n"), l("b"), l("a"), l("b")], l("a"))), "g": (["n", "a", "b", "c"], turn(["call", "f", down("n"), l("b"), l("a")], l("b")))}, n)
show_("1 swap, 3 and 4 parameters, one passed twice", swap, (2, 6, 24))
three = lambda n: doc({"main": main(l("p")), "f": (["n"], turn(["call", "g", down("n"), l("n")], l("n"))), "g": (["n", "u"], turn(["call", "k", l("u"), down("n"), l("n")], l("n"))), "k": (["w", "n", "u"], turn(["call", "f", down("n")], l("n")))}, n)
show_("2 three in a circle, parameters unread or read twice", three, (3, 12, 24))
show_("3 one edge not last (a field)", lambda n: doc({"main": main(l("p")), "f": (["n"], turn(["call", "g", down("n")], l("n"))), "g": (["n"], ["tuple", ["call", "f", l("n")]])}, n), (2, 6, 12), "grows in every arm")
show_("4 the call stands in the subject", lambda n: doc({"main": main(l("p")), "f": (["n"], turn(["call", "g", down("n")], l("n"))), "g": (["n"], ["case_of", ["call", "f", l("n")], "order", [], k("one")])}, n), (2, 6, 12), "grows in every arm")
show_("5 outer caller holds a value; the call is an argument", lambda n: doc({"main": (["p"], ["let", ["tuple", l("p"), l("p")], "t", ["tuple", ["call", "f", l("p"), l("t")], l("t")]]), "f": (["n", "t"], turn(["call", "g", down("n"), l("t")], l("t"))), "g": (["n", "t"], turn(["call", "f", down("n"), l("t")], l("t")))}, n), (2, 6, 12))
two = lambda n: doc({"main": main(l("p")), "f": (["n"], turn(["call", "g", down("n")], ["call", "h", k("n")])), "g": (["n"], ["call", "f", l("n")]), "h": (["n"], turn(["call", "k", down("n"), l("n"), l("n")], l("n"))), "k": (["n", "a", "b"], ["call", "h", l("n")])}, n)
show_("6 two components one after the other", two, (2, 6, 12), "rooms " + str(static(two(2)["program"]["definitions"])[0]))
show_("7 growing argument", lambda n: doc({"main": main(l("p"), k("e")), "f": (["n", "a"], turn(["call", "g", down("n"), ["tuple", l("a")]], l("a"))), "g": (["n", "a"], turn(["call", "f", down("n"), ["tuple", l("a")]], l("a")))}, n), (2, 4, 8, 16), "R constant, V not")
show_("8 last turn matches no rule", lambda n: doc({"main": main(l("p")), "f": (["n"], turn(["call", "g", down("n"), k("e")], l("n"))), "g": ("n x", [([["var", "n"], ["con", "order", 0, []]], l("r0.n"))])}, n), (2,))
def stop(after, visit): return lambda n: doc({"main": main(l("p"), k("e")), "f": (["n", "a"], ["call", "g", l("n"), ["tuple", l("a")]]), "g": (["n", "a"], ["call", "f", l("n"), l("a")])}, n, W=1000, stop=dict(selection=["f", "s1", visit], after=after, cause="why"))
for a in ("before-quote", "hold", "commit"): show_("9 stop at the third turn, " + a, stop(a, 3))
show_("10 the entry takes turns too", lambda n: doc({"main": (["p"], turn(["call", "f", down("p")], l("p"), "p")), "f": (["n"], ["call", "main", l("n")])}, n), (2, 6, 12))
print("\n11 no end: f(x)=g(x), g(x)=f(x). Store limit L against work grant W")
for W in (20, 200):
    d = doc({"main": main(l("p")), "f": (["x"], ["call", "g", l("x")]), "g": (["x"], ["call", "f", l("x")])}, W=W); x = ref.run(sys.argv[1], d); e = ref_trace(ref.records(x[1]))[1]
    print("  W=%d L=12: evaluator (no L) %s; none %s after %d; scc %s after %d; all %s after %d" % ((W, e) + sum([(m.end, m.E) for m in (Machine(d, "none", L=12).run(), Machine(d, "scc", L=12).run(), Machine(d, "all", L=12).run())], ())))
print("\n11b a true pair that ends, n=2: the smallest limit each arm needs, and what the draft does at the pair's limit")
d = doc({"main": main(l("p")), "f": (["n"], turn(["call", "g", down("n")], l("n"))), "g": (["n"], ["call", "f", l("n")])}, 2); need = {a: Machine(d, a).run().need for a in ("none", "scc", "all")}
print("  need", need, "| at L=%d: none %s, scc %s" % (need["scc"], Machine(d, "none", L=need["scc"]).run().end, Machine(d, "scc", L=need["scc"]).run().end))
print("\n12 shared names: the growth of one event may be larger, the total not")
d = doc({"main": main(l("p")), "f": (["x"], ["let", ["tuple", l("x")], "a", ["call", "g", l("x")]]), "g": (["x"], ["tuple", l("x")])})
for a in ("none", "all"): m = Machine(d, a, "scope", "shared").run(); print("  %-4s (V, R, growth) at the last event %s, peak %d" % (a, m.occ[-1], m.peak))
if len(sys.argv) > 3:
    print("\n13 the author's own small cases, by this machine")
    for L in (12, 17):
        d = json.load(open(sys.argv[3] + "/reader/L%d.json" % L)); d["pool"].update(e=["tuple", []], none=["case", "option", 2, 0, "e"])
        for a in ("none", "scc", "all"): m = Machine(d, a, "scope", "fresh", L).run(); print("  L%d %-4s end %s paid W%d R%d need %d" % (L, a, m.end, d["grant"]["W"] - m.W, m.maxR, m.need))
    d = json.load(open(sys.argv[3] + "/ZERO-TURN-SCC.json"))["doc"]
    for a, f in (("none", None), ("all", None), ("all", "group-reserve")): m = Machine(d, a, fault=f).run(); print("  zero turn %-4s %s end %s peak %d" % (a, f or "", m.end, m.peak))
