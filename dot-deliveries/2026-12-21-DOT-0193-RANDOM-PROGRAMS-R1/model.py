"""Card 0193: corrected bounded logical evaluator; no native or wire claim."""
from collections import Counter, defaultdict
from dataclasses import dataclass

BUILTINS = {"option": 2, "order": 3, "truth": 2}
E3_DI = "e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e"
EMPTY = ("t", ())
NONE = ("c", "option", 2, 0, EMPTY)
ROWS = (
    "top.entry", "literal.read", "local.read", "let", "arguments.order", "call.ordinary",
    "return.transfer.propagate", "tuple.form", "case.form", "choice.admission",
    "choice.analysis", "analysis.mapped", "analysis.else", "analysis.outside",
    "match.heads", "match.unmatched", "match.unreached", "tail.self",
    "add.natural", "add.wrong-kind", "sub.natural", "sub.wrong-kind",
    "compare.different-width", "compare.same-width", "compare.wrong-kind",
    "get.tuple-natural", "get.inside", "get.outside", "get.wrong-kind", "length.tuple", "length.wrong-kind",
    "divmod.funded", "divmod.short", "divmod.zero", "divmod.wrong-kind",
    "hold.work", "hold.full", "cut.work", "cut.construction",
    "schedule.before-quote", "schedule.hold", "schedule.commit",
    "linked.commit", "linked.end", "outcome.return", "outcome.failure", "outcome.stop",
    "get.last-legal-index", "get.first-illegal-index", "get.empty",
    "get.header-only", "get.index-under-hold",
)
E3_WHATS = {"local", "literal", "let", "call", "tuple", "case", "case_of", "prim", "length", "get"}
B8_WHATS = {"local", "literal", "prim"}
ADMISSION = (
    "missing-required-grant", "visit-zero", "unknown-occurrence", "structural-selection",
    "unadmitted-handle", "built-in-choice-redeclared", "duplicate-choice-declaration",
    "choice-descriptor-outside-program", "root-case-number-out-of-range",
    "undeclared-choice", "case-number-out-of-range", "undeclared-analysis-choice",
    "duplicate-branch-number", "branch-number-out-of-range", "incomplete-case-coverage",
    "empty-rule-definition", "rule-head-arity", "duplicate-pattern-variable",
    "undeclared-pattern-choice", "pattern-alternative-out-of-range", "missing-operation-row",
    "live-operand-analysis",
)
MUTANTS = {
    1: "omit literal toll", 2: "omit local toll", 3: "price structural let",
    4: "forward initializer instead of let body", 5: "reverse written argument evaluation",
    6: "double charge call entry", 7: "deduplicate tuple field contributions",
    8: "omit construction on interning hit", 9: "recurse into case argument contribution",
    10: "outside analysis takes else", 11: "use ordinal as written branch position",
    12: "regroup constructor heads before generic heads",
    13: "empty constructor pattern ignores payload", 14: "discard committed unmatched debit",
    15: "sample terminal availability", 16: "early abstract arithmetic sizing",
    17: "retain old physical tail frame", 18: "reuse old logical activation slot",
    19: "collapse equal argument positions in grouped binding evidence",
    20: "read abstract subject payload before testing matched tag",
    21: "omit the last legal tuple index",
}
HEAVY = {11, 16, 17, 18, 20}


@dataclass(frozen=True)
class Caps:
    sites: int = 64
    depth: int = 12
    frames: int = 12
    pool: int = 16
    bits: int = 8
    events: int = 256


class Check(Exception):
    pass


class Limit(Check):
    pass


class End(Exception):
    def __init__(self, outcome):
        self.outcome = outcome


class Jump(Exception):
    def __init__(self, arguments, site, origin):
        self.arguments, self.site, self.origin = arguments, site, origin


def require(test, why):
    if not test:
        raise Check(why)


def natural(n):
    return type(n) is int and n >= 0


def bits(n):
    return max(1, n.bit_length())


def h(value):
    return bits(value) if natural(value) else 1


def is_t(value):
    return not natural(value) and value[0] == "t"


def is_c(value):
    return not natural(value) and value[0] == "c"


def rendered(value):
    if natural(value):
        return value
    if is_t(value):
        return ["tuple", [rendered(v) for v in value[1]]]
    return ["case", value[1], value[2], value[3], rendered(value[4])]


