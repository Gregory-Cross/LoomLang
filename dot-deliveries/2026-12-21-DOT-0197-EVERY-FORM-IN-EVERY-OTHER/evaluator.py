"""Fresh bounded E3 paired-profile desk model. No executable, descriptor installer,
private stream format, or physical ownership/capacity claim. See EVALUATOR.md."""
import copy
import json


PROFILES = {"a3a-pair", "a3b-pair"}
BUILTINS = {"option": 2, "order": 3, "truth": 2}
LIMIT = 1024


class Boundary(Exception):
    def __init__(self, phase, reason, evidence=None):
        self.phase, self.reason, self.evidence = phase, reason, evidence


def demand(ok, detail):
    if not ok:
        raise Boundary("DocumentError", detail)


def natural(x):
    return type(x) is int and x >= 0


def width(n):
    return max(1, n.bit_length())


def vec(x, n=None):
    return type(x) is list and (n is None or len(x) == n)


def name(x):
    return type(x) is str and x != "" and "." not in x


def unique_object(pairs):
    out = {}
    for k, v in pairs:
        demand(k not in out, "duplicate object key")
        out[k] = v
    return out


def no_scalar(s):
    raise Boundary("DocumentError", "unrecognised number or scalar")


def decimal(s):
    demand(s.isascii() and s.isdecimal() and (len(s) == 1 or s[0] != "0"),
           "noncanonical decimal natural")
    if len(s) > 4096:
        raise Boundary("BoundedUnsupported", "desk 4096-decimal-digit cap")
    return int(s)


def normalize(data):
    if isinstance(data, bytes):
        if len(data) > 8_000_000 or len(data) == 8_000_000 and not data.endswith(b"\n"):
            raise Boundary("BoundedUnsupported", "image intake exceeds framing ceiling")
        demand(data.endswith(b"\n") and b"\n" not in data[:-1],
               "offer bytes must be one UTF-8 JSON line with final LF")
        data = data.decode("utf-8")
    if isinstance(data, str):
        demand("\\" not in data, "input strings have no escapes (PI 15)")
        data = json.loads(data, object_pairs_hook=unique_object,
                          parse_int=decimal, parse_float=no_scalar, parse_constant=no_scalar)
    def walk(x, depth):
        if type(x) in {dict, list}:
            if depth >= 64:
                raise Boundary("BoundedUnsupported", "PI 15 open-container limit")
            if type(x) is dict:
                for k, y in x.items():
                    walk(k, depth + 1)
                    walk(y, depth + 1)
            else:
                for y in x:
                    walk(y, depth + 1)
        elif type(x) is str:
            demand(not any(ord(ch) < 32 or 0xD800 <= ord(ch) <= 0xDFFF for ch in x),
                   "non-scalar string or control character")
        else:
            demand(x is None or natural(x), "scalar outside PI 15")
    walk(data, 0)
    return data


def line(record):
    return json.dumps(record, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False) + "\n"


def pattern_vars(p):
    demand(vec(p) and p, "invalid pattern")
    if p[0] == "var":
        demand(vec(p, 2) and name(p[1]), "invalid pattern variable")
        return [p[1]]
    demand(p[0] == "con" and vec(p, 4) and name(p[1]) and natural(p[2])
           and vec(p[3]) and len(p[3]) <= 1, "invalid constructor pattern")
    return pattern_vars(p[3][0]) if p[3] else []


def children(x):
    """Written occurrence children, retaining position multiplicity."""
    a = x[0]
    if a == "let" or a == "get":
        demand(vec(x, 3), "invalid two-child node")
        return x[1:]
    if a == "case_of":
        demand(vec(x, 5) and name(x[2]) and vec(x[3]) and all(
            vec(b, 2) and natural(b[0]) for b in x[3]), "invalid analysis")
        return [x[1]] + [b[1] for b in x[3]] + ([] if x[4] is None else [x[4]])
    if a == "case":
        demand(vec(x, 4) and name(x[1]) and natural(x[2]), "invalid case")
        return [x[3]]
    if a == "length":
        demand(vec(x, 2), "invalid length")
        return [x[1]]
    if a == "prim":
        demand(vec(x, 3) and x[1] in {"add", "sub", "compare"} and vec(x[2], 2),
               "invalid arithmetic/compare")
        return x[2]
    if a == "call":
        demand(vec(x, 3) and name(x[1]) and vec(x[2]) and x[2], "invalid positive call")
        return x[2]
    if a == "tuple":
        demand(vec(x, 2) and vec(x[1]), "invalid tuple")
        return x[1]
    demand(a in {"local", "literal"} and vec(x, 2) and type(x[1]) is str,
           "unsupported expression form")
    return []


