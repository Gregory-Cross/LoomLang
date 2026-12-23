"""Refusals and reports before entry. Written for this review from E3-a, E3-d and PROGRAM-INPUT.md, lines 14 to 56.

  python3 -I -B faults.py          needs LOOM_RUST and LOOM_REFERENCE

1. hand: single documents whose due answer was worked out from the page first.
2. pairs: every two of the 21 causes and of the document errors in one document. Two causes must give the sum of the grounds, a document error
   beside a cause must win, and the screen for analyses as operands must come last.
3. bytes: one byte changed, put in or taken out at places of a small document.
"""
import collections, concurrent.futures as cf, copy, itertools, json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c

lit = lambda: ["literal", "one"]


def base(profile="a3b-pair"):
    """A start that runs and has a place for every fault."""
    return {
        "admissions": {"h": "one"}, "batch": "f", "builtin_pool": ["empty", "none"],
        "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile},
                    "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"},
        "declarations": [["a", 2], ["z", 0]], "grant": {"W": 500, "C": 500}, "offered": ["h"],
        "pool": {"one": 1, "empty": ["tuple", []], "none": ["case", "option", 2, 0, "empty"], "a0": ["case", "a", 2, 0, "one"]},
        "program": {"entry": "d", "definitions": {
            "d": {"parameters": ["p"], "root": "n", "sites": {"n": ["tuple", ["v", "w", "x", "y"]], "v": lit(), "w": ["case", "a", 1, "w1"], "w1": lit(),
                                                              "x": ["let", "x1", "x2"], "x1": lit(), "x2": ["local", "d.x"], "y": ["length", "y1"], "y1": ["literal", "a0"]}},
            "u": {"parameters": ["q"], "root": "k", "sites": {"k": ["local", "u.q"]}}}},
        "selection": ["d", "v", 1], "start": "s"}


def site(d, form, **more):
    """Puts a form under the entry's tuple, with its children."""
    s = d["program"]["definitions"]["d"]["sites"]
    n = "e%d" % len(s)
    s["n"][1].append(n)
    names = {k: "%s_%s" % (n, k) for k in more}
    swap = lambda x: names.get(x, x) if isinstance(x, str) else [swap(y) for y in x] if isinstance(x, list) else x
    s[n] = [form[0], *swap(form[1:])]
    for k, f in more.items():
        s[names[k]] = [f[0], *swap(f[1:])] if f[0] not in ("literal", "local") else f
    return n


def rule(d, parameters, *heads):
    n = "g%d" % len(d["program"]["definitions"])
    d["program"]["definitions"][n] = {"parameters": parameters, "sites": {"m%d" % i: lit() for i in range(len(heads))},
                                      "rules": [{"patterns": h, "body": "m%d" % i} for i, h in enumerate(heads)]}


def put(d, path, v):
    for k in path[:-1]:
        d = d[k]
    d[path[-1]] = v


def drop(d, *path):
    for k in path[:-1]:
        d = d[k]
    del d[path[-1]]


