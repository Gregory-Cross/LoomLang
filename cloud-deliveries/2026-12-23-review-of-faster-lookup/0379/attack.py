"""Named cases of my own: strange names in every place, shape of the graph, malformed documents, malformed texts, size. Every document also goes to the evaluator.
usage: S=... python3 -B attack.py"""
import copy, sys, time
from forms import *
def doc(program, pool=None, inp="one", grant=(10**6, 10**6), decl=(), sel=None, b=("e", "none")):
    pool = dict(dict(zero=0, one=1, two=2, e=["tuple", []], none=["case", "option", 2, 0, "e"], pair=["tuple", ["two", "one"]]), **(pool or {}))
    return dict(batch="R379", start="A", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"), export="b", program="P", schedule="no-external-interruption", scope="serial-root"),
        pool=pool, admissions={"h": inp}, offered=["h"], grant=dict(W=grant[0], C=grant[1]), declarations=list(decl), program=program, selection=sel or [program["entry"], "entry", 1], builtin_pool=list(b))
def P(sites, root="r", **more): return dict(entry="d", definitions=dict({"d": dict(parameters=["p"], root=root, sites=sites)}, **more))
def end(d):
    try: x = ref.run(REF, d)
    except Exception as e: return "not a document (%s)" % type(e).__name__, None
    if x[0]: return "exit %d: %s" % (x[0], x[2].strip()[:95]), x
    l = json.loads(x[1].splitlines()[-1])
    if "report" in l: return "pre-entry " + l["report"]["cause"], x
    ev = [json.loads(q) for q in x[1].splitlines()]; ev = [q for q in ev if q["kind"] == "private-event"]
    return "%s, paid %s" % (json.dumps(l["projection"].get("result", l["projection"].get("stop", l["projection"].get("failure"))), ensure_ascii=False)[:60], ev[-1]["committed_pair"]), x
def line(title, g):
    a, x = end(doc(g)); print("\n%s\n   evaluator, the document itself: %s" % (title, a))
    for f in FORMS:
        v, t, h = there_and_back(f, g)
        if v == "same": s = ""
        elif v == "CHANGED": s = " -> evaluator after the way there and back: " + end(doc(h))[0]
        else: s = " (" + t + ")"
        print("   %-8s %s%s" % (f, v, s))
