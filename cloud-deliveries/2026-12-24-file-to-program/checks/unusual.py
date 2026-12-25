#!/usr/bin/env python3
"""unusual.py TREE EVALUATOR [E4RUN [FRAMES]]: documents that are well formed letter by letter, or nearly, but written as nobody writes them. Both readers get each:
the evaluator's (json_in.ml, program.ml) and Lean's (Decode.lean, through e4run). Compared: refused or not, the number or cause of the grounds, and the whole run
with places, prices, names and balances, for both observers. FRAMES: other documents instead, as docs.py of algebra-read writes them; an end of line in one becomes
a space, since e4run takes one document from each line. The comparison is that of TREE/reference/lean/E4/checks/compare.py."""
import collections, copy, json, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
tree, evaluator = Path(sys.argv[1]).resolve(), sys.argv[2]
lean = sys.argv[3] if len(sys.argv) > 3 else str(tree / "reference/lean/E4/.lake/build/bin/e4run")
argv, sys.argv = sys.argv, sys.argv[:1]
sys.path.insert(0, str(tree / "reference/lean/E4/checks"))
import compare as C

raw = lambda d: json.dumps(d, ensure_ascii=False, separators=(",", ":"))
BASE = {"batch": "b", "start": "s", "context": {"admission": "a", "admission_map": "m", "build": "u", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-pair"},
        "export": "b", "program": "p", "schedule": "no-external-interruption", "scope": "serial-root"},
        "pool": {"in": ["tuple", ["n5", "hot"]], "n5": 5, "two": 2, "unit": ["tuple", []], "hot": ["case", "hue", 3, 1, "n5"]},
        "admissions": {"input": "in"}, "offered": ["input"], "grant": {"W": 100000, "C": 100000}, "declarations": [["hue", 3]],
        "program": {"entry": "main", "definitions": {
            "main": {"parameters": ["x"], "root": "l", "sites": {"l": ["let", "g", "c"], "g": ["get", "x0", "i"], "x0": ["local", "main.x"], "i": ["literal", "two2"],
                "c": ["call", "pick", ["x1", "y"]], "x1": ["local", "main.x"], "y": ["local", "main.l"]}},
            "pick": {"parameters": ["p", "q"], "root": "k", "sites": {"k": ["case_of", "s", "hue", [[1, "a"], [0, "z"]], "e"], "s": ["get", "p0", "one"], "p0": ["local", "pick.p"],
                "one": ["literal", "one1"], "a": ["prim", "mul", ["a1", "a1"]], "a1": ["local", "pick.k.b0"], "z": ["length", "z1"], "z1": ["local", "pick.p"], "e": ["call", "rule", ["e1"]], "e1": ["local", "pick.q"]}},
            "rule": {"parameters": ["r"], "rules": [{"patterns": [["con", "option", 1, [["var", "v"]]]], "body": "b"}, {"patterns": [["var", "w"]], "body": "d"}],
                "sites": {"b": ["local", "rule.r0.v"], "d": ["tuple", ["d1"]], "d1": ["local", "rule.r1.w"]}}}},
        "selection": ["main", "entry", 1], "builtin_pool": []}
BASE["pool"].update({"two2": 0, "one1": 1})
DOCS = []
def doc(name, change=None, text=None):
    d = copy.deepcopy(BASE)
    if change: change(d)
    t = raw(d)
    if text: t2 = text(t); assert t2 != t, name; t = t2
    DOCS.append((name, t if isinstance(t, bytes) else t.encode("utf-8")))
D = lambda d, n="main": d["program"]["definitions"][n]
def put(*path, value):
    def f(d):
        for p in path[:-1]: d = d[p]
        d[path[-1]] = value
    return f
def sites(n, **kw): return lambda d: D(d, n)["sites"].update(kw)
def rename(old, new): return lambda t: t.replace(old, new)
def swap(d, *path):
    for p in path[:-1]: d = d[p]
    d[path[-1]] = dict(reversed(d[path[-1]].items()))