x, y = ["var", "x"], ["var", "y"]
# cause -> (what puts it in, grounds for ordinary, grounds for linked-exact)
CAUSES = {
    "missing-required-grant": (lambda d: drop(d, "grant", "C"), 1, 1),
    "visit-zero": (lambda d: put(d, ["selection", 2], 0), 0, 1),
    "unknown-occurrence": (lambda d: put(d, ["selection", 1], "nowhere"), 0, 1),
    "structural-selection": (lambda d: put(d, ["selection", 1], "x"), 0, 1),
    "unadmitted-handle": (lambda d: put(d, ["offered"], ["stranger"]), 1, 1),
    "built-in-choice-redeclared": (lambda d: d["declarations"].append(["truth", 2]), 1, 1),
    "duplicate-choice-declaration": (lambda d: d["declarations"].extend([["twice", 1], ["twice", 1]]), 1, 1),
    "choice-descriptor-outside-program": (lambda d: (put(d, ["pool", "gh"], ["case", "ghost", 1, 0, "one"]), site(d, ["literal", "gh"])), 1, 1),
    "root-case-number-out-of-range": (lambda d: (put(d, ["pool", "a7"], ["case", "a", 2, 7, "one"]), d["builtin_pool"].append("a7")), 1, 1),
    "undeclared-choice": (lambda d: site(d, ["case", "spook", 0, "c"], c=lit()), 1, 1),
    "case-number-out-of-range": (lambda d: site(d, ["case", "a", 2, "c"], c=lit()), 1, 1),
    "undeclared-analysis-choice": (lambda d: site(d, ["case_of", "c", "spook", [], "e"], c=lit(), e=lit()), 1, 1),
    "duplicate-branch-number": (lambda d: site(d, ["case_of", "c", "a", [[1, "f"], [1, "g"]], "e"], c=lit(), e=lit(), f=lit(), g=lit()), 1, 1),
    "branch-number-out-of-range": (lambda d: site(d, ["case_of", "c", "a", [[2, "f"]], "e"], c=lit(), e=lit(), f=lit()), 1, 1),
    "incomplete-case-coverage": (lambda d: site(d, ["case_of", "c", "a", [[1, "f"]], None], c=lit(), f=lit()), 1, 1),
    "empty-rule-definition": (lambda d: rule(d, ["q"]), 1, 1),
    "rule-head-arity": (lambda d: rule(d, ["q"], [x, y]), 1, 1),
    "duplicate-pattern-variable": (lambda d: rule(d, ["q", "r"], [x, x]), 1, 1),
    "undeclared-pattern-choice": (lambda d: rule(d, ["q"], [["con", "spook", 0, [x]]]), 1, 1),
    "pattern-alternative-out-of-range": (lambda d: rule(d, ["q"], [["con", "a", 0, [["con", "a", 2, []]]]]), 1, 1),
    "missing-operation-row": (lambda d: (put(d, ["context", "descriptors", "profile"], "a3a-pair"), site(d, ["case_of", "c", "a", [], "e"], c=lit(), e=lit())), 1, 1),
}
screen = lambda d: site(d, ["length", "l"], l=["let", "i", "c"], i=lit(), c=["case_of", "s", "a", [], "e"], s=lit(), e=lit())
s = ["program", "definitions", "d", "sites"]
ERRORS = {
    "no grant": lambda d: drop(d, "grant"), "grant with X": lambda d: put(d, ["grant", "X"], 1), "W as text": lambda d: put(d, ["grant", "W"], "5"),
    "W null": lambda d: put(d, ["grant", "W"], None), "canonical K1": lambda d: put(d, ["context", "descriptors", "canonical"], "K1"),
    "profile a2-pair": lambda d: put(d, ["context", "descriptors", "profile"], "a2-pair"),
    "rule_mode": lambda d: put(d, ["rule_mode"], "guard-free-first-match"), "admission_mode": lambda d: put(d, ["admission_mode"], "program-choice-roots"),
    "guard_mode": lambda d: put(d, ["guard_mode"], "x"), "reading": lambda d: put(d, ["reading"], "A"), "fixture_key": lambda d: put(d, ["fixture_key"], "f/s"),
    "statement": lambda d: put(d, ["statement"], {}), "result_maps": lambda d: put(d, ["result_maps"], {}), "format": lambda d: put(d, ["format"], "loom"),
    "note in a definition": lambda d: put(d, ["program", "definitions", "u", "note"], "x"), "note in the context": lambda d: put(d, ["context", "note"], "x"),
    "root and rules": lambda d: put(d, ["program", "definitions", "u", "rules"], []), "neither root nor rules": lambda d: drop(d, "program", "definitions", "u", "root"),
    "no builtin_pool": lambda d: drop(d, "builtin_pool"), "builtin_pool null": lambda d: put(d, ["builtin_pool"], None), "root outside pool": lambda d: d["builtin_pool"].append("no"),
    "dangling map": lambda d: put(d, ["admissions", "k"], "no"), "two offered": lambda d: put(d, ["offered"], ["h", "h"]), "nothing offered": lambda d: put(d, ["offered"], []),
    "two spellings": lambda d: put(d, ["pool", "uno"], ["natural", 1, "1"]), "cycle": lambda d: put(d, ["pool", "ring"], ["tuple", ["ring"]]),
    "width": lambda d: put(d, ["pool", "w"], ["natural", 3, "01"]), "high zero": lambda d: put(d, ["pool", "w"], ["natural", 2, "10"]), "no digits": lambda d: put(d, ["pool", "w"], ["natural", 0, ""]),
    "entry unknown": lambda d: put(d, ["program", "entry"], "no"), "entry ruled": lambda d: (rule(d, ["q"], [x]), put(d, ["program", "entry"], "g2")),
    "parameter entry": lambda d: put(d, ["program", "definitions", "u", "parameters"], ["q", "entry"]), "parameter twice": lambda d: put(d, ["program", "definitions", "u", "parameters"], ["q", "q"]),
    "parameter like a site": lambda d: put(d, ["program", "definitions", "u", "parameters"], ["q", "k"]), "empty parameter": lambda d: put(d, ["program", "definitions", "u", "parameters"], ["q", ""]),
    "site entry": lambda d: site(d, ["tuple", ["c"]], c=lit()) and (put(d, s + ["entry"], lit()), d["program"]["definitions"]["d"]["sites"]["n"][1].append("entry")),
    "site with a dot": lambda d: (put(d, s + ["a.b"], lit()), d["program"]["definitions"]["d"]["sites"]["n"][1].append("a.b")),
    "two paths": lambda d: d["program"]["definitions"]["d"]["sites"]["n"][1].append("v"), "idle site": lambda d: put(d, s + ["idle"], lit()),
    "get twice the same": lambda d: site(d, ["get", "c", "c"], c=lit()), "own ancestor": lambda d: put(d, s + ["v"], ["length", "n"]),
    "local out of scope": lambda d: site(d, ["local", "d.x"]), "local of another": lambda d: site(d, ["local", "u.q"]), "arity": lambda d: site(d, ["call", "u", ["a", "b"]], a=lit(), b=lit()),
    "unknown call": lambda d: site(d, ["call", "no", ["a"]], a=lit()), "mul": lambda d: site(d, ["prim", "mul", ["a", "b"]], a=lit(), b=lit()), "sum of three": lambda d: site(d, ["prim", "add", ["a", "b", "c"]], a=lit(), b=lit(), c=lit()),
    "case number as text": lambda d: site(d, ["case", "a", "1", "c"], c=lit()), "literal outside pool": lambda d: site(d, ["literal", "no"]),
    "pattern with two": lambda d: rule(d, ["q"], [["con", "a", 0, [x, y]]]), "pattern wildcard": lambda d: rule(d, ["q"], [["any"]]), "empty variable": lambda d: rule(d, ["q"], [["var", ""]]),
    "choice with a mark": lambda d: d["declarations"].append(["a.b", 1]), "count as text": lambda d: d["declarations"].append(["c", "1"]),
    "selection of two": lambda d: put(d, ["selection"], ["d", "v"]), "visit as text": lambda d: put(d, ["selection", 2], "1"),
    "schedule at a let": lambda d: put(d, ["context", "schedule"], {"selection": ["d", "x", 1], "after": "hold", "cause": "c"}),
    "schedule visit 0": lambda d: put(d, ["context", "schedule"], {"selection": ["d", "v", 0], "after": "hold", "cause": "c"}),
    "schedule phase": lambda d: put(d, ["context", "schedule"], {"selection": ["d", "v", 1], "after": "quote", "cause": "c"}),
    "schedule extra": lambda d: put(d, ["context", "schedule"], {"selection": ["d", "v", 1], "after": "hold", "cause": "c", "x": 1}),
    "schedule entry of another": lambda d: put(d, ["context", "schedule"], {"selection": ["u", "entry", 1], "after": "hold", "cause": "c"}),
    "scope": lambda d: put(d, ["context", "scope"], "other"), "export": lambda d: put(d, ["context", "export"], "c"), "admission a number": lambda d: put(d, ["context", "admission"], 1),
}
DOC, SCREEN = ("refused", "document", None), ("refused", "operand", None)
jobs = []                                                     # (title, bytes, observer, due); due: a cause, a number of grounds, DOC, SCREEN, "runs", a reader's (byte, place), None