if __name__ == "__main__":
    print("== 1. strange names, one name in all places at once (definition, parameter, site, pool label, choice, rule variable)")
    names = ["a b", " ", 'q"q', "b\\s", "new\nline", "\t", "\x00", "\x01", "\x1f", "\x7f", "\u0085", "e\u0301", "é", "\u2028", "\u2029", "\u200b", "\U0001d53d", "\ud800", "0", "12", "-", "--", "%", "%61", "&", "@", "!x", "~x", "#", "", "x.y", ".", "[1]", "(", ",", ":", "->", "a->b", "x-", "w" * 100000,
        "entry", "end", "rule", "rules", "root", "def", "else", "orphan", "var", "con", "read", "lit", "u0", "u1", "b0", "true", "null", "ＡB"]
    bad = {f: [] for f in FORMS}; kinds = {f: 0 for f in FORMS}; agree = {f: 0 for f in FORMS}; refused_doc = []
    def places(n):
        yield "site", P({n: ["prim", "add", ["zz", "y"]], "zz": ["local", "d.p"], "y": ["literal", "one"]}, root=n)
        yield "parameter", dict(entry="d", definitions=dict(d=dict(parameters=[n], root="r", sites=dict(r=["local", "d." + n]))))
        yield "definition", dict(entry=n, definitions={n: dict(parameters=["p"], root="r", sites=dict(r=["let", "i", "k"], i=["local", n + ".p"], k=["local", n + ".r"]))})
        yield "pool label", P(dict(r=["literal", n]))
        yield "choice", P(dict(r=["case_of", "m", n, [[0, "k"]], None], m=["case", n, 0, "v"], v=["local", "d.p"], k=["local", "d.r.b0"]))
        yield "rule variable", P(dict(r=["call", "f", ["v"]], v=["local", "d.p"]), f=dict(parameters=["q"], rules=[dict(patterns=[["con", "option", 1, [["var", n]]]], body="a"), dict(patterns=[["var", n]], body="b")], sites=dict(a=["local", "f.r0." + n], b=["local", "f.r1." + n])))
    for n in names:
        for where, g in places(n):
            D = lambda g: doc(g, pool={n: 77} if where == "pool label" else None, decl=[[n, 1]] if where == "choice" else ())
            e0, x0 = end(D(g)); ok = x0 is not None and x0[0] == 0
            if not ok: refused_doc.append((n[:9], where))
            for f in FORMS:
                v, t, h = there_and_back(f, g); kinds[f] += v == "same"
                if v != "same": bad[f].append((n[:9], where, v, "evaluator accepts the document" if ok else "evaluator refuses the document"))
                elif ok: agree[f] += ref.run(REF, D(h)) == x0
    print("cases", len(names) * 6, "of them the evaluator refuses", len(refused_doc))
    for f in FORMS:
        print(f, "same", kinds[f], "; same record of the evaluator", agree[f]); 
        for b in bad[f]: print("    ", *map(repr, b))
    print("\n== 2. shapes")
    L = ["literal", "one"]
    line("a site shared by both operands of one primitive (allowed)", P(dict(r=["prim", "sub", ["a", "a"]], a=["prim", "add", ["b", "b"]], b=["local", "d.p"])))
    line("a site shared by two fields (refused by the evaluator)", P(dict(r=["tuple", ["a", "a"]], a=L)))
    line("unreachable sites, one the child of the other", P(dict(r=L, x=["length", "y"], y=L)))
    line("a cycle", P(dict(r=["tuple", ["r"]])))
    line("a child that does not exist", P(dict(r=["length", "nowhere"])))
    line("root that does not exist", P(dict(r=L), root="nowhere"))
    line("written binders that read alike: arm b0 of the analysis at site r0, and variable b0 of rule 0", P(dict(r=["call", "f", ["v"]], v=["local", "d.p"]), f=dict(parameters=["q"], rules=[dict(patterns=[["var", "b0"]], body="r0")], sites=dict(r0=["case_of", "a", "order", [[0, "k"]], "z"], a=L, z=L, k=["local", "f.r0.b0"]))))
    line("nested analyses in subject, arm and else; branch numbers out of order", P(dict(r=["case_of", "q", "option", [[1, "x"], [0, "y"]], None], q=["case_of", "c", "order", [[2, "s"], [0, "m"]], "n"], c=["prim", "compare", ["i", "j"]], i=["literal", "two"], j=L, s=["case", "option", 1, "t"], t=["local", "d.p"], m=["literal", "none"], n=["literal", "none"], x=["local", "d.r.b0"], y=["literal", "zero"])))
    big = 10**60
    line("branch number and case number 10**60 (a document; refused at admission)", P(dict(r=["case", "option", big, "a"], a=L)))
    line("branch number written twice", P(dict(r=["case_of", "a", "option", [[0, "x"], [0, "y"]], "z"], a=L, x=L, y=L, z=L)))
    line("no arm at all, only else", P(dict(r=["case_of", "a", "option", [], "z"], a=L, z=L)))
    line("no arm and no else", P(dict(r=["case_of", "a", "option", [], None], a=L)))
    line("empty tuple; definition without parameters; empty rule list", P(dict(r=["tuple", []]), f=dict(parameters=[], root="r", sites=dict(r=L))))
    line("rules of length zero", P(dict(r=L), f=dict(parameters=["q"], rules=[], sites={})))
    line("rule without a pattern", P(dict(r=L), f=dict(parameters=["q"], rules=[dict(patterns=[], body="a")], sites=dict(a=L))))
    print("\n== 3. malformed documents: refused or silently changed?")
    F = lambda pats: P(dict(r=["call", "f", ["v"]], v=["literal", "sm"]), f=dict(parameters=["q"], rules=[dict(patterns=pats, body="a")], sites=dict(a=L)))
    X = dict(pool=dict(sm=["case", "option", 2, 1, "one"]))
    _d = doc
    def doc(g, **k): return _d(g, **dict(X, **k))
    globals()["doc"] = doc
    line("constructor pattern with two subpatterns", F([["con", "option", 1, [["var", "x"], ["var", "y"]]]]))
    line("a third member of a local", P(dict(r=["local", "d.p", "junk"])))
    line("a third member of a literal", P(dict(r=["literal", "one", ["literal", "two"]])))
    line("a fourth member of a call (the memberships of a guarded program)", P(dict(r=["call", "f", ["v"], {"0": "test"}], v=L), f=dict(parameters=["q"], root="a", sites=dict(a=["local", "f.q"]))))
    line("a third branch member", P(dict(r=["case_of", "a", "option", [[0, "x", "y"]], "z"], a=L, x=L, z=L)))
    line("a definition with root and rules", P(dict(r=L), f=dict(parameters=["q"], root="a", rules=[], sites=dict(a=L))))
    line("a definition with conditions (guarded program)", P(dict(r=L), f=dict(parameters=["q"], root="a", conditions=[dict(test="t", on=[0])], sites=dict(a=L))))
    line("a rule with another member", P(dict(r=L), f=dict(parameters=["q"], rules=[dict(patterns=[["var", "x"]], body="a", guard="g")], sites=dict(a=L))))
    line("a program with another member", dict(P(dict(r=L)), version=3))
    line("add with three operands and add with one, in one tuple", P(dict(r=["tuple", ["s", "t"]], s=["prim", "add", ["a", "b", "c"]], t=["prim", "add", ["e"]], a=L, b=L, c=L, e=L)))
    line("add with three operands alone", P(dict(r=["prim", "add", ["a", "b", "c"]], a=L, b=L, c=L)))
    line("case number -1", P(dict(r=["case", "option", -1, "a"], a=L)))
    line("case number true", P(dict(r=["case", "option", True, "a"], a=L)))
    line("case number 1.0", P(dict(r=["case", "option", 1.0, "a"], a=L)))
    line("case number written as text", P(dict(r=["case", "option", "one", "a"], a=L)))
    line("divmod", P(dict(r=["prim", "divmod", ["a", "b"]], a=L, b=L)))
    line("for", P(dict(r=["for", "a", "b", "c"], a=L, b=L, c=L)))
    line("a site that names a child by a number", P(dict(r=["length", 5])))
    print("\n== 4. malformed or unusual texts: what the reader makes of them")
    H = lambda b: "entry d\ndef d(p) root\n  " + b + "\nend\n"
    texts = {"COMPACT": [("negative case number", H("!a:v:one !k:c:option:-1")), ("negative branch number", H("!a:v:one !b:v:one ~k:s:option:-3:0")), ("number 1_0", H("!a:v:one !k:c:option:1_0")), ("number +1", H("!a:v:one !k:c:option:+1")), ("other digits (Arabic one)", H("!a:v:one !k:c:option:\u0661")), ("number 007", H("!a:v:one !k:c:option:007")), ("name %61 for a", H("!%61:v:one")), ("same site twice", H("!a:v:one !a:v:one !k:t:2")), ("operand too few", H("!a:v:one !k:+")), ("operand too many", H("!a:v:one !b:v:one !k:n")), ("tuple count 1 for 2", H("!a:v:one !b:v:one !k:t:1")), ("unknown operation", H("!a:q:one")), ("wrong mark", H("~a:v:one")), ("reference to nothing", H("&zz")), ("two entry lines", "entry d\n" + H("!a:v:one")), ("text after end", H("!a:v:one") + "hello\n"), ("no end", H("!a:v:one")[:-5]), ("empty text", ""), ("body missing", "entry d\ndef d(p) root\nend\n"), ("two bodies", H("!a:v:one\n  !b:v:one")), ("comment", H("!a:v:one # x")), ("definition twice", H("!a:v:one") + H("!a:v:one")[8:]), ("parameter twice", H("!a:v:one").replace("(p)", "(p,p)")), ("entry of no definition", H("!a:v:one").replace("entry d", "entry x"))],
             "NESTED": [("negative case number", H("@k!make(option,-1,@a!lit(one))")), ("number 007", H("@k!make(option,007,@a!lit(one))")), ("name %61 for a", H("@%61!lit(one)")), ("same site twice", H("@k!tuple(@a!lit(one),@a!lit(one))")), ("one operand", H("@k!add(@a!lit(one))")), ("three operands", H("@k!add(@a!lit(one),@b!lit(one),@c!lit(one))")), ("wrong mark", H("@a~lit(one)")), ("reference to nothing", H("&zz")), ("reference to an unnamed site's later name", H("!add(!lit(one),&u1)")), ("no else", H("~choose(option,!lit(one),0:!lit(one))")), ("missing bracket", H("@k!tuple(@a!lit(one)")), ("text after end", H("@a!lit(one)") + "hello\n"), ("two bodies", H("@a!lit(one)\n  @b!lit(one)")), ("a comment as in the page's own example", H("@a!lit(one)   # paid")), ("empty text", ""), ("definition twice", H("@a!lit(one)") + H("@a!lit(one)")[8:]), ("parameter twice", H("@a!lit(one)").replace("(p)", "(p,p)"))],
             "EXPLICIT": [("root names nothing", "entry d\ndef d(p) root r\n  a = literal one\nend\n"), ("number 007", "entry d\ndef d(p) root k\n  a = literal one\n  k = make(option,007,a)\nend\n"), ("site twice", "entry d\ndef d(p) root a\n  a = literal one\n  a = literal one\nend\n"), ("two entry lines", "entry d\nentry d\ndef d(p) root a\n  a = literal one\nend\n"), ("empty text", ""), ("rules in a root definition", "entry d\ndef d(p) root a\n  rule var(x) -> a\n  a = literal one\nend\n")]}
    for f, ts in texts.items():
        for t, x in ts:
            try: g = FORMS[f][1](x); s = "ACCEPTED as " + json.dumps(g["definitions"]["d"], ensure_ascii=False) + " | evaluator: " + end(doc(g))[0]
            except Exception as q: s = "refused, %s: %s" % (type(q).__name__, str(q)[:70])
            print("   %-8s %-42s %s" % (f, t, s[:330]))
    print("\n== 5. depth and size: chain of n lets, each reading the one before (a tree; the evaluator accepts it)")
    for n in (50, 100, 200, 300, 330, 400, 490, 900, 1100, 3000):
        s = {}
        for i in range(n): s["l%d" % i] = ["let", "i%d" % i, "l%d" % (i + 1)]; s["i%d" % i] = ["local", "d.l%d" % (i - 1) if i else "d.p"]
        s["l%d" % n] = ["local", "d.l%d" % (n - 1)]; g = P(s, root="l0"); a = end(doc(g))[0]; out = []
        for f in FORMS:
            v, t, h = there_and_back(f, g); out.append("%s %s" % (f, "same, %d bytes" % len(t) if v == "same" else v + " " + t[:30]))
        print("  ", n, "|", a, "|", " | ".join(out))
