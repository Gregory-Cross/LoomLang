"""Before entry: the document errors, grounds and screen of E4-a, E3-a, E3-d and E4-d, for ev4.py.
check(text, observer) -> None (admitted), "refused" (exit 2, no line) or the one line of a report."""
import json
import re

OPS = {"add", "sub", "compare", "mul", "divmod", "shl", "shr", "and", "or", "xor"}
BUILT_IN = {"option": 2, "order": 3, "truth": 2}


class Bad(Exception):
    pass


def need(ok, why):
    if not ok:
        raise Bad(why)


def natural(v):
    return type(v) is int


def read(text):
    body = re.sub(r'"[^"]*"', '""', text)
    need("\\" not in text and len(text.encode()) <= 8_000_000, "text")
    need(not re.search(r'[^\[\]{}:,"0-9nul \t\r\n]|(?<![0-9])0[0-9]|-', body), "token")
    need(all(ord(ch) >= 32 for s in re.findall(r'"([^"]*)"', text) for ch in s), "byte below 0x20")
    depth = deepest = 0
    for ch in body:
        depth += (ch in "[{") - (ch in "]}")
        deepest = max(deepest, depth)
    need(deepest <= 64, "nesting")

    def pairs(items):
        need(len({k for k, _ in items}) == len(items), "member twice")
        return dict(items)
    try:
        return json.loads(text, object_pairs_hook=pairs)
    except ValueError:
        raise Bad("JSON")


def members(o, *names):
    need(isinstance(o, dict) and set(o) == set(names), "members %s" % (names,))


def texts(*vs):
    need(all(isinstance(v, str) for v in vs), "a text")


def values(pool):
    """label -> contents as nested tuples"""
    need(isinstance(pool, dict), "pool")
    out = {}

    def go(label, above):
        texts(label)
        need(label in pool and label not in above, "label")
        if label not in out:
            v = pool[label]
            if natural(v):
                r = ("n", v)
            else:
                need(isinstance(v, list) and v, "value")
                if v[0] == "natural":
                    need(len(v) == 3 and natural(v[1]) and isinstance(v[2], str), "natural")
                    need(re.fullmatch("0|[01]*1", v[2]) and len(v[2]) == v[1], "digits")
                    r = ("n", int(v[2][::-1], 2))
                elif v[0] == "tuple":
                    need(len(v) == 2 and isinstance(v[1], list), "tuple")
                    r = ("t",) + tuple(go(x, above | {label}) for x in v[1])
                else:
                    need(v[0] == "case" and len(v) == 5 and isinstance(v[1], str)
                         and natural(v[2]) and natural(v[3]), "case")
                    r = ("c", v[1], v[2], v[3], go(v[4], above | {label}))
            out[label] = r
        return out[label]
    for label in pool:
        go(label, frozenset())
    need(len(set(out.values())) == len(out), "equal contents")
    return out


