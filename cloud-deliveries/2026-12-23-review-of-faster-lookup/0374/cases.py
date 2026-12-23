"""python3 -B cases.py NOTATION.PY REF : hand-made cases. Each line says what happened; no line is a pass by itself."""
import importlib.util, json, pathlib, sys
here = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(here), str(here.parent / "shared")]
import ref
spec = importlib.util.spec_from_file_location("notation", sys.argv[1]); N = importlib.util.module_from_spec(spec); spec.loader.exec_module(N); REF = sys.argv[2]
def doc(g, pool=None, inp=2, decl=None, W=10**6, C=10**6):
    pool = dict(pool or {"one": 1}); pool.setdefault("INPUT", inp)
    return dict(batch="R", start="S", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"), export="b", program="P", schedule="no-external-interruption", scope="serial-root"),
        pool=pool, admissions={"h": "INPUT"}, offered=["h"], grant=dict(W=W, C=C), declarations=decl or [], program=g, selection=[g["entry"], "entry", 1], builtin_pool=[])
def run(d):
    x, out, err = ref.run(REF, d)
    if x: return "exit %d %s" % (x, err.strip()[:130])
    q = json.loads(out.splitlines()[-1])
    if q["kind"] == "pre-entry": return "pre-entry " + json.dumps(q["report"])[:150]
    ev = [e for e in map(json.loads, out.splitlines()) if e["kind"] == "private-event"]
    return "W,C %s, %d events, %s" % (ev[-1]["committed_pair"], len(ev), next(k for k in ("stop", "failure", "result") if k in q["projection"]))
def text(name, t, **kw):
    try: g, m, d = N.parse(t, **kw)
    except Exception as x: print("TEXT %-34s REFUSED %s: %s" % (name, type(x).__name__, str(x)[:120])); return None
    try: r = run(doc(g, d["constants"], decl=[list(x) for x in d["choices"].items()]))
    except Exception as x: r = "no run: " + type(x).__name__
    print("TEXT %-34s accepted; evaluator: %s" % (name, r)); return g
def program(name, g, **kw):
    e = run(doc(g, **kw))
    try: t = N.inverse(g)
    except Exception as x: print("PROG %-34s inverse REFUSED %s: %s; evaluator: %s" % (name, type(x).__name__, str(x)[:70], e)); return
    r = []
    for mode, k in (("graph-only", dict(graph_only=True)), ("strict", dict(external_pool=True))):
        try: g2 = N.parse(t, **k)[0]; r.append(mode + (" same" if json.dumps(g2) == json.dumps(g) or N.canonical(g2) == N.canonical(g) else " CHANGED to " + run(doc(g2, **kw))))
        except Exception as x: r.append("%s refused (%s)" % (mode, str(x)[:75]))
    print("PROG %-34s %s; evaluator on the original: %s" % (name, "; ".join(r), e))
def one(sites, root="r", ps=("x",), **more): return {"entry": "m", "definitions": {"m": dict(parameters=list(ps), root=root, sites=sites), **more}}
RD = ["local", "m.x"]
print("-- texts that look alike")
A = "entry m\ndef m(x) root r\n  r = read x\nend\n"; text("plain", A)
for ch in ("\u2028", "\x0b", "\x1c", "\u0085", "\r"):
    text("comment hides code after U+%04X" % ord(ch), "entry m # first program%sdef m(x) root r%s r = add(a,a)%s a = read x%send\n" % (ch, ch, ch, ch) + A.replace("entry m\n", "").replace("def m", "def n"))
text("names equal after normalization", 'entry m\nconst "\u00e9" 1\nconst "e\u0301" 1606938044258990275541962092341162602522202993782792835301376\ndef m(x) root r\n r = add(a,b)\n a = literal "e\u0301"\n b = read x\nend\n')
text("the same picture, other name", 'entry m\nconst "\u00e9" 1\nconst "e\u0301" 1606938044258990275541962092341162602522202993782792835301376\ndef m(x) root r\n r = add(a,b)\n a = literal "\u00e9"\n b = read x\nend\n')
print("-- one program text, two documents (inverse drops the pool)")
G = one({"r": ["prim", "add", ["a", "b"]], "a": ["literal", "k"], "b": RD}); D = [doc(G, {"k": v}) for v in (1, 2**200)]
print("texts equal:", N.inverse(D[0]) == N.inverse(D[1]), "|", run(D[0]), "|", run(D[1])); print("back from the text without the pool:", run(doc(N.parse(N.inverse(D[0]), graph_only=True)[0], {})))
print("-- strict and graph-only on one text")
T = "entry m\ndef m(x) root r\n r = read x\nend\n"; print("  strict", N.parse(T)[0]["definitions"]["m"]["sites"]); text("graph-only read x", T, graph_only=True)
print("-- malformed texts")
H = "entry m\ndef m(x) root r\n"
for n, t in (("numeral 007", "entry m\nconst k 007\ndef m(x) root r\n r = literal k\nend\n"), ("site named (", H + " ( = read x\n r = tuple(\"(\")\nend\n"), ("site named 5", H + " 5 = read x\n r = tuple(\"5\")\nend\n"), ("double site", H + " r = read x\n r = read x\nend\n"), ("two entries", "entry m\n" + H + " r = read x\nend\n"),
             ("no end", H + " r = read x\n"), ("trailing word", H + " r = read x y\nend\n"), ("trailing comma", H + " r = tuple(a,)\n a = read x\nend\n"), ("unreachable site", H + " r = read x\n q = read x\nend\n"), ("shared site in a tuple", H + " r = tuple(a,a)\n a = read x\nend\n"),
             ("shared in primitive", H + " r = add(a,a)\n a = read x\nend\n"), ("choice option 5", "entry m\nchoice option 5\ndef m(x) root r\n r = make(option,4,a)\n a = read x\nend\n"), ("equal constants", "entry m\nconst a 7\nconst b 7\ndef m(x) root r\n r = literal a\nend\n"),
             ("undeclared choice", H + " r = make(foo,4,a)\n a = read x\nend\n"), ("no constant declared", H + " r = literal nowhere\nend\n"), ("unknown escape", H + ' r = read "\\x"\nend\n'), ("lone surrogate", 'entry "\\ud800"\ndef "\\ud800"(x) root r\n r = read x\nend\n'),
             ("shadowed branch binder b0", H + " r = choose(a,truth,0:s,else:e)\n a = read x\n s = choose(b,truth,0:c,else:d)\n b = read x\n c = read b0\n d = read x\n e = read x\nend\n"),
             ("empty name", 'entry ""\ndef ""(x) root r\n r = read x\nend\n'), ("name with a dot", 'entry a.b\ndef a.b(x) root r\n r = read x\nend\n'), ("numeral of 5000 digits", "entry m\nconst k " + "9" * 5000 + "\ndef m(x) root r\n r = literal k\nend\n")): text(n, t)