class Document:
    def __init__(self, offer, observer):
        demand(type(offer) is dict, "offer must be an object")
        self.o = offer
        self.observer = observer
        self.program = offer["program"]
        self.ctx = offer["context"]
        self.profile = self.ctx["descriptors"]["profile"]
        if self.profile not in PROFILES:
            raise Boundary("BoundedUnsupported", "non-E3 profile; no legacy route")
        prohibited = {"admission_mode", "rule_mode", "guard_mode", "reading",
                      "statement", "result_maps", "fixture_key"}
        demand(not prohibited.intersection(offer), "legacy field on E3")
        demand(set(offer) == {"program", "context", "declarations", "pool",
                              "admissions", "builtin_pool", "batch", "start",
                              "offered", "grant", "selection"}, "invalid offer fields")
        demand(set(self.ctx) == {"admission", "admission_map", "build", "descriptors",
                                  "export", "program", "schedule", "scope"} and
               all(type(self.ctx[k]) is str for k in self.ctx
                   if k not in {"schedule", "descriptors"}), "invalid context")
        demand(set(self.ctx["descriptors"]) == {"canonical", "hash", "profile"} and
               all(type(v) is str for v in self.ctx["descriptors"].values()),
               "invalid descriptors")
        demand(self.ctx["scope"] == "serial-root" and self.ctx["export"] == "b",
               "outside sole serial root/export b")
        demand(type(offer["batch"]) is str and type(offer["start"]) is str, "invalid labels")
        demand(vec(offer["offered"], 1) and type(offer["offered"][0]) is str, "invalid offered handle")
        self.handle = offer["offered"][0]
        demand(type(offer["grant"]) is dict and set(offer["grant"]) <= {"W", "C"} and
               all(natural(v) for v in offer["grant"].values()), "invalid grant")
        demand(self.selection_shape(offer["selection"]), "invalid selection vector")
        self.select = offer["selection"]
        demand(vec(offer["declarations"]) and all(vec(d, 2) and name(d[0]) and natural(d[1])
               and d[1] > 0 for d in offer["declarations"]), "invalid declarations")
        self.choices = dict(BUILTINS)
        self.decl_counts = {}
        self.grounds = []
        for position, (tag, count) in enumerate(offer["declarations"]):
            if tag in BUILTINS:
                self.ground("admission", "built-in-choice-redeclared", "declaration",
                            {"declaration_position": position}, choice=tag)
                self.choices.pop(tag, None)
            elif tag in self.decl_counts:
                self.ground("admission", "duplicate-choice-declaration", "declaration",
                            {"declaration_position": position}, choice=tag)
                self.choices.pop(tag, None)
            else:
                self.choices[tag] = count
            self.decl_counts[tag] = self.decl_counts.get(tag, 0) + 1
        self.values = {}
        self.pool = offer["pool"]
        demand(type(self.pool) is dict, "invalid catalogue")
        self.visiting = set()
        for k in self.pool:
            self.catalogue(k)
        demand(len(set(self.values.values())) == len(self.values),
               "catalogue content not unique")
        self.labels = {v: k for k, v in self.values.items()}
        self.map = offer["admissions"]
        demand(type(self.map) is dict and all(type(v) is str and v in self.pool for v in self.map.values()),
               "dangling admission map")
        demand(vec(offer["builtin_pool"]) and all(type(k) is str and k in self.pool
               for k in offer["builtin_pool"]), "invalid builtin roots")
        self.root_key = self.map.get(self.handle)
        self.defs = self.program["definitions"]
        self.entry = self.program["entry"]
        demand(type(self.defs) is dict and self.entry in self.defs and set(self.program) ==
               {"definitions", "entry"}, "invalid entry/definitions")
        for d, v in self.defs.items():
            demand(name(d) and type(v) is dict and set(v) in ({"parameters", "sites", "root"},
                   {"parameters", "sites", "rules"}), "invalid definition")
            pars, sites = v["parameters"], v["sites"]
            demand(vec(pars) and pars and all(name(x) for x in pars) and len(set(pars)) == len(pars),
                   "invalid parameters")
            demand(type(sites) is dict and all(name(k) and k != "entry" for k in sites)
                   and not set(pars).intersection(sites), "invalid occurrence name or parameter collision")
        demand("root" in self.defs[self.entry] and
               len(self.defs[self.entry]["parameters"]) == 1, "entry must be plain unary")
        self.roots = []
        if self.root_key is not None:
            self.roots.append((self.root_key, "input", {"handle": self.handle, "reference": self.root_key}))
        for k in offer["builtin_pool"]:
            self.roots.append((k, "builtin", {"reference": k}))
        for d, spec in self.defs.items():
            self.definition(d, spec)
        if "W" not in offer["grant"] or "C" not in offer["grant"]:
            self.ground("configuration", "missing-required-grant", "export",
                        {"export": self.ctx["export"]})
        if self.root_key is None:
            self.ground("admission", "unadmitted-handle", "handle",
                        {"admission_map": self.ctx["admission_map"], "offered": offer["offered"]})
        for root, locus, fields in self.roots:
            self.check_root(root, [], locus, fields)
        if observer == "linked-exact":
            selection_class = self.target(self.select)
            if self.select[2] == 0:
                self.ground("configuration", "visit-zero", "selection", {"selection": self.select})
            if selection_class == "absent":
                self.ground("configuration", "unknown-occurrence", "selection", {"selection": self.select})
            if selection_class == "structural":
                self.ground("admission", "structural-selection", "selection", {"selection": self.select})
        self.schedule = self.ctx["schedule"]
        if self.schedule != "no-external-interruption":
            s = self.schedule
            demand(type(s) is dict and set(s) == {"after", "cause", "selection"} and
                   s["after"] in {"before-quote", "hold", "commit"} and type(s["cause"]) is str and
                   self.selection_shape(s["selection"]) and s["selection"][2] > 0 and
                   self.target(s["selection"]) == "priced", "invalid scheduled target")
        if not self.grounds:
            self.live_screen()

    def selection_shape(self, s):
        return vec(s, 3) and type(s[0]) is str and type(s[1]) is str and natural(s[2])

    def ground(self, category, cause, kind, locus, **extra):
        row = {"category": category, "cause": cause, "detail": cause, "phase": "pre-entry",
               "subject": {"kind": "program", "program": self.ctx["program"]},
               "locus": {"kind": kind, **locus}, **extra}
        self.grounds.append(row)

    def catalogue(self, k):
        demand(type(k) is str and k in self.pool and k not in self.visiting,
               "catalogue reference absent or cyclic")
        if k in self.values:
            return self.values[k]
        self.visiting.add(k)
        x = self.pool[k]
        if natural(x):
            result = x
        else:
            demand(vec(x) and x, "invalid catalogue value")
            if x[0] == "natural":
                demand(vec(x, 3) and natural(x[1]) and x[1] > 0 and
                       type(x[2]) is str and len(x[2]) == x[1] and set(x[2]) <= {"0", "1"}
                       and (x[1] == 1 or x[2][-1] == "1"), "noncanonical natural digits")
                result = int(x[2][::-1], 2)
            elif x[0] == "tuple":
                demand(vec(x, 2) and vec(x[1]), "invalid catalogue tuple")
                result = ("tuple", tuple(self.catalogue(a) for a in x[1]))
            else:
                demand(x[0] == "case" and vec(x, 5) and name(x[1]) and natural(x[2]) and
                       natural(x[3]), "invalid catalogue case")
                result = ("case", x[1], x[2], x[3], self.catalogue(x[4]))
        self.values[k] = result
        self.visiting.remove(k)
        return result

    def root_closure(self):
        keep = set()
        def visit(k):
            if k in keep:
                return
            keep.add(k)
            val = self.pool[k]
            if vec(val) and val[0] == "tuple":
                for v in val[1]:
                    visit(v)
            elif vec(val) and val[0] == "case":
                visit(val[4])
        for k, _, _ in self.roots:
            visit(k)
        return keep

    def check_root(self, k, path, locus, fields):
        if len(path) >= 64:
            raise Boundary("BoundedUnsupported", "desk root-depth cap")
        path = path + [k]
        self.root_steps = getattr(self, "root_steps", 0) + 1
        if self.root_steps > 16384:
            raise Boundary("BoundedUnsupported", "desk root-path cap")
        node = self.pool[k]
        if vec(node) and node[0] == "tuple":
            for child in node[1]:
                self.check_root(child, path, locus, fields)
        elif vec(node) and node[0] == "case":
            tag, count, alt, child = node[1:]
            extra = {"alternative": alt, "catalogue_reference": k, "choice": tag,
                     "count": count, "path": path}
            if tag not in self.choices and tag not in self.decl_counts and tag not in BUILTINS or (
                    tag in self.choices and self.choices[tag] != count):
                self.ground("admission", "choice-descriptor-outside-program", locus, fields, **extra)
            if alt >= count:
                self.ground("admission", "root-case-number-out-of-range", locus, fields, **extra)
            self.check_root(child, path, locus, fields)

    def definition(self, d, spec):
        sites = spec["sites"]
        seen = set()

        def check(key, scope):
            demand(type(key) is str and key in sites and key not in seen,
                   "not a written tree: missing, cyclic or multiply owned occurrence")
            seen.add(key)
            x = sites[key]
            demand(vec(x) and x and type(x[0]) is str, "invalid written entity")
            a = x[0]
            ch = children(x)
            if a == "local":
                demand(scope.count(x[1]) == 1, "local must name exactly one resolved binder")
            elif a == "literal":
                demand(x[1] in self.pool, "literal does not resolve")
                self.roots.append((x[1], "literal",
                                  {"definition": d, "occurrence": key,
                                   "reference": x[1], "site": d + "." + key}))
            elif a == "call":
                demand(x[1] in self.defs and len(ch) == len(self.defs[x[1]]["parameters"]),
                       "wrong call definition or arity")
            elif a == "case":
                choice, alt = x[1:3]
                where = {"definition": d, "occurrence": key}
                if choice not in self.choices and choice not in self.decl_counts and choice not in BUILTINS:
                    self.ground("admission", "undeclared-choice", "constructor", where,
                                choice=choice, alternative=alt)
                if choice in self.choices and alt >= self.choices[choice]:
                    self.ground("admission", "case-number-out-of-range", "constructor", where,
                                choice=choice, alternative=alt, count=self.choices[choice])
            if a == "case_of":
                self.analysis_grounds(d, key, x)
                check(x[1], scope)
                for p, (_, body) in enumerate(x[3]):
                    check(body, scope + [d + "." + key + ".b" + str(p)])
                if x[4] is not None:
                    check(x[4], scope)
            elif a == "let":
                check(ch[0], scope)
                check(ch[1], scope + [d + "." + key])
            else:
                for child in (dict.fromkeys(ch) if a == "prim" else ch):
                    check(child, scope)

        if "root" in spec:
            check(spec["root"], [d + "." + p for p in spec["parameters"]])
        else:
            rules = spec["rules"]
            demand(vec(rules), "rules not an ordered list")
            if self.profile == "a3a-pair":
                self.ground("profile", "missing-operation-row", "definition", {"definition": d},
                            operation="rule-selection", profile=self.profile)
            if not rules:
                self.ground("admission", "empty-rule-definition", "definition", {"definition": d})
            for i, rule in enumerate(rules):
                demand(type(rule) is dict and set(rule) == {"body", "patterns"} and
                       vec(rule["patterns"]), "invalid rule")
                pats = rule["patterns"]
                variables = set()
                locus = {"definition": d, "rule": i}
                if len(pats) != len(spec["parameters"]):
                    self.ground("admission", "rule-head-arity", "rule-head", locus,
                                expected=len(spec["parameters"]), observed=len(pats))
                for p, pat in enumerate(pats, 1):
                    pattern_vars(pat)
                    self.pattern_grounds(pat, variables, locus, p, 0)
                check(rule["body"], [d + ".r" + str(i) + "." + v for v in variables])
        demand(seen == set(sites), "disconnected written occurrence")

    def pattern_grounds(self, pat, variables, where, pos, depth):
        loc = {**where, "parameter_position": pos, "payload_depth": depth}
        if pat[0] == "var":
            if pat[1] in variables:
                self.ground("admission", "duplicate-pattern-variable", "rule-head", loc, variable=pat[1])
            variables.add(pat[1])
        else:
            choice, alt, child = pat[1:]
            if choice not in self.choices and choice not in self.decl_counts and choice not in BUILTINS:
                self.ground("admission", "undeclared-pattern-choice", "rule-head", loc, choice=choice)
            if choice in self.choices and alt >= self.choices[choice]:
                self.ground("admission", "pattern-alternative-out-of-range", "rule-head", loc,
                            choice=choice, alternative=alt, count=self.choices[choice])
            if child:
                self.pattern_grounds(child[0], variables, where, pos, depth + 1)

    def analysis_grounds(self, d, key, x):
        locus = {"definition": d, "occurrence": key}
        choice = x[2]
        count = self.choices.get(choice)
        if self.profile == "a3a-pair":
            self.ground("profile", "missing-operation-row", "occurrence", locus,
                        operation="analysis", profile=self.profile)
        if count is None and choice not in self.decl_counts and choice not in BUILTINS:
            self.ground("admission", "undeclared-analysis-choice", "occurrence", locus, choice=choice)
        alts = set()
        for p, (alt, _) in enumerate(x[3]):
            extra = {"choice": choice, "position": p, "alternative": alt}
            if count is not None:
                extra["count"] = count
            if alt in alts:
                self.ground("admission", "duplicate-branch-number", "occurrence", locus, **extra)
            if count is not None and alt >= count:
                self.ground("admission", "branch-number-out-of-range", "occurrence", locus, **extra)
            alts.add(alt)
        if count is not None and x[4] is None and sum(a < count for a in alts) != count:
            self.ground("admission", "incomplete-case-coverage", "occurrence", locus)

    def target(self, select):
        d, s, _ = select
        if d not in self.defs:
            return "absent"
        if s == "entry":
            return "priced" if d == self.entry else "structural"
        x = self.defs[d]["sites"].get(s)
        if x is None:
            return "absent"
        return "structural" if x[0] in {"let", "case_of"} else "priced"

    def live_screen(self):
        defs = [self.entry]
        seen = set()
        while defs:
            d = defs.pop()
            if d in seen:
                continue
            seen.add(d)
            spec = self.defs[d]
            sites = spec["sites"]
            active = []
            if "rules" in spec:
                for r in spec["rules"]:
                    active.append(r["body"])
                    if all(p[0] == "var" for p in r["patterns"]):
                        break
            else:
                active.append(spec["root"])
            live = set()
            while active:
                o = active.pop()
                if o in live:
                    continue
                live.add(o)
                x = sites[o]
                ch = children(x)
                active.extend(ch)
                if x[0] == "call":
                    defs.append(x[1])
                if x[0] in {"prim", "length", "get"}:
                    for k in ch:
                        while sites[k][0] == "let":
                            k = sites[k][2]
                        if sites[k][0] == "case_of":
                            raise Boundary("B14", "live primitive operand has analysis root: " + d + "." + k)