def definition(name, d, doc):
    ruled = "rules" in d
    members(d, "parameters", "sites", "rules" if ruled else "root")
    ps, sites, defs = d["parameters"], d["sites"], doc["program"]["definitions"]
    need(isinstance(ps, list) and isinstance(sites, dict), "definition")
    texts(*ps)
    for n in [name, *ps, *sites]:
        need(n and "." not in n, "name")
    need(len(set(ps)) == len(ps) and not set(ps) & set(sites), "parameters")
    need("entry" not in ps and "entry" not in sites, "entry")
    seen = set()

    def site(o, scope):
        texts(o)
        need(o in sites and o not in seen, "tree")
        seen.add(o)
        x, me = sites[o], name + "." + o
        need(isinstance(x, list) and x, "site")
        k, n = x[0], len(x)
        if k == "local":
            need(n == 2 and scope.count(x[1]) == 1, "scope")
        elif k == "literal":
            need(n == 2 and isinstance(x[1], str) and x[1] in doc["pool"], "literal")
        elif k == "let":
            need(n == 3, "let")
            site(x[1], scope)
            site(x[2], scope + [me])
        elif k == "call":
            need(n == 3 and isinstance(x[1], str) and x[1] in defs and isinstance(x[2], list), "call")
            need(x[2] and len(x[2]) == len(defs[x[1]]["parameters"]), "arity")
            for c in x[2]:
                site(c, scope)
        elif k == "tuple":
            need(n == 2 and isinstance(x[1], list), "tuple")
            for c in x[1]:
                site(c, scope)
        elif k == "case":
            need(n == 4 and isinstance(x[1], str) and natural(x[2]), "case")
            site(x[3], scope)
        elif k == "case_of":
            need(n == 5 and isinstance(x[2], str) and isinstance(x[3], list), "case_of")
            site(x[1], scope)
            for i, arm in enumerate(x[3]):
                need(isinstance(arm, list) and len(arm) == 2 and natural(arm[0]), "arm")
                site(arm[1], scope + ["%s.b%d" % (me, i)])
            if x[4] is not None:
                site(x[4], scope)
        elif k == "prim":
            need(n == 3 and isinstance(x[1], str) and x[1] in OPS and isinstance(x[2], list) and len(x[2]) == 2, "prim")
            for c in x[2][:1] if x[2][0] == x[2][1] else x[2]:
                site(c, scope)
        elif k == "length":
            need(n == 2, "length")
            site(x[1], scope)
        elif k == "get":
            need(n == 3, "get")
            site(x[1], scope)
            site(x[2], scope)
        else:
            raise Bad("form")

    def names(p):
        need(isinstance(p, list) and p, "pattern")
        if p[0] == "var":
            need(len(p) == 2 and isinstance(p[1], str) and p[1] and "." not in p[1], "variable")
            return {p[1]}
        need(p[0] == "con" and len(p) == 4 and isinstance(p[1], str) and natural(p[2])
             and isinstance(p[3], list) and len(p[3]) < 2, "constructor")
        return names(p[3][0]) if p[3] else set()
    if ruled:
        need(isinstance(d["rules"], list), "rules")
        for i, r in enumerate(d["rules"]):
            members(r, "patterns", "body")
            need(isinstance(r["patterns"], list), "patterns")
            bound = set().union(*map(names, r["patterns"]))
            site(r["body"], ["%s.r%d.%s" % (name, i, v) for v in bound])
    else:
        site(d["root"], [name + "." + p for p in ps])
    need(seen == set(sites), "a site on no path")


def site_kind(doc, d, o):
    defs = doc["program"]["definitions"]
    if d not in defs:
        return "unknown"
    if o == "entry":
        return "priced" if d == doc["program"]["entry"] else "structural"
    if o not in defs[d]["sites"]:
        return "unknown"
    return "structural" if defs[d]["sites"][o][0] in ("let", "case_of") else "priced"


def target(v):
    need(isinstance(v, list) and len(v) == 3 and natural(v[2]), "selection")
    texts(*v[:2])


