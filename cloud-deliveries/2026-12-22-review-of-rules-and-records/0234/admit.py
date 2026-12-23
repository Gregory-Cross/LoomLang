"""My own reader for M2 starts of profile a3a-pair / a3b-pair. Rule 3 of DEFINITION.md names admission and defers it,
so this file is written from EDITION.md E3-a and E3-d. admit(doc, observer) -> ('start', s) | ('pre-entry', report) | ('tool', why)."""
import json
class Bad(Exception): pass
def need(c, why):
    if not c: raise Bad(why)
def nat(x): return isinstance(x, int) and not isinstance(x, bool) and x >= 0
def isname(x): return isinstance(x, str) and x != "" and "." not in x
def load(raw):
    def pairs(ps):
        d = {}
        for k, v in ps:
            need(k not in d, "repeated member " + k); d[k] = v
        return d
    def no(x): raise Bad("not a natural " + x)
    def num(x): need(x[0] != "-", "negative"); return int(x)
    try: return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_float=no, parse_constant=no, parse_int=num)
    except ValueError as e: raise Bad(str(e))
def keys(o, must, may=(), what=""):
    need(isinstance(o, dict), what + " is no object")
    need(set(must) <= set(o) <= set(must) | set(may), what + " members " + str(sorted(set(o) ^ set(must))))
MARKS = set(".(),⟨⟩")
def admit(doc, observer, trial=None):
    try: return _admit(doc, observer, trial)
    except Bad as e: return ("tool", str(e))
