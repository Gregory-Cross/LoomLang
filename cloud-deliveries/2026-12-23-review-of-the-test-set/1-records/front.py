"""Part 1 (reader, document check, grounds, screen) of an evaluator of edition 3 written from the page alone.
Sources: EDITION.md E3-a, E3-d; PROGRAM-INPUT.md; descriptor contract. No evaluator was opened for it."""
import json

BUILTIN = {"option": 2, "order": 3, "truth": 2}
MARKS = ".(),⟨⟩"
WALK = 100000


class DocError(Exception):
    pass


def need(ok, why):
    if not ok:
        raise DocError(why)


# ---------- reader (PI 15) : objects are kept as Obj (written order)
class Obj(dict):
    pass


def read(b):
    pos = 0
    n = len(b)
    depth = 0

    def ws():
        nonlocal pos
        while pos < n and b[pos] in b" \t\n\r":
            pos += 1

    def string():
        nonlocal pos
        need(pos < n and b[pos] == 0x22, "string expected")
        pos += 1
        s = pos
        while True:
            need(pos < n, "input ends in a string")
            c = b[pos]
            if c == 0x22:
                break
            need(c != 0x5C, "escape sequence")
            need(c >= 0x20, "control byte in a string")
            pos += 1
        raw = b[s:pos]
        pos += 1
        try:
            return raw.decode("utf-8", "strict")
        except UnicodeDecodeError:
            raise DocError("not strict UTF-8")

    def value():
        nonlocal pos, depth
        ws()
        need(pos < n, "input ends")
        c = b[pos]
        if c == 0x22:
            return string()
        if 0x30 <= c <= 0x39:
            s = pos
            while pos < n and 0x30 <= b[pos] <= 0x39:
                pos += 1
            t = b[s:pos]
            need(len(t) == 1 or t[0] != 0x30, "numeral not canonical")
            v = 0
            for i in range(0, len(t), 4000):
                part = t[i:i + 4000]
                v = v * 10 ** len(part) + int(part)
            return v
        if b[pos:pos + 4] == b"null":
            pos += 4
            return None
        if c in b"[{":
            depth += 1
            need(depth <= 64, "65 open containers")
            pos += 1
            close = 0x5D if c == 0x5B else 0x7D
            out = [] if c == 0x5B else Obj()
            ws()
            if pos < n and b[pos] == close:
                pos += 1
                depth -= 1
                return out
            while True:
                if c == 0x7B:
                    ws()
                    k = string()
                    need(k not in out, "repeated member")
                    ws()
                    need(pos < n and b[pos] == 0x3A, "colon expected")
                    pos += 1
                    out[k] = value()
                else:
                    out.append(value())
                ws()
                need(pos < n, "input ends")
                if b[pos] == 0x2C:
                    pos += 1
                    continue
                need(b[pos] == close, "bad delimiter")
                pos += 1
                depth -= 1
                return out
        raise DocError("unknown token")

    v = value()
    ws()
    need(pos == n, "trailing data")
    return v


# ---------- document check
def isnat(x):
    return type(x) is int and x >= 0


def isstr(x):
    return type(x) is str


def closed(o, members, where, optional=()):
    need(type(o) is Obj, where + " is an object")
    for k in o:
        need(k in members or k in optional, "unknown member %s in %s" % (k, where))
    for k in members:
        need(k in o, "missing member %s in %s" % (k, where))


class Doc:
    pass


def bits(x):
    return max(1, x.bit_length())


def children(node):
    k = node[0]
    if k in ("local", "literal"):
        return []
    if k == "let":
        return [node[1], node[2]]
    if k == "call":
        return list(node[2])
    if k == "tuple":
        return list(node[1])
    if k == "case":
        return [node[3]]
    if k == "case_of":
        return [node[1]] + [x[1] for x in node[3]] + ([node[4]] if node[4] is not None else [])
    if k == "prim":
        return list(node[2])
    if k == "length":
        return [node[1]]
    if k == "get":
        return [node[1], node[2]]