def document(doc):
    members(doc, "batch", "start", "context", "pool", "admissions", "offered", "builtin_pool", "grant",
            "declarations", "program", "selection")
    c, prog = doc["context"], doc["program"]
    members(c, "admission", "admission_map", "build", "descriptors", "export", "program", "schedule", "scope")
    members(c["descriptors"], "canonical", "hash", "profile")
    members(prog, "entry", "definitions")
    texts(doc["batch"], doc["start"], c["admission"], c["admission_map"], c["build"], c["program"], prog["entry"])
    need(c["export"] == "b" and c["scope"] == "serial-root", "context")
    need(c["descriptors"] == {"canonical": "K0", "hash": "H0", "profile": "a4-pair"}, "descriptors")
    vals = values(doc["pool"])
    need(isinstance(doc["admissions"], dict) and isinstance(doc["offered"], list) and len(doc["offered"]) == 1
         and isinstance(doc["builtin_pool"], list), "admissions")
    texts(*doc["offered"], *doc["builtin_pool"], *doc["admissions"].values())
    need(all(x in vals for x in [*doc["builtin_pool"], *doc["admissions"].values()]), "label")
    need(isinstance(doc["grant"], dict) and set(doc["grant"]) <= {"W", "C"}
         and all(map(natural, doc["grant"].values())), "grant")
    ds = doc["declarations"]
    ds = [list(i) for i in ds.items()] if isinstance(ds, dict) else ds
    need(isinstance(ds, list), "declarations")
    for x in ds:
        need(isinstance(x, list) and len(x) == 2 and isinstance(x[0], str) and natural(x[1])
             and not set(x[0]) & set(".(),⟨⟩"), "declaration")
    defs = prog["definitions"]
    need(isinstance(defs, dict) and prog["entry"] in defs, "entry")
    for d in defs.values():
        need(isinstance(d, dict) and isinstance(d.get("parameters"), list), "definition")
    for n, d in defs.items():
        definition(n, d, doc)
    e = defs[prog["entry"]]
    need("root" in e and len(e["parameters"]) == 1, "entry")
    target(doc["selection"])
    s = c["schedule"]
    if s != "no-external-interruption":
        members(s, "selection", "after", "cause")
        texts(s["cause"])
        target(s["selection"])
        need(s["after"] in ("before-quote", "hold", "commit") and s["selection"][2]
             and site_kind(doc, *s["selection"][:2]) == "priced", "schedule")
    return vals, ds


def grounds(doc, vals, ds, observer):
    out, sel, ctx = [], doc["selection"], doc["context"]

    def add(cause, kind, extras=None, category="admission", **locus):
        out.append({"category": category, "cause": cause, "detail": cause, "phase": "pre-entry",
                    "locus": dict(locus, kind=kind), **(extras or {}),
                    "subject": {"kind": "program", "program": ctx["program"]}})
    if set(doc["grant"]) != {"W", "C"}:
        add("missing-required-grant", "export", category="configuration", export=ctx["export"])
    if doc["offered"][0] not in doc["admissions"]:
        add("unadmitted-handle", "handle", admission_map=ctx["admission_map"], offered=doc["offered"])
    if observer == "linked-exact":
        if sel[2] == 0:
            add("visit-zero", "selection", category="configuration", selection=sel)
        kind = site_kind(doc, *sel[:2])
        if kind == "unknown":
            add("unknown-occurrence", "selection", category="configuration", selection=sel)
        if kind == "structural":
            add("structural-selection", "selection", selection=sel)
    known, unclear, before = dict(BUILT_IN), set(), set()
    for i, (n, count) in enumerate(ds):
        if n in BUILT_IN:
            add("built-in-choice-redeclared", "declaration", {"choice": n}, declaration_position=i)
        if n in before:
            add("duplicate-choice-declaration", "declaration", {"choice": n}, declaration_position=i)
        if n in BUILT_IN or n in before:
            unclear.add(n)
        before.add(n)
        known.setdefault(n, count)
    # E3-d: a name with no unique resolution gives no missing-name or resolved-count fault

    def root(label, kind, **locus):
        def walk(at, path):
            v = doc["pool"][at]
            if natural(v) or v[0] == "natural":
                return
            if v[0] == "case":
                more = {"alternative": v[3], "catalogue_reference": at, "choice": v[1], "count": v[2], "path": path}
                if v[1] not in unclear and known.get(v[1]) != v[2]:
                    add("choice-descriptor-outside-program", kind, more, reference=label, **locus)
                if v[3] >= v[2]:
                    add("root-case-number-out-of-range", kind, more, reference=label, **locus)
            for x in v[1] if v[0] == "tuple" else [v[4]]:
                walk(x, path + [x])
        walk(label, [label])
    if doc["offered"][0] in doc["admissions"]:
        root(doc["admissions"][doc["offered"][0]], "input", handle=doc["offered"][0])
    for x in doc["builtin_pool"]:
        root(x, "builtin")

    def tag(n, j, missing, beyond, kind, extras, **locus):
        extras = dict(extras, choice=n, alternative=j)
        if n in unclear:
            return
        if n not in known:
            add(missing, kind, {k: v for k, v in extras.items() if missing == "undeclared-choice" or k == "choice"}, **locus)
        elif j >= known[n]:
            add(beyond, kind, dict(extras, count=known[n]), **locus)
    for d, f in doc["program"]["definitions"].items():
        for o, x in f["sites"].items():
            at = {"definition": d, "occurrence": o}
            if x[0] == "literal":
                root(x[1], "literal", site=d + "." + o, **at)
            if x[0] == "case":
                tag(x[1], x[2], "undeclared-choice", "case-number-out-of-range", "constructor", {}, **at)
            if x[0] == "case_of":
                n = x[2]
                resolved = known.get(n) if n not in unclear else None
                if n not in known:
                    add("undeclared-analysis-choice", "occurrence", {"choice": n}, **at)
                numbers = set()
                for i, (j, _) in enumerate(x[3]):
                    more = {"choice": n, "position": i, "alternative": j}
                    if resolved is not None:
                        more["count"] = resolved
                    if j in numbers:
                        add("duplicate-branch-number", "occurrence", more, **at)
                    numbers.add(j)
                    if resolved is not None and j >= resolved:
                        add("branch-number-out-of-range", "occurrence", more, **at)
                if resolved is not None and x[4] is None and sum(j < resolved for j in numbers) < resolved:
                    add("incomplete-case-coverage", "occurrence", **at)
        if "rules" in f and not f["rules"]:
            add("empty-rule-definition", "definition", definition=d)
        for i, r in enumerate(f.get("rules", [])):
            if len(r["patterns"]) != len(f["parameters"]):
                add("rule-head-arity", "rule-head", {"expected": len(f["parameters"]),
                                                     "observed": len(r["patterns"])}, definition=d, rule=i)
            bound = set()
            for position, p in enumerate(r["patterns"], 1):
                depth = 0
                while p:
                    at = {"definition": d, "rule": i, "parameter_position": position, "payload_depth": depth}
                    if p[0] == "var":
                        if p[1] in bound:
                            add("duplicate-pattern-variable", "rule-head", {"variable": p[1]}, **at)
                        bound.add(p[1])
                        break
                    tag(p[1], p[2], "undeclared-pattern-choice", "pattern-alternative-out-of-range",
                        "rule-head", {}, **at)
                    p, depth = p[3][0] if p[3] else None, depth + 1
    return out