doc("base")
# one content, written in another way
doc("natural by its digits", put("pool", "n5", value=["natural", 3, "101"]))
doc("digits, highest one first (110 is 3, then a 0 on top)", put("pool", "n5", value=["natural", 3, "110"]))
doc("digits, wrong count", put("pool", "n5", value=["natural", 4, "101"]))
doc("digits of zero", put("pool", "two2", value=["natural", 1, "0"]))
doc("zero without digits", put("pool", "two2", value=["natural", 0, ""]))
doc("a digit 2", put("pool", "n5", value=["natural", 3, "121"]))
doc("one natural twice, once by digits", put("pool", "again", value=["natural", 3, "101"]))
doc("one tuple twice", put("pool", "again", value=["tuple", []]))
doc("one case twice", put("pool", "again", value=["case", "hue", 3, 1, "n5"]))
doc("one case with another count", put("pool", "again", value=["case", "hue", 4, 1, "n5"]))
# labels and names
for n, s in [("empty", ""), ("a dot", "a.b"), ("a space", "a b"), ("DEL", "a\x7fb"), ("not a character U+FFFE", "a\ufffe"), ("line separator", "\u2028"), ("beyond 16 bits", "\U0001F9F6"), ("quotes of print", "“a”"), ("slash and tilde", "a/b~c")]:
    doc(f"a label: {n}", lambda d, s=s: (d["pool"].update({s: d["pool"].pop("two2")}), sites("main", i=["literal", s])(d)))
doc("two labels that look alike (é in one and in two characters)", lambda d: (d["pool"].update({"\u00e9": 7, "e\u0301": 8}), sites("main", i=["literal", "e\u0301"])(d)))
doc("Latin a and Cyrillic a as labels", lambda d: (d["pool"].update({"a": 7, "\u0430": 8}), sites("main", i=["literal", "\u0430"])(d)))
for n, s in [("a dot", "h.e"), ("brackets", "h()"), ("a comma", "h,e"), ("angle brackets", "h⟨"), ("empty", ""), ("a space", "h e"), ("an umlaut", "hüe")]:
    doc(f"a choice: {n}", text=lambda t, s=s: t.replace('"hue"', json.dumps(s, ensure_ascii=False)))
for n, s in [("entry", "entry"), ("with a dot", "a.b"), ("empty", ""), ("like a rule's place", "r0"), ("like a branch's place", "b0"), ("with a space", "a b"), ("a number", "0")]:
    doc(f"a site: {n}", text=lambda t, s=s: t.replace('"g"', json.dumps(s)))
    doc(f"a parameter: {n}", text=lambda t, s=s: t.replace('"parameters":["r"]', f'"parameters":[{json.dumps(s)}]'))
