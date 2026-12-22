"""Independent bounded E3 paper reader. No effects, evaluation, imports of Loom code, or external I/O."""
import json


BUILTIN = {"option": 2, "order": 3, "truth": 2}
PROFILES = {"a3a-pair", "a3b-pair"}
PHASES = {"before-quote", "hold", "commit"}
FORBIDDEN = {
    "fixture_key", "statement", "result_maps", "admission_mode", "rule_mode",
    "guard_mode", "reading",
}
OPERATORS = {"add", "sub", "compare"}
DEGREE = {
    "local": 2, "literal": 2, "call": 3, "let": 3, "tuple": 2, "case": 4,
    "case_of": 5, "prim": 3, "length": 2, "get": 3,
}


class Invalid(Exception):
    def __init__(self, code, at=()):
        self.code, self.at = code, at


class OutsidePaperDomain(Exception):
    pass


def need(ok, code, at=()):
    if not ok:
        raise Invalid(code, at)


def nat(x):
    return type(x) is int and x >= 0


def arr(x, n=None):
    return type(x) is list and (n is None or len(x) == n)


def obj(x):
    return type(x) is dict


def string(x):
    return type(x) is str


def name(x):
    return string(x) and "." not in x


def strings(x):
    return arr(x) and all(map(string, x))


def selection(x):
    return arr(x, 3) and string(x[0]) and string(x[1]) and nat(x[2])


def encode(record):
    return json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"


def pointer(parts):
    return "".join("/" + str(p).replace("~", "~0").replace("/", "~1") for p in parts)


def parse(raw):
    if len(raw) > 16384:
        raise OutsidePaperDomain("paper input envelope: 16384 bytes; production cap untested")
    need(len(raw) > 1 and raw.find(b"\n") == len(raw) - 1, "frame")
    try:
        source = raw[:-1].decode("utf-8", errors="strict")
    except UnicodeDecodeError as e:
        raise Invalid("utf8") from e
    need("\\" not in source, "escaped-input")

    def names(items):
        result = {}
        for k, v in items:
            need(k not in result, "duplicate-object-member", (k,))
            result[k] = v
        return result

    def integer(s):
        need(not s.startswith("-"), "natural-token")
        if len(s) > 32:
            raise OutsidePaperDomain("paper natural envelope: 32 decimal digits")
        return int(s)

    def bad_number(_):
        raise Invalid("natural-token")

    try:
        doc = json.loads(
            source, object_pairs_hook=names, parse_int=integer,
            parse_float=bad_number, parse_constant=bad_number,
        )
    except json.JSONDecodeError as e:
        raise Invalid("json-syntax") from e
    except RecursionError as e:
        raise OutsidePaperDomain("host recursion outside paper envelope") from e

    def lexical(x, depth):
        need(type(x) is not bool, "boolean-token")
        if obj(x) or arr(x):
            if depth >= 64:
                raise OutsidePaperDomain("open-container boundary not modelled")
            for y in x.values() if obj(x) else x:
                lexical(y, depth + 1)

    lexical(doc, 0)
    return doc


def assert_properties(doc, required, at, allowed=None):
    need(obj(doc) and required <= doc.keys(), "required-fields", at)
    if allowed is not None and not doc.keys() <= allowed:
        raise OutsidePaperDomain(f"unsettled extra members at {pointer(at)}")