def screen(doc):
    """E4-d: is an analysis, or a let that ends in one, an operand at a live site?"""
    defs = doc["program"]["definitions"]
    reached, todo = set(), [doc["program"]["entry"]]
    while todo:
        d = todo.pop()
        if d in reached:
            continue
        reached.add(d)
        f = defs[d]
        sites, stack = f["sites"], [f["root"]] if "root" in f else []
        for r in f.get("rules", []):
            stack.append(r["body"])
            if all(p[0] == "var" for p in r["patterns"]):
                break
        while stack:
            x = sites[stack.pop()]
            k = x[0]
            operands = {"prim": lambda: x[2], "length": lambda: x[1:], "get": lambda: x[1:]}.get(k, list)()
            for o in operands:
                while sites[o][0] == "let":
                    o = sites[o][2]
                if sites[o][0] == "case_of":
                    return True
            stack += operands
            if k == "call":
                todo.append(x[1])
                stack += x[2]
            elif k == "let":
                stack += x[1:]
            elif k == "tuple":
                stack += x[1]
            elif k == "case":
                stack.append(x[3])
            elif k == "case_of":
                stack += [x[1]] + [b for _, b in x[3]] + ([x[4]] if x[4] is not None else [])
    return False


def check(text, observer):
    try:
        doc = read(text)
        vals, ds = document(doc)
    except Bad:
        return "refused"
    found = grounds(doc, vals, ds, observer)
    if len(found) > 1:
        return "refused"
    if found:
        return {"batch": doc["batch"], "start": doc["start"], "observer": observer, "kind": "pre-entry",
                "report": found[0]}
    return "refused" if screen(doc) else None
