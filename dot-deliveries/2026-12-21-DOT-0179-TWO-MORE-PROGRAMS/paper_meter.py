"""Card 0179 bounded meter, adapted from the sealed 0176 author meter."""
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
import sys


MAX_FRAMES = 64
MAX_EVAL_REACH = 500_000
MAX_BYTES = 1_048_576
MAX_SITES = 4096
MAX_VALUES = 50_000
PROGRAM_MODES = {"returned", "allowance-stop", "CAPPED"}
DEFAULT_ENTRY_SLOT = "<top-entry>"
ALLOWED = {"local", "literal", "call", "let", "tuple", "case", "case_of", "get", "prim", "length"}
STRUCTURAL = {"let", "case_of"}
NO_RESULT = object()


@dataclass(frozen=True)
class Tag:
    choice: str
    case: int
    payload: object


@dataclass(frozen=True)
class Produced:
    value: object
    supplying_commit: int | None


@dataclass(frozen=True)
class Jump:
    arguments: tuple
    activation: int


class Refusal(Exception):
    def __init__(self, item):
        self.item = item


class Cap(Exception):
    pass


class BadDocument(ValueError):
    pass


def require(ok, reason):
    if not ok:
        raise BadDocument(reason)


def is_nat(x):
    return type(x) is int and x >= 0


def bits(n):
    return max(1, n.bit_length())


def contribution(v):
    return bits(v) if is_nat(v) else 1


EMPTY = ()
NONE = Tag("option", 0, EMPTY)


def is_name(n):
    return type(n) is str and re.fullmatch(r"[a-zA-Z0-9_-]+", n) is not None


def fresh_members(pairs):
    a = {}
    for k, v in pairs:
        require(k not in a, "duplicate JSON member")
        a[k] = v
    return a


def load(path):
    with path.open("rb") as h:
        raw = h.read(MAX_BYTES + 1)
    require(len(raw) <= MAX_BYTES, "author document byte cap")
    require(not raw.startswith(b"\xef\xbb\xbf"), "unexpected BOM")
    require(b"\\" not in raw, "no escape sequences in this packet's subset")
    doc = json.loads(raw.decode("utf-8"), object_pairs_hook=fresh_members)
    depth = 0
    string = False
    for c in raw:
        if c == 34:
            string = not string
        if not string and c in (91, 123):
            depth += 1
            require(depth <= 64, "opener 65")
        if not string and c in (93, 125):
            depth -= 1
    return doc


