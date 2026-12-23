"""The decision of the pages about one E3 start, written from EDITION.md 11-15, 75-112, 120 and PROGRAM-INPUT.md 14-75, 114-137.
decide(doc, observer) -> ("document", why) | ("pre-entry", report) | ("several", n) | ("B14", site) | ("admitted", None).
read(bytes) -> ("ok", value) | ("bad", offset): the reader rule of PROGRAM-INPUT.md 18 and 68. Written without the evaluator's text in view as a model;
its order of checks inside "document" is free, because no page fixes one."""
import sys
sys.setrecursionlimit(10000)
class Doc(Exception): pass
def need(x, why):
    if not x: raise Doc(why)
nat = lambda x: type(x) is int and x >= 0
st = lambda x: isinstance(x, str)
BUILT = {"option": 2, "order": 3, "truth": 2}
def members(o, names, opt=()):
    need(isinstance(o, dict), "object"); need(set(o) <= set(names) | set(opt), "unlisted member"); need(set(names) <= set(o), "absent member")
def strings(x): need(isinstance(x, list) and all(map(st, x)), "list of strings"); return x
def triple(x): need(isinstance(x, list) and len(x) == 3 and st(x[0]) and st(x[1]) and nat(x[2]), "triple"); return x
def decide(d, observer):
    try: return _decide(d, observer)
    except Doc as e: return "document", str(e)