class Admission:
    """Whole-written validation and an independent grounds count in the model domain."""
    def __init__(self, doc, caps):
        self.doc = doc
        self.caps = caps
        self.profile = doc["context"]["descriptors"]["profile"]
        self.e3 = self.profile in ("a3a-pair", "a3b-pair")
        require(self.e3 or self.profile == "b8-pair", "study profile")
        self.program = doc["program"]["definitions"]
        self.entry = doc["program"]["entry"]
        self.literal_roots = []
        self.static_grounds = []
        self.pool = {}
        self.limit(len(doc["pool"]) <= caps.pool, "catalogue entries")
        self.limit(sum(len(q["sites"]) for q in self.program.values()) <= caps.sites, "written sites")
        self.require_document_shape()
        self.resolve_pool()
        self.read_declarations()
        self.resolve_program()
        self.read_roots()

    @staticmethod
    def limit(test, why):
        if not test:
            raise Limit(why)

    @staticmethod
    def name(s):
        return isinstance(s, str) and bool(s) and "." not in s

    def require_document_shape(self):
        d = self.doc
        require(d["context"]["export"] == "b" and d["context"]["scope"] == "serial-root", "scope/export")
        require(len(d["offered"]) == 1 and self.entry in self.program, "one offered handle, defined entry")
        require("root" in self.program[self.entry] and len(self.program[self.entry]["parameters"]) == 1, "plain unary entry")
        require(all(k in ("W", "C") and natural(v) for k, v in d["grant"].items()), "grant syntax")
        s = d["selection"]
        require(len(s) == 3 and all(isinstance(x, str) for x in s[:2]) and natural(s[2]), "selection syntax")
        if self.e3:
            require(not set(d).intersection({"fixture_key", "statement", "result_maps", "reading", "admission_mode", "rule_mode", "guard_mode"}), "E3 envelope")
        else:
            require("fixture_key" in d and d["admission_mode"] == "program-choice-roots", "B8 envelope")
        require(isinstance(d["builtin_pool"], list), "reserved root vector")
        require(all(i in d["pool"] for i in list(d["admissions"].values()) + d["builtin_pool"]), "dangling catalogue label")

    def resolve_pool(self):
        active = set()
        raw = self.doc["pool"]
        # Height is measured in catalogue occurrences, leaf height = 1.
        # Expanded occurrence size accounts for repeated outgoing positions
        # before taking any structural hashes of the resolved immutable value.
        stats = {}
        limit = self.caps.events * self.caps.pool

        def visit(key, depth):
            self.limit(depth <= self.caps.depth, "catalogue depth")
            require(key in raw and key not in active, "bad catalogue reference/cycle")
            if key in self.pool:
                height, _ = stats[key]
                self.limit(depth + height - 1 <= self.caps.depth, "catalogue depth")
                return self.pool[key]
            active.add(key)
            v = raw[key]
            height, size = 1, 1

            def child(label):
                nonlocal height, size
                result = visit(label, depth + 1)
                child_height, child_size = stats[label]
                height = max(height, 1 + child_height)
                size += child_size
                self.limit(size <= limit, "catalogue expanded-content budget")
                return result

            if natural(v):
                value = v
            elif v[0] == "natural":
                require(len(v) == 3 and natural(v[1]) and v[1] >= 1 and len(v[2]) == v[1]
                        and set(v[2]) <= {"0", "1"} and (v[1] == 1 or v[2][-1] == "1"), "binary natural")
                self.limit(v[1] <= self.caps.bits, "catalogue natural bits")
                value = int(v[2][::-1], 2)
            elif v[0] == "tuple":
                require(len(v) == 2, "tuple catalogue entry")
                value = ("t", tuple(child(i) for i in v[1]))
            else:
                require(v[0] == "case" and len(v) == 5 and self.name(v[1])
                        and natural(v[2]) and natural(v[3]), "case catalogue entry")
                value = ("c", v[1], v[2], v[3], child(v[4]))
            if natural(value):
                self.limit(bits(value) <= self.caps.bits, "catalogue natural bits")
            self.limit(depth + height - 1 <= self.caps.depth, "catalogue depth")
            active.remove(key)
            self.pool[key] = value
            stats[key] = height, size
            return value

        for k in raw:
            visit(k, 1)
        require(len(set(self.pool.values())) == len(self.pool), "catalogue contents must be unique")

    def ground(self, category, cause, kind, extra_locus=None, **extras):
        self.static_grounds.append({"category": category, "cause": cause,
            "locus": {"kind": kind, **(extra_locus or {})}, **extras})

    def read_declarations(self):
        written = self.doc["declarations"]
        if isinstance(written, dict):
            written = list(written.items())
        counts = Counter(k for k, _ in written)
        self.choices = dict(BUILTINS)
        declared = set()
        for pos, (k, n) in enumerate(written):
            require(self.name(k) and natural(n), "declaration syntax")
            if k in BUILTINS:
                self.ground("admission", "built-in-choice-redeclared", "declaration", {"declaration_position": pos}, choice=k)
            if k in declared:
                self.ground("admission", "duplicate-choice-declaration", "declaration", {"declaration_position": pos}, choice=k)
            if k not in BUILTINS and counts[k] == 1:
                self.choices[k] = n
            else:
                self.choices.pop(k, None)
            declared.add(k)
        self.ambiguous = {k for k, c in counts.items() if c > 1 or k in BUILTINS}

    def pattern(self, pat, d, rid, pno, depth, seen):
        self.limit(depth < self.caps.depth, "pattern depth")
        locus = {"definition": d, "rule": rid, "parameter_position": pno, "payload_depth": depth}
        if pat[0] == "var":
            name = pat[1]
            require(len(pat) == 2 and self.name(name), "variable pattern")
            if name in seen:
                self.ground("admission", "duplicate-pattern-variable", "rule-head", locus, variable=name)
            seen.add(name)
            return
        require(pat[0] == "con" and len(pat) == 4 and len(pat[3]) <= 1
                and self.name(pat[1]) and natural(pat[2]), "constructor pattern")
        if pat[1] not in self.choices and pat[1] not in self.ambiguous:
            self.ground("admission", "undeclared-pattern-choice", "rule-head", locus, choice=pat[1])
        elif pat[1] in self.choices and pat[2] >= self.choices[pat[1]]:
            self.ground("admission", "pattern-alternative-out-of-range", "rule-head", locus,
                        choice=pat[1], alternative=pat[2], count=self.choices[pat[1]])
        if pat[3]:
            self.pattern(pat[3][0], d, rid, pno, depth + 1, seen)

    @staticmethod
    def children(n):
        op = n[0]
        if op in ("local", "literal"):
            return []
        if op in ("let", "get"):
            return n[1:]
        if op == "call" or op == "prim":
            return n[2]
        if op == "tuple":
            return n[1]
        if op in ("case", "length"):
            return n[-1:]
        return [n[1], *(r[1] for r in n[3]), *([] if n[4] is None else [n[4]])]

    def resolve_program(self):
        for d, definition in self.program.items():
            sites, params = definition["sites"], definition["parameters"]
            require(self.name(d) and all(self.name(p) for p in params) and len(params) == len(set(params))
                    and bool(params) and not set(params) & set(sites)
                    and all(self.name(s) and s != "entry" for s in sites), "definition identities")
            ruled = "rules" in definition
            require(("root" in definition) != ruled, "one definition form")
            require(not ruled or self.e3, "B8 ruled definitions outside study")
            roots = []
            if ruled:
                if self.profile == "a3a-pair":
                    self.ground("profile", "missing-operation-row", "definition", {"definition": d},
                                operation="rule-selection", profile=self.profile)
                if not definition["rules"]:
                    self.ground("admission", "empty-rule-definition", "definition", {"definition": d})
                for i, rule in enumerate(definition["rules"]):
                    names = set()
                    if len(rule["patterns"]) != len(params):
                        self.ground("admission", "rule-head-arity", "rule-head", {"definition": d, "rule": i},
                                    expected=len(params), observed=len(rule["patterns"]))
                    for j, pat in enumerate(rule["patterns"], 1):
                        self.pattern(pat, d, i, j, 0, names)
                    roots.append((rule["body"], tuple(f"{d}.r{i}.{n}" for n in sorted(names))))
            else:
                roots.append((definition["root"], tuple(f"{d}.{p}" for p in params)))

            seen_sites = set()
            def walk(s, bindings, depth):
                self.limit(depth <= self.caps.depth, "written tree depth")
                require(s in sites and s not in seen_sites, "site tree")
                seen_sites.add(s)
                n = sites[s]
                op = n[0]
                require(op in (E3_WHATS if self.e3 else B8_WHATS), "form outside study route")
                count_fields = {"local": 2, "literal": 2, "let": 3, "call": 3, "tuple": 2,
                                "case": 4, "case_of": 5, "prim": 3, "length": 2, "get": 3}
                require(len(n) == count_fields[op], "node syntax")
                loc = {"definition": d, "occurrence": s}
                if op == "literal":
                    require(n[1] in self.pool, "literal reference")
                    self.literal_roots.append((n[1], "literal", {**loc, "reference": n[1], "site": d + "." + s}))
                elif op == "local":
                    require(bindings.count(n[1]) == 1, "local scope")
                elif op == "let":
                    walk(n[1], bindings, depth + 1)
                    walk(n[2], bindings + (f"{d}.{s}",), depth + 1)
                    return
                elif op == "call":
                    require(n[1] in self.program and len(n[2]) == len(self.program[n[1]]["parameters"]), "call arity")
                elif op == "case":
                    require(self.name(n[1]) and natural(n[2]), "case syntax")
                    if n[1] not in self.choices and n[1] not in self.ambiguous:
                        self.ground("admission", "undeclared-choice", "constructor", loc, choice=n[1], alternative=n[2])
                    elif n[1] in self.choices and n[2] >= self.choices[n[1]]:
                        self.ground("admission", "case-number-out-of-range", "constructor", loc,
                                    choice=n[1], alternative=n[2], count=self.choices[n[1]])
                elif op == "case_of":
                    name = n[2]
                    require(self.name(name), "analysis choice syntax")
                    if self.profile == "a3a-pair":
                        self.ground("profile", "missing-operation-row", "occurrence", loc, operation="analysis", profile=self.profile)
                    if name not in self.choices and name not in self.ambiguous:
                        self.ground("admission", "undeclared-analysis-choice", "occurrence", loc, choice=name)
                    used = set()
                    count = self.choices.get(name)
                    walk(n[1], bindings, depth + 1)
                    for pos, (j, b) in enumerate(n[3]):
                        require(natural(j), "branch ordinal")
                        args = {"choice": name, "position": pos, "alternative": j}
                        if count is not None:
                            args["count"] = count
                        if j in used:
                            self.ground("admission", "duplicate-branch-number", "occurrence", loc, **args)
                        if count is not None and j >= count:
                            self.ground("admission", "branch-number-out-of-range", "occurrence", loc, **args)
                        used.add(j)
                        walk(b, bindings + (f"{d}.{s}.b{pos}",), depth + 1)
                    if n[4] is not None:
                        walk(n[4], bindings, depth + 1)
                    elif count is not None and sum(j < count for j in used) != count:
                        self.ground("admission", "incomplete-case-coverage", "occurrence", loc)
                    return
                elif op == "prim":
                    allowed = ("add", "sub", "compare") if self.e3 else ("divmod", "compare")
                    require(n[1] in allowed and len(n[2]) == 2, "primitive for route")
                children = self.children(n)
                if op == "prim" and children[0] == children[1]:
                    children = children[:1]
                for t in children:
                    walk(t, bindings, depth + 1)

            for r, bindings in roots:
                walk(r, bindings, 1)
            require(len(seen_sites) == len(sites), "unreachable written site")
        s = self.doc["context"]["schedule"]
        if s != "no-external-interruption":
            k = s["selection"]
            require(set(s) == {"selection", "after", "cause"} and self.selection_kind(k) == "priced"
                    and natural(k[2]) and k[2] > 0 and s["after"] in ("before-quote", "hold", "commit")
                    and isinstance(s["cause"], str), "schedule selection")

    def read_roots(self):
        d = self.doc
        roots = list(self.literal_roots)
        handle = d["offered"][0]
        ref = d["admissions"].get(handle)
        if ref is not None:
            roots.insert(0, (ref, "input", {"handle": handle, "reference": ref}))
        roots += [(r, "builtin", {"reference": r}) for r in d["builtin_pool"]]
        self.rooted = set()
        # Study limits on graph size/depth imply bounded traversal; enforce a
        # separate local proof bound rather than re-create production walk tooling.
        visits = 0
        def walk(label, root_locus, loc, path):
            nonlocal visits
            visits += 1
            self.limit(visits <= self.caps.events * self.caps.pool, "study root-walk budget")
            self.rooted.add(label)
            raw, value = d["pool"][label], self.pool[label]
            if is_t(value):
                for child in raw[1]:
                    walk(child, root_locus, loc, path + [child])
            if is_c(value):
                _, name, n, j, _ = value
                extra = dict(alternative=j, catalogue_reference=label, choice=name, count=n, path=path)
                if name not in self.ambiguous and self.choices.get(name) != n:
                    self.ground("admission", "choice-descriptor-outside-program", root_locus, loc, **extra)
                if j >= n:
                    self.ground("admission", "root-case-number-out-of-range", root_locus, loc, **extra)
                walk(raw[4], root_locus, loc, path + [raw[4]])
        for root, kind, loc in roots:
            walk(root, kind, loc, [root])
        if not self.e3:
            # B8 PROGRAM-INPUT § B8 installs compounds only from these roots.
            # E3's separate builtin fallback is not a licence for B8.
            installed = [self.pool[k] for k in self.rooted]
            require(EMPTY in installed and NONE in installed, "B8 constants must be installed from roots")

    def selection_kind(self, selection):
        d, s, _ = selection
        if d not in self.program:
            return "unknown"
        if s == "entry":
            return "priced" if d == self.entry else "structural"
        return ("unknown" if s not in self.program[d]["sites"] else
                "structural" if self.program[d]["sites"][s][0] in ("let", "case_of") else "priced")

    def grounds(self, observer):
        d = self.doc
        grounds = list(self.static_grounds)
        def add(category, cause, kind, **locus):
            grounds.append({"category": category, "cause": cause, "locus": {"kind": kind, **locus}})
        if set(d["grant"]) != {"W", "C"}:
            add("configuration", "missing-required-grant", "export", export=d["context"]["export"])
        if d["offered"][0] not in d["admissions"]:
            add("admission", "unadmitted-handle", "handle", admission_map=d["context"]["admission_map"], offered=d["offered"])
        if observer == "linked-exact":
            s = d["selection"]
            k = self.selection_kind(s)
            if s[2] == 0:
                add("configuration", "visit-zero", "selection", selection=s)
            if k == "unknown":
                add("configuration", "unknown-occurrence", "selection", selection=s)
            elif k == "structural":
                add("admission", "structural-selection", "selection", selection=s)
        return grounds

    def live_screen(self):
        defs = {self.entry}
        pending = [self.entry]
        while pending:
            name = pending.pop()
            definition = self.program[name]
            sites = definition["sites"]
            if "root" in definition:
                stack = [definition["root"]]
            else:
                stack = []
                for rule in definition["rules"]:
                    stack.append(rule["body"])
                    if all(p[0] == "var" for p in rule["patterns"]):
                        break
            while stack:
                n = sites[stack.pop()]
                op = n[0]
                if op == "call" and n[1] not in defs:
                    defs.add(n[1])
                    pending.append(n[1])
                if op in ("prim", "get", "length"):
                    for t in self.children(n):
                        while sites[t][0] == "let":
                            t = sites[t][2]
                        if sites[t][0] == "case_of":
                            return "live-operand-analysis"
                stack.extend(self.children(n))
        return None


