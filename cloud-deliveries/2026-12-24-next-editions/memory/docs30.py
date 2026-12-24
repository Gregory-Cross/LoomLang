"""Thirty start documents for the limit on what is alive, with answers worked out by hand.

usage: python3 -I docs30.py          writes docs30.json beside this file
Each entry: id, kind, program in words, x, start document, hand answer. The answers were typed
before any model or evaluator was run on these documents (see the commit that adds this file).
requests = live size + request at each check that is reached, in order.
"""
import json, pathlib, sys

O = lambda v: ("o", v)
class Doc:
    def __init__(self): self.pool, self.seen, self.defs = {}, {}, {}
    def val(self, v):
        row = v if isinstance(v, int) else ["tuple", [self.val(t) for t in v[1:]]] if v[0] == "t" else \
              ["case", "option", 2, 1 if v[0] == "o" else 0, self.val(v[1] if v[0] == "o" else ("t",))]
        key = json.dumps(row)
        if key not in self.seen:
            self.seen[key] = f"v{len(self.pool)}"; self.pool[self.seen[key]] = row
        return self.seen[key]
    def tree(self, d, sites, e, env):
        """e: a name, a number, or (form, parts..). A site is named after its place in the text."""
        def put(tag, row):
            s = f"{tag}{sum(k.startswith(tag) for k in sites)}"; sites[s] = row; return s
        go = lambda t, more={}: self.tree(d, sites, t, {**env, **more})
        if isinstance(e, str): return put("read", ["local", env[e]])
        if isinstance(e, int): return put("lit", ["literal", self.val(e)])
        f = e[0]
        if f == "tuple": return put("tuple", ["tuple", [go(t) for t in e[1:]]])
        if f == "call": return put("call", ["call", e[1], [go(t) for t in e[2:]]])
        if f == "get": return put("get", ["get", go(e[1]), go(e[2])])
        if f == "let":
            s = f"let{sum(k.startswith('let') for k in sites)}"; sites[s] = None
            sites[s] = ["let", go(e[2]), go(e[3], {e[1]: f"{d}.{s}"})]; return s
        if f == "if":      # ("if", subject, choice, j, name, then, else)
            s = f"if{sum(k.startswith('if') for k in sites)}"; sites[s] = None
            sites[s] = ["case_of", go(e[1]), e[2], [[e[3], go(e[5], {e[4]: f"{d}.{s}.b0"})]], go(e[6])]; return s
        return put(f, ["prim", f, [go(e[1]), go(e[2])]])
    def plain(self, d, ps, body):
        sites = {}; root = self.tree(d, sites, body, {p: f"{d}.{p}" for p in ps})
        self.defs[d] = {"parameters": ps, "sites": sites, "root": root}
    def ruled(self, d, ps, rules):
        """rules: (heads, body); a head 'v' is a variable, ('o','v') is option.1 of a variable."""
        sites, out = {}, []
        for r, (heads, body) in enumerate(rules):
            names = [h if isinstance(h, str) else h[1] for h in heads]
            pats = [["var", h] if isinstance(h, str) else ["con", "option", 1, [["var", h[1]]]] for h in heads]
            out.append({"patterns": pats, "body": self.tree(d, sites, body, {n: f"{d}.r{r}.{n}" for n in names})})
        self.defs[d] = {"parameters": ps, "sites": sites, "rules": out}
    def document(self, name, x, W, C, L, stop=None):
        at = self.val(x)
        plan = "no-external-interruption" if stop is None else dict(selection=[stop[0], stop[1], stop[2]], after=stop[3], cause="planned")
        d = dict(batch="next-editions", start=name, context=dict(admission="A0", admission_map="M0", build="B0",
            descriptors=dict(canonical="K0", hash="H0", profile="a4-live"), export="b", program="P0", schedule=plan, scope="serial-root"),
            pool=self.pool, admissions={"h": at}, offered=["h"], builtin_pool=[], grant=dict(W=W, C=C, L=L),
            declarations=[], program=dict(entry="main", definitions=self.defs), selection=["main", "entry", 1])
        return d

ID = ("i", ["y"], "y")
rec = lambda body: ("f", ["a"], [([("o", "v")], body), (["z"], "z")])
T, CALL = (lambda *a: ("tuple", *a)), (lambda *a: ("call", *a))
FAIL = ("k", ["a"], [([("o", "v")], "v")])
GO = lambda arg, *more: ("go", ["a", "b"], [([("o", "v"), "w"], CALL("go", "v", arg)), *more])
LAST = (["a1", "z"], "z")
main = CALL("f", "x")