def _admit(doc, observer, trial=None):
    if isinstance(doc, bytes): doc = load(doc)
    keys(doc, ["batch", "start", "context", "pool", "admissions", "offered", "grant", "declarations", "program", "selection", "builtin_pool"], (), "document")
    cx = doc["context"]; keys(cx, ["admission", "admission_map", "build", "descriptors", "export", "program", "schedule", "scope"], (), "context")
    keys(cx["descriptors"], ["canonical", "hash", "profile"], (), "descriptors")
    prof = cx["descriptors"]["profile"]; need(prof in ("a3a-pair", "a3b-pair"), "profile")
    need(all(isinstance(x, str) for x in [doc["batch"], doc["start"], cx["admission"], cx["admission_map"], cx["build"], cx["program"], *cx["descriptors"].values()]), "labels")
    need(cx["export"] == "b" and cx["scope"] == "serial-root", "export/scope")
    keys(doc["grant"], [], ["W", "C"], "grant"); need(all(nat(v) for v in doc["grant"].values()), "grant natural")
    pool = {}
    need(isinstance(doc["pool"], dict), "pool")
    for l, e in doc["pool"].items():
        if nat(e): pool[l] = e
        else:
            need(isinstance(e, list) and e, "pool entry")
            if e[0] == "natural":
                need(len(e) == 3 and nat(e[1]) and e[1] > 0 and isinstance(e[2], str) and len(e[2]) == e[1] and set(e[2]) <= set("01") and (e[2][-1] == "1" or e[2] == "0"), "natural form")
                pool[l] = int(e[2][::-1], 2)
            elif e[0] == "tuple": need(len(e) == 2 and isinstance(e[1], list) and all(isinstance(x, str) for x in e[1]), "tuple form"); pool[l] = e
            else: need(e[0] == "case" and len(e) == 5 and isinstance(e[1], str) and nat(e[2]) and nat(e[3]) and isinstance(e[4], str), "case form"); pool[l] = e
    kid = lambda l: [] if isinstance(pool[l], int) else pool[l][1] if pool[l][0] == "tuple" else [pool[l][4]]
    need(all(c in pool for l in pool for c in kid(l)), "dangling pool reference")
    order, state = [], {}
    for r in pool:                                                            # acyclic, children first
        st = [(r, 0)]
        while st:
            l, i = st.pop()
            if i == 0:
                if state.get(l) == 2: continue
                need(state.get(l) != 1, "cyclic pool"); state[l] = 1
            ks = kid(l)
            if i < len(ks):
                st.append((l, i + 1))
                if state.get(ks[i]) != 2: need(state.get(ks[i]) != 1, "cyclic pool"); st.append((ks[i], 0))
            else: state[l] = 2; order.append(l)
    ids, byc = {}, {}
    for l in order:
        e = pool[l]; c = ("n", e) if isinstance(e, int) else ("t",) + tuple(ids[x] for x in e[1]) if e[0] == "tuple" else ("c", e[1], e[2], e[3], ids[e[4]])
        need(c not in byc, "two labels hold one value"); byc[c] = ids[l] = len(byc)
    need(isinstance(doc["admissions"], dict) and all(isinstance(v, str) and v in pool for v in doc["admissions"].values()), "admissions")
    need(isinstance(doc["offered"], list) and len(doc["offered"]) == 1 and isinstance(doc["offered"][0], str), "offered")
    need(isinstance(doc["builtin_pool"], list) and all(isinstance(x, str) and x in pool for x in doc["builtin_pool"]), "builtin_pool")
    dl = doc["declarations"]; dl = list(map(list, dl.items())) if isinstance(dl, dict) else dl
    need(isinstance(dl, list) and all(isinstance(x, list) and len(x) == 2 and isinstance(x[0], str) and nat(x[1]) and not set(x[0]) & MARKS for x in dl), "declarations")
    pg = doc["program"]; keys(pg, ["entry", "definitions"], (), "program"); defs = pg["definitions"]
    need(isinstance(defs, dict) and all(isname(k) for k in defs) and pg["entry"] in defs, "definitions")
    out, sites_of, grounds, literals = {}, {}, [], []
    G = lambda cat, cause, locus, **ex: grounds.append(dict(category=cat, cause=cause, locus=locus, **ex))
    # choices
    B = {"option": 2, "order": 3, "truth": 2}; seen, cnt = {}, {}
    for n, c in dl: seen[n] = seen.get(n, 0) + 1
    CH = dict(B)
    for n, c in dl: CH[n] = c if seen[n] == 1 and n not in B else None        # None: no unique resolution
    first = set()
    for i, (n, c) in enumerate(dl):
        L = {"kind": "declaration", "declaration_position": i}
        if n in B: G("admission", "built-in-choice-redeclared", L, choice=n)
        if n in first: G("admission", "duplicate-choice-declaration", L, choice=n)
        first.add(n)
    for d, D in defs.items():
        keys(D, ["parameters", "sites"], ["root", "rules"], "definition"); need(("root" in D) != ("rules" in D), "root or rules")
        P, S = D["parameters"], D["sites"]; need(isinstance(P, list) and P and all(isname(x) and x != "entry" for x in P) and len(set(P)) == len(P), "parameters")
        need(isinstance(S, dict) and all(isname(x) and x != "entry" for x in S), "sites"); need(not set(P) & set(S), "parameter has the name of a site")
    for d, D in defs.items():
        P, S = D["parameters"], D["sites"]; visited = set(); ns = {}
        def walk(site, scope):
            st = [(site, scope)]
            while st:
                site, sc = st.pop(); need(isinstance(site, str) and site in S, "unknown site"); need(site not in visited, "site reached twice"); visited.add(site)
                n = S[site]; need(isinstance(n, list) and n and isinstance(n[0], str), "node"); op = n[0]; O = {"kind": "occurrence", "definition": d, "occurrence": site}
                sch = lambda l: sc + [l]
                if op == "local":
                    need(len(n) == 2 and isinstance(n[1], str), "local"); m = {b for w, b in sc if w == n[1]}
                    need(len(m) == 1, "local resolves to %d binders" % len(m)); ns[site] = ["local", m.pop()]
                elif op == "literal": need(len(n) == 2 and n[1] in pool, "literal"); ns[site] = n; literals.append((n[1], d, site))
                elif op == "let": need(len(n) == 3, "let"); ns[site] = n; st += [(n[2], sc + [(d + "." + site, ("l", d, site))]), (n[1], sc)]
                elif op == "call":
                    need(len(n) == 3 and n[1] in defs and isinstance(n[2], list) and len(n[2]) == len(defs[n[1]]["parameters"]), "call"); ns[site] = n; st += [(x, sc) for x in n[2]]
                elif op == "tuple": need(len(n) == 2 and isinstance(n[1], list), "tuple"); ns[site] = n; st += [(x, sc) for x in n[1]]
                elif op == "case":
                    need(len(n) == 4 and isinstance(n[1], str) and nat(n[2]), "case"); ns[site] = n; st.append((n[3], sc)); L = dict(O, kind="constructor")
                    if n[1] not in CH: G("admission", "undeclared-choice", L, choice=n[1], alternative=n[2])
                    elif CH[n[1]] is not None and n[2] >= CH[n[1]]: G("admission", "case-number-out-of-range", L, choice=n[1], alternative=n[2], count=CH[n[1]])
                elif op == "case_of":
                    need(len(n) == 5 and isinstance(n[2], str) and isinstance(n[3], list) and all(isinstance(b, list) and len(b) == 2 and nat(b[0]) for b in n[3]), "case_of"); ns[site] = n
                    st.append((n[1], sc)); st += [(b[1], sc + [("%s.%s.b%d" % (d, site, i), ("b", d, site, i))]) for i, b in enumerate(n[3])]
                    if n[4] is not None: st.append((n[4], sc))
                    c = CH.get(n[2], -1); had = set()
                    if c == -1: G("admission", "undeclared-analysis-choice", O, choice=n[2])
                    for i, (j, _) in enumerate(n[3]):
                        ex = dict(choice=n[2], position=i, alternative=j, **({"count": c} if c not in (-1, None) else {}))
                        if j in had: G("admission", "duplicate-branch-number", O, **ex)
                        had.add(j)
                        if c not in (-1, None) and j >= c: G("admission", "branch-number-out-of-range", O, **ex)
                    if c not in (-1, None) and n[4] is None and len({j for j in had if j < c}) < c: G("admission", "incomplete-case-coverage", O)
                    if prof == "a3a-pair": G("profile", "missing-operation-row", O, operation="analysis", profile=prof)
                elif op == "prim":
                    need(len(n) == 3 and n[1] in ("add", "sub", "compare") and isinstance(n[2], list) and len(n[2]) == 2, "prim"); ns[site] = n
                    st += [(x, sc) for x in dict.fromkeys(map(str, n[2]))]
                elif op == "length": need(len(n) == 2, "length"); ns[site] = n; st.append((n[1], sc))
                elif op == "get": need(len(n) == 3, "get"); ns[site] = n; st += [(n[1], sc), (n[2], sc)]
                else: need(False, "node " + op)
        O = {"parameters": P} ; nd = dict(params=P, sites=ns)
        if "root" in D:
            walk(D["root"], [(d + "." + x, ("p", d, x)) for x in P]); nd["root"] = D["root"]
        else:
            need(d != pg["entry"], "ruled entry"); need(isinstance(D["rules"], list), "rules")
            if not D["rules"]: G("admission", "empty-rule-definition", {"kind": "definition", "definition": d})
            if prof == "a3a-pair": G("profile", "missing-operation-row", {"kind": "definition", "definition": d}, operation="rule-selection", profile=prof)
            nd["rules"] = []
            for i, r in enumerate(D["rules"]):
                keys(r, ["patterns", "body"], (), "rule"); need(isinstance(r["patterns"], list), "patterns"); vs = []
                R = {"kind": "rule-head", "definition": d, "rule": i}
                if len(r["patterns"]) != len(P): G("admission", "rule-head-arity", R, expected=len(P), observed=len(r["patterns"]))
                for pp, pt in enumerate(r["patterns"], 1):
                    dep = 0
                    while True:
                        need(isinstance(pt, list) and pt, "pattern"); L = dict(R, parameter_position=pp, payload_depth=dep)
                        if pt[0] == "var":
                            need(len(pt) == 2 and isname(pt[1]), "variable")
                            if pt[1] in vs: G("admission", "duplicate-pattern-variable", L, variable=pt[1])
                            vs.append(pt[1]); break
                        need(pt[0] == "con" and len(pt) == 4 and isinstance(pt[1], str) and nat(pt[2]) and isinstance(pt[3], list) and len(pt[3]) <= 1, "constructor pattern")
                        if pt[1] not in CH: G("admission", "undeclared-pattern-choice", L, choice=pt[1])
                        elif CH[pt[1]] is not None and pt[2] >= CH[pt[1]]: G("admission", "pattern-alternative-out-of-range", L, choice=pt[1], alternative=pt[2], count=CH[pt[1]])
                        if not pt[3]: break
                        pt = pt[3][0]; dep += 1
                walk(r["body"], [("%s.r%d.%s" % (d, i, x), ("r", d, i, x)) for x in vs]); nd["rules"].append((r["patterns"], r["body"]))
        need(visited == set(S), "disconnected site"); out[d] = nd
    sel = doc["selection"]; need(isinstance(sel, list) and len(sel) == 3 and isinstance(sel[0], str) and isinstance(sel[1], str) and nat(sel[2]), "selection")
    entry = pg["entry"]; need(len(defs[entry]["parameters"]) == 1, "entry unary")
    PRICED = {"local", "literal", "call", "tuple", "case", "prim", "length", "get"}
    def status(d, o):
        if d not in defs: return "unknown"
        if o == "entry": return "priced" if d == entry else "structural"
        return "unknown" if o not in defs[d]["sites"] else "priced" if defs[d]["sites"][o][0] in PRICED else "structural"
    sc = cx["schedule"]
    if sc != "no-external-interruption":
        keys(sc, ["selection", "after", "cause"], (), "schedule"); t = sc["selection"]
        need(isinstance(t, list) and len(t) == 3 and all(isinstance(x, str) for x in t[:2]) and nat(t[2]) and t[2] > 0 and sc["after"] in ("before-quote", "hold", "commit") and isinstance(sc["cause"], str), "schedule")
        need(status(*t[:2]) == "priced", "schedule target")
    else: sc = None
    if set(doc["grant"]) != {"W", "C"}: G("configuration", "missing-required-grant", {"kind": "export", "export": "b"})
    SL = {"kind": "selection", "selection": sel}
    if observer == "linked-exact":
        if sel[2] == 0: G("configuration", "visit-zero", SL)
        s0 = status(sel[0], sel[1])
        if s0 == "unknown": G("configuration", "unknown-occurrence", SL)
        if s0 == "structural": G("admission", "structural-selection", SL)
    h = doc["offered"][0]; inp = doc["admissions"].get(h)
    if inp is None: G("admission", "unadmitted-handle", {"kind": "handle", "admission_map": cx["admission_map"], "offered": doc["offered"]})
    # catalogue paths
    clean = {}
    def faults(l):
        e = pool[l]; r = []
        if not isinstance(e, int) and e[0] == "case":
            if e[1] not in CH or (CH[e[1]] is not None and CH[e[1]] != e[2]): r.append("choice-descriptor-outside-program")
            if e[3] >= e[2]: r.append("root-case-number-out-of-range")
        return r
    for l in order: clean[l] = not faults(l) and all(clean[c] for c in kid(l))
    roots = ([(inp, {"kind": "input", "handle": h, "reference": inp})] if inp is not None else []) + \
            [(l, {"kind": "literal", "definition": d, "occurrence": o, "reference": l, "site": d + "." + o}) for l, d, o in literals] + [(l, {"kind": "builtin", "reference": l}) for l in doc["builtin_pool"]]
    n = 0
    for r, L in roots:
        st = [[r]]
        while st:
            p = st.pop(); l = p[-1]; n += 1; need(n <= 100000, "walk bound")
            for c in faults(l): G("admission", c, L, alternative=pool[l][3], catalogue_reference=l, choice=pool[l][1], count=pool[l][2], path=p)
            st += [p + [c] for c in reversed(kid(l)) if not clean[c]]
    if len(grounds) > 1: raise Bad("%d grounds" % len(grounds))
    if grounds:
        g = grounds[0]; return ("pre-entry", dict(g, detail=g["cause"], phase="pre-entry", subject={"kind": "program", "program": cx["program"]}))
    # B14 screen, E3:112
    def live(d):
        D = out[d]
        if "root" in D: return [D["root"]]
        r = []
        for ps, b in D["rules"]:
            r.append(b)
            if all(p[0] == "var" for p in ps): break
        return r
    done, todo = set(), [entry]
    while todo:
        d = todo.pop()
        if d in done: continue
        done.add(d); S = out[d]["sites"]; st = live(d)
        while st:
            x = S[st.pop()]; op = x[0]; ch = {"call": lambda: x[2], "tuple": lambda: x[1], "case": lambda: [x[3]], "let": lambda: x[1:], "prim": lambda: x[2], "length": lambda: x[1:], "get": lambda: x[1:], "case_of": lambda: [x[1]] + [b[1] for b in x[3]] + ([x[4]] if x[4] is not None else [])}.get(op, list)()
            if op == "call": todo.append(x[1])
            if op in ("prim", "length", "get"):
                for c in ch:
                    while S[c][0] == "let": c = S[c][2]
                    need(S[c][0] != "case_of", "B14: primitive operand ends in an analysis")
            st += list(dict.fromkeys(ch))
    p2 = {l: e if isinstance(e, int) else e if e[0] == "tuple" else ["case", e[1], e[3], e[4]] for l, e in pool.items()}
    return ("start", dict(pool=p2, defs=out, entry=entry, input=inp, literals=[l for l, _, _ in literals], builtin=doc["builtin_pool"], grant=(doc["grant"]["W"], doc["grant"]["C"]), selection=sel, schedule=sc))