def validate(d):
    """The packet subset, not a general decoder, profile admission or checker gate."""
    required = {"batch", "start", "context", "pool", "admissions", "offered", "grant",
                "declarations", "builtin_pool", "program", "selection"}
    require(type(d) is dict and set(d) == required, "packet top-level members")
    ctx = d["context"]
    require(set(ctx) == {"admission", "admission_map", "build", "descriptors", "export",
                         "program", "schedule", "scope"}, "context shape")
    require(set(ctx["descriptors"]) == {"canonical", "hash", "profile"} and
            ctx["descriptors"]["profile"] == "a3b-pair" and ctx["descriptors"]["hash"] ==
            sha256(Path(__file__).with_name("PROFILE.md").read_bytes()).hexdigest(),
            "paper profile and precise binding only")
    texts = [d["batch"], d["start"], *(v for k, v in ctx.items() if k != "descriptors"),
             *ctx["descriptors"].values()]
    require(all(type(s) is str for s in texts), "context labels are strings")
    require((ctx["export"], ctx["schedule"], ctx["scope"]) ==
            ("b", "no-external-interruption", "serial-root"), "serial plain boundary")
    require(set(d["grant"]) == {"W", "C"} and all(is_nat(x) for x in d["grant"].values()),
            "packet requires supplied finite grants")
    require(type(d["builtin_pool"]) is list and not d["builtin_pool"], "packet roots")
    require(d["offered"] == list(d["admissions"]) and len(d["offered"]) == 1,
            "require one offered and one admitted handle")
    require(is_name(d["offered"][0]), "handle spelling")

    declarations = {"option": 2, "order": 3, "truth": 2}
    for c, j in d["declarations"].items():
        require(is_name(c) and is_nat(j) and j > 0 and c not in declarations, "choice declaration")
        declarations[c] = j

    catalogue = d["pool"]
    seen_content = {}
    value_by_name = {}
    pending = set()
    require(len(catalogue) <= MAX_VALUES, "author catalogue cap")
    def visit_value(n):
        require(is_name(n) and n in catalogue and n not in pending, "catalogue reference/cycle")
        if n in value_by_name:
            return value_by_name[n]
        pending.add(n)
        row = catalogue[n]
        if is_nat(row):
            v = row
        else:
            require(type(row) is list and len(row) == 2 and row[0] == "tuple" and
                    type(row[1]) is list, "packet catalogue value")
            v = tuple(visit_value(child) for child in row[1])
        require(v not in seen_content, "catalogue values are interned by content")
        value_by_name[n] = v
        seen_content[v] = n
        pending.remove(n)
        return v
    for n in catalogue:
        visit_value(n)

    require(set(d["program"]) == {"entry", "definitions"}, "program shape")
    definitions = d["program"]["definitions"]
    entry = d["program"]["entry"]
    require(entry in definitions and len(definitions[entry]["parameters"]) == 1, "unary entry")
    require(sum(len(my["sites"]) for my in definitions.values()) <= MAX_SITES, "author site cap")
    roots = set(d["admissions"].values())
    require(all(v in value_by_name for v in roots), "handles resolve")
    for name, definition in definitions.items():
        require(is_name(name) and set(definition) == {"root", "parameters", "sites"}, "definition")
        params = definition["parameters"]
        sites = definition["sites"]
        require(type(params) is list and params and all(is_name(n) and n not in sites for n in params)
                and len(set(params)) == len(params), "parameters")
        seen = set()

        def visit_site(n, scope):
            require(is_name(n) and n in sites and n not in seen, "sites form one occurrence tree")
            seen.add(n)
            row = sites[n]
            require(type(row) is list and row and row[0] in ALLOWED, "packet node")
            tag, *a = row
            spec_arity = {"local": 1, "literal": 1, "call": 2, "let": 2, "tuple": 1, "case": 3,
                          "case_of": 4, "get": 2, "prim": 2, "length": 1}
            require(len(a) == spec_arity[tag], "node field count")
            if tag == "local":
                require(a[0] in scope, "local binder in scope")
            elif tag == "literal":
                require(a[0] in value_by_name, "pool reference")
                roots.add(a[0])
            elif tag in ("call", "prim"):
                require(type(a[1]) is list, "left-to-right operand list")
                if tag == "call":
                    require(a[0] in definitions and len(a[1]) ==
                            len(definitions[a[0]]["parameters"]) > 0, "positive call arity")
                else:
                    require(a[0] in {"add", "compare"} and len(a[1]) == 2, "two-operand primitive")
                for child in a[1]:
                    visit_site(child, scope)
            elif tag == "let":
                visit_site(a[0], scope)
                visit_site(a[1], scope | {f"{name}.{n}"})
            elif tag in ("tuple", "get"):
                require(tag == "get" or type(a[0]) is list, "fields in order")
                for child in a[0] if tag == "tuple" else a:
                    visit_site(child, scope)
            elif tag == "length":
                visit_site(a[0], scope)
            elif tag == "case":
                require(a[0] in declarations and is_nat(a[1]) and a[1] < declarations[a[0]],
                        "case descriptor and number")
                visit_site(a[2], scope)
            elif tag == "case_of":
                subject, choice, branches, otherwise = a
                require(choice in declarations and type(branches) is list, "analysis choice")
                visit_site(subject, scope)
                numbers = set()
                for i, pair in enumerate(branches):
                    require(type(pair) is list and len(pair) == 2, "arm")
                    j, b = pair
                    require(is_nat(j) and j < declarations[choice] and j not in numbers, "arm number")
                    numbers.add(j)
                    visit_site(b, scope | {f"{name}.{n}.b{i}"})
                require(otherwise is not None or len(numbers) == declarations[choice], "coverage")
                if otherwise is not None:
                    visit_site(otherwise, scope)
        visit_site(definition["root"], {f"{name}.{p}" for p in params})
        require(len(sites) == len(seen), "unreachable written site")

    dsel, ssel, visit = d["selection"]
    require(dsel in definitions and ssel in definitions[dsel]["sites"] and
            definitions[dsel]["sites"][ssel][0] not in STRUCTURAL and is_nat(visit) and visit > 0,
            "valid paid-site selection for linked-exact")
    installed = set()
    def install(n):
        if n in installed:
            return
        installed.add(n)
        if not is_nat(catalogue[n]):
            for child in catalogue[n][1]:
                install(child)
    for n, v in value_by_name.items():
        if is_nat(v) or n in roots:
            install(n)
    intern = {v: (["canonical", "natural-zero"] if v == 0 else ["pool", n])
              for n, v in value_by_name.items() if n in installed}
    intern.setdefault(EMPTY, ["builtin", "empty-tuple"])
    intern.setdefault(NONE, ["builtin", "none"])
    return value_by_name, intern