doc("a definition named entry", text=lambda t: t.replace('"rule"', '"entry"').replace("rule.r", "entry.r"))
doc("a definition with a dot", text=lambda t: t.replace('"rule"', '"ru.le"').replace("rule.r", "ru.le.r"))
doc("a parameter named as a site", text=lambda t: t.replace('"parameters":["x"]', '"parameters":["g"]').replace("main.x", "main.g"))
doc("a pattern variable named as the parameter", text=lambda t: t.replace('["var","w"]', '["var","r"]').replace("rule.r1.w", "rule.r1.r"))
doc("a pattern variable: empty", text=lambda t: t.replace('["var","w"]', '["var",""]').replace("rule.r1.w", "rule.r1."))
# the order in which things stand
doc("sites the other way round", lambda d: [swap(d, "program", "definitions", n, "sites") for n in ("main", "pick", "rule")])
doc("definitions the other way round", lambda d: swap(d, "program", "definitions"))
doc("pool the other way round", lambda d: swap(d, "pool"))
doc("all members the other way round", lambda d: [d.__setitem__(k, d.pop(k)) for k in reversed(list(d))])
doc("declarations as an object", put("declarations", value={"hue": 3}))
doc("two choices, not in the order of the alphabet", put("declarations", value=[["zoo", 1], ["hue", 3]]))
# declarations
doc("a choice declared twice alike", put("declarations", value=[["hue", 3], ["hue", 3]]))
doc("a choice declared twice, unlike", put("declarations", value=[["hue", 3], ["hue", 4]]))
doc("a built-in choice declared again", put("declarations", value=[["hue", 3], ["option", 2]]))
doc("a choice without cases, unused", put("declarations", value=[["hue", 3], ["no", 0]]))
doc("a declared count beyond 64 bits", lambda d: (put("declarations", value=[["hue", 2**70]])(d), put("pool", "hot", value=["case", "hue", 2**70, 2**70 - 1, "n5"])(d)))
doc("a case number equal to the count, beyond 64 bits", lambda d: (put("declarations", value=[["hue", 2**70]])(d), put("pool", "hot", value=["case", "hue", 2**70, 2**70, "n5"])(d)))
doc("a branch number that is 1 modulo 2^64", lambda d: (put("declarations", value=[["hue", 2**70]])(d), put("pool", "hot", value=["case", "hue", 2**70, 1, "n5"])(d), sites("pick", k=["case_of", "s", "hue", [[1, "a"], [2**64 + 1, "z"]], "e"])(d)))
# expressions
doc("one site as both operands of get", sites("main", g=["get", "x0", "x0"]))
doc("one site twice in a tuple", sites("rule", d=["tuple", ["d1", "d1"]]))
doc("one site under two parents", sites("main", c=["call", "pick", ["x0", "y"]]))
doc("a site that nothing reaches", sites("main", lost=["literal", "two"]))
doc("a site that contains itself", sites("main", y=["length", "y"]))
doc("a call of a definition that isn't there", sites("main", c=["call", "gone", ["x1", "y"]]))
doc("a call without arguments", sites("main", c=["call", "pick", []]))
doc("an unknown binder", sites("main", x0=["local", "main.z"]))
doc("the binder of a let inside its own first part", sites("main", x0=["local", "main.l"]))
doc("a binder of another definition", sites("main", x0=["local", "pick.p"]))
doc("the binder of another branch", sites("pick", z1=["local", "pick.k.b0"]))
doc("no else, not all cases", sites("pick", k=["case_of", "s", "hue", [[1, "a"], [0, "z"]], None], e=["local", "pick.q"]))
doc("no else and its sites left out", lambda d: (sites("pick", k=["case_of", "s", "hue", [[1, "a"], [0, "z"]], None])(d), D(d, "pick")["sites"].pop("e"), D(d, "pick")["sites"].pop("e1")))
doc("all cases, no else", lambda d: (sites("pick", k=["case_of", "s", "hue", [[1, "a"], [0, "z"], [2, "e"]], None])(d)))
doc("a branch twice", sites("pick", k=["case_of", "s", "hue", [[1, "a"], [1, "z"]], "e"]))
doc("no branch at all", lambda d: (sites("pick", k=["case_of", "s", "hue", [], "e"])(d), [D(d, "pick")["sites"].pop(k) for k in ("a", "a1", "z", "z1")]))
doc("a case analysis as an operand", sites("rule", d=["tuple", ["d2"]], d2=["case_of", "d1", "option", [], "d3"], d3=["literal", "two"]))
doc("a node with one member too many", sites("main", x0=["local", "main.x", None]))
doc("an unknown operation", sites("pick", a=["prim", "div", ["a1", "a1"]]))
doc("the first letter of an operation large", sites("pick", a=["prim", "Mul", ["a1", "a1"]]))
doc("a definition that nobody calls", put("program", "definitions", "idle", value={"parameters": ["x"], "root": "r", "sites": {"r": ["local", "idle.x"]}}))
doc("a definition that nobody calls, with a fault in it", put("program", "definitions", "idle", value={"parameters": ["x"], "root": "r", "sites": {"r": ["local", "idle.y"]}}))
# rules and roots
doc("a root and rules", put("program", "definitions", "rule", "root", value="b"))
doc("neither root nor rules", lambda d: D(d, "rule").pop("rules"))
doc("no rule in the list", lambda d: (D(d, "rule").__setitem__("rules", []), D(d, "rule").__setitem__("sites", {})))
doc("rules null, with a root", lambda d: (D(d, "rule").__setitem__("rules", None), D(d, "rule").__setitem__("root", "b")))
doc("a variable twice in one rule", lambda d: (D(d, "rule").__setitem__("parameters", ["r", "s"]), sites("pick", e=["call", "rule", ["e1", "e2"]], e2=["local", "pick.q"])(d),
    D(d, "rule")["rules"].__setitem__(0, {"patterns": [["var", "v"], ["var", "v"]], "body": "b"}), D(d, "rule")["rules"].__setitem__(1, {"patterns": [["var", "w"], ["var", "u"]], "body": "d"})))