def check_node(x):
    need(type(x) is list and x and isstr(x[0]), "node form")
    k = x[0]
    if k in ("local", "literal"):
        need(len(x) == 2 and isstr(x[1]), k)
    elif k == "let":
        need(len(x) == 3 and isstr(x[1]) and isstr(x[2]), k)
    elif k == "call":
        need(len(x) == 3 and isstr(x[1]) and type(x[2]) is list and all(map(isstr, x[2])), k)
        need(len(x[2]) >= 1, "nullary call")
    elif k == "tuple":
        need(len(x) == 2 and type(x[1]) is list and all(map(isstr, x[1])), k)
    elif k == "case":
        need(len(x) == 4 and isstr(x[1]) and isnat(x[2]) and isstr(x[3]), k)
    elif k == "case_of":
        need(len(x) == 5 and isstr(x[1]) and isstr(x[2]) and type(x[3]) is list and (x[4] is None or isstr(x[4])), k)
        for b in x[3]:
            need(type(b) is list and len(b) == 2 and isnat(b[0]) and isstr(b[1]), "branch form")
    elif k == "prim":
        need(len(x) == 3 and x[1] in ("add", "sub", "compare"), "unknown primitive")
        need(type(x[2]) is list and len(x[2]) == 2 and all(map(isstr, x[2])), k)
    elif k == "length":
        need(len(x) == 2 and isstr(x[1]), k)
    elif k == "get":
        need(len(x) == 3 and isstr(x[1]) and isstr(x[2]), k)
    else:
        raise DocError("unknown node " + k)


def check_pattern(p):
    need(type(p) is list and p and isstr(p[0]), "pattern form")
    if p[0] == "var":
        need(len(p) == 2 and isstr(p[1]), "var")
        need(p[1] != "" and "." not in p[1], "pattern variable name")
    elif p[0] == "con":
        need(len(p) == 4 and isstr(p[1]) and isnat(p[2]) and type(p[3]) is list, "con")
        need(len(p[3]) <= 1, "constructor pattern with more than one child")
        for q in p[3]:
            check_pattern(q)
    else:
        raise DocError("pattern form")


def pattern_vars(p, depth=0):
    """(variable, payload depth) outer to inner"""
    if p[0] == "var":
        return [(p[1], depth)]
    return [v for q in p[3] for v in pattern_vars(q, depth + 1)]