print("-- program documents, good and bad")
program("control: read", one({"r": RD}))
for s in ("end", "rule", "else", "entry2", "read", "-", "5", "a b", "[x]", '"', "\\", "\n", "\x01", "w" * 100000, "e\u0301", "\u2028", "\u0085", "\x7f"): program("site %r" % s[:9], one({s: RD}, s))
program("site with a dot", one({"a.b": RD}, "a.b")); program("empty site", one({"": RD}, ""))
program("pattern with two subpatterns", one({"r": ["call", "f", ["a"]], "a": RD}, f=dict(parameters=["p"], rules=[dict(patterns=[["con", "option", 1, [["var", "v"], ["var", "w"]]]], body="b")], sites={"b": ["local", "f.r0.v"]})))
program("unknown pattern word", one({"r": ["call", "f", ["a"]], "a": RD}, f=dict(parameters=["p"], rules=[dict(patterns=[["konst", "option", 1, []]], body="b")], sites={"b": ["literal", "one"]})))
program("prim named tuple", one({"r": ["prim", "tuple", ["a", "b"]], "a": RD, "b": RD}))
program("literal with a third part", one({"r": ["literal", "one", "two"]})); program("case number as a string", one({"r": ["case", "option", "1", "a"], "a": RD}))
program("extra member in a definition", {"entry": "m", "definitions": {"m": dict(parameters=["x"], root="r", sites={"r": RD}, note="kept?")}})
program("extra member in the program", dict(one({"r": RD}), note="kept?"))
program("root and rules at once", {"entry": "m", "definitions": {"m": dict(parameters=["x"], root="r", rules=[dict(patterns=[["var", "v"]], body="r")], sites={"r": RD})}})
program("rule member that is not known", one({"r": ["call", "f", ["a"]], "a": RD}, f=dict(parameters=["p"], rules=[dict(patterns=[["var", "v"]], body="b", note="?")], sites={"b": ["local", "f.r0.v"]})))
program("shared site in a tuple", one({"r": ["tuple", ["a", "a"]], "a": RD})); program("unreachable site", one({"r": RD, "q": RD}))
program("choice name with bracket", one({"r": ["case", "o(1", 0, "a"], "a": RD}), decl=[["o(1", 1]])
program("uncalled definition", one({"r": RD}, f=dict(parameters=["p"], root="r", sites={"r": ["local", "f.p"]})))
program("two binders of one written name", one({"r": ["call", "f", ["a"]], "a": RD}, f=dict(parameters=["p"], rules=[dict(patterns=[["var", "b0"]], body="r0")], sites={"r0": ["case_of", "q", "truth", [[0, "s"]], "e"], "q": ["literal", "one"], "s": ["local", "f.r0.b0"], "e": ["literal", "one"]})))
program("branch number twice", one({"r": ["case_of", "a", "truth", [[0, "b"], [0, "c"]], "d"], "a": RD, "b": RD, "c": RD, "d": RD}))
program("analysis under add", one({"r": ["prim", "add", ["a", "b"]], "b": RD, "a": ["case_of", "s", "truth", [], "d"], "s": RD, "d": RD}))
program("empty rule list, not called", one({"r": RD}, f=dict(parameters=["p"], rules=[], sites={})))
def chain(k): return one({**{"s%d" % j: ["let", "i%d" % j, "s%d" % (j + 1)] for j in range(k)}, **{"i%d" % j: RD for j in range(k)}, "s%d" % k: RD}, "s0")
for k in (100, 400, 600, 5000): program("%d lets, one in the other" % k, chain(k))
print("-- the example's price"); g, m, d = N.parse("entry main\nconst one 1\ndef main(x) root sum\n a = read x\n b = literal one\n sum = add(a,b)\nend\n"); print("  ", run(N.start(g, d, 2, 100, 100)))
print("-- one line that pays in two places"); text("comparebranch", H + " r = comparebranch(c,a,b,l,e,g)\n a = read x\n b = read x\n l = read x\n e = read x\n g = read x\nend\n"); text("compare, then choose", H + " r = choose(c,order,0:l,1:e,2:g,else:-)\n c = compare(a,b)\n a = read x\n b = read x\n l = read x\n e = read x\n g = read x\nend\n"); text("add(a,b)", H + " r = add(a,b)\n a = read x\n b = read x\nend\n")