def kind(v):
    return "natural" if type(v) is int else v[0]


def amount(v):
    return width(v) if kind(v) == "natural" else 1


def expand(v):
    budget = 16384
    def recur(x):
        nonlocal budget
        budget -= 1
        if budget < 0:
            raise Boundary("BoundedUnsupported", "desk projection path cap")
        if type(x) is int:
            return x
        if x[0] == "tuple":
            return [recur(k) for k in x[1]]
        return [x[1], x[3], recur(x[4])]
    return recur(v)


def plus(a, b):
    return [x + y for x, y in zip(a, b)]


def shortfalls(request, available):
    return [None if x is None else max(0, x - y) for x, y in zip(request, available)]


class Run:
    def __init__(self, doc):
        self.d = doc
        self.o = doc.o
        self.grant = [doc.o["grant"]["W"], doc.o["grant"]["C"]]
        self.available = self.grant.copy()
        self.committed_pair = [0, 0]
        self.visits = {}
        self.reached, self.pairs, self.attempts, self.paid = [], [], [], []
        self.structural, self.cuts, self.pending, self.owning, self.subjects = [], [], [], [], []
        self.assigned = set()
        self.selected = None
        self.activation = 1
        self.next_formation = 1
        self.def_depth = 0
        self.open_order = 0
        roots = doc.root_closure()
        self.index = {v: (["canonical", "natural-zero"] if v == 0 else doc.labels[v])
                      for k, v in doc.values.items() if type(v) is int or k in roots}
        self.empty = ("tuple", ())
        self.none = ("case", "option", 2, 0, self.empty)
        self.index.setdefault(self.empty, ["builtin", "empty-tuple"])
        self.index.setdefault(self.none, ["builtin", "none"])
        self.seeded_zero = 0 in self.index

    def reach(self, d, s, a, form, parent):
        if len(self.reached) >= LIMIT:
            raise Boundary("BoundedUnsupported", "desk reached-expression cap")
        k = (d, s)
        v = self.visits.get(k, 0) + 1
        self.visits[k] = v
        rec = {"site": d + "." + s, "definition": d, "occurrence": s,
               "visit": v, "activation": a, "form": form, "parent": parent,
               "paid_prefix_before": len(self.paid), "reach_index": len(self.reached) + 1,
               "finished": False}
        self.reached.append(rec)
        if parent is not None:
            self.pairs.append({"outer": parent["form"], "role": parent["role"], "inner": form,
                               "outer_site": parent["site"], "outer_visit": parent["visit"],
                               "outer_activation": parent["activation"], "inner_site": rec["site"],
                               "inner_visit": v, "inner_activation": a, "slot": parent["slot"],
                               "inner_reach_index": rec["reach_index"]})
        return rec

    def mark(self, r):
        return {k: r[k] for k in ("site", "definition", "occurrence", "visit", "activation")}

    def parent(self, r, role, slot=None, form=None):
        return {**self.mark(r), "form": form or r["form"], "role": role, "slot": slot,
                "reach_index": r["reach_index"]}

    def info(self, v, role, slot):
        # v = (value, semantic origin, designated paid-supplier ordinal).
        return {"role": role, "slot": slot, "name": self.index[v[0]],
                "value_kind": kind(v[0]), "origin": v[1], "supplier": v[2]}

    def bind(self, env, binder, v, role, r, slot=None):
        prefix = len(self.paid)
        self.open_order += 1
        owner = {**self.mark(r), **self.info(v, role, slot), "binder": binder,
                 "bound_at_prefix": prefix, "open_order": self.open_order}
        self.owning.append(owner)
        return {**env, binder: (v[0], prefix)}

    def finish(self, r, v):
        r.update(finished=True, paid_prefix_after=len(self.paid), result_id=self.index[v[0]],
                 value_kind=kind(v[0]), origin=v[1], supplier=v[2])
        return v

    def rule_row(self, call, **extra):
        row = {**self.mark(call), "kind": "rule-selection", "paid_prefix": len(self.paid), **extra}
        self.structural.append(row)

    def child_frame(self, r, records, roles):
        self.open_order += 1
        return {**self.mark(r), "form": r["form"], "obtained": records, "waiting": roles,
                "open_order": self.open_order}

    def des(self, r, d, occurrence, a, env, tail, role, records, slot=None, parent=None):
        frame = self.child_frame(r, records, {"role": role, "slot": slot})
        self.pending.append(frame)
        try:
            return self.expr(d, occurrence, a, env, tail, parent or self.parent(r, role, slot))
        finally:
            self.pending.pop()

    def snapshot(self, e, stop=None):
        return {**e, "pending": copy.deepcopy(self.pending),
                "owning": copy.deepcopy(self.owning), "open_subjects": copy.deepcopy(self.subjects),
                "committed_prefix": len(self.paid), "committed_pair": self.committed_pair.copy(),
                "available": self.available.copy(),
                "outstanding_final": [0, 0], **({"stop": stop} if stop is not None else {})}

    def abort(self, phase, e, released=None, stop=None):
        e["phase"] = phase
        e["released"] = [] if released is None else released
        e["terminal_keys"] = ["commit", "stop"] if phase == "HostStop" and "commit" in e else ["stop"]
        if phase in {"WorkCheck", "ConstructionCheck"} and e["form"] == "call-ruled":
            self.rule_row(e, status="unreached", cause=phase, definition_called=e["definition_called"])
        self.cuts = [{**record, "origin": self.mark(e), "phase": phase}
                     for record in reversed(self.subjects)]
        raise Boundary(phase, stop["cause"] if stop else phase, self.snapshot(e, stop))

    def hook(self, phase, e, outstanding):
        s = self.d.schedule
        if type(s) is not dict or s["after"] != phase or s["selection"] != [
                e["definition"], e["occurrence"], e["visit"]]:
            return
        h = {"after": phase, "phase": "HostStop", "cause": s["cause"],
             **{k: e[k] for k in ("site", "definition", "occurrence", "visit")},
             "committed_prefix": len(self.paid), "committed_pair": self.committed_pair.copy(),
             "outstanding_at_stop": outstanding}
        if phase != "before-quote":
            h["scheduled_stage"] = "after_full_hold" if phase == "hold" else "after_commit"
        if phase == "hold":
            e["logical_steps"] += ["HostStop", "Release"]
        self.abort("HostStop", e, [outstanding] if phase == "hold" else [], h)

    def supply(self, recs, ev):
        donors = [r["supplier"] for r in recs]
        if any(type(k) is not int or k < 1 or k > len(self.paid) for k in donors) or (
                len(set(donors)) != len(donors)) or self.assigned.intersection(donors):
            raise Boundary("BoundedUnsupported", "designated call-producer obligation failed")
        self.assigned.update(donors)
        ev["assignments"] = donors

    def price(self, r, ops, quote, donors=False, **extra):
        event = {**self.mark(r), "form": r["form"], "parent": r["parent"],
                 "reach_index": r["reach_index"], "request": None, "requested": None,
                 "attempted_debit": None, "debit_attempted": False, "request_prefix": [],
                 "logical_steps": [], "debit": [0, 0], "event_debit": [0, 0],
                 "current_operands": copy.deepcopy(ops), "holds": [], "assignments": [],
                 "available_before": self.available.copy(), "paid_prefix_before": len(self.paid),
                 **extra}
        self.attempts.append(event)
        self.hook("before-quote", event, [0, 0])
        if donors:
            self.supply(ops, event)
        row, w, c, produce, allocate, interval = quote()
        event.update(row=row, request=[w, c], requested=[w, c], attempted_debit=[w, c],
                     debit_attempted=True, request_prefix=[w] if c is None else [w, c])
        event["logical_steps"].extend(["Quote", "WorkCheck" if c in (0, None) else "PairCheck"])
        event["deficits"] = shortfalls([w, c], self.available)
        if self.available[0] < w:
            if interval is not None:
                lo, hi = interval
                cl = self.available[1]
                diffs = [max(0, lo - cl), max(0, hi - cl)]
                event["construction_width_range"] = [lo, hi]
                event["construction_deficit_range"] = diffs
                event["symbolic_construction_deficit"] = {"op": f"bits({r['form']}-result)-C floor at zero",
                      "row": row, "site": r["site"], "visit": r["visit"],
                      "activation": r["activation"], "profile": self.d.profile,
                      "arguments": [v["name"] for v in ops], "effective_C": cl}
                event["construction_status"] = ("sufficient" if diffs[1] == 0 else
                                                "short" if diffs[0] > 0 else "undetermined")
                if diffs[0] == diffs[1]:
                    event["deficits"][1] = diffs[0]
            self.abort("WorkCheck", event)
        value = None
        if c is None:  # natural add/sub: result width learned only on funded sizing
            event["holds"].append([w, 0])
            event["logical_steps"].extend(["WorkHold", "Size", "ConstructionCheck"])
            value, read_evidence = produce()
            event.update(read_evidence)
            c = width(value)
            event.update(request=[w, c], requested=[w, c], attempted_debit=[w, c],
                         deficits=shortfalls([w, c], self.available))
        if self.available[1] < c:
            if interval is not None:
                event["logical_steps"].append("Release")
            self.abort("ConstructionCheck", event, [[w, 0]] if interval is not None else [])
        event["holds"].append([w, c])
        event["logical_steps"].append("FullHold")
        self.hook("hold", event, [w, c])
        if interval is None:
            value, read_evidence = produce()
            event.update(read_evidence)
        event["logical_steps"].extend(["Stage", "Commit"])
        hit = value in self.index if allocate else None
        if allocate and not hit:
            self.index[value] = ["formed", self.next_formation]
            self.next_formation += 1
        self.available = [self.available[0] - w, self.available[1] - c]
        self.committed_pair = plus(self.committed_pair, [w, c])
        ordinal = len(self.paid) + 1
        origin = {"kind": "paid", **self.mark(r), "ordinal": ordinal}
        name = self.index[value] if value is not None else None
        event.update(ordinal=ordinal, debit=[w, c], event_debit=[w, c],
                     available=self.available.copy(), phase="Commit",
                     result_id=name, result_kind=kind(value) if value is not None else None,
                     commit={"ordinal": ordinal, "debit": [w, c], "result_id": name})
        if hit is not None:
            event["interned"] = hit
        self.paid.append(event.copy())
        if [r["definition"], r["occurrence"], r["visit"]] == self.d.select:
            self.selected = [[w, c], self.available.copy()]
        self.hook("commit", event, [0, 0])
        return (value, origin, ordinal)

    def fixed(self, row, value):
        return lambda: (row, 1, 0, lambda: (value, {}), False, None)

    def op_quote(self, form, values, r):
        if form == "tuple":
            content = ("tuple", tuple(values))
            return "tuple.form", sum(map(amount, values)) + len(values) + 1, len(values) + 1, lambda: (content, {}), True, None
        if form == "case":
            choice, alt = r[1:3]
            content = ("case", choice, self.d.choices[choice], alt, values[0])
            return "case.form", amount(values[0]) + 2, 2, lambda: (content, {}), True, None
        if form == "length":
            t = values[0]
            if kind(t) != "tuple":
                return "length.wrong-kind", amount(t) + 1, 0, lambda: (self.none, {}), False, None
            n = len(t[1])
            return "length.tuple", 1 + width(n), width(n), lambda: (n, {}), True, None
        x, y = values
        w = amount(x) + amount(y) + 1
        if form == "get":
            if kind(x) != "tuple" or kind(y) != "natural":
                return "get.wrong-kind", w, 0, lambda: (self.none, {"position_check": "unreached"}), False, None
            def got():
                n = len(x[1])
                if n == 0 or width(y) > width(n):
                    return self.none, {"position_check": "header-outside", "settled_row": "get.outside"}
                if y >= n:
                    return self.none, {"position_check": "index-outside", "settled_row": "get.outside"}
                return x[1][y], {"position_check": "inside", "slot_read": y, "settled_row": "get.inside"}
            return "get.tuple-natural-common", w, 0, got, False, None
        if any(kind(k) != "natural" for k in values):
            return form + ".wrong-kind", w, 0, lambda: (self.none, {}), False, None
        a, b = width(x), width(y)
        m = max(a, b)
        p = width(2 * (a + b + 2))
        if form == "compare":
            def compare():
                alt = 0 if a < b else 2 if a > b else 1
                positions = []
                if a == b:
                    for i in range(m - 1, -1, -1):
                        positions.append(i)
                        left, right = (x >> i) & 1, (y >> i) & 1
                        if left != right:
                            alt = 0 if left < right else 2
                            break
                return ("case", "order", 3, alt, self.empty), {"compare_scanned_bit_positions": positions}
            row = "compare.same-width" if a == b else "compare.different-width"
            return row, a + b + 4 + 4 * p + (2 * m if a == b else 0), 2, compare, True, None
        if form == "add":
            s = (a + 1, a + 1) if a == b and a >= 2 else (m, m + 1)
            return "add.natural", a + b + (m + 1) + 4 * p + 2 * (m + 1), None, lambda: (x + y, {}), True, s
        assert form == "sub"
        if a < b:
            s = (1, 1)
        elif a == b:
            s = (1, max(1, a - 1))
        elif a == b + 1:
            s = (1, a)
        else:
            s = (a - 1, a)
        return "sub.natural", a + b + a + 4 * p + 2 * (m + 1), None, lambda: (max(x - y, 0), {}), True, s

    def expr(self, d, s, a, env, tail, parent=None):
        x = self.d.defs[d]["sites"][s]
        form = x[1] if x[0] == "prim" else "analysis" if x[0] == "case_of" else x[0]
        if form == "call":
            form += "-ruled" if "rules" in self.d.defs[x[1]] else "-plain"
        r = self.reach(d, s, a, form, parent)
        if form == "literal":
            return self.finish(r, self.price(r, [], self.fixed("literal.read", self.d.values[x[1]])))
        if form == "local":
            v, bound = env[x[1]]
            return self.finish(r, self.price(r, [], self.fixed("local.read", v),
                                             binder=x[1], bound_at_prefix=bound))
        if form == "let":
            v = self.des(r, d, x[1], a, env, False, "init", [])
            r["init_id"] = self.index[v[0]]
            self.structural.append({**self.mark(r), "kind": "let-extension",
                                    "bound_at_prefix": len(self.paid), **self.info(v, "init", 0)})
            own_count = len(self.owning)
            env2 = self.bind(env, r["site"], v, "let-binder", r)
            try:
                returned = self.des(r, d, x[2], a, env2, tail, "body", [])
                return self.finish(r, returned)
            finally:
                del self.owning[own_count:]
        if form == "analysis":
            entered = {**self.mark(r), "kind": "analysis-enter", "paid_prefix": len(self.paid)}
            self.subjects.append(entered)
            self.structural.append(entered)
            try:
                subject = self.des(r, d, x[1], a, env, False, "subject", [])
            finally:
                self.subjects.pop()
            v = subject[0]
            info = self.info(subject, "subject", None)
            selected = {**self.mark(r), "kind": "analysis-select", **info,
                        "subject_origin": info["origin"], "choice": x[2], "paid_prefix": len(self.paid)}
            self.structural.append(selected)
            if kind(v) != "case" or v[1] != x[2]:
                selected["route"] = "Q-CaseNone"
                return self.finish(r, (self.none, {"kind": "Q-CaseNone", **self.mark(r)}, subject[2]))
            for pos, (alt, child) in enumerate(x[3]):
                if v[3] == alt:
                    selected.update(route="arm", slot_read=0, written_position=pos)
                    own_count = len(self.owning)
                    payload = (v[4], subject[1], subject[2])
                    env2 = self.bind(env, r["site"] + ".b" + str(pos), payload, "analysis-binder", r, pos)
                    try:
                        return self.finish(r, self.des(r, d, child, a, env2, tail, "arm", [], pos))
                    finally:
                        del self.owning[own_count:]
            selected["route"] = "else"
            return self.finish(r, self.des(r, d, x[4], a, env, tail, "else", []))
        ch = children(x)
        ops, vals = [], []
        if form.startswith("call-"):
            roles = ["arg-first"] + ["arg-later"] * (len(ch) - 1)
        elif form == "tuple":
            roles = (["field-first"] + ["field-later"] * (len(ch) - 1)) if ch else []
        elif form == "case":
            roles = ["payload"]
        elif form == "length":
            roles = ["subject"]
        elif form == "get":
            roles = ["tuple", "index"]
        else:
            roles = ["left", "right"]
        for i, (o, role) in enumerate(zip(ch, roles)):
            v = self.des(r, d, o, a, env, False, role, ops, i)
            saved = self.info(v, role, i)
            if form in {"tuple", "case"}:
                saved["contribution"] = amount(v[0])
            ops.append(saved)
            vals.append(v)
        if not form.startswith("call-"):
            return self.finish(r, self.price(r, ops, lambda: self.op_quote(form, [v[0] for v in vals], x)))
        target = x[1]
        _, origin, supplier = self.price(r, ops, self.fixed("call.ordinary", None), donors=True,
                                         definition_called=target, jump=tail and target == d)
        self.activation += 1
        callee = self.activation
        if tail and target == d:
            r["jump"] = True
            raise Jump(r, vals, callee, origin, supplier)
        body = self.invoke(target, r, vals, callee)
        return self.finish(r, (body[0], origin, supplier))

    def match(self, pattern, v, binders, attempts, par, depth):
        if pattern[0] == "var":
            binders.append((pattern[1], v))
            return True
        wanted = pattern[1:3]
        match = kind(v[0]) == "case" and list((v[0][1], v[0][3])) == wanted
        read = {"parameter_position": par, "payload_depth": depth, "expected": wanted,
                "value_kind": kind(v[0]), "tag_matched": match, "payload_read": match}
        attempts.append(read)
        if not match:
            return False
        child = (v[0][4], v[1], v[2])
        return (child[0] == self.empty if not pattern[3] else
                self.match(pattern[3][0], child, binders, attempts, par, depth + 1))

    def invoke(self, d, caller, vals, a):
        self.def_depth += 1
        if self.def_depth > 64:
            raise Boundary("BoundedUnsupported", "desk non-tail invocation cap")
        spec = self.d.defs[d]
        suspended = []
        creator = None if caller is None else self.mark(caller)
        try:
            while True:
                own_count = len(self.owning)
                try:
                    v = self.invoke_once(d, spec, caller, vals, a, creator)
                    for rr, origin, supplier in reversed(suspended):
                        v = self.finish(rr, (v[0], origin, supplier))
                    return v
                except Jump as hop:
                    suspended.append((hop.call, hop.origin, hop.supplier))
                    self.structural.append({**self.mark(hop.call), "kind": "jump",
                                            "new_activation": hop.activation, "creator": creator,
                                            "depth": self.def_depth})
                    caller, vals, a = hop.call, hop.values, hop.activation
                finally:
                    del self.owning[own_count:]
        finally:
            self.def_depth -= 1

    def invoke_once(self, d, spec, caller, vals, a, creator):
        if caller is None:
            entry = self.reached[0]
            env = self.bind({}, d + "." + spec["parameters"][0], vals[0], "entry-parameter", entry, 0)
            return self.expr(d, spec["root"], a, env, True)
        incoming = [self.info(v, "argument", i) for i, v in enumerate(vals)]
        parent = self.parent(caller, "body")
        callee = {"definition": d, "site": caller["site"], "occurrence": caller["occurrence"],
                  "visit": caller["visit"], "activation": a}
        if "root" in spec:
            env = {}
            for i, (p, v) in enumerate(zip(spec["parameters"], vals)):
                env = self.bind(env, d + "." + p, v, "parameter", callee, i)
            parent["callee_activation"] = a
            return self.des(caller, d, spec["root"], a, env, True, "body", [], parent=parent)
        tried = []
        for i, rule in enumerate(spec["rules"]):
            binders, inspections = [], []
            matched = all(self.match(pat, v, binders, inspections, pos, 0)
                          for pos, (pat, v) in enumerate(zip(rule["patterns"], vals), 1))
            tried.append({"rule": i, "matched": matched, "inspections": inspections})
            if matched:
                self.rule_row(caller, status="selected", definition_called=d, callee_activation=a,
                              rule=i, tried=tried, incoming=incoming, creator=creator)
                env = {}
                for j, (p, v) in enumerate(binders):
                    env = self.bind(env, d + ".r" + str(i) + "." + p, v, "rule-variable", callee, j)
                parent = self.parent(caller, "body", i, "rule")
                parent.update(callee_activation=a, call_form="call-ruled")
                return self.des(caller, d, rule["body"], a, env, True, "body", [], i, parent)
        self.rule_row(caller, status="unmatched", definition_called=d, callee_activation=a,
                      tried=tried, incoming=incoming, creator=creator)
        stop = {"phase": "Unmatched", **self.mark(caller), "failed_definition": d,
                "failed_activation": a, "arguments": [expand(v[0]) for v in vals],
                "argument_ids": [self.index[v[0]] for v in vals], "held": [],
                "incoming": incoming, "creator": creator}
        raise Boundary("Unmatched", "unmatched-call", self.snapshot(stop))

    def result(self):
        e = self.reach(self.d.entry, "entry", 1, "entry", None)
        datum = self.d.values[self.d.root_key]
        terminal = None
        v = None
        detail = None
        try:
            paid_entry = self.finish(e, self.price(e, [], self.fixed("top.entry", datum)))
            v = self.invoke(self.d.entry, None, [paid_entry], 1)
            phase = "Return"
        except Boundary as b:
            phase, detail, terminal = b.phase, b.reason, b.evidence
        except RecursionError:
            phase, detail = "BoundedUnsupported", "desk recursion cap"
        sample = (self.selected or [[0, 0], self.available.copy()]) if self.d.observer == "linked-exact" else None
        answer = {"phase": phase, "detail": detail, "value": expand(v[0]) if phase == "Return" else None,
                  "value_kind": kind(v[0]) if phase == "Return" else None,
                  "result_id": self.index[v[0]] if phase == "Return" else None,
                  "sample": sample if phase != "BoundedUnsupported" else None,
                  "available": self.available, "committed_pair": self.committed_pair,
                  "paid": self.paid, "attempts": self.attempts, "reached": self.reached, "pairs": self.pairs,
                  "terminal": terminal, "cuts": self.cuts, "structural": self.structural,
                  "allocated": self.next_formation - 1, "seeded_zero": self.seeded_zero}
        if phase == "HostStop":
            projection = {"public_actions": [], "later_readable_state": {},
                          "stop": {"cause": terminal["stop"]["cause"]}}
            if self.d.observer == "linked-exact":
                projection.update(selected_debit=sample[0], available=sample[1])
            answer["host_projection_line"] = line({"batch": self.o["batch"], "start": self.o["start"],
                "observer": self.d.observer, "kind": "public-projection",
                "private_projection_accesses": [], "projection": projection})
        if terminal is not None and phase in {"HostStop", "WorkCheck", "ConstructionCheck", "Unmatched"}:
            # Source-bounded logical cleanup targets, not a physical O9 proof or a claim about wire.
            announce = (terminal.get("current_operands", []) or terminal.get("incoming", []))
            dropped = [{"owner_site": terminal["site"], **t} for t in reversed(announce)]
            holders = [(f["open_order"], f["site"], f["obtained"]) for f in terminal["pending"]]
            holders += [(t["open_order"], t["site"], [t]) for t in terminal["owning"]]
            for _, site, xs in sorted(holders, reverse=True):
                dropped.extend({"owner_site": site, **t} for t in reversed(xs))
            answer["logical_unwind_targets"] = dropped
        return answer