def parse_shape(doc, key):
    members = {"batch", "start", "context", "pool", "admissions", "offered", "grant",
               "declarations", "program", "selection", "builtin_pool"}
    assert_properties(doc, members, ())
    for k in FORBIDDEN:
        need(k not in doc, "forbidden-field", (k,))
    if not doc.keys() <= members:
        raise OutsidePaperDomain("extra top-level member not settled by allowlisted examples")
    need(string(doc["batch"]) and string(doc["start"]), "batch-start")
    bare_key = doc["batch"] + "/" + doc["start"]
    need(key is None or key == bare_key, "bare-purchase-key")
    c = doc["context"]
    context_fields = {"admission", "admission_map", "build", "descriptors", "export",
                      "program", "schedule", "scope"}
    assert_properties(c, context_fields, ("context",), context_fields)
    for k in context_fields - {"descriptors", "schedule"}:
        need(string(c[k]), "context-string", ("context", k))
    need(c["export"] == "b" and c["scope"] == "serial-root", "context-domain", ("context",))
    ds = c["descriptors"]
    df = {"canonical", "hash", "profile"}
    assert_properties(ds, df, ("context", "descriptors"), df)
    need(all(map(string, ds.values())), "descriptor-shape", ("context", "descriptors"))
    if ds["profile"] not in PROFILES:
        raise OutsidePaperDomain("profile dispatched on a non-E3 route")
    need(strings(doc["offered"]) and len(doc["offered"]) == 1, "one-offered-handle", ("offered",))
    grant = doc["grant"]
    need(obj(grant) and grant.keys() <= {"W", "C"} and all(map(nat, grant.values())),
         "grant-shape", ("grant",))
    need(selection(doc["selection"]), "selection-shape", ("selection",))
    dec = doc["declarations"]
    ds = list(dec.items()) if obj(dec) else dec
    need(arr(ds) and all(
        (type(row) is tuple or arr(row, 2)) and string(row[0]) and nat(row[1]) for row in ds
    ), "declaration-shape", ("declarations",))
    need(obj(doc["admissions"]) and all(map(string, doc["admissions"].values())),
         "admission-map-shape", ("admissions",))
    need(strings(doc["builtin_pool"]), "builtin-pool-shape", ("builtin_pool",))
    for k, p in doc["admissions"].items():
        need(obj(doc["pool"]) and p in doc["pool"], "dangling-admission", ("admissions", k))
    for i, p in enumerate(doc["builtin_pool"]):
        need(obj(doc["pool"]) and p in doc["pool"], "dangling-builtin", ("builtin_pool", i))
    return ds


def catalogue(doc):
    source = doc["pool"]
    need(obj(source), "pool-shape", ("pool",))
    nodes = {}
    for key, v in source.items():
        at = ("pool", key)
        if nat(v):
            nodes[key] = ("natural", v)
        elif arr(v, 3) and v[0] == "natural":
            _, w, s = v
            need(nat(w) and w > 0 and string(s) and len(s) == w, "binary-width", at)
            need(all(ch in "01" for ch in s), "binary-digit", at)
            need(w == 1 or s[-1] == "1", "binary-high-digit", at)
            nodes[key] = ("natural", int(s[::-1], 2))
        elif arr(v, 2) and v[0] == "tuple" and strings(v[1]):
            nodes[key] = ("tuple", tuple(v[1]))
        elif arr(v, 5) and v[0] == "case" and string(v[1]) and nat(v[2]) and nat(v[3]) and string(v[4]):
            nodes[key] = tuple(v)
        else:
            raise Invalid("pool-entry-form", at)
    for key, v in nodes.items():
        need(all(k in nodes for k in slots(v)), "dangling-pool", ("pool", key))
    content = {}
    made = {}
    open_labels = set()

    def intern(k):
        if k not in nodes:
            return -1
        if k in made:
            return made[k]
        if k in open_labels:
            raise Invalid("pool-cycle", ("pool", k))
        open_labels.add(k)
        v = nodes[k]
        if v[0] == "natural":
            shape = v
        elif v[0] == "tuple":
            shape = ("tuple", tuple(intern(child) for child in v[1]))
        else:
            shape = (*v[:4], intern(v[4]))
        need(shape not in content, "duplicate-pool-content", ("pool", k))
        made[k] = content.setdefault(shape, len(content))
        open_labels.remove(k)
        return made[k]

    for k in nodes:
        intern(k)
    return nodes


def slots(node):
    if node[0] == "tuple":
        return node[1]
    if node[0] == "case":
        return (node[4],)
    return ()