def add(title, d, due, text=None, linked=None):
    for o, v in (("ordinary", due), ("linked-exact", due if linked is None else linked)):
        jobs.append((title, c.pack(d) if text is None else text, o, v))


def made(*changes, profile="a3b-pair"):
    d = base(profile)
    for f in changes:
        f(d)
    return d


due = lambda n, cause: "runs" if n == 0 else cause if n == 1 else n
add("nothing wrong", base(), "runs")
add("screen alone", made(screen), SCREEN)
for name, (f, a, b) in CAUSES.items():
    add(name, made(f), due(a, name), linked=due(b, name))
    more = name == "missing-operation-row"                    # the analysis that the screen would refuse lacks its row too
    add(name + " and the screen", made(f, screen), due(a + more, name) if a else SCREEN, linked=due(b + more, name))
for name, f in ERRORS.items():
    add(name, made(f), DOC)
    add(name + " and the screen", made(screen, f), DOC)
for (n1, (f1, a1, b1)), (n2, (f2, a2, b2)) in itertools.combinations(CAUSES.items(), 2):
    if {n1, n2} == {"unknown-occurrence", "structural-selection"}:
        continue                                              # one selection can't be both
    more = 0
    if "missing-operation-row" in (n1, n2):                   # under a3a-pair each analysis and each ruled definition lacks its row as well
        more = sum(n in ("undeclared-analysis-choice", "duplicate-branch-number", "branch-number-out-of-range", "incomplete-case-coverage", "empty-rule-definition", "rule-head-arity",
                         "duplicate-pattern-variable", "undeclared-pattern-choice", "pattern-alternative-out-of-range") for n in (n1, n2))
    add(n1 + " + " + n2, made(f1, f2), due(a1 + a2 + more, n1 if a1 else n2), linked=due(b1 + b2 + more, n1 if b1 else n2))
