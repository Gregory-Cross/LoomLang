"""Documents at the border: evaluator's outcome against the verdicts. A bound is wrong if the start runs and the price is outside."""
from common import *
from wrong_bounds import helper, loop, spin
import copy
def one(name, x):
    raw = x if isinstance(x, bytes) else enc(x); sys.set_int_max_str_digits(0); r = actual(raw); sys.set_int_max_str_digits(4300); out = []
    for w in "ab":
        p, e = proof(raw, w)
        if p is None: out.append(e[:62]); continue
        ok = "" if r[1] is None or r[0] == "pre-entry" else " holds" if judge(p["bounds"], r) else " WRONG BOUND"
        out.append("%s/%s %s%s" % (A(raw, p)[0][:4], B(raw, p)[0][:4], p["bounds"]["prefix"] if len(str(p["bounds"])) < 90 else "", ok))
    print("%-44s evaluator: %s %s | A-proof: %s | B-proof: %s" % (name, r[0], r[1] if r[1] else str(r[2])[:60], *out))
def small(node, more=lambda p: None, inp=1, **k):
    p = Prog(); p.d("main", ["i"]); p.defs["main"]["root"] = node(p); more(p); return p.doc(inp, **k)
L = lambda p: p.loc("main", "main.i")
h = helper(1); c = lambda f: (lambda d: (f(d), d)[1])(copy.deepcopy(h))
one("plain", h); one("profile a3a-pair", c(lambda d: d["context"]["descriptors"].update(profile="a3a-pair")))
one("choice with count 0 declared", c(lambda d: d.update(declarations={"q": 3, "void": 0}))); one("declarations as a list of pairs", c(lambda d: d.update(declarations=[["q", 3]])))
one("a choice declared twice", c(lambda d: d.update(declarations=[["q", 3], ["q", 3]])))
one("grant of 1100 bits", c(lambda d: d["grant"].update(W=1 << 1100))); one("input of 1100 bits", small(L, inp=1 << 1100))
one("grant of 5000 decimal digits", enc(h).replace(b'"W":1000000000', b'"W":1' + b"0" * 5000))
one("grant without C", c(lambda d: d["grant"].pop("C"))); one("handle not admitted", c(lambda d: d.update(offered=["z"])))
one("site that no path reaches", c(lambda d: d["program"]["definitions"]["main"]["sites"].update(zz=["literal", "L0"])))
def cov(p): return p.at("main", ["case_of", p.at("main", ["case", "q", 1, L(p)]), "q", [[1, p.lit("main", 5)]], None])
one("missing branches, only the present one met", small(cov))
one("add of an analysis (B14)", small(lambda p: p.at("main", ["prim", "add", [p.at("main", ["case_of", L(p), "q", [], p.lit("main", 5)]), L(p)]])))
one("case count of a pool entry is wrong", small(lambda p: p.lit("main", ("c", "q", 4, 1, 7))))
one("numeral with a false width", c(lambda d: d["pool"].update({d["admissions"]["h"]: ["natural", 9, "11001"]})))
one("numeral written out", c(lambda d: d["pool"].update({d["admissions"]["h"]: ["natural", 5, "11001"]})))
one("two pool labels, one value", c(lambda d: d["pool"].update(zz=19)))
one("document in UTF-16", json.dumps(h).encode("utf-16")); one("document with an escape", enc(h).replace(b'"main.i"', b'"m\\u0061in.i"'))
one("schedule object with an unknown site", c(lambda d: d["context"].update(schedule={"selection": ["main", "nix", 1], "after": "hold", "cause": "x"})))
one("schedule: cut before the entry's quote", c(lambda d: d["context"].update(schedule={"selection": ["main", "entry", 1], "after": "before-quote", "cause": "x"})))
one("call without end, W 1000", spin())
def grow(p): p.d("f", ["n"]); p.defs["f"]["root"] = p.at("f", ["call", "f", [p.at("f", ["prim", "add", [p.loc("f", "f.n"), p.lit("f", 1)]])]]); return p.at("main", ["call", "f", [L(p)]])
one("f(n)=f(n+1), W 3000", small(grow, W=3000))
def down(p, start=300):
    p.d("f", ["n"]); q = lambda: p.loc("f", "f.n"); r = p.at("f", ["call", "f", [p.at("f", ["prim", "sub", [q(), p.lit("f", 1)]])]])
    p.defs["f"]["root"] = p.at("f", ["case_of", p.at("f", ["prim", "compare", [q(), p.lit("f", 0)]]), "order", [[1, p.lit("f", 7)], [2, r]], p.lit("f", 7)]); return p.at("main", ["call", "f", [L(p)]])
one("count down from 3", small(down, inp=3)); one("count down from 300 (ends)", small(down, inp=300))
def selfentry(p): return p.at("main", ["case_of", L(p), "q", [[1, p.at("main", ["call", "main", [p.loc("main", "main.top.b0")]])]], p.lit("main", 4)], "top")
one("entry calls itself on a chain of 5", small(selfentry, inp=json and __import__("functools").reduce(lambda v, _: ("c", "q", 3, 1, v), range(5), ("c", "q", 3, 0, ("t", ())))))
def deep(p):
    x = L(p)
    for _ in range(70): x = p.at("main", ["prim", "add", [x, p.lit("main", 0)]])
    return x
one("70 nested additions", small(deep)); one("chain of 29", loop(29)); one("chain of 31", loop(31)); one("chain of 50", loop(50))
def nul(p): p.d("g", []); p.defs["g"]["root"] = p.lit("g", 3)
one("unused definition without parameters", small(L, nul))
one("both grants zero", c(lambda d: d.update(grant={"W": 0, "C": 0})))