def site_children(node, at):
    need(arr(node) and bool(node) and string(node[0]) and node[0] in DEGREE,
         "site-tag", at)
    k = node[0]
    need(len(node) == DEGREE[k], "site-vector-width", at)
    tail = node[1:]
    if k in {"local", "literal", "length", "let", "get"}:
        need(all(map(string, tail)), "site-child-form", at)
        return [] if k in {"literal", "local"} else tail
    if k == "call":
        need(string(node[1]) and strings(node[2]), "call-form", at)
        need(bool(node[2]), "positive-call-arity", at)
        return node[2]
    if k == "tuple":
        need(strings(node[1]), "tuple-form", at)
        return node[1]
    if k == "prim":
        need(string(node[1]) and node[1] in OPERATORS, "primitive-name", at)
        need(strings(node[2]) and len(node[2]) == 2, "primitive-positions", at)
        return node[2]
    if k == "case":
        need(string(node[1]) and nat(node[2]) and string(node[3]), "case-form", at)
        return node[3:]
    need(string(node[1]) and string(node[2]) and arr(node[3]) and
         all(arr(row, 2) and nat(row[0]) and string(row[1]) for row in node[3]) and
         (node[4] is None or string(node[4])), "analysis-form", at)
    return [node[1], *[body for _, body in node[3]], *([] if node[4] is None else [node[4]])]


def pattern_nodes(p, at, depth=0):
    need(arr(p) and bool(p) and string(p[0]), "pattern-form", at)
    if p[0] == "var":
        need(arr(p, 2) and name(p[1]), "pattern-variable-form", at)
        yield depth, p
        return
    need(p[0] == "con" and arr(p, 4) and string(p[1]) and nat(p[2]) and arr(p[3]),
         "pattern-constructor-form", at)
    need(len(p[3]) <= 1, "pattern-payload-arity", at)
    yield depth, p
    for c in p[3]:
        yield from pattern_nodes(c, at, depth + 1)


def written(doc, pool):
    p = doc["program"]
    p_fields = {"entry", "definitions"}
    assert_properties(p, p_fields, ("program",), p_fields)
    definitions, entry = p["definitions"], p["entry"]
    need(name(entry) and obj(definitions) and entry in definitions, "program-entry", ("program", "entry"))
    children, patterns, bindings = {}, {}, {}
    for d, defn in definitions.items():
        prefix = ("program", "definitions", d)
        need(name(d), "definition-name", prefix)
        assert_properties(defn, {"parameters", "sites"}, prefix, {"parameters", "sites", "root", "rules"})
        need(("rules" in defn) != ("root" in defn), "root-xor-rules", prefix)
        parms, sites = defn["parameters"], defn["sites"]
        need(arr(parms) and all(map(name, parms)) and obj(sites), "definition-shape", prefix)
        if len(set(parms)) != len(parms):
            raise OutsidePaperDomain("duplicate parameter declarations not fixed by allowlisted clauses")
        need(not set(parms).intersection(sites), "parameter-site-collision", prefix)
        need(all(map(name, sites)), "occurrence-name", prefix)
        need("entry" not in sites, "reserved-entry-occurrence", prefix)
        cs = children[d] = {}
        for o, n in sites.items():
            at = (*prefix, "sites", o)
            desc = site_children(n, at)
            need(all(c in sites for c in desc), "dangling-child", at)
            if n[0] == "literal":
                need(n[1] in pool, "dangling-literal", at)
            cs[o] = desc
        if "root" in defn:
            need(string(defn["root"]) and defn["root"] in sites, "unknown-root", prefix)
        else:
            need(arr(defn["rules"]), "rules-shape", prefix)
            for i, rule in enumerate(defn["rules"]):
                at = (*prefix, "rules", i)
                assert_properties(rule, {"patterns", "body"}, at, {"patterns", "body"})
                need(arr(rule["patterns"]) and string(rule["body"]) and rule["body"] in sites,
                     "rule-shape", at)
                patterns[d, i] = [list(pattern_nodes(pat, (*at, "patterns", j)))
                                  for j, pat in enumerate(rule["patterns"])]
    need("root" in definitions[entry] and len(definitions[entry]["parameters"]) == 1,
         "plain-unary-entry", ("program", "entry"))

    for d, defn in definitions.items():
        sites = defn["sites"]
        prefix = ("program", "definitions", d, "sites")
        for o, n in sites.items():
            if n[0] == "call":
                need(n[1] in definitions, "unknown-call-target", (*prefix, o))
                need(n[1] not in definitions or len(n[2]) == len(definitions[n[1]]["parameters"]),
                     "call-arity-mismatch", (*prefix, o))

        seen, active = set(), set()
        parms = {(f"{d}.{x}", "parameter", (d, x)) for x in defn["parameters"]}

        def walk(o, scope):
            if o not in sites:
                return
            at = (*prefix, o)
            need(o not in active, "site-cycle", at)
            need(o not in seen, "shared-site", at)
            if o in seen:
                return
            seen.add(o)
            active.add(o)
            n = sites[o]
            k = n[0]
            if k == "local":
                matches = [(tag, parts) for disp, tag, parts in sorted(scope) if disp == n[1]]
                need(len(matches) == 1, "local-resolution", at)
                if matches:
                    bindings[d, o] = matches[-1]
            elif k == "let":
                binder = {(f"{d}.{o}", "let", (d, o))}
                walk(n[1], scope)
                walk(n[2], scope | binder)
            elif k == "case_of":
                walk(n[1], scope)
                for j, (_, body) in enumerate(n[3]):
                    walk(body, scope | {(f"{d}.{o}.b{j}", "arm", (d, o, j))})
                if n[4] is not None:
                    walk(n[4], scope)
            else:
                cs = children[d][o]
                if k == "prim" and cs[0] == cs[1]:
                    cs = cs[:1]
                for c in cs:
                    walk(c, scope)
            active.remove(o)

        if "root" in defn:
            walk(defn["root"], parms)
        else:
            for i, rule in enumerate(defn["rules"]):
                vars_here = {
                    (f"{d}.r{i}.{pat[1]}", "rule", (d, i, pat[1]))
                    for column in patterns[d, i] for _, pat in column if pat[0] == "var"
                }
                walk(rule["body"], vars_here)
        need(seen == sites.keys(), "disconnected-site", prefix)
    return entry, definitions, children, patterns, bindings


