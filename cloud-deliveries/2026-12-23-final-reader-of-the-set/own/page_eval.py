"""An evaluator of edition 3, written from EDITION.md, the descriptor's contract and PROGRAM-INPUT.md alone, before any stored record was read.
  python3 -I -B page_eval.py KEY OBSERVER program-stdin BYTES      the command line of the reference
FAULT (environment) turns one planted fault on; see `F(` below."""
import os, sys, threading
getattr(sys, "set_int_max_str_digits", int)(0)
FAULT = os.environ.get("FAULT", "")
F = lambda name: FAULT == name
PROFILES = ("a3a-pair", "a3b-pair")
BUILTIN = {"option": 2, "order": 3, "truth": 2}
MARKS = set(".(),⟨⟩")
bits = lambda x: max(1, x.bit_length())


class Refuse(Exception):
    pass


def bad(*what):
    raise Refuse("document error: " + " ".join(map(str, what)))


# ---------------------------------------------------------------- reader

def read(b):
    n, i = len(b), 0

    def die(at, what):
        raise Refuse("reader: %s at byte %d" % (what, at))

    def space():
        nonlocal i
        while i < n and b[i] in b" \t\n\r":
            i += 1

    def string(taken=None):
        nonlocal i
        i += 1
        began = i
        while True:
            if i >= n:
                die(n, "the input ends in a string")
            c = b[i]
            if c == 34:
                s = b[began:i].decode("utf-8")
                if taken is not None and s in taken:
                    die(i, "a member stands twice")
                i += 1
                return s
            if c < 32 or c == 92:
                die(i, "a byte that no string has")
            if c < 128:
                i += 1
                continue
            if 0xC2 <= c <= 0xDF: k, lo, hi = 1, 0x80, 0xBF
            elif c == 0xE0: k, lo, hi = 2, 0xA0, 0xBF
            elif c == 0xED: k, lo, hi = 2, 0x80, 0x9F
            elif 0xE1 <= c <= 0xEF: k, lo, hi = 2, 0x80, 0xBF
            elif c == 0xF0: k, lo, hi = 3, 0x90, 0xBF
            elif 0xF1 <= c <= 0xF3: k, lo, hi = 3, 0x80, 0xBF
            elif c == 0xF4: k, lo, hi = 3, 0x80, 0x8F
            else: die(i, "no UTF-8")
            for j in range(k):
                i += 1
                if i >= n:
                    die(n, "the input ends in a string")
                if not (lo if j == 0 else 0x80) <= b[i] <= (hi if j == 0 else 0xBF):
                    die(i, "no UTF-8")
            i += 1

    def value(depth):
        nonlocal i
        space()
        if i >= n:
            die(n, "the input ends")
        c = b[i]
        if c == 34:
            return string()
        if 48 <= c <= 57:
            j = i
            i += 1
            if c != 48:
                while i < n and 48 <= b[i] <= 57:
                    i += 1
            elif i < n and 48 <= b[i] <= 57:
                die(i, "a zero leads")
            return int(b[j:i])
        if c == 110:
            for x in b"null":
                if i >= n: die(n, "the input ends")
                if b[i] != x: die(i, "no value")
                i += 1
            return None
        if c not in b"[{":
            die(i, "no value")
        if depth == 64:
            die(i, "more than 64 open")
        i += 1
        space()
        if c == 91:
            out = []
            if i < n and b[i] == 93:
                i += 1
                return out
            while True:
                out.append(value(depth + 1))
                space()
                if i >= n: die(n, "the input ends")
                if b[i] == 93:
                    i += 1
                    return out
                if b[i] != 44: die(i, "no comma")
                i += 1
        out = {}
        if i < n and b[i] == 125:
            i += 1
            return out
        while True:
            space()
            if i >= n: die(n, "the input ends")
            if b[i] != 34: die(i, "no name")
            k = string(out)
            space()
            if i >= n: die(n, "the input ends")
            if b[i] != 58: die(i, "no colon")
            i += 1
            out[k] = value(depth + 1)
            space()
            if i >= n: die(n, "the input ends")
            if b[i] == 125:
                i += 1
                return out
            if b[i] != 44: die(i, "no comma")
            i += 1

    v = value(0)
    space()
    if i < n:
        die(i, "something follows")
    return v


# ---------------------------------------------------------------- document

isnat = lambda x: type(x) is int
isstr = lambda x: type(x) is str


def members(x, what, need, may=()):
    if type(x) is not dict:
        bad(what, "is no object")
    for k in need:
        if k not in x: bad(what, "lacks", k)
    for k in x:
        if k not in need and k not in may: bad(what, "has", k)


def name(s, what):
    if not isstr(s) or not s or "." in s:
        bad("no name for a", what)


class Doc:
    pass


def check(d):
    members(d, "the document", ("batch", "start", "context", "pool", "admissions", "offered", "grant", "declarations", "program", "selection", "builtin_pool"))
    D = Doc()
    D.d = d
    for k in ("batch", "start"):
        if not isstr(d[k]): bad(k)
    c = d["context"]
    members(c, "context", ("admission", "admission_map", "build", "descriptors", "export", "program", "schedule", "scope"))
    for k in ("admission", "admission_map", "build", "export", "program", "scope"):
        if not isstr(c[k]): bad(k)
    if c["export"] != "b": bad("export")
    if c["scope"] != "serial-root": bad("scope")
    members(c["descriptors"], "descriptors", ("canonical", "hash", "profile"))
    if c["descriptors"]["canonical"] != "K0" or c["descriptors"]["hash"] != "H0": bad("K0, H0")
    D.profile = c["descriptors"]["profile"]
    if D.profile not in PROFILES: bad("another profile")
    members(d["grant"], "grant", (), ("W", "C"))
    if not all(map(isnat, d["grant"].values())): bad("grant")
    s = d["selection"]
    if type(s) is not list or len(s) != 3 or not isstr(s[0]) or not isstr(s[1]) or not isnat(s[2]): bad("selection")
    # declarations
    dec = d["declarations"]
    if type(dec) is dict: dec = [[k, v] for k, v in dec.items()]
    if type(dec) is not list: bad("declarations")
    for x in dec:
        if type(x) is not list or len(x) != 2 or not isstr(x[0]) or not isnat(x[1]): bad("declaration")
        if set(x[0]) & MARKS: bad("a mark in a choice name")
    D.dec = dec
    many = {}
    for n_, k in dec:
        many.setdefault(n_, []).append(k)
    D.choice = lambda n_: ("two" if n_ in BUILTIN or len(many[n_]) > 1 else many[n_][0]) if n_ in many else BUILTIN.get(n_)
    pool(D)
    a = d["admissions"]
    if type(a) is not dict: bad("admissions")
    for v in a.values():
        if not isstr(v) or v not in D.pool: bad("a dangling mapping")
    o = d["offered"]
    if type(o) is not list or len(o) != 1 or not isstr(o[0]): bad("offered")
    if type(d["builtin_pool"]) is not list: bad("builtin_pool")
    for x in d["builtin_pool"]:
        if not isstr(x) or x not in D.pool: bad("builtin_pool")
    program(D)
    s = c["schedule"]
    D.schedule = None
    if isstr(s):
        if s != "no-external-interruption": bad("schedule")
    else:
        members(s, "schedule", ("selection", "after", "cause"))
        t = s["selection"]
        if type(t) is not list or len(t) != 3 or not isstr(t[0]) or not isstr(t[1]) or not isnat(t[2]) or t[2] == 0: bad("target")
        if s["after"] not in ("before-quote", "hold", "commit") or not isstr(s["cause"]): bad("schedule")
        if place(D, t) != "priced": bad("target")
        D.schedule = (t[0], t[1], t[2], s["after"], s["cause"])
    return D