class Engine:
    def __init__(self, d):
        self.d = d
        self.values, self.intern = validate(d)
        self.form_counter = 0
        self.defs = d["program"]["definitions"]
        self.account = d["grant"].copy()
        self.selected = tuple(d["selection"])
        self.sample = None
        self.visits = Counter()
        self.ordinal = 0
        self.paid = Counter()
        self.costs = Counter()
        self.structures = Counter()
        self.activation = 0
        self.assigned = set()
        self.max_frames = 0
        self.tail_reuse = 0
        self.dispatches = 0
        self.digest = sha256()
        self.first = []
        self.last = []
        self.computed_rows = None
        self.table_probe = None

    def record(self, item):
        self.digest.update(json.dumps(item, separators=(",", ":"), sort_keys=True).encode("ascii"))
        self.digest.update(b"\n")
        if len(self.first) < 3:
            self.first.append(item)
        self.last = (self.last + [item])[-3:]

    def form_ref(self, v):
        if v not in self.intern:
            if self.form_counter >= MAX_VALUES:
                raise Cap("formed value limit")
            self.form_counter += 1
            self.intern[v] = ["formed", self.form_counter]
        return self.intern[v]

    def structure(self, tag, d, n, act, v=None, **data):
        self.structures[tag] += 1
        self.record({"op": tag, "site": [d, n], "visit": v, "activation": act, **data})

    def pay(self, tag, d, n, act, frames, w, c, build=None, evidence=None, sizing=None):
        """Resource decisions are separated from value construction.
        For Add, sizing computes the natural and cost only under held work.
        """
        key = (d, n)
        self.visits[key] += 1
        visit = self.visits[key]
        before = self.account.copy()
        item = {"op": tag, "site": [d, n], "visit": visit, "activation": act,
                "depth": frames, "before": before}
        if evidence:
            item.update(evidence)
        dw = max(0, w - before["W"])
        if dw:
            if sizing is not None:
                xw, yw = sizing[0:2]
                m = max(xw, yw)
                allowed = [m + 1] if xw == yw and m >= 2 else [m, m + 1]
                c = allowed[0] if len(allowed) == 1 else None
                item["construction_deficit_image"] = sorted({max(0, v - before["C"]) for v in allowed})
            item.update({"outcome": "refused", "axis": "work", "quote": [w, c],
                         "deficit": [dw, None if c is None else max(0, c - before["C"])],
                         "sizing": "unreached", "after": before})
            self.record(item)
            raise Refusal(item)
        if sizing is not None:
            # After checking work, the sizer performs the size pass. If C cannot
            # fund it, no staging or debit occurs and the W hold is released.
            y = sizing[2]()
            c = bits(y)
            build = lambda: y
            item["sizing"] = "work-held"
        dc = max(0, c - before["C"])
        if dc:
            item.update({"outcome": "refused", "axis": "construction", "quote": [w, c],
                         "deficit": [0, dc], "after": before})
            if sizing is not None:
                item["released"] = [w, 0]
            self.record(item)
            raise Refusal(item)
        value = NO_RESULT if build is None else build()
        if value is not NO_RESULT:
            item["result_ref"] = self.form_ref(value)
        self.ordinal += 1
        self.account = {"W": before["W"] - w, "C": before["C"] - c}
        self.paid[tag] += 1
        self.costs[(tag, "W")] += w
        self.costs[(tag, "C")] += c
        item.update({"outcome": "committed", "quote": [w, c], "ordinal": self.ordinal,
                     "after": self.account.copy()})
        self.record(item)
        if (d, n, visit) == self.selected:
            self.sample = {"selected_debit": [w, c], "available": self.account.copy(),
                           "basis": "selected-commit"}
        return Produced(value, self.ordinal)

    def evaluate_node(self, d, n, env, act, frames, tail=False):
        self.dispatches += 1
        if self.dispatches > MAX_EVAL_REACH:
            raise Cap("author node-reach ceiling")
        tag, *a = self.defs[d]["sites"][n]
        def ev(p):
            q = self.evaluate_node(d, p, env, act, frames)
            if not isinstance(q, Produced):
                raise RuntimeError("non-tail operand returned a tail transfer")
            return q
        def payoff(w, c, body=None, **kw):
            return self.pay(tag if tag != "prim" else a[0], d, n, act, frames, w, c, body, **kw)
        if tag == "local":
            return payoff(1, 0, lambda: env[a[0]], evidence={"binder": a[0]})
        if tag == "literal":
            return payoff(1, 0, lambda: self.values[a[0]], evidence={"pool_reference": a[0]})
        if tag == "let":
            u = ev(a[0])
            ext = f"{d}.{n}"
            self.structure("let-extension", d, n, act, binder=ext, prior_commit=self.ordinal,
                           origin=u.supplying_commit)
            return self.evaluate_node(d, a[1], {**env, ext: u.value}, act, frames, tail)
        if tag == "tuple":
            ps = tuple(ev(x) for x in a[0])
            v = tuple(p.value for p in ps)
            j = len(v)
            return payoff(sum(contribution(x) for x in v) + j + 1, j + 1,
                          lambda: v, evidence={"operands": [p.supplying_commit for p in ps]})
        if tag == "case":
            x = ev(a[2])
            return payoff(contribution(x.value) + 2, 2, lambda: Tag(a[0], a[1], x.value),
                          evidence={"operand": x.supplying_commit})
        if tag == "case_of":
            self.visits[(d, n)] += 1
            vi = self.visits[(d, n)]
            self.structure("analysis-enter", d, n, act, vi)
            try:
                subject = ev(a[0])
            except Refusal:
                self.structure("analysis-subject-cut", d, n, act, vi)
                raise
            cv = subject.value
            if not isinstance(cv, Tag) or cv.choice != a[1]:
                self.structure("analysis-select", d, n, act, vi, arm="bare-none",
                               subject_commit=subject.supplying_commit)
                return Produced(NONE, None)
            for i, (num, child) in enumerate(a[2]):
                if num == cv.case:
                    ext = f"{d}.{n}.b{i}"
                    self.structure("analysis-select", d, n, act, vi, arm=i, binder=ext,
                                   subject_commit=subject.supplying_commit)
                    return self.evaluate_node(d, child, {**env, ext: cv.payload}, act, frames, tail)
            self.structure("analysis-select", d, n, act, vi, arm="else",
                           subject_commit=subject.supplying_commit)
            return self.evaluate_node(d, a[3], env, act, frames, tail)
        if tag == "length":
            p = ev(a[0])
            t = p.value
            e = {"operand": p.supplying_commit}
            if type(t) is tuple:
                j = len(t)
                w = bits(j)
                return payoff(1 + w, w, lambda: j, evidence=e)
            return payoff(contribution(t) + 1, 0, lambda: NONE, evidence=e)
        if tag == "get":
            p, q = ev(a[0]), ev(a[1])
            t, i = p.value, q.value
            return payoff(contribution(t) + contribution(i) + 1, 0,
                          lambda: t[i] if type(t) is tuple and is_nat(i) and i < len(t) else NONE,
                          evidence={"operands": [p.supplying_commit, q.supplying_commit]})
        if tag == "prim":
            p, q = (ev(x) for x in a[1])
            x, y = p.value, q.value
            wp, wq = contribution(x), contribution(y)
            origins = {"operands": [p.supplying_commit, q.supplying_commit]}
            if not (is_nat(x) and is_nat(y)):
                return payoff(wp + wq + 1, 0, lambda: NONE, evidence=origins)
            k = bits(2 * (wp + wq + 2))
            if a[0] == "add":
                # The sizing hook is not allowed to run on work refusal.
                w = wp + wq + 3 * (max(wp, wq) + 1) + 4 * k
                return payoff(w, None, sizing=(wp, wq, lambda: x + y), evidence=origins)
            w = wp + wq + 4 + 4 * k + (2 * wp if wp == wq else 0)
            return payoff(w, 2, lambda: Tag("order", (x > y) + (x >= y), EMPTY), evidence=origins)
        if tag == "call":
            target = a[0]
            args = tuple(ev(p) for p in a[1])
            witnesses = [q.supplying_commit for q in args]
            if (None in witnesses or len(set(witnesses)) != len(witnesses) or
                    any(not 0 < k <= self.ordinal or k in self.assigned for k in witnesses)):
                raise BadDocument("call quote lacks run-injective preceding witnesses")
            self.assigned.update(witnesses)
            reuses = tail and target == d
            paid = payoff(1, 0, evidence={"target": target, "witnesses": witnesses,
                                          "direct_tail_self": reuses})
            self.activation += 1
            act_next = self.activation
            vals = tuple(p.value for p in args)
            if reuses:
                self.tail_reuse += 1
                return Jump(vals, act_next)
            answer = self.invoke(target, vals, act_next, frames + 1)
            if d == "main" and target == "rows":
                self.computed_rows = answer.value
            if d == "main" and target == "check":
                self.table_probe = answer.value.case
            # A nested call supplies the caller-site Commit, not the callee's last read.
            return Produced(answer.value, paid.supplying_commit)
        raise RuntimeError("unmodelled node: " + tag)

    def invoke(self, d, args, act, frames):
        if frames > MAX_FRAMES:
            raise Cap("64 open-frame ceiling")
        self.max_frames = max(self.max_frames, frames)
        definition = self.defs[d]
        while True:
            env = {f"{d}.{p}": q for p, q in zip(definition["parameters"], args, strict=True)}
            r = self.evaluate_node(d, definition["root"], env, act, frames, tail=True)
            if not isinstance(r, Jump):
                return r
            args, act = r.arguments, r.activation

    def run(self):
        entry = self.d["program"]["entry"]
        h = self.d["offered"][0]
        arg = self.values[self.d["admissions"][h]]
        status = "returned"
        answer = None
        stop = None
        try:
            self.pay("entry", entry, DEFAULT_ENTRY_SLOT, 1, 1, 1, 0)
            self.activation = 1
            answer = self.invoke(entry, (arg,), 1, 1).value
            if not is_nat(answer):
                raise BadDocument("this packet promises a natural result")
        except Refusal as exc:
            status = "allowance-stop"
            stop = exc.item
        except Cap as exc:
            status = "CAPPED"
            stop = {"reason": str(exc)}
        matrix = None
        if self.computed_rows is not None:
            matrix = [decode_list(r) for r in decode_list(self.computed_rows)]
        sample = self.sample
        if sample is None and status != "CAPPED":
            sample = {"selected_debit": [0, 0], "available": self.account.copy(),
                      "basis": "admitted-end-no-selected-commit"}
        result = {"status": status, "answer": answer, "first_stop": stop,
                  "paid_steps": self.ordinal, "available": self.account.copy(),
                  "debit": {k: self.d["grant"][k] - self.account[k] for k in ("W", "C")},
                  "greatest_open_frames": self.max_frames, "activations": self.activation,
                  "tail_self_reuses": self.tail_reuse, "node_reaches": self.dispatches,
                  "paid_by_operation": dict(sorted(self.paid.items())),
                  "debit_by_operation": {op: {k: self.costs[(op, k)] for k in ("W", "C")}
                                         for op in sorted(self.paid)},
                  "structural_by_kind": dict(sorted(self.structures.items())),
                  "first_three_evidence_rows": self.first, "last_three_evidence_rows": self.last,
                  "modeled_event_stream_sha256": self.digest.hexdigest(),
                  "formed_misses": self.form_counter, "witnesses_assigned": len(self.assigned),
                  "linked_exact_sample": sample, "table_check_number": self.table_probe,
                  "model_matrix_in_cons_order": matrix}
        assert sum(self.paid.values()) == self.ordinal
        assert len(self.assigned) <= self.ordinal
        assert all(sum(self.costs[(op, k)] for op in self.paid) == result["debit"][k] for k in ("W", "C"))
        return result


def decode_list(link):
    rows = []
    while link != EMPTY:
        if type(link) is not tuple or len(link) != 2 or len(rows) == 15:
            raise BadDocument("bounded cons-list diagnostic")
        x, link = link
        rows.append(x)
    return rows


def evaluate(document):
    return Engine(document).run()


if __name__ == "__main__":
    for name in sys.argv[1:]:
        d = load(Path(name))
        print(json.dumps({"start": d["start"], **evaluate(d)}, sort_keys=True))