def check(text):
    d = read(text)
    top = ["batch", "start", "context", "pool", "admissions", "offered", "grant", "declarations",
           "program", "selection", "builtin_pool"]
    closed(d, top, "document")
    need(isstr(d["batch"]) and isstr(d["start"]), "labels")
    c = d["context"]
    closed(c, ["admission", "admission_map", "build", "descriptors", "export", "program", "schedule", "scope"], "context")
    for k in ("admission", "admission_map", "build", "export", "program", "scope"):
        need(isstr(c[k]), "context." + k)
    need(c["export"] == "b", "export")
    need(c["scope"] == "serial-root", "scope")
    ds = c["descriptors"]
    closed(ds, ["canonical", "hash", "profile"], "descriptors")
    need(ds["canonical"] == "K0", "canonical is K0")
    need(ds["hash"] == "H0", "hash is H0")
    need(ds["profile"] in ("a3a-pair", "a3b-pair"), "profile")
    g = d["grant"]
    closed(g, [], "grant", ("W", "C"))
    need(all(isnat(x) for x in g.values()), "grant naturals")
    # pool
    pool = d["pool"]
    need(type(pool) is Obj, "pool")
    val = {}
    state = {}
    for lab, e in pool.items():
        if isnat(e):
            continue
        need(type(e) is list and e and isstr(e[0]), "catalogue entry")
        if e[0] == "natural":
            need(len(e) == 3 and isnat(e[1]) and isstr(e[2]), "binary form")
            w, s = e[1], e[2]
            need(w >= 1 and len(s) == w, "binary has exactly w digits")
            need(set(s) <= {"0", "1"}, "binary digits")
            need(w == 1 or s[-1] == "1", "high digit one")
        elif e[0] == "tuple":
            need(len(e) == 2 and type(e[1]) is list and all(map(isstr, e[1])), "tuple entry")
        elif e[0] == "case":
            need(len(e) == 5 and isstr(e[1]) and isnat(e[2]) and isnat(e[3]) and isstr(e[4]), "case entry")
        else:
            raise DocError("catalogue entry")

    def refs(e):
        if isnat(e) or e[0] == "natural":
            return []
        return e[1] if e[0] == "tuple" else [e[4]]

    ids = {}    # content (with interned children) -> label

    def visit(lab):
        stack = [(lab, 0)]
        state[lab] = 1
        while stack:
            l, i = stack.pop()
            r = refs(pool[l])
            if i < len(r):
                stack.append((l, i + 1))
                q = r[i]
                need(q in pool, "dangling pool reference")
                need(state.get(q) != 1, "cyclic pool")
                if q not in state:
                    state[q] = 1
                    stack.append((q, 0))
                continue
            e = pool[l]
            if isnat(e):
                key = ("n", e)
            elif e[0] == "natural":
                key = ("n", int(e[2][::-1], 2))
            elif e[0] == "tuple":
                key = ("t", tuple(e[1]))
            else:
                key = ("c", e[1], e[2], e[3], e[4])
            need(key not in ids, "two references hold one content")
            ids[key] = l
            val[l] = key
            state[l] = 2
    for lab in pool:
        if lab not in state:
            visit(lab)
    adm = d["admissions"]
    need(type(adm) is Obj and all(map(isstr, adm.values())), "admissions")
    for h, l in adm.items():
        need(l in pool, "dangling mapping")
    off = d["offered"]
    need(type(off) is list and len(off) == 1 and isstr(off[0]), "one offered handle")
    bp = d["builtin_pool"]
    need(type(bp) is list and all(map(isstr, bp)), "builtin_pool list")
    for l in bp:
        need(l in pool, "builtin_pool label")
    # declarations
    dec = d["declarations"]
    if type(dec) is Obj:
        decl = list(dec.items())
    else:
        need(type(dec) is list, "declarations")
        for p in dec:
            need(type(p) is list and len(p) == 2, "declaration pair")
        decl = [tuple(p) for p in dec]
    for nme, cnt in decl:
        need(isstr(nme) and isnat(cnt), "declaration")
        need(not any(m in nme for m in MARKS), "choice name holds a mark")
    sel = d["selection"]
    need(type(sel) is list and len(sel) == 3 and isstr(sel[0]) and isstr(sel[1]) and isnat(sel[2]), "selection triple")
    # program
    prog = d["program"]
    closed(prog, ["entry", "definitions"], "program")
    defs = prog["definitions"]
    need(isstr(prog["entry"]) and type(defs) is Obj, "program")
    need(prog["entry"] in defs, "entry is a definition")
    for dn, df in defs.items():
        need(dn != "" and "." not in dn, "definition name")
        closed(df, ["parameters", "sites"], "definition", ("root", "rules"))
        need(("root" in df) != ("rules" in df), "either root or rules")
        ps = df["parameters"]
        need(type(ps) is list and all(map(isstr, ps)), "parameters")
        for p in ps:
            need(p != "" and "." not in p and p != "entry", "parameter name")
        need(len(set(ps)) == len(ps), "parameters distinct")
        st = df["sites"]
        need(type(st) is Obj, "sites")
        for o, node in st.items():
            need(o != "" and "." not in o and o != "entry", "site name")
            check_node(node)
        for p in ps:
            need(p not in st, "parameter named like a site")
        if "root" in df:
            need(isstr(df["root"]), "root")
        else:
            need(type(df["rules"]) is list, "rules")
            for r in df["rules"]:
                closed(r, ["patterns", "body"], "rule")
                need(isstr(r["body"]) and type(r["patterns"]) is list, "rule")
                for p in r["patterns"]:
                    check_pattern(p)
    ent = defs[prog["entry"]]
    need("root" in ent and len(ent["parameters"]) == 1, "plain unary entry")
    resolved = {}    # (definition, local site) -> binder
    for dn, df in defs.items():
        st = df["sites"]
        seen = set()

        def go(o, scope):
            """scope : list of (written name, binder)"""
            need(o in st, "child names no site")
            need(o not in seen, "site on two paths")
            seen.add(o)
            node = st[o]
            k = node[0]
            if k == "local":
                hit = {b for (w, b) in scope if w == node[1]}
                need(len(hit) == 1, "local does not fit exactly one binder")
                resolved[dn, o] = hit.pop()
            elif k == "literal":
                need(node[1] in pool, "literal label")
            elif k == "let":
                go(node[1], scope)
                go(node[2], scope + [(dn + "." + o, ("let", dn, o))])
            elif k == "call":
                need(node[1] in defs, "call target")
                need(len(defs[node[1]]["parameters"]) == len(node[2]), "call arity")
                for q in node[2]:
                    go(q, scope)
            elif k == "case_of":
                go(node[1], scope)
                for i, (j, body) in enumerate(node[3]):
                    go(body, scope + [("%s.%s.b%d" % (dn, o, i), ("branch", dn, o, i))])
                if node[4] is not None:
                    go(node[4], scope)
            elif k == "prim":
                a, b = node[2]
                go(a, scope)
                if a != b:
                    go(b, scope)
            else:
                for q in children(node):
                    go(q, scope)
        if "root" in df:
            go(df["root"], [(dn + "." + p, ("param", dn, p)) for p in df["parameters"]])
        else:
            for i, r in enumerate(df["rules"]):
                vs = {v for p in r["patterns"] for v, _ in pattern_vars(p)}
                go(r["body"], [("%s.r%d.%s" % (dn, i, v), ("rule", dn, i, v)) for v in sorted(vs)])
        need(seen == set(st), "a site stands apart")
    sch = c["schedule"]
    hook = None
    if isstr(sch):
        need(sch == "no-external-interruption", "schedule word")
    else:
        closed(sch, ["selection", "after", "cause"], "schedule")
        t = sch["selection"]
        need(type(t) is list and len(t) == 3 and isstr(t[0]) and isstr(t[1]) and isnat(t[2]), "schedule target")
        need(sch["after"] in ("before-quote", "hold", "commit"), "schedule phase")
        need(isstr(sch["cause"]), "schedule cause")
        need(t[2] >= 1, "schedule visit zero")
        need(site_kind(prog, t[0], t[1]) == "priced", "schedule target is no priced site")
        hook = (tuple(t), sch["after"], sch["cause"])
    x = Doc()
    x.d, x.val, x.decl, x.resolved, x.hook = d, val, decl, resolved, hook
    x.prog, x.defs, x.pool = prog, defs, pool
    x.profile = ds["profile"]
    # admission walks (contract 36). Offered and literal roots share one count of visits.
    x.root_grounds = []
    count = {}
    for nme, k in list(BUILTIN.items()) + decl:
        count.setdefault(nme, []).append(k)
    x.resolve = lambda nme: ("ok", count[nme][0]) if len(count.get(nme, [])) == 1 else (("none", None) if nme not in count else ("many", None))
    visits = 0

    def faults(l):
        out = []
        v = val[l]
        if v[0] == "c":
            r, k = x.resolve(v[1])
            if r == "none" or (r == "ok" and k != v[2]):
                out.append("choice-descriptor-outside-program")
            if v[3] >= v[2]:
                out.append("root-case-number-out-of-range")
        return out

    def sub(l):
        v = val[l]
        return [] if v[0] == "n" else (list(v[1]) if v[0] == "t" else [v[4]])

    roots = []
    if off[0] in adm:
        roots.append((adm[off[0]], {"kind": "input", "handle": off[0], "reference": adm[off[0]]}))
    for dn, df in defs.items():
        for o, node in df["sites"].items():
            if node[0] == "literal":
                roots.append((node[1], {"kind": "literal", "definition": dn, "occurrence": o, "reference": node[1], "site": dn + "." + o}))
    for l, locus in roots:
        stack = [(l, [l])]
        while stack:
            q, path = stack.pop()
            visits += 1
            need(visits <= WALK, "root walk bound")
            for f in faults(q):
                x.root_grounds.append((f, locus, q, path))
            for z in reversed(sub(q)):
                stack.append((z, path + [z]))
    # reserved roots: labels once, grounds with path multiplicity
    fresh = set()
    memo = {}

    def total(l):
        st2 = [(l, False)]
        while st2:
            q, done = st2.pop()
            if done:
                memo[q] = len(faults(q)) + sum(memo[z] for z in sub(q))
            elif q not in memo:
                if q not in fresh:
                    fresh.add(q)
                    need(len(fresh) <= WALK, "reserved label bound")
                st2.append((q, True))
                st2.extend((z, False) for z in sub(q))
        return memo[l]
    rg = sum(total(l) for l in bp)
    need(rg <= WALK, "reserved ground bound")
    for l in bp:
        if memo[l]:
            stack = [(l, [l])]
            while stack:
                q, path = stack.pop()
                for f in faults(q):
                    x.root_grounds.append((f, {"kind": "builtin", "reference": l}, q, path))
                for z in reversed(sub(q)):
                    if memo[z]:
                        stack.append((z, path + [z]))
    x.fresh_reserved = fresh
    return x


