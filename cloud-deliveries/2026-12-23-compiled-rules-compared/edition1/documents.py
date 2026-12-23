"""Healthy documents of edition 1 and one-fault changes of them. Deterministic: every choice comes from random.Random(text).

A document is a tree: O = object as a list of [name, value] (so a name can stand twice), list, str, int, None, or Raw = bytes put in as they are.
The faulty document and the faulty offer are written from the same changed tree, so both have the same single fault."""
import copy, json, random

PIN = "5b8894baa252169b53590f420b4e339d1ddfba96bb7870c6ae7f578bcbfc184b"


class O(list):
    pass


class Raw(bytes):
    pass


def tree(x):
    if type(x) is dict:
        return O([k, tree(v)] for k, v in x.items())
    return [tree(v) for v in x] if type(x) is list else x


def ser(x):
    if isinstance(x, Raw):
        return bytes(x)
    if isinstance(x, O):
        return b"{" + b",".join(ser(k) + b":" + ser(v) for k, v in x) + b"}"
    if isinstance(x, list):
        return b"[" + b",".join(map(ser, x)) + b"]"
    if x is None:
        return b"null"
    return str(x).encode() if type(x) is int else json.dumps(x, ensure_ascii=False).encode()


def spot(t, path):
    """The holder and the place in it of a path."""
    for step in path[:-1]:
        t = get(t, step)
    return t, next(i for i, m in enumerate(t) if m[0] == path[-1]) if isinstance(t, O) else path[-1]


def get(t, step):
    return next(v for k, v in t if k == step) if isinstance(t, O) else t[step]


def at(t, path):
    for step in path:
        t = get(t, step)
    return t


def put(t, path, v):
    h, i = spot(t, path)
    if isinstance(h, O):
        h[i][1] = v
    else:
        h[i] = v


def cut(t, path):
    h, i = spot(t, path)
    del h[i]


# ---- healthy documents