def target(entry, defs, d, o):
    if d not in defs:
        return "unknown"
    if o == "entry":
        return "priced" if d == entry else "structural"
    if o not in defs[d]["sites"]:
        return "unknown"
    return "structural" if defs[d]["sites"][o][0] in {"let", "case_of"} else "priced"


def schedule(doc, entry, defs):
    s = doc["context"]["schedule"]
    if s == "no-external-interruption":
        return
    at = ("context", "schedule")
    need(obj(s) and s.keys() == {"selection", "after", "cause"} and
         selection(s["selection"]) and string(s["after"]) and
         s["after"] in PHASES and string(s["cause"]), "schedule-shape", at)
    d, o, v = s["selection"]
    need(v > 0, "schedule-visit", (*at, "selection"))
    need(target(entry, defs, d, o) == "priced", "schedule-target", (*at, "selection"))


def locus(kind, **fields):
    return {"kind": kind, **fields}


def ground(category, cause, place, **extras):
    return {"category": category, "cause": cause, "locus": place, **extras}


def decl_resolve(declarations, out):
    by_name = {}
    for i, (c, k) in enumerate(declarations):
        loc = locus("declaration", declaration_position=i)
        if c in BUILTIN:
            out.append(ground("admission", "built-in-choice-redeclared", loc, choice=c))
        if c in by_name:
            out.append(ground("admission", "duplicate-choice-declaration", loc, choice=c))
        by_name.setdefault(c, []).append(k)
    choices = dict(BUILTIN)
    for c in sorted(by_name, key=lambda name: name.encode("utf-8")):
        row = by_name[c]
        choices[c] = row[0] if len(row) == 1 and c not in BUILTIN else None
    return choices