def pool(D):
    p = D.d["pool"]
    if type(p) is not dict: bad("pool")
    D.pool = {}
    for l, e in p.items():
        if isnat(e):
            v = ("n", e)
        elif type(e) is list and e and e[0] == "natural":
            if len(e) != 3 or not isnat(e[1]) or not isstr(e[2]) or e[1] == 0 or len(e[2]) != e[1] or set(e[2]) - set("01") or (e[1] > 1 and e[2][-1] != "1"): bad("natural", l)
            v = ("n", int(e[2][::-1], 2))
        elif type(e) is list and e and e[0] == "tuple":
            if len(e) != 2 or type(e[1]) is not list or not all(map(isstr, e[1])): bad("tuple", l)
            v = ("t", tuple(e[1]))
        elif type(e) is list and e and e[0] == "case":
            if len(e) != 5 or not isstr(e[1]) or not isnat(e[2]) or not isnat(e[3]) or not isstr(e[4]): bad("case", l)
            v = ("c", (e[1], e[2], e[3]), e[4])
        else:
            bad("pool entry", l)
        D.pool[l] = v
    kids = lambda v: v[1] if v[0] == "t" else (v[2],) if v[0] == "c" else ()
    for l, v in D.pool.items():
        for k in kids(v):
            if k not in D.pool: bad("dangling reference")
    state, D.order, content, numbers = {}, [], {}, {}
    for l in D.pool:                                       # depth first without recursion; finds a cycle, gives children before parents
        if l in state: continue
        state[l] = 1
        stack = [(l, iter(kids(D.pool[l])))]
        while stack:
            x, it = stack[-1]
            for k in it:
                if state.get(k) == 1: bad("a cycle in the pool")
                if k not in state:
                    state[k] = 1
                    stack.append((k, iter(kids(D.pool[k]))))
                    break
            else:
                state[x] = 2
                D.order.append(x)
                stack.pop()
    for l in D.order:
        v = D.pool[l]
        key = v if v[0] == "n" else ("t", tuple(numbers[k] for k in v[1])) if v[0] == "t" else ("c", v[1], numbers[v[2]])
        if key in content: bad("two labels for one content")
        content[key] = numbers[l] = len(numbers)
    D.kids = kids


ARITY = dict(local=2, literal=2, let=3, call=3, tuple=2, case=4, case_of=5, prim=3, length=2, get=3)


def program(D):
    g = D.d["program"]
    members(g, "program", ("entry", "definitions"))
    defs = g["definitions"]
    if type(defs) is not dict: bad("definitions")
    for dn, f in defs.items():
        name(dn, "definition")
        if type(f) is not dict: bad("definition")
        members(f, "definition", ("parameters", "sites", "rules" if "rules" in f else "root"))
        if type(f["parameters"]) is not list or type(f["sites"]) is not dict: bad("definition", dn)
        for x in f["parameters"]:
            name(x, "parameter")
            if x == "entry" or x in f["sites"]: bad("parameter", x)
        if len(set(f["parameters"])) != len(f["parameters"]): bad("parameters twice")
        for o, s in f["sites"].items():
            name(o, "site")
            if o == "entry": bad("a site entry")
            node(D, s)
        if "rules" in f:
            if type(f["rules"]) is not list: bad("rules")
            for r in f["rules"]:
                members(r, "rule", ("patterns", "body"))
                if type(r["patterns"]) is not list or not isstr(r["body"]): bad("rule")
                for q in r["patterns"]:
                    pattern(q)
        elif not isstr(f["root"]): bad("root")
    if not isstr(g["entry"]) or g["entry"] not in defs: bad("entry")
    e = defs[g["entry"]]
    if "rules" in e or len(e["parameters"]) != 1: bad("the entry")
    D.entry, D.defs, D.binder = g["entry"], defs, {}
    for dn, f in defs.items():
        for k, s in f["sites"].items():
            if s[0] == "call":
                if s[1] not in defs or not s[2] or len(defs[s[1]]["parameters"]) != len(s[2]): bad("a call at", k)
            if s[0] == "literal" and s[1] not in D.pool: bad("a literal at", k)
        seen = set()
        if "rules" in f:
            for i, r in enumerate(f["rules"]):
                walk(D, dn, f, r["body"], [("rule", i, x) for x in dict.fromkeys(v for q in r["patterns"] for v, _ in variables(q))], seen)
        else:
            walk(D, dn, f, f["root"], [("param", p) for p in f["parameters"]], seen)
        if seen != set(f["sites"]): bad("a site apart in", dn)


def variables(q, depth=0):
    while q[0] == "con":
        if not q[3]: return
        q, depth = q[3][0], depth + 1
    yield q[1], depth


def pattern(q):
    while True:
        if type(q) is not list or not q: bad("pattern")
        if q[0] == "var":
            if len(q) != 2: bad("pattern")
            return name(q[1], "variable")
        if q[0] != "con" or len(q) != 4 or not isstr(q[1]) or not isnat(q[2]) or type(q[3]) is not list or len(q[3]) > 1: bad("pattern")
        if not q[3]: return
        q = q[3][0]