for i, (n1, (f, _, _)) in enumerate(CAUSES.items()):
    for j, (n2, g) in enumerate(ERRORS.items()):
        if (i + j) % 3 == 0 and n1 not in ("missing-required-grant", "visit-zero", "unknown-occurrence", "structural-selection", "unadmitted-handle"):
            add(n1 + " + " + n2, made(f, g), DOC)
for (n1, f), (n2, g) in itertools.islice(itertools.combinations(ERRORS.items(), 2), 0, None, 7):
    try:
        add(n1 + " + " + n2, made(f, g), DOC)
    except (KeyError, TypeError):
        pass

# counts worked out by hand from E3-d
P = lambda *decl: lambda d: put(d, ["declarations"], [["a", 2], *decl])
add("option/2 three times", made(P(["option", 2], ["option", 2], ["option", 2])), 5)                       # 3 redeclared, 2 repeated
add("a count that differs, and a number too large", made(P(), lambda d: put(d, ["pool", "q"], ["case", "a", 3, 3, "one"]), lambda d: d["builtin_pool"].append("q")), 2)
add("a name declared twice: no other ground of it", made(P(["b", 1], ["b", 2]), lambda d: site(d, ["case", "b", 9, "c"], c=lit())), "duplicate-choice-declaration")
add("the same, but the number against the stored count counts", made(P(["b", 1], ["b", 2]), lambda d: put(d, ["pool", "q"], ["case", "b", 9, 9, "one"]), lambda d: d["builtin_pool"].append("q")), 2)
add("three branches with one number out of range", made(lambda d: site(d, ["case_of", "c", "a", [[5, "f"], [5, "g"], [5, "i"]], "e"], c=lit(), e=lit(), f=lit(), g=lit(), i=lit())), 5)
add("the same without else", made(lambda d: site(d, ["case_of", "c", "a", [[5, "f"], [5, "g"], [5, "i"]], None], c=lit(), f=lit(), g=lit(), i=lit())), 6)
add("repeated numbers of an unknown choice, no else", made(lambda d: site(d, ["case_of", "c", "ghost", [[0, "f"], [0, "g"]], None], c=lit(), f=lit(), g=lit())), 2)
add("count zero, no branch, no else", made(lambda d: site(d, ["case_of", "c", "z", [], None], c=lit())), "runs")
add("count zero, one branch", made(lambda d: site(d, ["case_of", "c", "z", [[0, "f"]], None], c=lit(), f=lit())), "branch-number-out-of-range")
add("a head: arity, unknown, range, and one name four times", made(lambda d: rule(d, ["q"], [x, ["con", "ghost", 0, [x]], ["con", "a", 2, [x]], x])), 6)
add("one name in two heads", made(lambda d: rule(d, ["q"], [x], [x])), "runs")
add("a constructor over a constructor, both out of range", made(lambda d: rule(d, ["q"], [["con", "a", 2, [["con", "a", 3, []]]]])), 2)
add("a pool path through one label three times", made(lambda d: put(d, ["pool", "g"], ["case", "ghost", 1, 1, "one"]), lambda d: put(d, ["pool", "t"], ["tuple", ["g", "g", "g"]]), lambda d: d["builtin_pool"].append("t")), 6)
add("the same label as a literal and reserved", made(lambda d: put(d, ["pool", "g"], ["case", "ghost", 1, 0, "one"]), lambda d: site(d, ["literal", "g"]), lambda d: d["builtin_pool"].append("g")), 2)
add("a literal in a definition that nothing calls", made(lambda d: put(d, ["pool", "g"], ["case", "ghost", 1, 0, "one"]), lambda d: put(d, ["program", "definitions", "u", "sites", "k"], ["literal", "g"])), "choice-descriptor-outside-program")
add("a faulty case inside a faulty case", made(lambda d: put(d, ["pool", "g"], ["case", "ghost", 1, 0, "one"]), lambda d: put(d, ["pool", "h"], ["case", "spook", 1, 0, "g"]), lambda d: put(d, ["admissions", "h"], "h")), 2)
add("a3a: two analyses, a ruled definition", made(lambda d: site(d, ["case_of", "c", "a", [], "e"], c=lit(), e=lit()), lambda d: site(d, ["case_of", "c", "a", [], "e"], c=lit(), e=lit()), lambda d: rule(d, ["q"], [x], [x]), profile="a3a-pair"), 3)
add("entry of the entry with visit 2^70", made(lambda d: put(d, ["selection"], ["d", "entry", 1 << 70])), "runs")
add("the entry of another definition, visit 0", made(lambda d: put(d, ["selection"], ["u", "entry", 0])), "runs", linked=2)
add("grant {}", made(lambda d: put(d, ["grant"], {})), "missing-required-grant")
add("grant 0 0", made(lambda d: put(d, ["grant"], {"W": 0, "C": 0})), "runs")
# the screen: only live places
an = dict(c=["case_of", "s", "a", [], "e"], s=lit(), e=lit())
add("screen: a definition that nothing calls", made(lambda d: put(d, ["program", "definitions", "u"], {"parameters": ["q"], "root": "k", "sites": {"k": ["length", "c"], **an}})), "runs")
add("screen: behind a call", made(lambda d: put(d, ["program", "definitions", "u"], {"parameters": ["q"], "root": "c", "sites": dict(an)}), lambda d: site(d, ["length", "l"], l=["call", "u", ["a"]], a=lit())), "runs")
add("screen: in a field below", made(lambda d: site(d, ["length", "l"], l=["tuple", ["c"]], **an)), "runs")
for i, w in enumerate(("runs", SCREEN)):
    heads = [[x], [["con", "a", 0, []]]] if i == 0 else [[["con", "a", 0, []]], [x]]
    def live(d, heads=heads, i=i):
        k = {"m0": lit(), "m1": ["length", "c"], **an} if i == 0 else {"m0": ["length", "c"], "m1": lit(), **an}
        d["program"]["definitions"]["u"] = {"parameters": ["q"], "sites": k, "rules": [{"patterns": h, "body": "m%d" % n} for n, h in enumerate(heads)]}
        site(d, ["call", "u", ["a"]], a=lit())
    add("screen: a rule %s the sure one" % ("after" if i == 0 else "before"), made(live), w)