def all_grounds(doc, observer, declarations, pool, entry, defs, patterns):
    out = []
    c = doc["context"]
    if doc["grant"].keys() != {"W", "C"}:
        out.append(ground("configuration", "missing-required-grant",
                          locus("export", export=c["export"])))
    h = doc["offered"][0]
    if h not in doc["admissions"]:
        out.append(ground("admission", "unadmitted-handle",
                          locus("handle", admission_map=c["admission_map"], offered=doc["offered"])))
    if observer == "linked-exact":
        d, o, v = doc["selection"]
        select = locus("selection", selection=doc["selection"])
        if v == 0:
            out.append(ground("configuration", "visit-zero", select))
        t = target(entry, defs, d, o)
        if t == "unknown":
            out.append(ground("configuration", "unknown-occurrence", select))
        if t == "structural":
            out.append(ground("admission", "structural-selection", select))
    choices = decl_resolve(declarations, out)
    path_count = 0

    def root_walk(label, loc, prior=()):
        nonlocal path_count
        path_count += 1
        if path_count > 2048:
            raise OutsidePaperDomain("paper walk envelope: 2048 path visits; A04 caps not exercised")
        if label not in pool:
            return
        v = pool[label]
        path = (*prior, label)
        if v[0] == "case":
            _, name, stored, j, _ = v
            fields = dict(alternative=j, catalogue_reference=label, choice=name,
                          count=stored, path=list(path))
            if name not in choices or choices[name] not in {None, stored}:
                out.append(ground("admission", "choice-descriptor-outside-program", loc, **fields))
            if j >= stored:
                out.append(ground("admission", "root-case-number-out-of-range", loc, **fields))
        for child in slots(v):
            root_walk(child, loc, path)

    if h in doc["admissions"]:
        r = doc["admissions"][h]
        root_walk(r, locus("input", handle=h, reference=r))
    for d, defi in defs.items():
        for o, node in defi["sites"].items():
            if node[0] == "literal":
                r = node[1]
                root_walk(r, locus("literal", definition=d, occurrence=o, reference=r, site=f"{d}.{o}"))
    for r in doc["builtin_pool"]:
        root_walk(r, locus("builtin", reference=r))

    for d, defi in defs.items():
        for o, node in defi["sites"].items():
            t = node[0]
            if t == "case":
                _, c_name, j, _ = node
                loc = locus("constructor", definition=d, occurrence=o)
                if c_name not in choices:
                    out.append(ground("admission", "undeclared-choice", loc, choice=c_name, alternative=j))
                elif choices[c_name] is not None and j >= choices[c_name]:
                    out.append(ground("admission", "case-number-out-of-range", loc,
                                      choice=c_name, alternative=j, count=choices[c_name]))
            if t == "case_of":
                _, _, c_name, pairs, fallback = node
                loc = locus("occurrence", definition=d, occurrence=o)
                if c_name not in choices:
                    out.append(ground("admission", "undeclared-analysis-choice", loc, choice=c_name))
                size = choices.get(c_name)
                prior = set()
                for i, (j, _) in enumerate(pairs):
                    extras = dict(choice=c_name, position=i, alternative=j)
                    if size is not None:
                        extras["count"] = size
                    if j in prior:
                        out.append(ground("admission", "duplicate-branch-number", loc, **extras))
                    if size is not None and j >= size:
                        out.append(ground("admission", "branch-number-out-of-range", loc, **extras))
                    prior.add(j)
                if size is not None and fallback is None and sum(j < size for j in prior) < size:
                    out.append(ground("admission", "incomplete-case-coverage", loc))
                if c["descriptors"]["profile"] == "a3a-pair":
                    out.append(ground("profile", "missing-operation-row", loc,
                                      operation="analysis", profile="a3a-pair"))
        if "rules" in defi:
            dloc = locus("definition", definition=d)
            if c["descriptors"]["profile"] == "a3a-pair":
                out.append(ground("profile", "missing-operation-row", dloc,
                                  operation="rule-selection", profile="a3a-pair"))
            if not defi["rules"]:
                out.append(ground("admission", "empty-rule-definition", dloc))
            for i, rule in enumerate(defi["rules"]):
                observed = len(rule["patterns"])
                expected = len(defi["parameters"])
                if observed != expected:
                    out.append(ground("admission", "rule-head-arity",
                                      locus("rule-head", definition=d, rule=i),
                                      expected=expected, observed=observed))
                prior = set()
                for col, pats in enumerate(patterns[d, i], 1):
                    for dep, pat in pats:
                        loc = locus("rule-head", definition=d, rule=i,
                                    parameter_position=col, payload_depth=dep)
                        if pat[0] == "var":
                            if pat[1] in prior:
                                out.append(ground("admission", "duplicate-pattern-variable", loc,
                                                  variable=pat[1]))
                            prior.add(pat[1])
                        else:
                            c_name, j = pat[1:3]
                            if c_name not in choices:
                                out.append(ground("admission", "undeclared-pattern-choice", loc,
                                                  choice=c_name))
                            elif choices[c_name] is not None and j >= choices[c_name]:
                                out.append(ground("admission", "pattern-alternative-out-of-range", loc,
                                                  choice=c_name, alternative=j, count=choices[c_name]))
    return out, choices, path_count