doc("too few patterns", lambda d: D(d, "rule")["rules"][1].__setitem__("patterns", []))
doc("a constructor with two parts", lambda d: D(d, "rule")["rules"][0]["patterns"].__setitem__(0, ["con", "option", 1, [["var", "v"], ["var", "u"]]]))
doc("an entry with rules", put("program", "entry", value="rule"))
doc("an entry with two parameters", put("program", "entry", value="pick"))
# pool
doc("a ring in the pool, unused", put("pool", "ring", value=["tuple", ["ring"]]))
doc("a label that isn't there, unused", put("pool", "bad", value=["tuple", ["gone"]]))
doc("a faulty case in the pool, unused", put("pool", "bad", value=["case", "nohue", 3, 1, "n5"]))
doc("a faulty case in builtin_pool", lambda d: (put("pool", "bad", value=["case", "nohue", 3, 1, "n5"])(d), put("builtin_pool", value=["bad"])(d)))
doc("one label twice in builtin_pool", put("builtin_pool", value=["n5", "n5"]))
doc("an unknown label in builtin_pool", put("builtin_pool", value=["gone"]))
# offer, grant, selection, schedule
doc("two handles for one label", put("admissions", value={"input": "in", "other": "in"}))
doc("two offered handles", put("offered", value=["input", "input"]))
doc("an offered handle that isn't admitted", put("offered", value=["in"]))
doc("no C in the grant", lambda d: d["grant"].pop("C"))
doc("a grant beyond 64 bits", put("grant", value={"W": 2**64, "C": 2**64 + 1}))
doc("an empty grant", put("grant", value={"W": 0, "C": 0}))
doc("a visit beyond 64 bits in the selection", put("selection", value=["main", "entry", 2**64 + 1]))
doc("visit 0 in the selection", put("selection", value=["main", "entry", 0]))
doc("the selection at a let", put("selection", value=["main", "l", 1]))
doc("the selection at the entry of another definition", put("selection", value=["pick", "entry", 1]))
S = lambda f, o, v, a="hold", c="why": put("context", "schedule", value={"selection": [f, o, v], "after": a, "cause": c})
doc("stopped at hold", S("pick", "s", 1)); doc("stopped after commit at the entry", S("main", "entry", 1, "commit")); doc("stopped before a quote", S("pick", "a", 1, "before-quote"))
doc("stopped at a let", S("main", "l", 1)); doc("stopped at visit 0", S("main", "entry", 0)); doc("stopped at a visit beyond 64 bits", S("main", "entry", 2**64 + 1))
doc("a stop without a cause", S("pick", "s", 1, "hold", "")); doc("a stop at an unknown phase", S("pick", "s", 1, "held"))
doc("another profile", put("context", "descriptors", "profile", value="a3b-pair")); doc("the oldest profile", put("context", "descriptors", "profile", value="a3a-pair"))
# letters
doc("tabs, returns and spaces everywhere", text=lambda t: t.replace(",", " ,\t\r ").replace(":[", " :\r[ "))
doc("a form feed between two members", text=lambda t: t.replace(',"start"', ',\f"start"', 1))
doc("a no-break space between two members", text=lambda t: t.replace(',"start"', ',\u00a0"start"', 1))
doc("a byte-order mark in front", text=lambda t: "\ufeff" + t); doc("a zero byte behind", text=lambda t: t + "\0"); doc("a zero byte in a string", text=lambda t: t.replace('"u"', '"u\0"'))
for n, h in [("a surrogate", "eda080"), ("a slash in two bytes", "c0af"), ("above U+10FFFF", "f4908080"), ("a byte that only continues", "80"), ("a letter cut short", "e282")]:
    doc(f"not UTF-8 in a string: {n}", text=lambda t, h=h: t.encode().replace(b'"u"', b'"u' + bytes.fromhex(h) + b'"'))