class Run:
    """Small exact interpreter. Values are immutable; returned origin is a Commit serial."""
    def __init__(self, admission, observer, mutant=0, evidence=True):
        self.adm = admission
        self.doc = adm_doc = admission.doc
        self.observer, self.mut = observer, mutant
        self.initial = (adm_doc["grant"]["W"], adm_doc["grant"]["C"])
        self.W, self.C = self.initial
        self.selected = tuple(adm_doc["selection"])
        self.sample = None
        self.schedule = adm_doc["context"]["schedule"]
        self.events = []
        self.steps = []
        self.reached = Counter()
        self.decided = Counter()
        self.visits = Counter()
        self.serial = 0
        self.activations = 1
        self.assigned = set()
        self.name_index = {}
        self.formed = 0
        self.evidence = evidence
        self.analysis_pending = []
        self.analysis_cuts = []
        self.pending_positions = []
        self.none_origins = {}
        for k, value in admission.pool.items():
            if natural(value) or k in admission.rooted:
                self.name_index[value] = ["canonical", "natural-zero"] if value == 0 else ["pool", k]
        if admission.e3:
            self.name_index.setdefault(EMPTY, ["builtin", "empty-tuple"])
            self.name_index.setdefault(NONE, ["builtin", "none"])
        else:
            require(EMPTY in self.name_index and NONE in self.name_index, "B8 constants not installed")
        self.mark("choice.admission", True)

    def avail(self):
        return [self.W, self.C]

    def paid(self):
        return [self.initial[0] - self.W, self.initial[1] - self.C]

    def mark(self, row, decided=False):
        self.reached[row] += 1
        if decided:
            self.decided[row] += 1

    def step(self, row, data=None, decide=True):
        self.mark(row, decide)
        if self.evidence:
            self.steps.append([row, data])

    def visit(self, d, s):
        self.visits[d, s] += 1
        if sum(self.visits.values()) > self.adm.caps.events:
            raise Limit("reached-site cap")
        return self.visits[d, s]

    def scheduled(self, here, stage):
        return (self.schedule != "no-external-interruption" and
                tuple(self.schedule["selection"]) == here and self.schedule["after"] == stage)

    def host(self, e, stage, outstanding):
        self.mark("schedule." + stage, True)
        e.update(phase="HostStop", after=stage, outstanding_at_stop=list(outstanding),
                 released=list(outstanding), paid_prefix=self.serial, paid=self.paid())
        raise End({"kind": "stop", "cause": self.schedule["cause"], "boundary": stage,
                   "site": e["site"]})

    def start_event(self, d, s, act, op, depth, physical):
        visit = self.visit(d, s)
        e = {"site": [d,s,visit], "activation": act, "logical_depth": depth, "physical_depth_model": physical,
             "kind": op, "phase": "BeforeQuote", "prefix_before": self.serial,
             "available_before": self.avail(), "debit": [0,0], "fragments": []}
        self.events.append(e)
        if self.scheduled((d,s,visit), "before-quote"):
            if op in ("top.entry", "literal.read", "local.read", "call.ordinary", "tuple.form", "case.form"):
                self.mark(op)
                e["row"] = op
            self.host(e, "before-quote", (0,0))
        return e

    def name_form(self, value):
        if value in self.name_index:
            return False
        self.formed += 1
        self.name_index[value] = ["formed", self.formed]
        return True

    def event(self, e, row, w, price_c, result, *, construct=False, work_size=None, before=None,
              formed_fields=(), accesses=(), quote=None):
        self.mark(row)
        e.update(row=row, requested_work=w, fragments=["Quote"])
        if before is not None:
            before(e)
        if quote is not None:
            e["quote_evidence"] = quote
        if work_size is not None:
            e["fragments"].append("WorkCheck")
            if self.W < w:
                lo, hi = work_size
                e["construction_width_enclosure"] = [lo,hi]
                image = [max(0,lo-self.C), max(0,hi-self.C)]
                e["construction_deficit_image"] = image
                status = "sufficient" if image[1] == 0 else "short" if image[0] > 0 else "undetermined"
                e["construction_status"] = status
                e["deficit_binding"] = [self.adm.profile, row, e["site"], quote, self.C]
                e["deficits"] = [w - self.W, image[0] if image[0] == image[1] else None]
                e["phase"] = "WorkCheck"
                if self.mut == 16:
                    e["fragments"].insert(1, "AbstractSizeRead")
                    e["abstract_early_actual_width"] = price_c()
                self.decided[row] += 1
                self.mark("cut.work", True)
                raise End({"kind":"stop", "axis":"work", "site":e["site"]})
            self.mark("hold.work", True)
            e["fragments"] += ["WorkHold", "SizePass", "ConstructionCheck"]
            c = price_c()
        else:
            c = price_c
            # Evidence is keyed by source row, not by a numerical coincidence
            # of the invoices. B8's closed wrong-kind dispatch has its own row.
            work_only = row in {
                "top.entry", "literal.read", "local.read", "call.ordinary",
                "get.tuple-natural", "get.wrong-kind", "length.wrong-kind",
            } or (self.adm.profile == "b8-pair" and row in {"compare.wrong-kind", "divmod.wrong-kind"})
            require(not work_only or c == 0, "nonzero construction on work-only row")
            e["fragments"].append("WorkCheck" if work_only else "PairCheck")
        if self.mut == 8 and construct and c and self.W >= w:
            val = result()
            if val in self.name_index:
                c = 0
        e["requested"] = [w,c]
        e["deficits"] = [max(0,w-self.W), max(0,c-self.C)]
        self.decided[row] += 1
        if self.W < w or self.C < c:
            axis = "work" if self.W < w else "construction"
            if work_size is not None:
                e["fragments"].append("ReleaseWork")
                e["released"] = [w,0]
            e["phase"] = e["fragments"][-2] if work_size is not None else e["fragments"][-1]
            self.mark("cut." + axis, True)
            raise End({"kind":"stop", "axis":axis, "site":e["site"]})
        self.mark("hold.full", True)
        e["fragments"].append("FullHold")
        if self.scheduled(tuple(e["site"]), "hold"):
            e["fragments"] += ["HostStop", "Release"]
            self.host(e, "hold", (w,c))
        value = result()
        e["fragments"].extend(["Stage", "Commit"])
        if construct:
            for v in formed_fields:
                self.name_form(v() if callable(v) else v)
            e["interned"] = not self.name_form(value)
        # The model's value bindings/publication and debit become current here.
        self.W -= w
        self.C -= c
        self.serial += 1
        e.update(phase="Commit", debit=[w,c], available_after=self.avail(), commit=self.serial)
        if accesses:
            e["abstract_accesses"] = list(accesses)
        if value is not None:
            e["value_ref"] = self.name_index.get(value)
        if tuple(e["site"]) == self.selected:
            self.sample = {"selected_debit":[w,c], "available":self.avail()}
        if self.scheduled(tuple(e["site"]), "commit"):
            self.host(e, "commit", (0,0))
        return value, self.serial

    def child_positions(self, d, parent, nodes, env, act, depth, physical, *, field_contributions=False):
        self.mark("arguments.order")
        ans = [None] * len(nodes)
        obtained = []
        order = range(len(nodes))
        if self.mut == 5:
            order = reversed(order)
        for i in order:
            self.step("argument-position", [d, parent, nodes[i], i + 1, act])
            try:
                val,origin = ans[i] = self.expr(d, nodes[i], env, act, depth, physical)
            except End as err:
                self.pending_positions.append({"position":i+1,"parent":[d,parent,act],
                    "obtained":sorted(obtained,key=lambda o:o["position"]), "end":err.outcome["kind"]})
                raise
            evidence = {"position":i+1,"ref":self.name_index[val],"producer":origin}
            if field_contributions:
                evidence["saved_contribution"] = h(val)
            if val==NONE and origin in self.none_origins:
                evidence["structural_origin"] = self.none_origins[origin]
            obtained.append(evidence)
            self.step("argument-obtained", [d,parent,act,evidence])
        if nodes:
            self.decided["arguments.order"] += 1
        return ans

    def binary(self, e, op, pair):
        vals = [v for v,_ in pair]
        x,y = vals
        met = {"operand_refs":[self.name_index[v] for v in vals],
               "origins":[o for _,o in pair], "contributions":[h(x),h(y)]}
        if not (natural(x) and natural(y)):
            require(self.adm.e3 or all(natural(v) or is_t(v) or v == NONE for v in vals), "B8 wrong-kind trial scope")
            return self.event(e, op+".wrong-kind", h(x)+h(y)+1, 0, lambda: NONE, quote=met)
        a,b = bits(x),bits(y)
        m,p = max(a,b),bits(2*(a+b+2))
        if op == "compare":
            width_row = "different-width" if a != b else "same-width"
            return self.event(e, "compare."+width_row, a+b+4+4*p+(2*a if a == b else 0), 2,
                              lambda: ("c","order",3,0 if x<y else 1 if x==y else 2,EMPTY),
                              construct=True, accesses=("high-to-low-digits",) if a == b else (), quote=met)
        if op == "add" or op == "sub":
            if op == "add":
                w = a+b+3*(m+1)+4*p
                size = (a+1, a+1) if a == b and a >= 2 else (m,m+1)
                fn = lambda: x+y
            else:
                w = a+b+a+4*p+2*(m+1)
                size = ((1,1) if a < b else (1,max(1,a-1)) if a == b else
                        (1,a) if a == b+1 else (a-1,a))
                fn = lambda: max(0,x-y)
            return self.event(e, op+".natural", w, lambda: bits(fn()), fn, construct=True,
                              work_size=size, accesses=("funded-digit-measure",), quote=met)
        assert op == "divmod" and not self.adm.e3
        if y == 0:
            require(0 in self.name_index, "B8 zero needs admitted canonical zero")
            return self.event(e, "divmod.zero", a+b+4, 3, lambda: ("t",(0,x)),
                              construct=True, quote=met)
        r_bound = 3+max(1,a-b+1)+min(a,b)
        def q():
            return x//y
        def r():
            return x%y
        def fn():
            return ("t", (q(), r()))
        if a < b:
            return self.event(e, "divmod.short", a+b+3*r_bound+8*p, a+4, fn,
                              construct=True, formed_fields=(q,r), quote=met)
        w = a+b+3*r_bound+b+1+8*p+8*a*(b+1)
        size = (a+4,a+4) if b == 1 else (5,r_bound)
        return self.event(e, "divmod.funded", w, lambda: 3+bits(q())+bits(r()), fn,
                          construct=True, formed_fields=(q,r), work_size=size,
                          accesses=("funded-long-division-measure",), quote=met)

    def analysis(self, d, s, n, env, act, depth, physical, tail):
        visit = self.visit(d,s)
        self.mark("choice.analysis")
        loc = [d,s,visit,act]
        self.analysis_pending.append(loc)
        self.step("analysis-enter", loc)
        try:
            v, origin = self.expr(d,n[1],env,act,depth,physical)
        except End as err:
            if err.outcome["kind"] == "stop":
                self.analysis_cuts.append(loc)
            raise
        finally:
            self.analysis_pending.pop()
        good = is_c(v) and v[1:3] == (n[2],self.adm.choices[n[2]])
        reads = ["tag"]
        if self.mut == 20 and is_c(v):
            reads.insert(0, "payload")
        for pos, (j, body) in enumerate(n[3]):
            if good and j == v[3]:
                if self.mut == 11 and v[3] < len(n[3]):
                    pos = v[3]
                    body = n[3][pos][1]
                reads.append("payload")
                self.step("analysis.mapped", [loc,pos,reads,origin])
                self.decided["choice.analysis"] += 1
                return self.expr(d,body,{**env, f"{d}.{s}.b{pos}":(v[4],origin)},act,depth,physical,tail)
        if good or (self.mut == 10 and n[4] is not None):
            assert n[4] is not None
            self.step("analysis.else", [loc,reads,origin])
            self.decided["choice.analysis"] += 1
            return self.expr(d,n[4],env,act,depth,physical,tail)
        self.none_origins[origin] = {"kind":"analysis-none","site":loc}
        self.step("analysis.outside", [loc,reads,{"value_origin":self.none_origins[origin],"supplying_payment":origin}])
        self.decided["choice.analysis"] += 1
        return NONE, origin

    def matcher(self, pat, v, origin, bindings, observations):
        if pat[0] == "var":
            bindings[pat[1]] = (v,origin)
            return True
        good = is_c(v) and v[1:4] == (pat[1],self.adm.choices[pat[1]],pat[2])
        if self.mut == 20 and is_c(v):
            observations.append("payload")
        observations.append("tag")
        if not good:
            return False
        if self.mut != 13 or pat[3]:
            observations.append("payload")
        if not pat[3]:
            return self.mut == 13 or v[4] == EMPTY
        return self.matcher(pat[3][0],v[4],origin,bindings,observations)

    def body(self, d, args, act, depth, physical, incoming):
        if depth > self.adm.caps.frames:
            raise Limit("logical frame cap")
        definition = self.adm.program[d]
        creator = incoming
        while True:
            if "root" in definition:
                root = definition["root"]
                bindings = dict(zip((f"{d}.{x}" for x in definition["parameters"]),args))
            else:
                self.mark("match.heads")
                rules = list(enumerate(definition["rules"]))
                if self.mut == 12:
                    rules.sort(key=lambda row: all(p[0] == "var" for p in row[1]["patterns"]))
                failed_heads = []
                for j, rule in rules:
                    tmp = {}
                    partial = []
                    failing_position = None
                    for pos, (p,(v,origin)) in enumerate(zip(rule["patterns"],args),1):
                        seen = []
                        ok = self.matcher(p,v,origin,tmp,seen)
                        partial.append([pos,seen,ok])
                        if not ok:
                            failing_position = pos
                            break
                    if failing_position is None:
                        self.step("match.selected", [d,act,j,failed_heads,partial])
                        if self.mut == 19:
                            have = []
                            for val,origin in args:
                                if val not in have:
                                    have.append(val)
                            self.step("match.retained_positions", [len(have),act])
                        else:
                            self.step("match.retained_positions", [len(args),act])
                        self.decided["match.heads"] += 1
                        bindings = {f"{d}.r{j}.{k}": v for k,v in tmp.items()}
                        root = rule["body"]
                        break
                    failed_heads.append([j,failing_position,partial])
                else:
                    self.decided["match.heads"] += 1
                    self.step("match.unmatched", [d,act,incoming,failed_heads])
                    if self.mut == 14:
                        self.W += 1
                    raise End({"kind":"failure","definition":d,
                               "arguments":[rendered(v) for v,_ in args],"held":[]})
            try:
                return self.expr(d,root,bindings,act,depth,physical,True)
            except Jump as jump:
                old = act
                if self.mut != 18:
                    self.activations += 1
                    act = self.activations
                if self.mut == 17:
                    physical += 1
                self.step("tail.self", [d,old,act,depth,physical,creator,jump.origin,jump.site])
                args = jump.arguments
                incoming = jump.origin

    def arg_check(self, args):
        def before(e):
            orig = [o for _,o in args]
            if not all(isinstance(o,int) and 1 <= o <= self.serial for o in orig):
                raise Check("call has no established producing payment")
            require(len(set(orig)) == len(orig) and not self.assigned.intersection(orig),
                    "call producer reused")
            self.assigned.update(orig)
            e["argument_origins"] = orig
            e["argument_refs"] = [self.name_index[v] for v,_ in args]
            e["structural_value_origins"] = [self.none_origins.get(o) if v==NONE else None for v,o in args]
        return before

    def expr(self,d,s,env,act,depth,physical,tail=False):
        n = self.adm.program[d]["sites"][s]
        op = n[0]
        begin = lambda k: self.start_event(d,s,act,k,depth,physical)
        if op in ("literal","local"):
            row = op+".read"
            e = begin(row)
            if op == "literal":
                value = self.adm.pool[n[1]]
                w = 0 if self.mut == 1 else 1
            else:
                value,_ = env[n[1]]
                w = 0 if self.mut == 2 else 1
            e["resolved_source"] = n[1]
            return self.event(e,row,w,0,lambda:value)
        if op == "let":
            visit = self.visit(d,s)
            self.mark("let")
            val = self.expr(d,n[1],env,act,depth,physical)
            self.step("let-extension", [d,s,visit,act,val[1]])
            self.decided["let"] += 1
            if self.mut == 3:
                self.event(begin("let-extra"),"let-extra",1,0,lambda:None)
            body = self.expr(d,n[2],{**env, f"{d}.{s}":val},act,depth,physical,tail)
            return val if self.mut == 4 else body
        if op == "case_of":
            return self.analysis(d,s,n,env,act,depth,physical,tail)
        if op == "call":
            target = n[1]
            args = self.child_positions(d,s,n[2],env,act,depth,physical)
            e = begin("call.ordinary")
            try:
                _,o = self.event(e,"call.ordinary",1+(self.mut==6),0,lambda:None,before=self.arg_check(args))
            except End as err:
                if e["phase"] == "WorkCheck" and "rules" in self.adm.program[target]:
                    self.step("match.unreached", [target,e["site"],act])
                raise
            if tail and target == d:
                raise Jump(args,e["site"],o)
            self.activations += 1
            self.mark("return.transfer.propagate")
            try:
                v,_ = self.body(target,args,self.activations,depth+1,physical+1,o)
            finally:
                self.decided["return.transfer.propagate"] += 1
            return v,o
        if op == "tuple":
            args = self.child_positions(d,s,n[1],env,act,depth,physical,field_contributions=True)
            e = begin("tuple.form")
            values = tuple(v for v,_ in args)
            j = len(values)
            contributions = values if self.mut != 7 else tuple(dict.fromkeys(values))
            return self.event(e,"tuple.form",sum(map(h,contributions))+j+1,j+1,
                              lambda:("t",values),construct=True,
                              quote={"contributors":[h(v) for v in contributions],"origins":[o for _,o in args]})
        if op == "case":
            v,o = self.expr(d,n[3],env,act,depth,physical)
            e = begin("case.form")
            def contribution(x):
                return contribution(x[4])+2 if self.mut == 9 and is_c(x) else h(x)
            return self.event(e,"case.form",contribution(v)+2,2,
                lambda:("c",n[1],self.adm.choices[n[1]],n[2],v),construct=True,
                quote={"contribution":contribution(v),"origin":o})
        if op == "prim":
            args = self.child_positions(d,s,n[2],env,act,depth,physical)
            return self.binary(begin(n[1]),n[1],args)
        if op == "length":
            v,o = self.expr(d,n[1],env,act,depth,physical)
            e = begin(op)
            if is_t(v):
                j = len(v[1])
                return self.event(e,"length.tuple",1+bits(j),bits(j),lambda:j,construct=True,quote={"origin":o})
            return self.event(e,"length.wrong-kind",h(v)+1,0,lambda:NONE,quote={"origin":o})
        assert op == "get"
        args = self.child_positions(d,s,n[1:],env,act,depth,physical)
        (v,o),(i,p) = args
        e = begin(op)
        pair = {"origins":[o,p]}
        if natural(i) and is_t(v):
            def select():
                j = len(v[1])
                skip = j == 0 or bits(i) > bits(j)
                if j == 0:
                    self.mark("get.empty", True)
                elif i == j - 1:
                    self.mark("get.last-legal-index", True)
                if i == j:
                    self.mark("get.first-illegal-index", True)
                self.mark("get.header-only" if skip else "get.index-under-hold", True)
                inside = not skip and i < j
                if self.mut == 21 and inside and i == j - 1:
                    inside = False
                row = "get.inside" if inside else "get.outside"
                self.mark(row, True)
                e["subrow"] = row
                e["get_position_check"] = ("index-width-or-empty" if skip else "under-hold-index")
                if inside:
                    e["abstract_accesses"] = ["selected-slot"]
                return v[1][i] if inside else NONE
            return self.event(e,"get.tuple-natural",2+bits(i),0,select,quote=pair)
        return self.event(e,"get.wrong-kind",h(v)+h(i)+1,0,lambda:NONE,quote=pair)

    def execute(self):
        d = self.adm.entry
        input_value = self.adm.pool[self.doc["admissions"][self.doc["offered"][0]]]
        try:
            obtained,o = self.event(self.start_event(d,"entry",1,"top.entry",1,1),"top.entry",1,0,lambda: input_value)
            value,_ = self.body(d,[(obtained,o)],1,1,1,None)
            outcome = {"kind":"return", "result":rendered(value)}
        except End as e:
            outcome = e.outcome
        self.mark("outcome."+outcome["kind"],True)
        projection = {"public_actions":[], "later_readable_state":{}}
        if outcome["kind"] == "return":
            projection["result"] = outcome["result"]
        if outcome["kind"] == "failure":
            projection["failure"] = {"payload":{"definition":outcome["definition"],"arguments":outcome["arguments"]},
                                     "held":outcome["held"]}
        if outcome["kind"] == "stop":
            key = "axis" if "axis" in outcome else "cause"
            projection["stop"] = {key:outcome[key]}
        if self.observer == "linked-exact":
            if self.sample is None:
                self.mark("linked.end",True)
                projection.update(selected_debit=[0,0],available=self.avail())
            else:
                self.mark("linked.commit",True)
                projection.update(self.sample)
                if self.mut == 15:
                    projection["available"] = self.avail()
        return {"status":"classified", "outcome":outcome, "paid":self.paid(), "final_available":self.avail(),
                "projection":projection, "events":self.events, "structure":self.steps,
                "analysis_subject_cuts":self.analysis_cuts,"pending_positions":self.pending_positions,
                "coverage":{"reached":dict(self.reached),"decided":dict(self.decided)}}