def live_operand_analysis(entry, defs, children):
    ready = [entry]
    scanned = set()
    for d in ready:
        if d in scanned:
            continue
        scanned.add(d)
        v = defs[d]
        if "root" in v:
            live_roots = [v["root"]]
        else:
            live_roots = []
            for rule in v["rules"]:
                live_roots.append(rule["body"])
                if all(p[0] == "var" for p in rule["patterns"]):
                    break
        pending = list(live_roots)
        seen = set()
        for o in pending:
            if o in seen:
                continue
            seen.add(o)
            n = v["sites"][o]
            pending.extend(children[d][o])
            if n[0] == "call":
                ready.append(n[1])
            if n[0] not in {"prim", "get", "length"}:
                continue
            for pos, child in enumerate(children[d][o]):
                peeled = child
                while v["sites"][peeled][0] == "let":
                    peeled = v["sites"][peeled][2]
                if v["sites"][peeled][0] == "case_of":
                    return d, o, pos, peeled
    return None


def read(raw, observer="ordinary", key=None):
    """Canonical records are distinct from this model's diagnostics and metadata."""
    if observer not in {"ordinary", "linked-exact"}:
        raise OutsidePaperDomain("not an E3 observer")
    try:
        doc = parse(raw)
        declarations = parse_shape(doc, key)
        pool = catalogue(doc)
        entry, defs, children, patterns, bindings = written(doc, pool)
        schedule(doc, entry, defs)
        grounds, choices, visits = all_grounds(doc, observer, declarations, pool, entry, defs, patterns)
        if len(grounds) >= 2:
            return {"verdict": "multiple-grounds", "exit": 2, "count": len(grounds), "canonical": "",
                    "model_grounds": grounds}
        if grounds:
            g = grounds[0]
            rec = {"batch": doc["batch"], "start": doc["start"], "observer": observer,
                   "kind": "pre-entry", "report": {
                       **g, "detail": g["cause"], "phase": "pre-entry",
                       "subject": {"kind": "program", "program": doc["context"]["program"]},
                   }}
            return {"verdict": "pre-entry-report", "exit": 0, "canonical": encode(rec), "record": rec}
        hit = live_operand_analysis(entry, defs, children)
        if hit is not None:
            return {"verdict": "post-ground-screen", "exit": 2, "canonical": "", "model_locus": hit}
        return {"verdict": "accept-to-entry", "exit": None, "canonical": "",
                "model_bindings": [[d, o, v[0], list(v[1])] for (d, o), v in sorted(bindings.items())],
                "model_choice_order": list(choices), "model_path_visits": visits}
    except Invalid as e:
        return {"verdict": "document-error", "exit": 2, "canonical": "",
                "model_diagnostic": e.code, "model_pointer": pointer(e.at)}
    except OutsidePaperDomain as e:
        return {"verdict": "outside-paper-domain", "exit": None, "canonical": "", "reason": str(e)}