doc("an escape in a string", text=lambda t: t.replace('"u"', '"\\u0075"')); doc("a comma too many", text=lambda t: t.replace('"n5":5', '"n5":5,,')); doc("a comma before a bracket", text=lambda t: t.replace('["input"]', '["input",]'))
for n in ["05", "00", "-5", "+5", "5.0", "5e0", "٥", "5 5", "0x5", "true"]: doc(f"a number: {n}", text=lambda t, n=n: t.replace('"n5":5', '"n5":' + n))
doc("a number of 5000 digits", text=lambda t: t.replace('"n5":5', '"n5":' + "7" * 5000))
doc("a member twice", text=lambda t: t.replace('"n5":5', '"n5":5,"n5":5')); doc("a member twice, unlike", text=lambda t: t.replace('"batch":"b"', '"batch":"b","batch":"c"'))
doc("nul", text=lambda t: t.replace('"e"]', "nul]")); doc("nullx", text=lambda t: t.replace('"e"]', "nullx]")); doc("two documents", text=lambda t: t + t); doc("only a string", text=lambda t: '"x"'); doc("nothing", text=lambda t: " ")
doc("a member that nobody knows", put("note", value="x")); doc("a member that only older starts have", put("reading", value="x")); doc("an unknown member in a definition", put("program", "definitions", "main", "note", value="x"))


def lean_says(raw):
    assert b"\n" not in raw
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / "d"; f.write_bytes(raw)
        p = subprocess.run([lean, str(f)], capture_output=True, timeout=100)
    if p.returncode or p.stdout.count(b"\n") != 1: return {"broken": p.returncode}
    o = json.loads(p.stdout); why = o["ordinary"].get("refused", "")
    assert not str(why).startswith("internal"), why
    return {x: {"refused": True} if "refused" in o[x] else o[x] for x in C.OBSERVERS}, why
def one(d):
    name, raw = d
    if len(argv) > 4:
        try: profile = json.loads(raw)["context"]["descriptors"]["profile"]
        except Exception: profile = "a3b-pair"
        if profile not in ("a3a-pair", "a3b-pair", "a4-pair"): return name, "of an older edition", "", None
    try: theirs = C.ask(evaluator, raw)
    except AssertionError as e: return name, "not compared: " + str(e)[:100], "", None
    ours, why = lean_says(raw)
    kind = theirs["ordinary"]; kind = "run: " + kind["run"]["end"]["kind"] if "run" in kind else next(iter(kind)) + (f" {kind['grounds']}" if "grounds" in kind else f": {kind['report']}" if "report" in kind else "")
    return name, kind, why, None if ours == theirs else C.difference(ours, theirs)
if len(argv) > 4:
    b, i, DOCS = Path(argv[4]).read_bytes(), 0, []
    while i < len(b):
        j = b.index(b"\n", i); n = int(b[i:j]); DOCS.append((f"#{len(DOCS)}", b[j + 1:j + 1 + n].replace(b"\n", b" "))); i = j + n + 2
with ThreadPoolExecutor(4) as ex: rows = list(ex.map(one, DOCS))
for r in rows: print(f"{'DIFFERENT ' + r[3] if r[3] else 'same'}\t{r[1]}\t{r[0]}\t{r[2]}")
print(len(rows), "documents,", sum(1 for r in rows if r[3]), "different;", dict(collections.Counter(r[1].split(":")[0] for r in rows)))