def body(r, name, params, callees, pool, ops, size):
    """One tree of sites. Every site is used once; locals name a parameter or a let around them."""
    sites, n = {}, [0]

    def new():
        n[0] += 1
        return "s%d" % n[0]

    def go(left, scope):
        me = new(); sites[me] = None
        choices = ["local"] * 3 + ["literal"] * 2
        if left > 1:
            choices += [o for o in ops if o != "call" or callees] * 3
        op = r.choice(choices)
        if op == "local":
            x = ["local", r.choice(scope)]
        elif op == "literal":
            x = ["literal", r.choice(pool)]
        elif op == "let":
            a = go(left // 2, scope); x = ["let", a, go(left - left // 2, scope + [name + "." + me])]
        elif op == "call":
            g, k = r.choice(callees); x = ["call", g, [go(left // (k + 1), scope) for _ in range(k)]]
        else:
            x = ["prim", op, [go(left // 2, scope), go(left - left // 2, scope)]]
        sites[me] = x
        return me
    root = go(size, [name + "." + p for p in params])
    return {"parameters": params, "root": root, "sites": sites}


def healthy(k):
    """Healthy document number k: 10 b2, 20 b3, 35 b13, 35 a1-add of each hundred."""
    r = random.Random("healthy %d" % k)
    profile = ("b2-pair" if k % 10 == 0 else "b3-pair" if k % 10 < 3 else "b13-pair" if k % 2 else "a1-add-pair")
    metered = profile in ("b13-pair", "a1-add-pair")
    ops = {"b2-pair": [], "b3-pair": ["call", "let"], "b13-pair": ["call", "let", "sub", "sub"],
           "a1-add-pair": ["call", "let", "sub", "add", "add"]}[profile]
    values = r.sample([0, 1, 2, 3, 5, 7, 8, 10, 100, 255, 2**32 - 1, 2**32, 10**9, 10**18 + 7, 2**64, 3**90], r.randint(3, 5))
    pool = {"v%d" % i: v for i, v in enumerate(values)}
    names = ["main"] + ["f%d" % i for i in range(1, 1 if profile == "b2-pair" else r.randint(1, 5))]
    arity = {n: 1 if metered or n == "main" else r.randint(1, 3) for n in names}
    defs = {}
    for i, n in enumerate(names):
        # the last definition has no caller among the others half of the time: nothing calls it
        later = [(m, arity[m]) for m in names[i + 1:len(names) - (len(names) > 2 and k % 4 < 2)]]
        for _ in range(50):
            defs[n] = body(r, n, ["p%d" % j for j in range(arity[n])], later, list(pool), ops, r.randint(3, 9) if ops else 1)
            if not ops or len(defs[n]["sites"]) > 2:
                break
    if metered and k % 7 == 3 and len(names) > 1:  # a definition that calls itself: the grant stops it
        defs["f1"] = {"parameters": ["p0"], "root": "a", "sites": {"a": ["call", "f1", ["b"]], "b": ["prim", "sub", ["c", "d"]],
                      "c": ["local", "f1.p0"], "d": ["literal", "v1"]}}
        defs["main"] = {"parameters": ["p0"], "root": "a", "sites": {"a": ["call", "f1", ["b"]], "b": ["local", "main.p0"]}}
    if profile == "b13-pair":
        assert '"add"' not in json.dumps(defs)
    priced = [(n, o) for n, d in defs.items() for o, x in d["sites"].items() if x[0] != "let"] + [("main", "entry")]
    n, o = r.choice(priced)
    schedule = "no-external-interruption"
    if metered and k % 3 == 0:
        a, b = r.choice(priced)
        schedule = {"selection": [a, b, r.choice([1, 1, 1, 2, 3])], "after": "before-quote", "cause": r.choice(["timer", "host", "Uhr é"])}
    start = "H%d" % k
    batch = {"b2-pair": "B2", "b3-pair": "B3"}.get(profile, "B13")
    handles = {"h%d" % i: r.choice(list(pool)) for i in range(r.randint(2, 3))}
    d = {"batch": batch, "start": start,
         "context": {"admission": "A0", "admission_map": "A02", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile},
                     "export": "b", "program": "P%d" % k, "schedule": schedule, "scope": "serial-root"},
         "pool": pool, "admissions": handles, "offered": [r.choice(list(handles))],
         "grant": {"W": r.choice([0, 1, 5, 40, 300, 5000]), "C": r.choice([0, 1, 50, 1000, 10**12])} if k % 2 else {"W": 100000 if k % 7 != 3 else 3000, "C": 100000},
         "declarations": {}, "selection": [n, o, r.choice([1, 1, 2, 2**70])]}
    if metered:
        d["fixture_key"] = "%s/%s@%s" % (batch, start, PIN)
        d["reading"] = "metered"
        d["statement"] = None if k % 5 < 3 else {"text": "is it so", "accept": 1, "reject": 0}
    d["program"] = {"entry": "main", "definitions": defs}
    return d


# ---- faults. Each kind: name -> (needs, change). change(t, d, r) changes the tree in place; it may return bytes that stand after the document.

KINDS = {}


def kind(name, needs="any"):
    def keep(f):
        KINDS[name] = (needs, f)
        return f
    return keep


def sites(d, *ops):
    return [(n, o) for n, f in d["program"]["definitions"].items() for o, x in f["sites"].items()
            if not ops or x[0] in ops or x[0] == "prim" and x[1] in ops]


def site_path(n, o):
    return ("program", "definitions", n, "sites", o)


STRINGS = [("batch",), ("start",), ("context", "admission"), ("context", "admission_map"), ("context", "build"), ("context", "program"),
           ("context", "export"), ("context", "scope"), ("context", "descriptors", "canonical"), ("context", "descriptors", "hash"), ("offered", 0), ("selection", 0), ("selection", 1)]
FREE = STRINGS[2:6]  # labels that any text may fill
NATURALS = [("grant", "W"), ("grant", "C"), ("selection", 2)]
TOP = ["batch", "start", "context", "pool", "admissions", "offered", "grant", "declarations", "selection"]
CONTEXT = ["admission", "admission_map", "build", "descriptors", "export", "program", "schedule", "scope"]


def natural_spots(d):
    return NATURALS + [("pool", k) for k in d["pool"]] + ([("statement", "accept"), ("statement", "reject")] if d.get("statement") else [])


# members
@kind("member of the document missing")
def _(t, d, r): cut(t, (r.choice(TOP),))
@kind("member of the context missing")
def _(t, d, r): cut(t, ("context", r.choice(CONTEXT)))
@kind("member of the descriptors missing")
def _(t, d, r): cut(t, ("context", "descriptors", r.choice(["canonical", "hash", "profile"])))
@kind("fixture_key missing", "metered")
def _(t, d, r): cut(t, ("fixture_key",))
@kind("statement missing", "metered")
def _(t, d, r): cut(t, ("statement",))
@kind("reading missing", "metered")
def _(t, d, r): cut(t, ("reading",))
@kind("reading, statement and fixture_key missing", "metered")
def _(t, d, r):
    for m in ("reading", "statement", "fixture_key"): cut(t, (m,))
@kind("the same three missing, no sum or difference in the program", "metered noprim nostop")
def _(t, d, r):
    for m in ("reading", "statement", "fixture_key"): cut(t, (m,))
@kind("member of the statement missing", "statement")
def _(t, d, r): cut(t, ("statement", r.choice(["text", "accept", "reject"])))
@kind("member of the schedule missing", "schedule")
def _(t, d, r): cut(t, ("context", "schedule", r.choice(["selection", "after", "cause"])))
@kind("unknown member of the document")
def _(t, d, r): t.insert(r.randint(0, len(t)), [r.choice(["extra", "Batch", "", "note", "pool ", "timing"]), r.choice([1, "x", None, O()])])
@kind("mode of a later edition")
def _(t, d, r): t.append(r.choice([["admission_mode", "program-choice-roots"], ["rule_mode", "guard-free-first-match"], ["guard_mode", "supplied-membership"], ["result_maps", O()], ["builtin_pool", []]]))
@kind("unknown member of the context")
def _(t, d, r): at(t, ("context",)).insert(r.randint(0, 8), [r.choice(["extra", "reading", "Export"]), "x"])
@kind("unknown member of the descriptors")
def _(t, d, r): at(t, ("context", "descriptors")).append([r.choice(["extra", "edition", "sha256"]), "x"])
@kind("unknown member of the grant")
def _(t, d, r): at(t, ("grant",)).insert(r.randint(0, 2), [r.choice(["w", "c", "X", "total", "D"]), 5])
@kind("unknown member of the statement", "statement")
def _(t, d, r): at(t, ("statement",)).append([r.choice(["extra", "Text"]), 3])
@kind("unknown member of the schedule", "schedule")
def _(t, d, r): at(t, ("context", "schedule")).append([r.choice(["extra", "phase"]), "x"])
@kind("unknown member of the program")
def _(t, d, r): at(t, ("program",)).append([r.choice(["extra", "exports", "Entry", "version"]), r.choice(["x", 1, None, O()])])
@kind("unknown member of a definition")
def _(t, d, r): at(t, ("program", "definitions", r.choice(list(d["program"]["definitions"])))).append([r.choice(["extra", "result", "arity", "name"]), r.choice(["x", 1, None, []])])
@kind("guard member of a definition")
def _(t, d, r): at(t, ("program", "definitions", r.choice(list(d["program"]["definitions"])))).append(r.choice([["conditions", []], ["result_check", "m"]]))
@kind("rules beside the root")
def _(t, d, r): at(t, ("program", "definitions", r.choice(list(d["program"]["definitions"])))).append(["rules", []])
@kind("member of a definition missing")
def _(t, d, r): cut(t, ("program", "definitions", r.choice(list(d["program"]["definitions"])), r.choice(["root", "sites", "parameters"])))
@kind("member of the program missing")
def _(t, d, r): cut(t, ("program", r.choice(["entry", "definitions"])))
@kind("the member program missing")
def _(t, d, r): cut(t, ("program",))


@kind("member twice")
def _(t, d, r):
    p = r.choice([(m,) for m in TOP if m != "program"] + [("context", m) for m in CONTEXT] + [("context", "descriptors", "hash"), ("grant", "W"), ("grant", "C")]
                 + [("pool", k) for k in d["pool"]] + [("admissions", k) for k in d["admissions"]])
    h, i = spot(t, p)
    h.insert(r.randint(0, len(h)), copy.deepcopy(h[i]))


@kind("part of the grant twice")
def _(t, d, r): at(t, ("grant",)).append([r.choice(["W", "C"]), 9])
@kind("member of the document twice")
def _(t, d, r):
    m = r.choice([m for m in TOP]); t.append([m, copy.deepcopy(at(t, (m,)))])


@kind("member of the program twice")
def _(t, d, r):
    n, o = r.choice(sites(d))
    h, i = spot(t, r.choice([("program", "entry"), ("program", "definitions", n), ("program", "definitions", n, "root"), site_path(n, o)]))
    h.insert(r.randint(0, len(h)), copy.deepcopy(h[i]))


# sorts
OTHER = [Raw(b"true"), Raw(b"false"), None, [], O(), 7, "7"]


def wrong(r, x):
    same = {str: lambda y: type(y) is str, int: lambda y: type(y) is int, O: lambda y: isinstance(y, O)}
    ok = same.get(type(x), lambda y: type(y) is type(x))
    return copy.deepcopy(r.choice([y for y in OTHER if not ok(y)]))


@kind("wrong sort of a label")
def _(t, d, r):
    p = r.choice(STRINGS); put(t, p, wrong(r, ""))
@kind("wrong sort of a number")
def _(t, d, r):
    p = r.choice(natural_spots(d)); put(t, p, wrong(r, 1))
@kind("a number written as a string")
def _(t, d, r):
    p = r.choice(natural_spots(d)); put(t, p, str(at(t, p)))
@kind("wrong sort of a container")
def _(t, d, r):
    p = r.choice([("pool",), ("admissions",), ("offered",), ("grant",), ("selection",), ("context",), ("context", "descriptors")])
    put(t, p, r.choice([Raw(b"true"), None, 7, "7"] + ([[]] if isinstance(at(t, p), O) else [O()])))
@kind("wrong sort of the declarations")
def _(t, d, r): put(t, ("declarations",), r.choice([None, 0, "", "{}", Raw(b"false")]))
@kind("wrong sort of the schedule")
def _(t, d, r): put(t, ("context", "schedule"), r.choice([None, 0, [], Raw(b"true"), ["main", "entry", 1]]))
@kind("wrong sort of a handle's entry")
def _(t, d, r): put(t, ("admissions", r.choice(list(d["admissions"]))), wrong(r, ""))
@kind("wrong sort of the reading", "metered")
def _(t, d, r): put(t, ("reading",), wrong(r, ""))
@kind("wrong sort of the fixture_key", "metered")
def _(t, d, r): put(t, ("fixture_key",), wrong(r, ""))
@kind("wrong sort of the statement", "metered")
def _(t, d, r): put(t, ("statement",), r.choice(["text", 1, [], Raw(b"false"), O()]))
@kind("wrong sort of a statement's member", "statement")
def _(t, d, r):
    p = ("statement", r.choice(["text", "accept", "reject"])); put(t, p, wrong(r, at(t, p)))
@kind("wrong sort inside the schedule", "schedule")
def _(t, d, r):
    p = ("context", "schedule") + r.choice([("after",), ("cause",), ("selection",), ("selection", 0), ("selection", 1), ("selection", 2)]); put(t, p, wrong(r, at(t, p)))
@kind("compound entry in the pool")
def _(t, d, r): put(t, ("pool", r.choice(list(d["pool"]))), r.choice([["tuple", []], ["natural", 1, "1"], ["case", "option", 2, 0, "v0"], ["tuple", ["v1"]]]))


# numerals
def numeral(name, form):
    @kind(name)
    def _(t, d, r):
        p = r.choice(natural_spots(d)); put(t, p, Raw(form(str(at(t, p)), r).encode()))
numeral("numeral with a leading zero", lambda s, r: "0" * r.randint(1, 2) + s)
numeral("numeral with a minus", lambda s, r: "-" + (s if s != "0" else "1"))
numeral("numeral with a plus", lambda s, r: "+" + s)
numeral("numeral with a fraction", lambda s, r: s + r.choice([".0", ".5", "."]))
numeral("numeral with an exponent", lambda s, r: s + r.choice(["e0", "E1", "e+2", "e"]))
numeral("not a decimal numeral", lambda s, r: r.choice(["0x1f", "1_000", "1 0", "NaN", "Infinity", "-Infinity", "\u0661", "1,000", "1n", "0b1", ""]))


@kind("leading zero in the visit of the selection")
def _(t, d, r): put(t, ("selection", 2), Raw(b"0%d" % r.randint(0, 9)))
@kind("minus zero")
def _(t, d, r):
    p = r.choice(natural_spots(d)); put(t, p, Raw(b"-0"))


# strings
def text(name, change, spots=FREE):
    @kind(name)
    def _(t, d, r):
        p = r.choice(spots); put(t, p, Raw(change(ser(at(t, p)), r)))
def inside(b, r, x):
    i = r.randint(1, len(b) - 1)
    return b[:i] + x + b[i:]
text("control byte in a string", lambda b, r: inside(b, r, bytes([r.choice([0, 1, 9, 13, 27, 31])])))
text("LF in a string", lambda b, r: inside(b, r, b"\n"))
text("escape for a plain letter", lambda b, r: inside(b, r, r.choice([rb"\u0041", rb"\u00e9", rb"\ud83d\ude00", rb"\/"])))
text("escape for a control byte", lambda b, r: inside(b, r, r.choice([rb"\n", rb"\t", rb"\r", rb"\b", rb"\f", rb"\u0001", rb"\u001f"])))
text("escape for a quote or a backslash", lambda b, r: inside(b, r, r.choice([rb"\"", rb"\\"])))
text("escape for NUL", lambda b, r: inside(b, r, rb"\u0000"))
text("half of a surrogate pair", lambda b, r: inside(b, r, r.choice([rb"\ud800", rb"\udc00", rb"\ud83dx", rb"\udbff\ud800"])))
text("no such escape", lambda b, r: inside(b, r, r.choice([rb"\x41", rb"\u12", rb"\q", rb"\'", rb"\U0001F600"])))
text("bad UTF-8", lambda b, r: inside(b, r, r.choice([b"\xff", b"\x80", b"\xc0\x80", b"\xc1\xbf", b"\xe0\x80\x80", b"\xe0\x9f\xbf", b"\xed\xa0\x80", b"\xf0\x8f\xbf\xbf", b"\xf4\x90\x80\x80", b"\xf5\x80\x80\x80", b"\xc3", b"\xe2\x82", b"\xf0\x9f\x98"])))
text("string without its end", lambda b, r: b[:-1])
text("string in single quotes", lambda b, r: b"'" + b[1:-1] + b"'")
text("string without quotes", lambda b, r: b[1:-1])


@kind("escape in a member name")
def _(t, d, r):
    p = r.choice([(m,) for m in TOP] + [("context", m) for m in CONTEXT] + [("grant", "W")] + [("pool", k) for k in d["pool"]] + [("admissions", k) for k in d["admissions"]])
    h, i = spot(t, p); s = h[i][0]; j = r.randrange(len(s))
    h[i][0] = Raw(('"%s\\u%04x%s"' % (s[:j], ord(s[j]), s[j + 1:])).encode())


@kind("escape in the program")
def _(t, d, r):
    n, o = r.choice(sites(d, "local", "literal")); p = site_path(n, o) + (1,); s = at(t, p)
    put(t, p, Raw(('"\\u%04x%s"' % (ord(s[0]), s[1:])).encode()))


# tokens and what stands around
@kind("bytes after the document")
def _(t, d, r): return r.choice([b"x", b"{}", b"null", b"]", b"}", b",", b"\x00", b"/**/"])
@kind("bytes before the document")
def _(t, d, r): return ("before", r.choice([b"\xef\xbb\xbf", b"x", b"[", b"//\t", b"\x00", b"\x0b", b"\xc2\xa0"]))
@kind("document cut short")
def _(t, d, r): return ("short", r.randint(1, 40))
@kind("comma too many")
def _(t, d, r):
    p = r.choice([("context",), ("pool",), ("grant",), ("admissions",), ("offered",), ("selection",), ("context", "descriptors")])
    b = ser(at(t, p)); put(t, p, Raw(r.choice([b[:-1] + b"," + b[-1:], b[:1] + b"," + b[1:], b.replace(b",", b",,", 1) if b"," in b else b[:-1] + b"," + b[-1:]])))
@kind("wrong mark between the parts")
def _(t, d, r):
    p = r.choice([("context",), ("pool",), ("admissions",), ("context", "descriptors")])
    b = ser(at(t, p)); put(t, p, Raw(r.choice([b.replace(b":", b"=", 1), b.replace(b":", b"", 1), b.replace(b":", b"::", 1), b[:-1] + b"]", b.replace(b'","', b'";"', 1).replace(b',"', b' "', 1), b"(" + b[1:]])))
@kind("comment")
def _(t, d, r):
    p = r.choice([("context",), ("pool",), ("grant",)]); put(t, p, Raw(r.choice([b"/*x*/", b"//x\r"]) + ser(at(t, p))))
@kind("space that is none")
def _(t, d, r):
    p = r.choice([("context",), ("pool",), ("grant",), ("offered",)]); put(t, p, Raw(r.choice([b"\x0b", b"\x0c", b"\xc2\xa0", b"\xe2\x80\xa8", b"\x00"]) + ser(at(t, p))))
@kind("64 or more open lists")
def _(t, d, r):
    n = r.choice([63, 64, 65, 200, 1000]); put(t, r.choice([("declarations",), ("offered",), ("pool", "v0")]), Raw(b"[" * n + b"]" * n))


# the offer
@kind("offered handle without an entry in the map")
def _(t, d, r): put(t, ("offered", 0), r.choice(["h9", "", "H0", "h0 ", "v0"]))
@kind("no handle offered")
def _(t, d, r): put(t, ("offered",), [])
@kind("two handles offered")
def _(t, d, r): put(t, ("offered",), list(d["admissions"])[:2])
@kind("a handle offered twice")
def _(t, d, r): put(t, ("offered",), d["offered"] * 2)
@kind("offered handle names no pool entry")
def _(t, d, r): put(t, ("admissions", d["offered"][0]), r.choice(["v9", "", "V0", "v0 ", "h0"]))
@kind("other handle names no pool entry")
def _(t, d, r): put(t, ("admissions", next(h for h in d["admissions"] if h != d["offered"][0])), r.choice(["v9", "", "V1", "v1.", "h1"]))
@kind("empty map of handles")
def _(t, d, r): put(t, ("admissions",), O())
@kind("empty pool")
def _(t, d, r): put(t, ("pool",), O())


@kind("two labels of one number")
def _(t, d, r):
    if r.random() < .5:
        at(t, ("pool",)).insert(r.randint(0, len(d["pool"])), [r.choice(["w", "v10", "z z"]), r.choice(list(d["pool"].values()))])
    else:
        a, b = r.sample(list(d["pool"]), 2); put(t, ("pool", a), d["pool"][b])


def literals(d, called):
    reached, todo = set(), ["main"]
    while todo:
        n = todo.pop()
        if n not in reached:
            reached.add(n); todo += [x[1] for x in d["program"]["definitions"][n]["sites"].values() if x[0] == "call"]
    return [(n, o) for n, o in sites(d, "literal") if (n in reached) == called]


@kind("literal names no pool entry", "literal")
def _(t, d, r): put(t, site_path(*r.choice(literals(d, True))) + (1,), r.choice(["v9", "V0", "h0", "v0x"]))
@kind("literal names no pool entry, in a definition that nothing calls", "literal uncalled")
def _(t, d, r): put(t, site_path(*r.choice(literals(d, False))) + (1,), r.choice(["v9", "V0", "h0"]))


@kind("pool entry of a literal missing", "literal unshared")
def _(t, d, r): cut(t, ("pool", r.choice(unshared(d))))


def unshared(d):
    return sorted({d["program"]["definitions"][n]["sites"][o][1] for n, o in sites(d, "literal")} - set(d["admissions"].values()))


# context
@kind("other export")
def _(t, d, r): put(t, ("context", "export"), r.choice(["a", "", "B", "b ", "main", "bb"]))
@kind("other scope")
def _(t, d, r): put(t, ("context", "scope"), r.choice(["root", "", "Serial-root", "serial-root ", "parallel-root", "serial_root"]))
@kind("other schedule text")
def _(t, d, r): put(t, ("context", "schedule"), r.choice(["", "none", "before-quote", "No-external-interruption", "no-external-interruption "]))
@kind("no such profile")
def _(t, d, r): put(t, ("context", "descriptors", "profile"), r.choice(["zzz-pair", "", "b13", "a1-add", "B13-pair", "b3-pair ", "b5-pair", "b99-pair"]))
@kind("profile without a row for a form", "row")
def _(t, d, r):
    p = d["context"]["descriptors"]["profile"]
    put(t, ("context", "descriptors", "profile"), "b2-pair" if p == "b3-pair" else "b13-pair")
@kind("profile that needs a reading", "plain")
def _(t, d, r): put(t, ("context", "descriptors", "profile"), r.choice(["b13-pair", "a1-add-pair"]))
@kind("profile that has no readings", "metered")
def _(t, d, r): put(t, ("context", "descriptors", "profile"), r.choice(["b2-pair", "b3-pair"]))


# grant
@kind("part of the grant missing")
def _(t, d, r): cut(t, ("grant", r.choice(["W", "C"])))
@kind("empty grant")
def _(t, d, r): put(t, ("grant",), O())


# declarations
@kind("built-in choice declared")
def _(t, d, r):
    c = r.choice([("option", 2), ("order", 3), ("truth", 2)]); put(t, ("declarations",), r.choice([O([list(c)]), [list(c)]]))
@kind("declared name with a mark")
def _(t, d, r): put(t, ("declarations",), O([[r.choice(["a.b", "f(", "g)", "a,b", "\u27e8"]), 2]]))
@kind("declared twice")
def _(t, d, r): put(t, ("declarations",), [["c", 2], ["c", 2]])
@kind("bad declaration")
def _(t, d, r): put(t, ("declarations",), r.choice([O([["c", None]]), O([["c", "2"]]), [["c"]], [["c", 2, 3]], ["c"], [[2, "c"]], O([["c", Raw(b"-1")]])]))


# selection
@kind("selection of an unknown definition")
def _(t, d, r): put(t, ("selection", 0), r.choice(["g", "", "Main", "main "]))
@kind("selection of an unknown site")
def _(t, d, r): put(t, ("selection", 1), r.choice(["s99", "", "S1", "s1 ", "p0", "Entry"]))
@kind("selection of visit zero")
def _(t, d, r): put(t, ("selection", 2), 0)
@kind("selection of a let", "let")
def _(t, d, r):
    n, o = r.choice(sites(d, "let")); put(t, ("selection",), [n, o, 1])
@kind("selection of the entry of another definition", "several")
def _(t, d, r): put(t, ("selection",), [r.choice(list(d["program"]["definitions"])[1:]), "entry", 1])
@kind("selection with too few or too many parts")
def _(t, d, r):
    s = list(d["selection"]); put(t, ("selection",), r.choice([s[:2], s + [1], [], s[:1], s[1:], [s]]))


# schedule. The two "schedule on a plain profile" kinds give a scheduled stop to a start without a reading.
@kind("schedule of an unknown definition", "schedule")
def _(t, d, r): put(t, ("context", "schedule", "selection", 0), r.choice(["g", "", "Main"]))
@kind("schedule of an unknown site", "schedule")
def _(t, d, r): put(t, ("context", "schedule", "selection", 1), r.choice(["s99", "", "S1", "p0"]))
@kind("schedule of visit zero", "schedule")
def _(t, d, r): put(t, ("context", "schedule", "selection", 2), 0)
@kind("schedule of a let", "schedule let")
def _(t, d, r):
    n, o = r.choice(sites(d, "let")); put(t, ("context", "schedule", "selection"), [n, o, 1])
@kind("schedule of the entry of another definition", "schedule several")
def _(t, d, r): put(t, ("context", "schedule", "selection"), [r.choice(list(d["program"]["definitions"])[1:]), "entry", 1])
@kind("schedule with a bad after", "schedule")
def _(t, d, r): put(t, ("context", "schedule", "after"), r.choice(["hold", "commit", "", "before-quote ", "Before-quote", "after"]))
@kind("schedule with too few or too many parts", "schedule")
def _(t, d, r):
    s = list(d["context"]["schedule"]["selection"]); put(t, ("context", "schedule", "selection"), r.choice([s[:2], s + [1], [], s[1:]]))
@kind("scheduled stop on a profile without readings", "plain")
def _(t, d, r): put(t, ("context", "schedule"), O([["selection", ["main", "entry", 1]], ["after", "before-quote"], ["cause", "timer"]]))
@kind("scheduled stop at a sum without a row", "sum-stop")
def _(t, d, r): put(t, ("context", "descriptors", "profile"), "b13-pair")


# reading
@kind("other reading", "metered")
def _(t, d, r): put(t, ("reading",), r.choice(["A", "B", "", "Metered", "metered ", "C"]))
@kind("reading alone on a plain profile", "plain")
def _(t, d, r): t.append(["reading", "metered"])
@kind("reading, statement and fixture_key on a plain profile", "plain")
def _(t, d, r): t.extend([["fixture_key", "%s/%s@%s" % (d["batch"], d["start"], PIN)], ["reading", "metered"], ["statement", None]])
@kind("statement on a plain profile", "plain")
def _(t, d, r): t.append(["statement", None])
@kind("fixture_key on a plain profile", "plain")
def _(t, d, r): t.append(["fixture_key", "%s/%s@%s" % (d["batch"], d["start"], PIN)])
@kind("one code for both answers", "metered")
def _(t, d, r): put(t, ("statement",), O([["text", "x"], ["accept", 1], ["reject", 1]]))
@kind("fixture_key of another start", "metered")
def _(t, d, r): put(t, ("fixture_key",), r.choice(["B13/other@" + PIN, "B3/%s@%s" % (d["start"], PIN), "", PIN, "%s/%sx@%s" % (d["batch"], d["start"], PIN)]))
@kind("fixture_key without the edition", "metered")
def _(t, d, r): put(t, ("fixture_key",), "%s/%s%s" % (d["batch"], d["start"], r.choice(["", "@"])))
@kind("start label without its fixture_key", "metered")
def _(t, d, r): put(t, ("start",), d["start"] + r.choice(["x", "@", " "]))


# the program
def program(name, needs, change):
    KINDS[name] = (needs, change)


def one(d, r): return r.choice(list(d["program"]["definitions"]))
def P(*p): return ("program", "definitions") + p


@kind("local without a binder", "local")
def _(t, d, r):
    n, o = r.choice(sites(d, "local")); put(t, site_path(n, o) + (1,), r.choice([n + ".p9", "p0", "", n + ".", ".p0", n + "." + o, "zz.p0"]))
@kind("local names a let outside of it", "let")
def _(t, d, r):
    n, o = r.choice(sites(d, "let")); a = at(t, site_path(n, o))[1]
    put(t, site_path(n, a), ["local", n + "." + o]) if at(t, site_path(n, a))[0] in ("local", "literal") else put(t, ("program", "definitions", n, "root"), a)
@kind("local names another definition's parameter", "several local")
def _(t, d, r):
    n, o = r.choice(sites(d, "local")); put(t, site_path(n, o) + (1,), r.choice([m for m in d["program"]["definitions"] if m != n]) + ".p0")
@kind("call of an unknown definition", "call")
def _(t, d, r): put(t, site_path(*r.choice(sites(d, "call"))) + (1,), r.choice(["g", "F1", "main.entry", ""]))
@kind("call without arguments", "call")
def _(t, d, r):
    n, o = r.choice(sites(d, "call")); x = at(t, site_path(n, o))
    for c in x[2]: drop(t, n, c)
    x[2] = []
@kind("call with one argument too many", "call")
def _(t, d, r):
    n, o = r.choice(sites(d, "call")); at(t, site_path(n, o))[2].append("extra"); at(t, P(n, "sites")).append(["extra", ["literal", "v0"]])


def drop(t, n, o):
    x = at(t, site_path(n, o)); kids = [o for o in x[1:] if x[0] == "let"] + (x[2] if x[0] in ("prim", "call") else [])
    for c in kids: drop(t, n, c)
    cut(t, site_path(n, o))


@kind("unknown form")
def _(t, d, r):
    n, o = r.choice(sites(d, "local", "literal")); put(t, site_path(n, o), r.choice([["lokal", "main.p0"], ["", "v0"], ["entry", "v0"], ["Literal", "v0"], ["reader", "x"]]))
@kind("form of a later edition")
def _(t, d, r):
    n, o = r.choice(sites(d, "local", "literal")); put(t, site_path(n, o), r.choice([["tuple", []], ["case", "option", 0, None], ["length", "s1"]]))
@kind("unknown operation", "prim")
def _(t, d, r): put(t, site_path(*r.choice(sites(d, "add", "sub"))) + (1,), r.choice(["mul", "", "Add", "compare", "divmod"]))
@kind("operation with one or three operands", "prim")
def _(t, d, r):
    n, o = r.choice(sites(d, "add", "sub")); x = at(t, site_path(n, o))
    if r.random() < .5:
        drop(t, n, x[2].pop())
    else:
        x[2].append("extra"); at(t, P(n, "sites")).append(["extra", ["literal", "v0"]])
@kind("site with one part too many or too few")
def _(t, d, r):
    n, o = r.choice(sites(d)); x = at(t, site_path(n, o)); x.append(r.choice(["x", None, 1])) if r.random() < .6 else x.pop()
@kind("site that is no list")
def _(t, d, r): put(t, site_path(*r.choice(sites(d))), r.choice([None, 1, "local", O(), []]))
@kind("wrong sort inside a site")
def _(t, d, r):
    n, o = r.choice(sites(d)); put(t, site_path(n, o) + (r.choice([0, 1]),), r.choice([None, 1, [], O()]))
@kind("root names no site")
def _(t, d, r): put(t, P(one(d, r), "root"), r.choice(["zz", "", "entry", None]))
@kind("child names no site", "inner")
def _(t, d, r):
    n, o = r.choice(sites(d, "let", "call", "prim", "add", "sub")); x = at(t, site_path(n, o))
    if x[0] == "let": x[r.choice([1, 2])] = "zz"
    else: x[2][0] = "zz"
@kind("site that nothing reaches")
def _(t, d, r): at(t, P(one(d, r), "sites")).append(["extra", r.choice([["literal", "v0"], ["let", "extra", "extra"]])])
@kind("site with two parents", "two")
def _(t, d, r):
    n, o = r.choice(sites(d, "add", "sub", "let")); x = at(t, site_path(n, o))
    a, b = (x[1], x[2]) if x[0] == "let" else x[2]
    drop(t, n, b)
    if x[0] == "let": x[2] = a
    else: x[2][1] = a
@kind("cycle of sites", "inner")
def _(t, d, r):
    n, o = r.choice(sites(d, "let", "call", "add", "sub")); x = at(t, site_path(n, o))
    c = x[2] if x[0] == "let" else x[2][-1]
    drop(t, n, c)
    if x[0] == "let": x[2] = o
    else: x[2][-1] = o
@kind("entry names no definition")
def _(t, d, r): put(t, ("program", "entry"), r.choice(["g", "", "Main", "main.entry"]))
@kind("wrong sort of the entry")
def _(t, d, r): put(t, ("program", "entry"), wrong(r, ""))
@kind("no definitions")
def _(t, d, r): put(t, ("program", "definitions"), r.choice([O(), [], None]))
@kind("parameters that are no list")
def _(t, d, r): put(t, P(one(d, r), "parameters"), r.choice([None, 1, O(), "p0", O([["p0", 1]])]))
@kind("one-letter text instead of the list of parameters", "b2")
def _(t, d, r):
    x = r.choice("pqxyz_Z"); rename(t, d, "main", x); put(t, P("main", "parameters"), x)
@kind("entry without or with two parameters")
def _(t, d, r):
    if r.random() < .5 or any(v == "main.p0" for v in _names(d)): put(t, P("main", "parameters"), ["p0", "q"])
    else: put(t, P("main", "parameters"), [])
def _names(d): return [x[1] for x in d["program"]["definitions"]["main"]["sites"].values() if x[0] == "local"]
@kind("uncalled definition with two parameters", "metered uncalled")
def _(t, d, r): at(t, P(r.choice(uncalled(d)), "parameters")).append("q")
@kind("parameter named twice")
def _(t, d, r):
    p = at(t, P(one(d, r), "parameters")); p.append(p[0])
@kind("parameter with a bad name")
def _(t, d, r): rename(t, d, r.choice(list(d["program"]["definitions"])), r.choice(["entry", "", "a.b"]))
@kind("parameter with the name of a site")
def _(t, d, r):
    n = one(d, r); rename(t, d, n, r.choice(list(d["program"]["definitions"][n]["sites"])))
@kind("site with a bad name")
def _(t, d, r):
    n = one(d, r); f = at(t, P(n)); old = d["program"]["definitions"][n]["root"]
    if d["program"]["definitions"][n]["sites"][old][0] == "let": old = next(o for o, x in d["program"]["definitions"][n]["sites"].items() if x[0] != "let")
    new = r.choice(["entry", "", "a.b"]); h, i = spot(t, site_path(n, old)); h[i][0] = new
    if get(f, "root") == old: put(f, ("root",), new)
    for _, x in get(f, "sites"):
        for j, y in enumerate(x):
            if j and x[0] == "let" and y == old: x[j] = new
            if isinstance(y, list): x[j] = [new if z == old else z for z in y]
@kind("definition with a bad name", "several")
def _(t, d, r):
    old, new = r.choice(list(d["program"]["definitions"])[1:]), r.choice(["", "a.b"]); h, i = spot(t, P(old)); h[i][0] = new
    for _, f in h:
        for _, x in get(f, "sites"):
            if x[0] == "call" and x[1] == old: x[1] = new
            if x[0] == "local" and x[1].startswith(old + "."): x[1] = new + x[1][len(old):]


def rename(t, d, n, new):
    at(t, P(n, "parameters"))[0] = new
    for _, x in at(t, P(n, "sites")):
        if x[0] == "local" and x[1] == n + ".p0": x[1] = n + "." + new


def uncalled(d):
    called = {x[1] for f in d["program"]["definitions"].values() for x in f["sites"].values() if x[0] == "call"}
    return [n for n in d["program"]["definitions"] if n not in called and n != "main"]


@kind("sum without a reading", "plain b3")
def _(t, d, r): arithmetic(t, d, r, "add")
@kind("difference without a reading", "plain b3")
def _(t, d, r): arithmetic(t, d, r, "sub")
@kind("sum on b13-pair", "b13")
def _(t, d, r): arithmetic(t, d, r, "add")
def arithmetic(t, d, r, op):
    n, o = r.choice(sites(d, "local", "literal")); put(t, site_path(n, o), ["prim", op, ["xa", "xb"]])
    at(t, P(n, "sites")).extend([["xa", ["literal", "v0"]], ["xb", ["literal", "v1"]]])


def fits(needs, d):
    p = d["context"]["descriptors"]["profile"]; metered = "reading" in d; stop = type(d["context"]["schedule"]) is dict
    adds = len(sites(d, "add"))
    return all({"any": True, "metered": metered, "plain": not metered, "b2": p == "b2-pair", "b3": p == "b3-pair", "b13": p == "b13-pair", "statement": bool(d.get("statement")), "schedule": stop, "nostop": not stop, "local": bool(sites(d, "local")), "noprim": not sites(d, "prim"),
                "literal": bool(literals(d, True)), "uncalled": bool(uncalled(d)), "unshared": bool(unshared(d)), "let": bool(sites(d, "let")), "several": len(d["program"]["definitions"]) > 1,
                "row": p == "b3-pair" and len(sites(d, "call", "let")) == 1 or p == "a1-add-pair" and adds == 1 and not stop,
                "sum-stop": p == "a1-add-pair" and stop and (tuple(d["context"]["schedule"]["selection"][:2]) in sites(d, "add")),
                "call": bool(sites(d, "call")), "prim": bool(sites(d, "prim")), "inner": bool(sites(d, "let", "call", "prim")), "two": bool(sites(d, "let", "add", "sub"))}[w]
               for w in needs.split()) and (needs != "literal uncalled" or bool(literals(d, False)))


def offer_tree(t, subject, observer):
    """The offer as prepare() makes it, but by hand: without the program, with three more members."""
    o = O(m for m in t if m[0] != "program")
    return O(o + [["format", "M2-offer-1"], ["observer", observer], ["subject", subject]])