def _decide(d, observer):
    members(d, "batch start context pool admissions offered grant declarations program selection builtin_pool".split())
    need(st(d["batch"]) and st(d["start"]), "labels")
    c = d["context"]; members(c, "admission admission_map build descriptors export program schedule scope".split())
    members(c["descriptors"], ("canonical", "hash", "profile")); need(all(map(st, c["descriptors"].values())), "descriptors")
    need(all(st(v) for k, v in c.items() if k not in ("descriptors", "schedule")), "context label")
    profile = c["descriptors"]["profile"]; need(profile in ("a3a-pair", "a3b-pair"), "other profile")
    need(c["export"] == "b" and c["scope"] == "serial-root", "export or scope")
    members(d["grant"], (), ("W", "C")); need(all(map(nat, d["grant"].values())), "grant")
    triple(d["selection"]); need(isinstance(d["offered"], list) and len(d["offered"]) == 1 and st(d["offered"][0]), "offered")
    # catalogue
    pool = d["pool"]; need(isinstance(pool, dict), "pool"); content, state = {}, {}
    def classof(r):
        need(r in pool, "label"); need(state.get(r) != 1, "cycle")
        if state.get(r) == 2: return content[r]
        state[r] = 1; e = pool[r]
        if nat(e): k = ("n", e)
        else:
            need(isinstance(e, list) and e and st(e[0]), "entry")
            if e[0] == "natural":
                need(len(e) == 3 and nat(e[1]) and st(e[2]) and len(e[2]) == e[1] > 0 and set(e[2]) <= {"0", "1"} and (e[2] == "0" or e[2][-1] == "1"), "binary"); k = ("n", int(e[2][::-1], 2))
            elif e[0] == "tuple": need(len(e) == 2, "entry"); k = ("t", tuple(classof(x) for x in strings(e[1])))
            elif e[0] == "case": need(len(e) == 5 and st(e[1]) and nat(e[2]) and nat(e[3]) and st(e[4]), "entry"); k = ("c", e[1], e[2], e[3], classof(e[4]))
            else: raise Doc("entry")
        ids.setdefault(k, r); need(ids[k] == r, "content twice"); state[r] = 2; content[r] = k; return k
    ids = {}
    for r in pool: classof(r)
    need(isinstance(d["admissions"], dict) and all(st(v) and v in pool for v in d["admissions"].values()), "admissions")
    need(all(r in pool for r in strings(d["builtin_pool"])), "reserved label")
    # declarations
    decl = d["declarations"]
    if isinstance(decl, dict): decl = [list(p) for p in decl.items()]
    need(isinstance(decl, list) and all(isinstance(p, list) and len(p) == 2 and st(p[0]) and nat(p[1]) for p in decl), "declarations")
    need(not any(m in n for n, _ in decl for m in ".(),⟨⟩"), "mark")
    names = [n for n, _ in decl]; count = lambda n: BUILT.get(n) if n in BUILT and n not in names else dict(decl)[n] if names.count(n) == 1 and n not in BUILT else None
    known = lambda n: n in BUILT or n in names
    # program
    P = d["program"]; members(P, ("entry", "definitions")); defs = P["definitions"]; need(isinstance(defs, dict) and st(P["entry"]), "program")
    good = lambda n: n != "" and "." not in n
    need(P["entry"] in defs, "entry"); trees, G = {}, []
    located = lambda cat, cause, locus, **x: G.append(dict({"category": cat, "cause": cause, "locus": locus}, **x))
    adm = lambda cause, locus, **x: located("admission", cause, locus, **x)
    for f, D in defs.items():
        need(good(f), "definition name"); members(D, ("parameters", "sites"), ("root", "rules")); need(("root" in D) != ("rules" in D), "shape")
        ps = strings(D["parameters"]); need(all(good(p) and p != "entry" for p in ps) and len(set(ps)) == len(ps), "parameters")
        S = D["sites"]; need(isinstance(S, dict) and all(good(s) and s != "entry" for s in S) and not set(ps) & set(S), "site names")
        for s, n in S.items(): form(n)
    e = defs[P["entry"]]; need("root" in e and len(e["parameters"]) == 1, "unary entry")
    def pattern(p, vs):
        need(isinstance(p, list) and p, "pattern")
        if p[0] == "var": need(len(p) == 2 and st(p[1]) and good(p[1]), "variable"); vs.append(p[1])
        else:
            need(p[0] == "con" and len(p) == 4 and st(p[1]) and nat(p[2]) and isinstance(p[3], list) and len(p[3]) <= 1, "constructor"); [pattern(q, vs) for q in p[3]]
    ruled_vars = {}
    for f, D in defs.items():
        S, used = D["sites"], set()
        def walk(s, scope):
            need(s in S, "site"); need(s not in used, "two parents"); used.add(s); n = S[s]; op = n[0]
            if op == "local": need(sum(w == n[1] for w, _ in scope) == 1, "binder")
            elif op == "literal": need(n[1] in pool, "literal")
            elif op == "call": need(n[1] in defs and 0 < len(n[2]) == len(defs[n[1]]["parameters"]), "call"); [walk(a, scope) for a in n[2]]
            elif op == "let": walk(n[1], scope); walk(n[2], scope | {(f"{f}.{s}", "let")})
            elif op == "tuple": [walk(a, scope) for a in n[1]]
            elif op == "case": walk(n[3], scope)
            elif op == "case_of":
                walk(n[1], scope); [walk(b, scope | {(f"{f}.{s}.b{i}", ("arm", s))}) for i, (_, b) in enumerate(n[3])]
                if n[4] is not None: walk(n[4], scope)
            elif op == "prim": [walk(a, scope) for a in (n[2] if n[2][0] != n[2][1] else n[2][:1])]
            else: [walk(a, scope) for a in n[1:]]
        if "root" in D: need(st(D["root"]), "root"); walk(D["root"], frozenset((f"{f}.{p}", "p") for p in D["parameters"]))
        else:
            need(isinstance(D["rules"], list), "rules"); ruled_vars[f] = []
            for i, r in enumerate(D["rules"]):
                members(r, ("patterns", "body")); need(isinstance(r["patterns"], list) and st(r["body"]), "rule"); vs = []
                for p in r["patterns"]: pattern(p, vs)
                ruled_vars[f].append(vs); walk(r["body"], frozenset((f"{f}.r{i}.{v}", "v") for v in vs))
        need(used == set(S), "disconnected")
    def target(t):
        f, o, _ = t
        if f not in defs: return "unknown"
        if o == "entry": return "priced" if f == P["entry"] else "structural"
        n = defs[f]["sites"].get(o); return "unknown" if n is None else "structural" if n[0] in ("let", "case_of") else "priced"
    s = c["schedule"]
    if s != "no-external-interruption":
        need(isinstance(s, dict), "schedule"); members(s, ("selection", "after", "cause")); triple(s["selection"])
        need(s["after"] in ("before-quote", "hold", "commit") and st(s["cause"]) and s["selection"][2] > 0 and target(s["selection"]) == "priced", "schedule")
    # grounds
    if set(d["grant"]) != {"W", "C"}: located("configuration", "missing-required-grant", {"kind": "export", "export": "b"})
    if observer == "linked-exact":
        L = {"kind": "selection", "selection": d["selection"]}; k = target(d["selection"])
        if d["selection"][2] == 0: located("configuration", "visit-zero", L)
        if k == "unknown": located("configuration", "unknown-occurrence", L)
        if k == "structural": adm("structural-selection", L)
    h = d["offered"][0]
    if h not in d["admissions"]: adm("unadmitted-handle", {"kind": "handle", "admission_map": c["admission_map"], "offered": d["offered"]})
    for i, n in enumerate(names):
        if n in BUILT: adm("built-in-choice-redeclared", {"kind": "declaration", "declaration_position": i}, choice=n)
        if n in names[:i]: adm("duplicate-choice-declaration", {"kind": "declaration", "declaration_position": i}, choice=n)
    steps = [0]
    def root(r, locus, path=()):
        steps[0] += 1; need(steps[0] <= 100000, "walk"); path += (r,); e = pool[r]
        if isinstance(e, int) or e[0] == "natural": return
        if e[0] == "tuple": [root(x, locus, path) for x in e[1]]; return
        x = dict(alternative=e[3], catalogue_reference=r, choice=e[1], count=e[2], path=list(path))
        if not known(e[1]) or (count(e[1]) is not None and count(e[1]) != e[2]): adm("choice-descriptor-outside-program", locus, **x)
        if e[3] >= e[2]: adm("root-case-number-out-of-range", locus, **x)
        root(e[4], locus, path)
    if h in d["admissions"]: r = d["admissions"][h]; root(r, {"kind": "input", "handle": h, "reference": r})
    for f, D in defs.items():
        for s_, n in D["sites"].items():
            if n[0] == "literal": root(n[1], {"kind": "literal", "definition": f, "occurrence": s_, "reference": n[1], "site": f + "." + s_})
    # the reserved walk: fresh labels and grounds along paths, each with its own bound of 100,000
    fresh, ways = set(), {}
    def below(r):
        if r in ways: return ways[r]
        fresh.add(r); need(len(fresh) <= 100000, "walk"); e = pool[r]; n = 0; kids = []
        if isinstance(e, list) and e[0] == "tuple": kids = e[1]
        if isinstance(e, list) and e[0] == "case":
            kids = [e[4]]; n = (not known(e[1]) or (count(e[1]) is not None and count(e[1]) != e[2])) + (e[3] >= e[2])
        n += sum(below(x) for x in kids); ways[r] = n; return n
    total = sum(below(r) for r in d["builtin_pool"]); need(total <= 100000, "walk")
    many = total if total > 1 else 0  # more than one: only the number counts
    if total == 1:
        steps[0] = 0
        for r in d["builtin_pool"]:
            if ways[r]: root(r, {"kind": "builtin", "reference": r})
    for f, D in defs.items():
        for o, n in D["sites"].items():
            if n[0] == "case":
                L = {"kind": "constructor", "definition": f, "occurrence": o}
                if not known(n[1]): adm("undeclared-choice", L, choice=n[1], alternative=n[2])
                elif count(n[1]) is not None and n[2] >= count(n[1]): adm("case-number-out-of-range", L, choice=n[1], alternative=n[2], count=count(n[1]))
            if n[0] == "case_of":
                L = {"kind": "occurrence", "definition": f, "occurrence": o}; k = count(n[2]); js = [j for j, _ in n[3]]
                if not known(n[2]): adm("undeclared-analysis-choice", L, choice=n[2])
                for i, j in enumerate(js):
                    x = dict(choice=n[2], position=i, alternative=j, **({} if k is None else {"count": k}))
                    if j in js[:i]: adm("duplicate-branch-number", L, **x)
                    if k is not None and j >= k: adm("branch-number-out-of-range", L, **x)
                if k is not None and n[4] is None and len({j for j in js if j < k}) < k: adm("incomplete-case-coverage", L)
                if profile == "a3a-pair": located("profile", "missing-operation-row", L, operation="analysis", profile=profile)
        if "rules" in D:
            L = {"kind": "definition", "definition": f}
            if profile == "a3a-pair": located("profile", "missing-operation-row", L, operation="rule-selection", profile=profile)
            if not D["rules"]: adm("empty-rule-definition", L)
            for i, r in enumerate(D["rules"]):
                H = {"kind": "rule-head", "definition": f, "rule": i}
                if len(r["patterns"]) != len(D["parameters"]): adm("rule-head-arity", H, expected=len(D["parameters"]), observed=len(r["patterns"]))
                seen = set()
                for j, p in enumerate(r["patterns"], 1):
                    depth = 0
                    while True:
                        A = dict(H, parameter_position=j, payload_depth=depth)
                        if p[0] == "var":
                            if p[1] in seen: adm("duplicate-pattern-variable", A, variable=p[1])
                            seen.add(p[1]); break
                        if not known(p[1]): adm("undeclared-pattern-choice", A, choice=p[1])
                        elif count(p[1]) is not None and p[2] >= count(p[1]): adm("pattern-alternative-out-of-range", A, choice=p[1], alternative=p[2], count=count(p[1]))
                        if not p[3]: break
                        p = p[3][0]; depth += 1
    if len(G) + many > 1: return "several", len(G) + many
    if G: g = G[0]; return "pre-entry", dict(g, detail=g["cause"], phase="pre-entry", subject={"kind": "program", "program": c["program"]})
    # B14
    reach, todo = set(), [P["entry"]]
    while todo:
        f = todo.pop()
        if f in reach: continue
        reach.add(f); D = defs[f]; S = D["sites"]; roots = [D["root"]] if "root" in D else []
        for r in D.get("rules", []):
            roots.append(r["body"])
            if all(p[0] == "var" for p in r["patterns"]): break
        def live(s):
            n = S[s]; op = n[0]; yield n
            kids = {"local": [], "literal": [], "call": n[-1], "let": n[1:], "tuple": n[-1], "case": n[3:]}.get(op) if op not in ("case_of", "prim", "length", "get") else \
                   [n[1]] + [b for _, b in n[3]] + ([n[4]] if n[4] is not None else []) if op == "case_of" else n[2] if op == "prim" else n[1:]
            for k in kids: yield from live(k)
        for r in roots:
            for n in live(r):
                if n[0] == "call": todo.append(n[1])
                for k in n[2] if n[0] == "prim" else n[1:] if n[0] in ("length", "get") else []:
                    while S[k][0] == "let": k = S[k][2]
                    if S[k][0] == "case_of": return "B14", f + "." + k
    return "admitted", None