def evaluate(doc, observer, caps=Caps(), mutant=0, evidence=True):
    if observer not in ("ordinary","linked-exact"):
        raise ValueError("unknown observer")
    try:
        a = Admission(doc,caps)
        gs = a.grounds(observer)
        coverage = {"reached":{"choice.admission":1}, "decided":{}}
        if len(gs) == 1:
            g, = gs
            coverage["reached"][g["cause"]] = 1
            coverage["decided"][g["cause"]] = 1
            return {"status":"pre-entry", "projection":None, "paid":[0,0], "events":[],
                    "report":{"subject":{"kind":"program","program":doc["context"]["program"]},
                              "phase":"pre-entry","detail":g["cause"], **g},
                    "coverage":coverage}
        if gs:
            counts = Counter(g["cause"] for g in gs)
            coverage["reached"].update(counts)
            coverage["decided"].update(counts)
            return {"status":"tool-model", "ground_count":len(gs), "grounds":gs, "paid":[0,0],
                    "projection":None,"events":[],"coverage":coverage}
        cause = a.live_screen()
        if cause:
            coverage["reached"][cause] = coverage["decided"][cause] = 1
            return {"status":"tool-model","cause":cause,"paid":[0,0],"projection":None,"events":[],"coverage":coverage}
        return Run(a,observer,mutant,evidence).execute()
    except Limit as e:
        return {"status":"bounded-unclassified", "reason":str(e), "projection":None}
    except Check as e:
        return {"status":"domain-unclassified", "reason":str(e), "projection":None}