class Jump(Exception):
    def __init__(self, call, values, activation, origin, supplier):
        self.call, self.values, self.activation = call, values, activation
        self.origin, self.supplier = origin, supplier


def evaluate(offer, observer="linked-exact"):
    """Return a finite logical record; inspect phase and detail before using it."""
    try:
        demand(observer in {"ordinary", "linked-exact"}, "unknown observer")
        o = normalize(offer)
        d = Document(o, observer)
    except Boundary as b:
        return {"phase": b.phase, "detail": b.reason,
                "model_exit": 2 if b.phase in {"DocumentError", "B14"} else None,
                "paid": [], "sample": None, "reached": [], "pairs": []}
    except (KeyError, TypeError, IndexError, ValueError, UnicodeError) as err:
        return {"phase": "DocumentError", "detail": str(err),
                "model_exit": 2, "paid": [], "sample": None, "reached": [], "pairs": []}
    except RecursionError:
        return {"phase": "BoundedUnsupported", "detail": "desk static walk cap",
                "model_exit": None, "paid": [], "sample": None, "reached": [], "pairs": []}
    if d.grounds:
        answer = {"phase": "PreEntry", "detail": d.grounds[0]["cause"] if len(d.grounds) == 1 else
                  "multiple independent grounds", "grounds": d.grounds, "ground_count": len(d.grounds),
                  "model_exit": 0 if len(d.grounds) == 1 else 2, "paid": [], "sample": None,
                  "reached": [], "pairs": []}
        if len(d.grounds) == 1:
            answer["preentry_line"] = line({"batch": o["batch"], "start": o["start"],
                "observer": observer, "kind": "pre-entry", "report": d.grounds[0]})
        return answer
    try:
        return Run(d).result()
    except Boundary as b:
        return {"phase": b.phase, "detail": b.reason, "model_exit": None,
                "paid": [], "sample": None, "reached": [], "pairs": []}