def node(D, s):
    if type(s) is not list or not s or not isstr(s[0]) or ARITY.get(s[0]) != len(s): bad("a form of node")
    strs = lambda x: type(x) is list and all(map(isstr, x))
    k = s[0]
    ok = {"local": lambda: isstr(s[1]), "literal": lambda: isstr(s[1]), "let": lambda: isstr(s[1]) and isstr(s[2]), "call": lambda: isstr(s[1]) and strs(s[2]),
          "tuple": lambda: strs(s[1]), "case": lambda: isstr(s[1]) and isnat(s[2]) and isstr(s[3]), "prim": lambda: s[1] in ("add", "sub", "compare") and strs(s[2]) and len(s[2]) == 2,
          "length": lambda: isstr(s[1]), "get": lambda: isstr(s[1]) and isstr(s[2]),
          "case_of": lambda: isstr(s[1]) and isstr(s[2]) and type(s[3]) is list and all(type(b) is list and len(b) == 2 and isnat(b[0]) and isstr(b[1]) for b in s[3]) and (s[4] is None or isstr(s[4]))}[k]
    if not ok(): bad("a node of kind", k)


def written(dn, b):
    return dn + "." + (b[1] if b[0] in ("param", "let") else "%s.b%d" % b[1:] if b[0] == "arm" else "r%d.%s" % b[1:])


def walk(D, dn, f, root, scope, seen):
    todo = [(root, scope)]
    while todo:
        o, sc = todo.pop()
        if o not in f["sites"]: bad("no site", o)
        if o in seen: bad("a site twice", o)
        seen.add(o)
        s = f["sites"][o]
        k = s[0]
        if k == "local":
            hit = [b for b in sc if written(dn, b) == s[1]]
            if len(hit) != 1: bad("a local with", len(hit), "binders")
            D.binder[dn, o] = hit[0]
        elif k == "let": todo += [(s[1], sc), (s[2], sc + [("let", o)])]
        elif k == "call": todo += [(x, sc) for x in s[2]]
        elif k == "tuple": todo += [(x, sc) for x in s[1]]
        elif k == "case": todo.append((s[3], sc))
        elif k == "prim": todo += [(x, sc) for x in dict.fromkeys(s[2])]
        elif k == "length": todo.append((s[1], sc))
        elif k == "get": todo += [(s[1], sc), (s[2], sc)]
        elif k == "case_of":
            todo.append((s[1], sc))
            todo += [(b[1], sc + [("arm", o, i)]) for i, b in enumerate(s[3])]
            if s[4] is not None: todo.append((s[4], sc))


def place(D, sel):
    f = D.defs.get(sel[0])
    if f is None: return "unknown"
    if sel[1] == "entry": return "priced" if sel[0] == D.entry else "structural"
    if sel[1] not in f["sites"]: return "unknown"
    return "structural" if f["sites"][sel[1]][0] in ("let", "case_of") else "priced"


# ---------------------------------------------------------------- grounds

def grounds(D, observer):
    out, d = [], D.d
    K = lambda kind, **m: dict(kind=kind, **m)
    g = lambda category, cause, locus, **extra: out.append((category, cause, locus, extra))
    if not {"W", "C"} <= set(d["grant"]): g("configuration", "missing-required-grant", K("export", export=d["context"]["export"]))
    if observer == "linked-exact":
        if d["selection"][2] == 0: g("configuration", "visit-zero", K("selection", selection=d["selection"]))
        w = place(D, d["selection"])
        if w == "unknown": g("configuration", "unknown-occurrence", K("selection", selection=d["selection"]))
        if w == "structural": g("admission", "structural-selection", K("selection", selection=d["selection"]))
    roots = []
    h = d["offered"][0]
    if h in d["admissions"]: roots.append((K("input", handle=h, reference=d["admissions"][h]), d["admissions"][h]))
    else: g("admission", "unadmitted-handle", K("handle", admission_map=d["context"]["admission_map"], offered=d["offered"]))
    early = set()
    for i, (n, _) in enumerate(D.dec):
        if n in BUILTIN: g("admission", "built-in-choice-redeclared", K("declaration", declaration_position=i), choice=n)
        if n in early: g("admission", "duplicate-choice-declaration", K("declaration", declaration_position=i), choice=n)
        early.add(n)
    for dn, f in D.defs.items():
        for o, s in f["sites"].items():
            if s[0] == "literal": roots.append((K("literal", definition=dn, occurrence=o, reference=s[1], site=dn + "." + o), s[1]))

    def own(l):
        v = D.pool[l]
        if v[0] != "c": return []
        (n, count, j), r = v[1], []
        c = D.choice(n)
        if c is None or c != "two" and c != count: r.append("choice-descriptor-outside-program")
        if j >= count: r.append("root-case-number-out-of-range")
        return r

    def faults(root, locus, visits=None):
        todo = [(root, (root, None))]
        while todo:
            l, path = todo.pop()
            if visits is not None:
                visits[0] += 1
                if visits[0] > 100000: raise Refuse("the walk of the roots has more than 100000 visits")
            for cause in own(l):
                full, p = [], path
                while p: full.append(p[0]); p = p[1]
                n, count, j = D.pool[l][1]
                g("admission", cause, locus, alternative=j, catalogue_reference=l, choice=n, count=count, path=full[::-1])
            todo += [(k, (k, path)) for k in reversed(D.kids(D.pool[l]))]
    visits = [0]
    for locus, l in roots:
        faults(l, locus, visits)
    below, fresh, total = {}, set(), 0
    todo = list(d["builtin_pool"])
    while todo:
        l = todo.pop()
        if l in fresh: continue
        fresh.add(l)
        if len(fresh) > 100000: raise Refuse("more than 100000 reserved labels")
        todo += D.kids(D.pool[l])
    for l in D.order:
        if l in fresh: below[l] = min(100001, len(own(l)) + sum(below[k] for k in D.kids(D.pool[l])))
    total = sum(below[l] for l in d["builtin_pool"])
    if total > 100000: raise Refuse("more than 100000 grounds below the reserved roots")
    extra = 0
    if total == 1:
        todo = [(l, (l,)) for l in d["builtin_pool"]]
        for root in d["builtin_pool"]:
            if below[root]:
                l, path = root, [root]
                while not own(l):
                    l = next(k for k in D.kids(D.pool[l]) if below[k])
                    path.append(l)
                n, count, j = D.pool[l][1]
                g("admission", own(l)[0], K("builtin", reference=root), alternative=j, catalogue_reference=l, choice=n, count=count, path=path)
    else: extra = total
    for dn, f in D.defs.items():
        for o, s in f["sites"].items():
            if s[0] == "case":
                c = D.choice(s[1])
                if c is None: g("admission", "undeclared-choice", K("constructor", definition=dn, occurrence=o), choice=s[1], alternative=s[2])
                elif c != "two" and s[2] >= c: g("admission", "case-number-out-of-range", K("constructor", definition=dn, occurrence=o), choice=s[1], alternative=s[2], count=c)
            if s[0] == "case_of":
                c, L, had = D.choice(s[2]), K("occurrence", definition=dn, occurrence=o), set()
                if c is None: g("admission", "undeclared-analysis-choice", L, choice=s[2])
                n = {"count": c} if isnat(c) else {}
                for i, (j, _) in enumerate(s[3]):
                    if j in had: g("admission", "duplicate-branch-number", L, choice=s[2], position=i, alternative=j, **n)
                    if n and j >= c: g("admission", "branch-number-out-of-range", L, choice=s[2], position=i, alternative=j, **n)
                    had.add(j)
                if n and s[4] is None and sum(j < c for j in had) != c: g("admission", "incomplete-case-coverage", L)
                if D.profile == "a3a-pair": g("profile", "missing-operation-row", L, operation="analysis", profile=D.profile)
        if "rules" not in f: continue
        if D.profile == "a3a-pair": g("profile", "missing-operation-row", K("definition", definition=dn), operation="rule-selection", profile=D.profile)
        if not f["rules"]: g("admission", "empty-rule-definition", K("definition", definition=dn))
        for i, r in enumerate(f["rules"]):
            if len(r["patterns"]) != len(f["parameters"]): g("admission", "rule-head-arity", K("rule-head", definition=dn, rule=i), expected=len(f["parameters"]), observed=len(r["patterns"]))
            had = set()
            for pos, q in enumerate(r["patterns"], 1):
                depth = 0
                while True:
                    L = K("rule-head", definition=dn, rule=i, parameter_position=pos, payload_depth=depth)
                    if q[0] == "var":
                        if q[1] in had: g("admission", "duplicate-pattern-variable", L, variable=q[1])
                        had.add(q[1])
                        break
                    c = D.choice(q[1])
                    if c is None: g("admission", "undeclared-pattern-choice", L, choice=q[1])
                    elif c != "two" and q[2] >= c: g("admission", "pattern-alternative-out-of-range", L, choice=q[1], alternative=q[2], count=c)
                    if not q[3]: break
                    q, depth = q[3][0], depth + 1
    return out, len(out) + extra