def form(n):
    need(isinstance(n, list) and n and st(n[0]), "site"); op = n[0]
    ok = {"local": lambda: len(n) == 2 and st(n[1]), "literal": lambda: len(n) == 2 and st(n[1]), "length": lambda: len(n) == 2 and st(n[1]),
          "let": lambda: len(n) == 3 and st(n[1]) and st(n[2]), "get": lambda: len(n) == 3 and st(n[1]) and st(n[2]),
          "call": lambda: len(n) == 3 and st(n[1]) and strings(n[2]) is n[2], "tuple": lambda: len(n) == 2 and strings(n[1]) is n[1],
          "case": lambda: len(n) == 4 and st(n[1]) and nat(n[2]) and st(n[3]),
          "prim": lambda: len(n) == 3 and n[1] in ("add", "sub", "compare") and len(strings(n[2])) == 2,
          "case_of": lambda: len(n) == 5 and st(n[1]) and st(n[2]) and isinstance(n[3], list) and all(isinstance(a, list) and len(a) == 2 and nat(a[0]) and st(a[1]) for a in n[3]) and (n[4] is None or st(n[4]))}
    need(op in ok and ok[op](), "site form")
# ---- reader: a state machine on bytes; the offset is the first byte no continuation can save, or the end
class Bad(Exception): pass
def read(b):
    pos = 0; n = len(b)
    def bad(): raise Bad(pos)
    def ws():
        nonlocal pos
        while pos < n and b[pos] in b" \t\r\n": pos += 1
    def lit(x):
        nonlocal pos
        for y in x:
            if pos == n or b[pos] != y: bad()
            pos += 1
    def string():
        nonlocal pos
        lit(b'"'); a = pos
        while True:
            if pos == n: bad()
            y = b[pos]
            if y == 0x22: pos += 1; return b[a:pos-1].decode()
            if y == 0x5C or y < 0x20: bad()
            if y < 0x80: pos += 1; continue
            # the longest prefix that can still become one scalar
            size = 2 if 0xC2 <= y <= 0xDF else 3 if 0xE0 <= y <= 0xEF else 4 if 0xF0 <= y <= 0xF4 else 0
            if not size: bad()
            got = pos; pos += 1
            for i in range(1, size):
                lo, hi = 0x80, 0xBF
                if i == 1: lo, hi = {0xE0: (0xA0, 0xBF), 0xED: (0x80, 0x9F), 0xF0: (0x90, 0xBF), 0xF4: (0x80, 0x8F)}.get(y, (lo, hi))
                if pos == n or not lo <= b[pos] <= hi: bad()
                pos += 1
    def value(open_):
        nonlocal pos
        ws()
        if pos == n: bad()
        y = b[pos]
        if y == 0x22: return string()
        if y == 0x6E: lit(b"null"); return None
        if 0x30 <= y <= 0x39:
            a = pos; pos += 1
            while pos < n and 0x30 <= b[pos] <= 0x39:
                if b[a] == 0x30: bad()
                pos += 1
            return int(b[a:pos])
        if y not in b"[{" or open_ == 64: bad()
        pos += 1; ws(); out = {} if y == 0x7B else []; end = 0x7D if y == 0x7B else 0x5D
        if pos < n and b[pos] == end: pos += 1; return out
        while True:
            if y == 0x7B:
                ws(); k = string()
                if k in out: pos -= 1; bad()
                ws(); lit(b":"); out[k] = value(open_ + 1)
            else: out.append(value(open_ + 1))
            ws()
            if pos < n and b[pos] == 0x2C: pos += 1; continue
            lit(bytes([end])); return out
    try:
        v = value(0); ws()
        if pos != n: bad()
        return "ok", v
    except Bad as e: return "bad", e.args[0]