add("screen: with no work at all", made(screen, lambda d: put(d, ["grant"], {"W": 0, "C": 0})), SCREEN)
for op in (["prim", "add", ["o", "c"]], ["prim", "sub", ["c", "o"]], ["prim", "compare", ["o", "c"]], ["get", "c", "o"], ["get", "o", "c"], ["length", "c"]):
    add("screen: %s" % op, made(lambda d: site(d, op, **({} if op[0] == "length" else {"o": lit()}), **an)), SCREEN)

# numbers, text, members: a caret marks the refused byte
for t, place in ((b'{"grant":{"W":^-1}}', "/grant/W"), (b'{"grant":{"W":0^1}}', "/grant/W"), (b'{"grant":{"W":1^.0}}', "/grant/W"), (b'{"grant":{"W":1^e2}}', "/grant/W"), (b'{"grant":{"W":^+1}}', "/grant/W"),
                 (b'{"grant":{"W":0^0}}', "/grant/W"), (b'{"grant":{"W":0^x1}}', "/grant/W"), (b'{"grant":{"W":1^_0}}', "/grant/W"), (b'{"grant":{"W":^.5}}', "/grant/W"), (b'{"grant":{"W":^NaN}}', "/grant/W"),
                 (b'{"grant":{"W":^Infinity}}', "/grant/W"), (b'{"grant":{"W":^\xd9\xa1}}', "/grant/W"), (b'{"grant":{"W":^true}}', "/grant/W"), (b'{"grant":{"W":1,"W^":1}}', "/grant/W"),
                 (b'{"a":{"b":[0,{"c":1,"c^":2}]}}', "/a/b/1/c"), (b'{"\xc3\xa9":1,"\xc3\xa9^":2}', "/\xe9"), (b'{"":0,"^":0}', "/"), (b'["^\xff"]', "/0"), (b'["\xc3^"]', "/0"), (b'["\xed^\xa0\x80"]', "/0"),
                 (b'["\xf4^\x90\x80\x80"]', "/0"), (b'["^\xc0\xaf"]', "/0"), (b'["\xe2\x82^"]', "/0"), (b'{"\xe2^(":1}', ""), (b'["a^\x00"]', "/0"), (b'["a^\x1f"]', "/0"), (b'["^\\u0061"]', "/0"), (b'["^\\\\"]', "/0"),
                 (b'^\xef\xbb\xbf{}', ""), (b'^\xff\xfe{\x00', ""), (b'^\xc2\xa0{}', ""), (b'{}^\x00', ""), (b'{} \n^{}', ""), (b'^', ""), (b' ^', ""), (b'^\x0c{}', ""), (b'[1,^]', "/1"), (b'{"a":1,^}', ""), (b"{^'a':1}", ""), (b'[1^/**/]', "/0")):
    at = t.index(b"^")
    add("bytes %r" % t, None, ("refused", "reader", (at, place)), text=t[:at] + t[at + 1:])