def site_kind(prog, dn, o):
    """priced, structural or unknown"""
    defs = prog["definitions"]
    if dn not in defs:
        return "unknown"
    if o == "entry":
        return "priced" if dn == prog["entry"] else "structural"
    if o not in defs[dn]["sites"]:
        return "unknown"
    return "structural" if defs[dn]["sites"][o][0] in ("let", "case_of") else "priced"


# ---------- grounds (E3-d)
def grounds(x, observer):
    d, out = x.d, []

    def add(cat, cause, locus, **extra):
        out.append(dict(category=cat, cause=cause, locus=locus, **extra))
    if not ("W" in d["grant"] and "C" in d["grant"]):
        add("configuration", "missing-required-grant", {"kind": "export", "export": d["context"]["export"]})
    if observer == "linked-exact":
        dn, o, v = d["selection"]
        L = {"kind": "selection", "selection": [dn, o, v]}
        if v == 0:
            add("configuration", "visit-zero", L)
        k = site_kind(x.prog, dn, o)
        if k == "unknown":
            add("configuration", "unknown-occurrence", L)
        elif k == "structural":
            add("admission", "structural-selection", L)
    if d["offered"][0] not in d["admissions"]:
        add("admission", "unadmitted-handle", {"kind": "handle", "admission_map": d["context"]["admission_map"], "offered": d["offered"]})
    seen = set()
    for i, (n, k) in enumerate(x.decl):
        L = {"kind": "declaration", "declaration_position": i}
        if n in BUILTIN:
            add("admission", "built-in-choice-redeclared", L, choice=n)
        if n in seen:
            add("admission", "duplicate-choice-declaration", L, choice=n)
        seen.add(n)
    for f, locus, q, path in x.root_grounds:
        v = x.val[q]
        add("admission", f, locus, alternative=v[3], catalogue_reference=q, choice=v[1], count=v[2], path=path)
    for dn, df in x.defs.items():
        for o, node in df["sites"].items():
            if node[0] == "case":
                r, k = x.resolve(node[1])
                L = {"kind": "constructor", "definition": dn, "occurrence": o}
                if r == "none":
                    add("admission", "undeclared-choice", L, choice=node[1], alternative=node[2])
                elif r == "ok" and node[2] >= k:
                    add("admission", "case-number-out-of-range", L, choice=node[1], alternative=node[2], count=k)
            if node[0] == "case_of":
                L = {"kind": "occurrence", "definition": dn, "occurrence": o}
                r, k = x.resolve(node[2])
                if r == "none":
                    add("admission", "undeclared-analysis-choice", L, choice=node[2])
                sn = set()
                for i, (j, _) in enumerate(node[3]):
                    ex = dict(choice=node[2], position=i, alternative=j)
                    if r == "ok":
                        ex["count"] = k
                    if j in sn:
                        add("admission", "duplicate-branch-number", L, **ex)
                    sn.add(j)
                    if r == "ok" and j >= k:
                        add("admission", "branch-number-out-of-range", L, **ex)
                if r == "ok" and node[4] is None and len([j for j in sn if j < k]) < k:
                    add("admission", "incomplete-case-coverage", L)
                if x.profile == "a3a-pair":
                    add("profile", "missing-operation-row", L, operation="analysis", profile=x.profile)
        if "rules" in df:
            if not df["rules"]:
                add("admission", "empty-rule-definition", {"kind": "definition", "definition": dn})
            for i, r in enumerate(df["rules"]):
                H = {"kind": "rule-head", "definition": dn, "rule": i}
                if len(r["patterns"]) != len(df["parameters"]):
                    add("admission", "rule-head-arity", H, expected=len(df["parameters"]), observed=len(r["patterns"]))
                vs = set()
                for pi, p in enumerate(r["patterns"], 1):
                    depth = 0
                    while True:
                        L = dict(H, parameter_position=pi, payload_depth=depth)
                        if p[0] == "var":
                            if p[1] in vs:
                                add("admission", "duplicate-pattern-variable", L, variable=p[1])
                            vs.add(p[1])
                            break
                        rr, k = x.resolve(p[1])
                        if rr == "none":
                            add("admission", "undeclared-pattern-choice", L, choice=p[1])
                        elif rr == "ok" and p[2] >= k:
                            add("admission", "pattern-alternative-out-of-range", L, choice=p[1], alternative=p[2], count=k)
                        if not p[3]:
                            break
                        p, depth = p[3][0], depth + 1
            if x.profile == "a3a-pair":
                add("profile", "missing-operation-row", {"kind": "definition", "definition": dn}, operation="rule-selection", profile=x.profile)
    return out