def allvars(r): return all(q[0] == "var" for q in r["patterns"])


def screen(D):
    reached, todo = {D.entry}, [D.entry]
    while todo:
        f = D.defs[todo.pop()]
        roots = [f["root"]] if "root" in f else []
        for r in f.get("rules", ()):
            roots.append(r["body"])
            if allvars(r): break
        while roots:
            s = f["sites"][roots.pop()]
            k, ops, kids = s[0], (), ()
            if k == "let": kids = s[1:]
            elif k == "call":
                kids = s[2]
                if s[1] not in reached: reached.add(s[1]); todo.append(s[1])
            elif k == "tuple": kids = s[1]
            elif k == "case": kids = s[3:]
            elif k == "prim": kids = ops = s[2]
            elif k in ("get", "length"): kids = ops = s[1:]
            elif k == "case_of": kids = [s[1], *(b[1] for b in s[3]), *([s[4]] if s[4] is not None else [])]
            for x in ops:
                while f["sites"][x][0] == "let": x = f["sites"][x][2]
                if f["sites"][x][0] == "case_of": raise Refuse("an analysis stands as a live operand of a primitive")
            roots += kids


# ---------------------------------------------------------------- output

def dump(x):
    out = []
    def go(x):
        if type(x) is dict:
            out.append("{")
            for i, k in enumerate(sorted(x, key=lambda s: s.encode())):
                if i: out.append(",")
                go(k); out.append(":"); go(x[k])
            out.append("}")
        elif type(x) in (list, tuple):
            out.append("[")
            for i, v in enumerate(x):
                if i: out.append(",")
                go(v)
            out.append("]")
        elif x is None: out.append("null")
        elif x is True: out.append("true")
        elif x is False: out.append("false")
        elif type(x) is int: out.append(str(x))
        else: out.append('"' + x.replace("\\", "\\\\").replace('"', '\\"') + '"')
    go(x)
    return "".join(out)


# ---------------------------------------------------------------- run

class V:
    """kind n: num. kind t: slots. kind c: tag (name, count, j), slots of one."""
    __slots__ = ("kind", "num", "tag", "slots", "ref")
    def __init__(s, kind, num=None, tag=None, slots=(), ref=None): s.kind, s.num, s.tag, s.slots, s.ref = kind, num, tag, slots, ref
    h = property(lambda s: bits(s.num) if s.kind == "n" else 1)
    def header(s):
        return {"kind": "natural"} if s.kind == "n" else {"kind": "tuple", "arity": len(s.slots)} if s.kind == "t" else {"kind": "case", "choice": s.tag[0], "count": s.tag[1], "alternative": s.tag[2]}


class R:
    """What an evaluation returns: the value, and its payment or, for a bare none, its origin; `supply` is the payment that a call position uses."""
    __slots__ = ("v", "paid", "origin", "supply")
    def __init__(s, v, paid=None, origin=None, supply=None): s.v, s.paid, s.origin, s.supply = v, paid, origin, supply or paid
    def by(s, a="paid_event", b="origin"): return {a: s.paid} if s.origin is None else {b: s.origin}


class End(Exception):
    pass


class Stop(End):
    def __init__(s, stop): s.stop = stop


class Fail(End):
    def __init__(s, d, args): s.d, s.args_ = d, args


def so(d, o): return {"definition": d, "occurrence": o, "site": d + "." + o}