#  id, kind, text, x, main, other definitions, planned stop, (W, C, L) or None, hand answer
CASES = [
 ("R1", "recursion", "f(o(v))=<f(v)>; f(z)=z", O(O(7)), main, [rec(T(CALL("f", "v")))], None, None,
   dict(requests=[1,3,6,9,8,7], end="return", below=6)),
 ("R2", "recursion", "f(o(v))=<<v>,f(v)>; f(z)=z", O(O(7)), main, [rec(T(T("v"), CALL("f", "v")))], None, None,
   dict(requests=[1,3,5,9,11,15,14,13], end="return", below=11)),
 ("R3", "recursion", "f(o(v))=<f(v),f(v)>; f(z)=z", O(7), main, [rec(T(CALL("f", "v"), CALL("f", "v")))], None, None,
   dict(requests=[1,3,6,7,6], end="return", below=6)),
 ("R4", "recursion", "s(n)= if n=0 then 0 else n+s(n-1)", 2, CALL("s", "x"),
   [("s", ["n"], ("if", ("compare", "n", 0), "order", 1, "e", 0, ("add", "n", CALL("s", ("sub", "n", 1)))))], None, None,
   dict(requests=[1,3,5,4,7,9,8,11,13,8,6], end="return", below=11)),
 ("R5", "recursion", "e(o(v))=d(v); d(o(v))=e(v); else the argument. Two definitions, each call is a last act", O(O(7)), CALL("e", "x"),
   [("e", ["a"], [([("o", "v")], CALL("d", "v")), (["z"], "z")]), ("d", ["a"], [([("o", "v")], CALL("e", "v")), (["z"], "z")])], None, None,
   dict(requests=[1,3,6,9], end="return", below=6)),
 ("R6", "recursion", "go(o(v),w)=go(v,g(w)); go(a,z)=z; g(y)=<y>. A call inside an argument of a jump", O(7), CALL("go", "x", "x"),
   [GO(CALL("g", "w"), LAST), ("g", ["y"], T("y"))], None, None, dict(requests=[1,3,9,11], end="return", below=9)),
 ("R7", "recursion", "f(o(v))= let a=<v> in let b=f(v) in b; f(z)=z. Nobody reads a", O(O(7)), main,
   [rec(("let", "a", T("v"), ("let", "b", CALL("f", "v"), "b")))], None, None, dict(requests=[1,3,5,9,11,15], end="return", below=11)),
 ("R8", "recursion", "f(o(v))= case f(v) of o(p)->p else <v>; f(z)=z. The call is a subject", O(O(7)), main,
   [rec(("if", CALL("f", "v"), "option", 1, "p", "p", T("v")))], None, None, dict(requests=[1,3,6,9,5], end="return", below=6)),
 ("U1", "no rule fits", "k(<x>), k(o(v))=v", 7, CALL("k", T("x")), [FAIL], None, None, dict(requests=[1,3,5], end="failure", below=3)),
 ("U2", "no rule fits", "<<x>,k(<x>)>", 7, T(T("x"), CALL("k", T("x"))), [FAIL], None, None, dict(requests=[1,3,5,8], end="failure", below=5)),
 ("U3", "no rule fits", "go(o(v),w)=go(v,<w>), no other rule: the third round fits nothing", O(O(7)), CALL("go", "x", "x"),
   [GO(T("w"))], None, None, dict(requests=[1,3,5,7], end="failure", below=5)),
 ("U4", "no rule fits", "f(o(v))=<f(v)>, no other rule: fails one call deep", O(7), main, [("f", ["a"], [([("o", "v")], T(CALL("f", "v")))])], None, None,
   dict(requests=[1,3,6], end="failure", below=3)),
 ("U5", "no rule fits", "let t=<x> in k(t,t), k(o(v),w)=v: one value, two arguments", 7, ("let", "t", T("x"), CALL("k", "t", "t")),
   [("k", ["a", "b"], [([("o", "v"), "w"], "v")])], None, None, dict(requests=[1,3,6], end="failure", below=3)),
 ("S1", "planned stop", "i(x), stopped at the call under its hold", 7, CALL("i", "x"), [ID], ("main", "call0", 1, "hold"), None,
   dict(requests=[1,3], end="planned", below=1)),
 ("S2", "planned stop", "go(o(v),w)=go(v,<w>); go(a,z)=z, stopped at the jump under its hold: a jump asks nothing", O(7), CALL("go", "x", "x"),
   [GO(T("w"), LAST)], ("go", "call0", 1, "hold"), None, dict(requests=[1,3,5], end="planned", below=3)),
 ("S3", "planned stop", "<<x>,x>, stopped after the inner tuple is paid", 7, T(T("x"), "x"), [], ("main", "tuple0", 1, "commit"), None,
   dict(requests=[1,3], end="planned", below=1)),
 ("S4", "planned stop", "x*x, stopped under the hold", 7, ("mul", "x", "x"), [], ("main", "mul0", 1, "hold"), None,
   dict(requests=[1,7], end="planned", below=1)),
 ("S5", "planned stop", "<<x>,<x>>, stopped before the outer tuple is priced", 7, T(T("x"), T("x")), [], ("main", "tuple2", 1, "before-quote"), None,
   dict(requests=[1,3,5], end="planned", below=3)),
 ("S6", "planned stop", "R1, stopped under the hold of the deepest tuple", O(O(7)), main, [rec(T(CALL("f", "v")))], ("f", "tuple0", 1, "hold"), None,
   dict(requests=[1,3,6,9,8], end="planned", below=6)),
 ("S7", "planned stop", "U1, stopped after the call is paid: the plan is named and not the failure", 7, CALL("k", T("x")), [FAIL],
   ("main", "call0", 1, "commit"), None, dict(requests=[1,3,5], end="planned", below=3)),
 ("O1", "which limit", "<x> with all three too small by one", 7, T("x"), [], None, (6, 1, 2), dict(requests=[1], end="work", largest=1)),
 ("O2", "which limit", "<x> with construction and L too small by one", 7, T("x"), [], None, (7, 1, 2), dict(requests=[1], end="construction", largest=1)),
 ("O3", "which limit", "<x> with only L too small by one", 7, T("x"), [], None, (7, 2, 2), dict(requests=[1,3], end="live", largest=1)),
 ("O4", "which limit", "the entry itself, nothing granted", 7, "x", [], None, (0, 0, 0), dict(requests=[], end="work", largest=0)),
 ("O5", "which limit", "i(x): the call lacks work and L", 7, CALL("i", "x"), [ID], None, (2, 0, 2), dict(requests=[1], end="work", largest=1)),
 ("O6", "which limit", "x*x = 49, C and L too small by one: measured, then construction", 7, ("mul", "x", "x"), [], None, (82, 5, 6), dict(requests=[1], end="construction", largest=1)),
 ("O7", "which limit", "x*x = 49, L too small by one", 7, ("mul", "x", "x"), [], None, (82, 6, 6), dict(requests=[1,7], end="live", largest=1)),
 ("O8", "which limit", "0 shifted left by 5, no construction and L too small", 0, ("shl", "x", 5), [], None, (1000, 0, 1), dict(requests=[1], end="construction", largest=1)),
 ("O9", "which limit", "1 shifted left by 255 with 20 work left: the price is not even written down", 1, ("shl", "x", 255), [], None, (23, 1000, 1), dict(requests=[1], end="work", largest=1)),
 ("D1", "arithmetic", "let q=(x divmod 2)[0] in <q,q>: three values made at once, two die", 7, ("let", "q", ("get", ("divmod", "x", 2), 0), T("q", "q")), [], None, None,
   dict(requests=[1,7,6], end="return", below=1)),
]

def build():
    out = []
    for name, kind, text, x, m, defs, stop, grant, hand in CASES:
        D = Doc(); D.plain("main", ["x"], m)
        for d, ps, body in defs: (D.ruled if isinstance(body, list) else D.plain)(d, ps, body)
        hand = dict(hand)
        if grant is None:                     # W and C ample, L = the peak: ends as planned; one less: refused
            hand["largest"] = max(hand["requests"]); grant = (10**6, 10**6, hand["largest"])
        out.append(dict(id=name, kind=kind, text=text, hand=hand, start=D.document(name, x, *grant, stop)))
    return out

if __name__ == "__main__":
    here = pathlib.Path(__file__).resolve().parent
    rows = build(); assert len(rows) == 30
    (here / "docs30.json").write_text(json.dumps(rows, separators=(",", ":")).replace('},{"id"', '},\n{"id"') + "\n", encoding="utf-8")
    print(len(rows), "documents")