# ---------- the B14 screen
def screen(x):
    """the first offending operand site, or None"""
    reached, todo = {x.prog["entry"]}, [x.prog["entry"]]
    while todo:
        dn = todo.pop()
        df = x.defs[dn]
        st = df["sites"]
        if "root" in df:
            starts = [df["root"]]
        else:
            starts = []
            for r in df["rules"]:
                starts.append(r["body"])
                if all(p[0] == "var" for p in r["patterns"]):
                    break
        stack = list(starts)
        while stack:
            o = stack.pop()
            node = st[o]
            stack.extend(children(node))
            if node[0] == "call" and node[1] not in reached:
                reached.add(node[1])
                todo.append(node[1])
            if node[0] in ("prim", "get", "length"):
                for q in children(node):
                    while st[q][0] == "let":
                        q = st[q][2]
                    if st[q][0] == "case_of":
                        return (dn, o, q)
    return None


def canon(o):
    """REF 74 as the page describes it: keys by UTF-8 bytes, compact, only quote and backslash escaped"""
    if o is None:
        return "null"
    if o is True:
        return "true"
    if o is False:
        return "false"
    if type(o) is int:
        return str(o)
    if isstr(o):
        return '"' + o.replace("\\", "\\\\").replace('"', '\\"') + '"'
    if isinstance(o, dict):
        return "{" + ",".join(canon(k) + ":" + canon(o[k]) for k in sorted(o, key=lambda s: s.encode())) + "}"
    return "[" + ",".join(map(canon, o)) + "]"