class Run:
    def __init__(s, D, observer, out):
        s.D, s.obs, s.out = D, observer, out
        d = D.d
        s.W, s.C = d["grant"]["W"], d["grant"]["C"]
        s.commits, s.debits, s.latest, s.formed, s.acts = 0, [0, 0], [0, 0], 0, 0
        s.visits, s.avisits = {}, {}
        s.pa, s.pp, s.pc = [], [], []
        s.sample = None
        s.install()
        ch = dict(BUILTIN); ch.update({n: k for n, k in D.dec})
        ctx = dict(d["context"], offered=d["offered"], selection=d["selection"], choices=ch, entry=D.entry, grant=d["grant"], admitted_input=s.val[d["admissions"][d["offered"][0]]].ref)
        if any(v == ("n", 0) for v in D.pool.values()): ctx["canonical_zero"] = ["canonical", "natural-zero"]
        if D.profile == "a3b-pair":
            cov = {n: "all-variable-head" if any(map(allvars, f["rules"])) else "coverage-unestablished" for n, f in D.defs.items() if "rules" in f}
            ctx["meaning_manifest"] = {"head_coverage": cov, "possible_effects": ["unmatched-call"] if "coverage-unestablished" in cov.values() else []}
        s.top = dict(batch=d["batch"], start=d["start"], observer=observer)
        s.ctx = ctx

    def install(s):
        D, d = s.D, s.D.d
        roots = {d["admissions"][d["offered"][0]], *d["builtin_pool"], *(x[1] for f in D.defs.values() for x in f["sites"].values() if x[0] == "literal")}
        todo, rooted = list(roots), set()
        while todo:
            l = todo.pop()
            if l not in rooted: rooted.add(l); todo += D.kids(D.pool[l])
        s.val, s.empty, s.none = {}, None, None
        for l in D.order:
            v = D.pool[l]
            if v[0] == "n": x = V("n", v[1], ref=["canonical", "natural-zero"] if v[1] == 0 else l)
            elif v[0] == "t": x = V("t", slots=[s.val[k] for k in v[1]], ref=l)
            else: x = V("c", tag=v[1], slots=[s.val[v[2]]], ref=l)
            s.val[l] = x
            if l in rooted:
                if x.kind == "t" and not x.slots: s.empty = x
                if x.kind == "c" and x.tag == ("option", 2, 0) and x.slots[0].kind == "t" and not x.slots[0].slots: s.none = x
        s.empty = s.empty or V("t", slots=[], ref=["builtin", "empty-tuple"])
        s.none = s.none or V("c", tag=("option", 2, 0), slots=[s.empty], ref=["builtin", "none"])

    def line(s, x): s.out.append(dump(dict(s.top, **x)))

    def name(s):
        s.formed += 1
        return ["formed", s.formed]

    # ---- one priced event. plan: dict(req, check, quote, arith, stage) ; stage() -> (members of Stage, value or None), called at the Commit
    def event(s, kind, d, o, act, source, quote, w, c, check, stage, arith=None, position=None, prim=None):
        s.visits[d, o] = visit = s.visits.get((d, o), 0) + 1
        W, C = s.W, s.C
        site = so(d, o)
        sch = s.D.schedule
        after, cause = (sch[3], sch[4]) if sch and sch[:3] == (d, o, visit) else (None, None)
        L = dict(site, kind="private-event", start_context=s.ctx, visit=visit, activation=act, event=kind, source=source, initial=[s.D.d["grant"]["W"], s.D.d["grant"]["C"]], balances_before=[W, C],
                 attempted_debit=None, debit_attempted=False, event_debit=[0, 0], committed_prefix_before=s.commits, outstanding=[0, 0], held_account=[], request_prefix=[], trail_prefix=[],
                 holds_reached=[], holds_released=[], holds_consumed=[], pending_arguments=s.pa, settled=[W, C])
        if s.pp or after == "before-quote": L["pending_primitives"] = s.pp
        if s.pc: L["pending_construction"] = s.pc
        frags, terminal, paid = [], {}, None

        def host(stage_name, out):
            t = dict(site, phase="HostStop", cause=cause, visit=visit, after=after, committed_prefix=s.commits, committed_pair=list(s.debits), outstanding_at_stop=out)
            if stage_name: t["scheduled_stage"] = stage_name
            return t

        def body():
            nonlocal paid, c
            if after == "before-quote":
                L.update(requested=None, deficits=None, pending_loops=[])
                return host(None, [0, 0])
            if prim: L["primitive"] = dict(position_check="unreached", result_source="unreached", route="unreached")
            frags.append(dict(quote, phase="Quote", requested=[w, None if arith else c]))
            refuse = lambda axis, phase: dict(site, visit=visit, axis=axis, phase=phase, limiting_scope=s.D.d["context"]["scope"])
            if arith:
                ok = w <= W
                fr = dict(phase="WorkCheck", affordable=ok)
                frags.append(fr)
                if not ok:
                    ev, sw, dw = arith["evidence"](C, visit)
                    fr.update(size_pass="unreached", width_evidence=ev)
                    L.update(requested=[w, sw], deficits=[w - W, dw])
                    return refuse("work", "WorkCheck")
                frags.append(dict(phase="WorkHold", pair=[w, 0], unreserved=[W - w, C]))
                frags.append(dict(phase="SizePass", construction=c, digit_reads=arith["reads"]()))
                L["holds_reached"].append([w, 0])
                L["requested"] = [w, c]
                if c > C:
                    frags.append(dict(phase="ConstructionCheck", affordable=False, deficit=c - C))
                    frags.append(dict(phase="Release", pair=[w, 0]))
                    L.update(deficits=[0, c - C], holds_released=[[w, 0]])
                    return refuse("construction", "ConstructionCheck")
            else:
                L["requested"] = [w, c]
                L["deficits"] = [max(0, w - W), max(0, c - C)]
                if check == "PairCheck": frags.append(dict(phase=check, work_affordable=w <= W, construction_affordable=c <= C))
                else: frags.append(dict(phase=check, affordable=w <= W))
                if w > W: return refuse("work", check)
                if c > C: return refuse("construction", check)
            L["deficits"] = [0, 0]
            fh = dict(phase="FullHold", pair=[w, c], unreserved=[W - w, C - c])
            if arith: fh["replaces"] = [w, 0]
            frags.append(fh)
            L["holds_reached"].append([w, c])
            if after == "hold":
                if arith: L["primitive"]["route"] = arith["route"]
                frags.append(dict(phase="HostStop", after="hold", cause=cause, outstanding=[w, c]))
                frags.append(dict(phase="Release", pair=[w, c]))
                L["holds_released"] = [[w, c]]
                return host("after_full_hold", [w, c])
            if position: frags.append(dict(position, phase="PositionCheck"))
            s.commits += 1
            s.W, s.C = W - w, C - c
            s.debits = [s.debits[0] + w, s.debits[1] + c]
            s.latest = [w, c]
            st = stage()
            paid = dict(site, visit=visit, activation=1 if act is None else act, commit_ordinal=s.commits)
            frags.append(dict(st, phase="Stage"))
            frags.append(dict(phase="Commit", debit=[w, c], paid_event=paid, publication=st))
            if prim:
                L["primitive"] = dict(position_check="unreached", result_source=dict(kind=prim[1], reference=st["reference"]), route=prim[0])
                if prim[0] == "natural-compare": del L["primitive"]["position_check"]
            L.update(attempted_debit=[w, c], debit_attempted=True, event_debit=[w, c], holds_consumed=[[w, c]], settled=[s.W, s.C])
            terminal["commit"] = paid
            if [d, o, visit] == s.D.d["selection"]: s.sample = [w, c], [s.W, s.C]
            if after == "commit": return host("after_commit", [0, 0])

        stop = body()
        if stop: terminal["stop"] = stop
        L.update(fragments=frags, terminal=terminal, phase="Commit" if paid else stop["phase"], latest_debit=s.latest, committed_prefix_after=s.commits, committed_pair=s.debits)
        s.line(L)
        if stop:
            if kind == "call" and stop["phase"] == "WorkCheck" and "rules" in s.D.defs[source["target"]]:
                s.structure("rule-selection", d, o, act, visit=visit, target=source["target"], phase="WorkCheck", ready_arguments=quote["prepayment"], selection="unreached")
            raise Stop(stop)
        return paid

    def structure(s, transition, d, o, act, **more):
        s.line(dict(so(d, o), kind="private-structure", start_context=s.ctx, transition=transition, available=[s.W, s.C], committed_prefix=s.commits, activation=act, **more))

    def children(s, stack, kind, d, o, act, kids, env):
        fr = dict(so(d, o), activation=act, completed=[], **({"target": kind[5:]} if stack is s.pa else {"event": kind}))
        if stack is s.pc: fr["contribution_reads"] = []
        got = []
        for i, k in enumerate(kids, 1):
            fr["position"], fr["child"] = i, k
            stack.append(fr)
            r = s.eval(d, k, act, env)
            stack.pop()
            got.append(r)
            x = dict(position=i, reference=r.v.ref, **r.by())
            if stack is not s.pa: x["site"] = so(d, k)
            fr["completed"].append(x)
            if stack is s.pc: fr["contribution_reads"].append(dict(access="argument-contribution", phase="OperandObtained", position=i, reference=r.v.ref, contribution=r.v.h))
        return got, fr

    def eval(s, d, o, act, env):
        D = s.D
        n = D.defs[d]["sites"][o]
        k = n[0]
        if k == "literal":
            v = s.val[n[1]]
            return R(v, s.event(k, d, o, act, dict(literal=n[1], reference=v.ref), {}, 1, 0, "WorkCheck", lambda: dict(reference=v.ref)))
        if k == "local":
            v, src = env[D.binder[d, o]]
            return R(v, s.event(k, d, o, act, src, {}, 1, 0, "WorkCheck", lambda: dict(reference=v.ref)))
        if k == "let":
            r = s.eval(d, n[1], act, env)
            m = dict(binder=d + "." + o, let_site=so(d, o), bound_at_prefix=s.commits, reference=r.v.ref, **r.by("initializer_paid_event", "initializer_origin"))
            s.structure("let-extension", d, o, act, **m)
            return s.eval(d, n[2], act, {**env, ("let", o): (r.v, dict(m, activation=act))})
        if k == "case_of": return s.analysis(d, o, act, env, n)
        if k == "call": return s.call(d, o, act, env, n)
        if k in ("tuple", "case"):
            kids = n[1] if k == "tuple" else [n[3]]
            got, fr = s.children(s.pc, k, d, o, act, kids, env)
            src = dict(operands=fr["completed"])
            tag = None
            if k == "case":
                tag = (n[1], D.choice(n[1]), n[2])
                src.update(choice=tag[0], count=tag[1], alternative=tag[2])
            v = V("t" if k == "tuple" else "c", tag=tag, slots=[r.v for r in got])
            def stage():
                v.ref = s.name()
                return dict(header=v.header(), slots=[x.ref for x in v.slots], reference=v.ref)
            w = sum(r.v.h for r in got) + len(got) + 1
            return R(v, s.event(k, d, o, act, src, dict(arity=len(got), contribution_reads=fr["contribution_reads"]), w, len(got) + 1, "PairCheck", stage))
        ev = n[1] if k == "prim" else k
        got, fr = s.children(s.pp, ev, d, o, act, n[2] if k == "prim" else n[1:], env)
        return s.primitive(ev, d, o, act, got, dict(operands=fr["completed"]))

    def primitive(s, k, d, o, act, got, src):
        vs = [r.v for r in got]
        heads = []
        for i, v in enumerate(vs, 1):
            h = dict(access="operand-header", phase="Quote", position=i, reference=v.ref, contribution=v.h, kind=v.header()["kind"])
            if v.kind == "n": h["width"] = v.h
            if k == "length" and v.kind == "t": h["arity"] = len(v.slots)
            heads.append(h)
        q = dict(operand_headers=heads)
        go = lambda *a, **m: s.event(k, d, o, act, src, q, *a, **m)
        none = s.none
        if k == "length":
            v = vs[0]
            if v.kind != "t": return R(none, go(v.h + 1, 0, "WorkCheck", lambda: dict(route="wrong-kind", result_source=dict(kind="admitted-none", reference=none.ref), reference=none.ref, accesses=[])))
            j = len(v.slots)
            x = V("n", j)
            def stage():
                x.ref = s.name()
                return dict(route="tuple", result_source=dict(kind="arity", reference=x.ref), arity=j, width=bits(j), reference=x.ref, accesses=[])
            return R(x, go(1 + bits(j), bits(j), "PairCheck", stage))
        a, b = vs
        if k == "get":
            w = a.h + b.h + 1
            if a.kind != "t" or b.kind != "n": return R(none, go(w, 0, "WorkCheck", lambda: dict(route="wrong-kind", result_source=dict(kind="admitted-none", reference=none.ref), reference=none.ref, accesses=[])))
            j, i = len(a.slots), b.num
            pos = dict(arity=j, tuple=a.ref, index=b.ref, in_range=i < j, accesses=[dict(access="index-value", phase="PositionCheck", position=2, reference=b.ref, value=i)] if j and bits(i) <= bits(j) else [])
            if i >= j: return R(none, go(w, 0, "WorkCheck", lambda: dict(route="out-of-range", result_source=dict(kind="admitted-none", reference=none.ref), reference=none.ref, accesses=[]), position=pos))
            x = a.slots[i]
            return R(x, go(w, 0, "WorkCheck", lambda: dict(route="in-range", result_source=dict(kind="field-slot", reference=x.ref), reference=x.ref, accesses=[dict(access="field-slot", phase="Stage", position=1, index=i, reference=a.ref, obtained_reference=x.ref)]), position=pos))
        pname = {"add": "natural_add_price", "sub": "natural_sub_price", "compare": "b8_price"}[k]
        if a.kind != "n" or b.kind != "n":
            q[pname.replace("natural", "wrong_kind")] = dict(route="wrong-kind", contributions=[a.h, b.h], alpha=a.h + b.h, R=0, T=0, gamma=1)
            return R(none, go(a.h + b.h + 1, 0, "WorkCheck", lambda: dict(construction=0, reference=none.ref), prim=("wrong-kind", "admitted-none")))
        x, y, A, B = a.num, b.num, a.h, b.h
        m, p = max(A, B), bits(2 * (A + B + 2))
        dig = lambda i: [dict(position=t, index=i, digit=v.num >> i & 1, reference=v.ref) for t, v in ((1, a), (2, b)) if i < v.h]
        if k == "compare":
            g = 1 + 2 * m if A == B else 1
            q[pname] = dict(route="natural-compare", a=A, b=B, m=m, p=p, alpha=A + B, R=3, T=4 * p, gamma=g)
            v = V("c", tag=("order", 3, (x > y) + (x >= y)), slots=[s.empty])
            def stage():
                v.ref = s.name()
                if A != B: wit = dict(method="width", widths=[A, B], digit_reads=[])
                else:
                    first = (x ^ y).bit_length() - 1 if x != y else None
                    wit = dict(method="digits", first_difference=first, digit_reads=[dict(r, sweep="compare") for i in range(m - 1, (first or 0) - 1, -1) for r in dig(i)])
                return dict(header=v.header(), slots=[s.empty.ref], reference=v.ref, construction=2, payload_source=dict(kind="admitted-empty-tuple", reference=s.empty.ref), order_witness=wit)
            return R(v, go(A + B + 3 + 4 * p + g, 2, "PairCheck", stage, prim=("natural-compare", "order-case")))
        add = k == "add"
        z = x + y if add else max(0, x - y)
        Rr = m + 1 if add else A
        w = A + B + Rr + 4 * p + 2 * (m + 1)
        q[pname] = dict(left_width=A, right_width=B, m=m, p=p, T=4 * p, R=Rr, work=w)

        def evidence(C, visit):
            cut = lambda t: max(0, t - C)
            if add: S = [A + 1] if A == B >= 2 else [m, m + 1]
            elif A >= B + 2: S = [A - 1, A]
            else: S = (1, 1) if A < B else (1, max(1, A - 1)) if A == B else (1, A)
            if type(S) is list:
                Dd = sorted({cut(t) for t in S})
                form = lambda t: dict(kind="set", members=t)
            else:
                Dd = tuple(map(cut, S))
                form = lambda t: dict(kind="interval", lower=t[0], upper=t[1])
            one = lambda t: t[0] if t[0] == t[-1] else None
            e = dict(classification="sufficient" if Dd[-1] == 0 else "short" if Dd[0] > 0 else "undetermined", minimum=Dd[0], exact_width=one(S), exact_deficit=one(Dd), possible_widths=form(S), deficit_image=form(Dd),
                     symbolic_deficit=dict(so(d, o), visit=visit, C=C, operands=[a.ref, b.ref], profile=s.D.profile, price_row=k, expression="max(0,bits(%s)-C)" % ("left+right" if add else "max(left-right,0)")))
            return e, one(S), one(Dd)
        v = V("n", z)
        def stage():
            v.ref = s.name()
            return dict(natural=z, width=bits(z), binary_digits=format(z, "b"), reference=v.ref, accesses=[dict(access="natural-payload", phase="Stage", position=t, reference=u.ref) for t, u in ((1, a), (2, b))])
        ar = dict(evidence=evidence, reads=lambda: [r for i in range(m) for r in dig(i)], route="natural-" + k)
        return R(v, go(w, bits(z), "WorkCheck", stage, arith=ar, prim=("natural-" + k, "constructed-sum" if add else "constructed-difference")))

    def call(s, d, o, act, env, n):
        t = n[1]
        f = s.D.defs[t]
        got, _ = s.children(s.pa, "call " + t, d, o, act, n[2], env)
        ready = [dict(position=i, reference=r.v.ref, paid_event=r.supply, **({} if r.origin is None else dict(origin=r.origin))) for i, r in enumerate(got, 1)]
        box = {}
        def stage():
            s.acts += 1
            box["a"] = s.acts
            return dict(activation=s.acts, definition=t, bindings=[dict(binder=t + "." + p, bound_by_commit=s.commits, reference=r.v.ref) for p, r in zip(f["parameters"], got)])
        paid = s.event("call", d, o, act, dict(target=t, child_sites=n[2], formals=[t + "." + p for p in f["parameters"]]), dict(prepayment=ready), 1, 0, "WorkCheck", stage)
        new, at = box["a"], s.commits
        if "root" in f:
            r = s.eval(t, f["root"], new, {("param", p): (r.v, dict(binder=t + "." + p, bound_by_commit=at, reference=r.v.ref)) for p, r in zip(f["parameters"], got)})
            return R(r.v, paid)
        rejected, hit = [], None
        for i, rule in enumerate(f["rules"]):
            acc, rows, why, fresh = [], [], None, {}
            for pos, (q, arg) in enumerate(zip(rule["patterns"], got), 1):
                v, depth = arg.v, 0
                look = lambda access, v, depth, **m: acc.append(dict(access=access, phase="RuleSelection", parameter_position=pos, payload_depth=depth, reference=v.ref, **m))
                while q[0] == "con":
                    look("pattern-header", v, depth, header=v.header())
                    tag = (q[1], s.D.choice(q[1]), q[2])
                    if v.kind != "c": why = dict(payload_depth=depth, reason="non-case"); break
                    if v.tag != tag: why = dict(payload_depth=depth, reason="different-tag", expected=tag, observed=v.tag); break
                    x = v.slots[0]
                    look("pattern-payload-reference", v, depth, obtained_reference=x.ref)
                    v, depth = x, depth + 1
                    if not q[3]:
                        look("empty-payload-header", v, depth, header=v.header())
                        if v.kind != "t" or v.slots: why = dict(payload_depth=depth, reason="non-empty-payload")
                        break
                    q = q[3][0]
                else:
                    row = dict(binder="%s.r%d.%s" % (t, i, q[1]), reference=v.ref, rule=i, parameter_position=pos, payload_depth=depth, activation=new, bound_at_prefix=at, argument_reference=arg.v.ref, argument_paid_event=arg.supply)
                    if arg.origin is not None: row["argument_origin"] = arg.origin
                    rows.append(row)
                    fresh["rule", i, q[1]] = (v, row)
                if why: break
            if why:
                rejected.append(dict(rule=i, failing_position=pos, accesses=acc, discarded_bindings=rows, failure=why))
                continue
            hit = i, rule, acc, rows, fresh
            break
        m = dict(visit=paid["visit"], target=t, phase="RuleSelection", ready_arguments=ready, callee_activation=new, call_commit_ordinal=at, rejected=rejected)
        if hit is None:
            s.structure("rule-selection", d, o, act, selection="unmatched", failure=dict(definition=t, argument_references=[r.v.ref for r in got], held=[]), **m)
            raise Fail(t, [r.v for r in got])
        i, rule, acc, rows, fresh = hit
        s.structure("rule-selection", d, o, act, selection="matched", selected=dict(rule=i, body=so(t, rule["body"]), accesses=acc, substitution=rows), **m)
        return R(s.eval(t, rule["body"], new, fresh).v, paid)

    def analysis(s, d, o, act, env, n):
        s.avisits[d, o] = visit = s.avisits.get((d, o), 0) + 1
        count = s.D.choice(n[2])
        four = dict(visit=visit, choice=[n[2], count], subject_site=so(d, n[1]), subject_prefix_before=s.commits)
        s.structure("analysis-enter", d, o, act, **four)
        try:
            r = s.eval(d, n[1], act, env)
        except Stop as e:
            s.structure("analysis-subject-cut", d, o, act, stop=e.stop, **four)
            raise
        v = r.v
        acc = [dict(access="subject-header", phase="AnalysisSelection", reference=v.ref)]
        origin = r.paid if r.origin is None else r.origin
        m = dict(four, accesses=acc, subject_header=v.header(), subject_origin=origin, subject_reference=v.ref)
        if v.kind != "c" or v.tag[:2] != (n[2], count):
            s.structure("analysis-select", d, o, act, selection=dict(kind="Q-CaseNone", reference=s.none.ref), **m)
            return R(s.none, origin=dict(so(d, o), visit=visit, activation=act, origin="Q-CaseNone"), supply=r.supply)
        for i, (j, b) in enumerate(n[3]):
            if j == v.tag[2]:
                x = v.slots[0]
                acc.append(dict(access="payload-reference", phase="AnalysisSelection", reference=v.ref, obtained_reference=x.ref))
                bind = dict(binder="%s.%s.b%d" % (d, o, i), reference=x.ref, activation=act, analysis_site=so(d, o), analysis_visit=visit, branch_position=i, bound_at_prefix=s.commits, subject_reference=v.ref, subject_origin=origin)
                s.structure("analysis-select", d, o, act, selection=dict(kind="branch", position=i, binding=bind, body=so(d, b)), **m)
                return s.eval(d, b, act, {**env, ("arm", o, i): (x, bind)})
        s.structure("analysis-select", d, o, act, selection=dict(kind="else", body=so(d, n[4])), **m)
        return s.eval(d, n[4], act, env)

    def show(s, v, more):
        """(text, accesses) of a value in full."""
        text, acc, todo = [], [], [v]
        while todo:
            v = todo.pop()
            if type(v) is str: text.append(v); continue
            if type(v) is dict: acc.append(v); continue
            a = lambda what, **m: dict(access=what, phase="Projection", observer=s.obs, reference=v.ref, **m, **more)
            if v.kind == "n": text.append(str(v.num)); acc.append(a("natural-payload")); continue
            acc.append(a("construction-header"))
            text.append("⟨" if v.kind == "t" else "%s.%d(" % (v.tag[0], v.tag[2]))
            todo.append("⟩" if v.kind == "t" else ")")
            for i in range(len(v.slots), 0, -1):
                todo += [v.slots[i - 1], a("construction-slot", position=i, obtained_reference=v.slots[i - 1].ref)]
                if i > 1: todo.append(",")
        return "".join(text), acc

    def main(s):
        d, D = s.D.d, s.D
        p, h = D.defs[D.entry]["parameters"][0], d["offered"][0]
        v = s.val[d["admissions"][h]]
        b = D.entry + "." + p
        proj, acc = dict(public_actions=[], later_readable_state={}), []
        def stage():
            s.acts = 1
            return dict(activation=1, definition=D.entry, bindings=[dict(binder=b, bound_by_commit=s.commits, reference=v.ref)])
        try:
            s.event("entry", D.entry, "entry", None, dict(binder=b, handle=h, reference=v.ref), {}, 1, 0, "WorkCheck", stage)
            r = s.eval(D.entry, D.defs[D.entry]["root"], 1, {("param", p): (v, dict(binder=b, bound_by_commit=1, reference=v.ref))})
            t, acc = s.show(r.v, {})
            proj["result"] = r.v.num if r.v.kind == "n" else t
        except Stop as e:
            proj["stop"] = dict(axis=e.stop["axis"]) if "axis" in e.stop else dict(cause=e.stop["cause"])
        except Fail as e:
            shown = [s.show(x, dict(failure_argument=i)) for i, x in enumerate(e.args_, 1)]
            acc = [y for _, z in shown for y in z]
            proj["failure"] = dict(held=[], payload=dict(definition=e.d, arguments=[x.num if x.kind == "n" else t for x, (t, _) in zip(e.args_, shown)]))
        if s.obs == "linked-exact":
            proj["selected_debit"], proj["available"] = s.sample or ([0, 0], [s.W, s.C])
        s.line(dict(kind="public-projection", projection=proj, private_projection_accesses=acc))


def answer(raw, observer):
    """(exit, output, message)"""
    try:
        D = check(read(raw))
        g, n = grounds(D, observer)
        if n > 1: raise Refuse("the start has %d pre-entry faults" % n)
        if n:
            category, cause, locus, extra = g[0]
            rep = dict(extra, category=category, cause=cause, detail=cause, phase="pre-entry", subject=dict(kind="program", program=D.d["context"]["program"]), locus=locus)
            return 0, dump(dict(batch=D.d["batch"], start=D.d["start"], observer=observer, kind="pre-entry", report=rep)) + "\n", ""
        screen(D)
        out = []
        Run(D, observer, out).main()
        return 0, "\n".join(out) + "\n", ""
    except Refuse as e:
        return 2, "", str(e)


def main():
    raw = sys.stdin.buffer.read()
    code, out, message = answer(raw, sys.argv[2])
    sys.stdout.buffer.write(out.encode()); sys.stdout.buffer.flush()
    if message: sys.stderr.buffer.write((message + "\n").encode()); sys.stderr.buffer.flush()
    os._exit(code)


if __name__ == "__main__":
    sys.setrecursionlimit(10 ** 6)
    threading.stack_size(1 << 29)
    t = threading.Thread(target=main)
    t.start(); t.join()