for t, w in ((b"{}", DOC), (b"[]", DOC), (b"0", DOC), (b"null", DOC), (b'""', DOC), (b'["\x7f"]', DOC), ('["\ud7ff\uffff\U0010ffff\u2028"]'.encode(), DOC)):
    add("a value alone %r" % t, None, w, text=t)
same = c.pack(base())
add("members in another order, spaces", None, "runs", text=json.dumps(dict(reversed(base().items())), indent=1).encode() + b"\r\n\t ")
add("e and e with an accent apart are two names", made(P(["\u00e9", 1], ["e\u0301", 1])), "runs")
add("100 digits with 0 at the end", made(lambda d: put(d, ["grant", "W"], 10**99)), "runs")

r = random.Random("bytes")
for i in range(1500):
    t = bytearray(same)
    for _ in range(r.choice([1, 1, 2])):
        k = r.randrange(len(t))
        w = r.randrange(4)
        b = r.choice([r.randrange(256), r.choice(b'"\\{}[],: \n0123-.e+/~ntf'), r.randrange(0x80, 0x100)])
        if w == 0:
            t[k] = b
        elif w == 1:
            t.insert(k, b)
        elif w == 2:
            del t[k : k + r.choice([1, 1, 2, 9])]
        else:
            m = r.randrange(len(t))
            t[k:k] = t[m : m + r.randrange(1, 30)]
    jobs.append(("drawn bytes", bytes(t), ("ordinary", "linked-exact")[i % 2], None))


def one(job):
    title, text, o, due = job
    ours, theirs = c.rust(text, o), c.reference(text, o)
    same = lambda a: DOC if a[:2] == ("refused", "walk") else a
    ok = json.dumps(same(ours)) == json.dumps(same(theirs))
    if due is None:
        good = theirs[0] != "none"
    elif due == "runs":
        good = ours[0] == "run"
    elif type(due) is int:
        good = ours == ("refused", "grounds", due)
    elif type(due) is str:
        good = ours[0] == "report" and ours[1]["cause"] == due == ours[1]["detail"]
    else:
        good = json.dumps(same(ours)) == json.dumps(due)
    return ok, good, ours, theirs


with cf.ThreadPoolExecutor(int(os.environ.get("JOBS", "4"))) as pool:
    found = list(pool.map(one, jobs))
kinds = collections.Counter(" ".join(map(str, (f[2][:2] if f[2][0] == "refused" else (f[2][0], f[2][1]["cause"]) if f[2][0] == "report" else f[2][:1]))) for f in found)
print("documents with a due answer %d, drawn bytes %d" % (sum(j[3] is not None for j in jobs), sum(j[3] is None for j in jobs)))
print("answers:", dict(kinds.most_common()))
print("the two evaluators differ: %d; not the due answer: %d" % (sum(not f[0] for f in found), sum(not f[1] for f in found)))
for j, f in [(j, f) for j, f in zip(jobs, found) if not (f[0] and f[1])][:8]:
    print(j[0], j[2], "\n due ", j[3], "\n here", str(f[2])[:250], "\n ref ", str(f[3])[:250], "\n", j[1][:1200] if j[3] is None else "")
sys.exit(any(not (a and b) for a, b, _, _ in found))
