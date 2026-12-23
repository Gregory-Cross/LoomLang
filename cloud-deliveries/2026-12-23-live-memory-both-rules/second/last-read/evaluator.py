"""Evaluator for profile a4-live, written from TEXT.md and IFACE.md alone."""
import sys
import threading

BUILTIN_CHOICES = {"option": 2, "order": 3, "truth": 2}   # L-f: always there


class Value:
    """kind 'nat' (data: int), 'tuple' (data: list), 'case' (data: name, count, j, payload).
    formed is its number k and cost its L-c cost; a document value has None and 0."""

    def __init__(self, kind, data, formed=None, cost=0):
        self.kind, self.data, self.formed, self.cost = kind, data, formed, cost

    def parts(self):
        return self.data if self.kind == "tuple" else [self.data[3]] if self.kind == "case" else []


EMPTY = Value("tuple", [])
NONE = Value("case", ("option", 2, 0, EMPTY))             # L-f: none is option.0(empty tuple)


def bits(n):
    return max(1, n.bit_length())


def h(v):
    """L-f: the width of a natural, 1 for a tuple or a case."""
    return bits(v.data) if v.kind == "nat" else 1


def show(v):
    if v.kind == "nat":
        return str(v.data)
    if v.kind == "tuple":
        return "⟨" + ",".join(show(x) for x in v.data) + "⟩"
    name, _, j, payload = v.data
    return f"{name}.{j}({show(payload)})"


class Activation:
    def __init__(self, definition, room):
        self.definition, self.room = definition, room
        self.bindings = {}                                # binder name -> value, while held


class Jump:
    """What a site in whole-result position gives back when a jump has committed."""

    def __init__(self, args):
        self.args = args


class End(Exception):
    """The run ends before the entry returns."""


class Run:
    def __init__(self, doc):
        self.doc = doc
        self.definitions = doc["program"]["definitions"]
        self.counts = {**BUILTIN_CHOICES, **{n: c for n, c in doc.get("declarations", [])}}
        self.W, self.C, self.L = (doc["grant"][g] for g in "WCL")
        schedule = doc.get("context", {}).get("schedule", "no-external-interruption")
        self.schedule = schedule if isinstance(schedule, dict) else None
        self.pool, self.read_sets, self.need = {}, {}, {}  # memo tables of things fixed by the text
        self.operands = []                                # L-b: operands, fields, payloads, arguments
        self.activations = []                             # the open ones, each with its bindings
        self.visits, self.events = {}, []
        self.formed = self.largest = 0

    # ---- the document -------------------------------------------------------

    def literal(self, label):
        if label not in self.pool:
            e = self.doc["pool"][label]
            if isinstance(e, int):                        # a numeral
                v = Value("nat", e)
            elif e[0] == "natural":                       # binary digits, the lowest first
                v = Value("nat", sum(int(d) << i for i, d in enumerate(e[2])))
            elif e[0] == "tuple":
                v = Value("tuple", [self.literal(x) for x in e[1]])
            else:                                         # ["case", name, count, j, label]
                v = Value("case", (e[1], e[2], e[3], self.literal(e[4])))
            self.pool[label] = v
        return self.pool[label]

    def form(self, d, site):
        return self.definitions[d]["sites"][site]

    @staticmethod
    def children(form):
        """Children of a form that is no let and no analysis, in written order."""
        kind = form[0]
        return {"local": lambda: [], "literal": lambda: [], "call": lambda: form[2],
                "tuple": lambda: form[1], "case": lambda: [form[3]], "prim": lambda: form[2],
                "length": lambda: [form[1]], "get": lambda: [form[1], form[2]]}[kind]()

    # ---- read off the text ---------------------------------------------------

    def reads(self, d, site):
        """L-b: the bindings of which a local stands at the site or below. What is bound inside
        the site is left out: a later run of the same site makes a new binding (NOTES 1)."""
        if (d, site) not in self.read_sets:
            f = self.form(d, site)
            if f[0] == "local":
                r = frozenset([f[1]])
            elif f[0] == "let":
                r = self.reads(d, f[1]) | (self.reads(d, f[2]) - {f"{d}.{site}"})
            elif f[0] == "case_of":
                r = self.reads(d, f[1]) | self.read_in_branches(d, site)
            else:
                r = frozenset().union(*(self.reads(d, c) for c in self.children(f)))
            self.read_sets[d, site] = r
        return self.read_sets[d, site]

    def read_in_branches(self, d, site):
        """What any branch or the else of the analysis reads."""
        _, _, _, branches, other = self.form(d, site)
        r = self.reads(d, other) if other is not None else frozenset()
        for n, (_, body) in enumerate(branches):
            r |= self.reads(d, body) - {f"{d}.{site}.b{n}"}
        return r

    def places(self, d, site):
        """L-c: the table of r(e)."""
        if (d, site) not in self.need:
            f = self.form(d, site)
            if f[0] == "let":
                r = max(self.places(d, f[1]), 1 + self.places(d, f[2]))
            elif f[0] == "case_of":
                r = max([self.places(d, f[1])] + [1 + self.places(d, b) for _, b in f[3]]
                        + ([self.places(d, f[4])] if f[4] is not None else []))
            else:                                         # (i-1) + r(e_i), i from 1; local, literal: 1
                r = max([1] + [i + self.places(d, c) for i, c in enumerate(self.children(f))])
            self.need[d, site] = r
        return self.need[d, site]

    def room(self, d):
        """L-c: 1 + k + r(root), or 1 + k + the largest v + r(body) over the rules."""
        definition = self.definitions[d]
        if "rules" not in definition:
            inside = self.places(d, definition["root"])
        else:
            inside = max([sum(map(self.variables, rule["patterns"])) + self.places(d, rule["body"])
                          for rule in definition["rules"]], default=0)
        return 1 + len(definition["parameters"]) + inside

    def variables(self, pattern):
        return 1 if pattern[0] == "var" else sum(map(self.variables, pattern[3]))

    # ---- the amount alive ----------------------------------------------------

    def values_alive(self):
        """V: walk from every holder and count each formed value once."""
        todo = list(self.operands)
        for a in self.activations:
            todo.extend(a.bindings.values())
        seen, total = set(), 0
        while todo:
            v = todo.pop()
            if v.formed is not None and v.formed not in seen:   # a document value counts nothing
                seen.add(v.formed)
                total += v.cost
                todo.extend(v.parts())
        return total

    def rooms_open(self):
        return sum(a.room for a in self.activations)

    # ---- one event -----------------------------------------------------------

    def event(self, d, occurrence, kind, w, c, growth, result=None):
        """Visit, checks, payment. result is (kind, data) if the event forms a value; its cost is c."""
        site = f"{d}.{occurrence}"
        visit = self.visits[site] = self.visits.get(site, 0) + 1   # visited before the checks
        s = self.schedule
        stop = s["after"] if s and s["selection"] == [d, occurrence, visit] else None
        if stop == "before-quote":                        # before every check
            raise End(["interrupted", stop, s["cause"], site, visit, None])
        if w > self.W:                                    # W first, then C, then L
            raise End(["refused", "work", site, visit, None])
        if c > self.C:
            raise End(["refused", "construction", site, visit, None])
        check = None
        if growth:                                        # L-d: only an event that grows is checked
            V, R = self.values_alive(), self.rooms_open()
            deficit = max(0, V + R + growth - self.L)
            check = [V, R, growth, self.L, deficit, deficit == 0]
            if deficit:
                raise End(["refused", "live", site, visit, check])
        if stop == "hold":                                # after all checks, unpaid
            raise End(["interrupted", stop, s["cause"], site, visit, check])
        self.W -= w                                       # Commit
        self.C -= c
        value = name = None
        if result:                                        # L-a 2: the k-th value formed
            self.formed += 1
            value, name = Value(*result, self.formed, c), ["formed", self.formed]
        if check:                                         # L-e 5: committed and checked
            self.largest = max(self.largest, V + R + growth)
        self.events.append([site, visit, kind, [w, c], name, check])
        if stop == "commit":                              # after the payment, before all else
            raise End(["interrupted", stop, s["cause"], site, visit, None])
        return value

    # ---- bindings ------------------------------------------------------------

    @staticmethod
    def bind(act, binder, value, scope_reads):
        """L-b moment 1: a binding that its scope doesn't read ends when it begins."""
        if binder in scope_reads:
            act.bindings[binder] = value

    # ---- sites ---------------------------------------------------------------

    def site(self, act, site, after, whole):
        """Evaluate a site. after: what can still be read after it (table of L-b).
        whole: it stands in whole-result position."""
        d = act.definition
        f = self.form(d, site)
        if f[0] == "let":
            return self.let(act, site, f, after, whole)
        if f[0] == "case_of":
            return self.analysis(act, site, f, after, whole)
        if f[0] == "local":
            value = act.bindings[f[1]]
            self.event(d, site, "local", 1, 0, 0)
            if f[1] not in after:                         # moment 2: its last read
                del act.bindings[f[1]]
            return value
        if f[0] == "literal":
            self.event(d, site, "literal", 1, 0, 0)
            return self.literal(f[1])
        children = self.children(f)
        base = len(self.operands)
        for i, child in enumerate(children):              # written order, each time anew
            later = after.union(*(self.reads(d, c) for c in children[i + 1:]))
            self.operands.append(self.site(act, child, later, False))
        args = self.operands[base:]
        if f[0] == "call":
            jump = whole and f[1] == d                    # L-b: a jump, from the text alone
            self.event(d, site, "call", 1, 0, 0 if jump else self.room(f[1]))
            del self.operands[base:]                      # the arguments become the parameters
            return Jump(args) if jump else self.invoke(f[1], args)
        value = self.operation(d, site, f, args)
        del self.operands[base:]                          # operands go once the result is held
        return value

    def let(self, act, site, f, after, whole):
        d, binder = act.definition, f"{act.definition}.{site}"
        body_reads = self.reads(d, f[2])
        value = self.site(act, f[1], after | (body_reads - {binder}), False)
        self.bind(act, binder, value, body_reads)
        result = self.site(act, f[2], after, whole)
        act.bindings.pop(binder, None)                    # at the latest when the body has returned
        return result

    def analysis(self, act, site, f, after, whole):
        d = act.definition
        _, subject_site, choice, branches, other = f
        subject = self.site(act, subject_site, after | self.read_in_branches(d, site), False)
        body = binder = None
        ours = subject.kind == "case" and subject.data[:2] == (choice, self.counts[choice])
        if ours:                                          # the branch of its number, or the else
            body = other
            for n, (j, b) in enumerate(branches):
                if j == subject.data[2]:
                    body, binder = b, f"{d}.{site}.b{n}"
        keep = after | self.reads(d, body) if ours else after
        for name in list(act.bindings):                   # moment 3: at the selection
            if name not in keep:
                del act.bindings[name]
        if not ours:                                      # any other subject: none, without a price
            return NONE
        if binder:
            self.bind(act, binder, subject.data[3], self.reads(d, body))
        result = self.site(act, body, after, whole)
        act.bindings.pop(binder, None)                    # at the latest when the branch has returned
        return result

    def operation(self, d, site, f, args):
        """L-f: the price table; growth is the construction."""
        def formed(kind, w, c, *result):
            return self.event(d, site, kind, w, c, c, result)

        kind = f[1] if f[0] == "prim" else f[0]
        if kind == "tuple":
            return formed(kind, 1 + len(args) + sum(map(h, args)), 1 + len(args), "tuple", args)
        if kind == "case":
            return formed(kind, h(args[0]) + 2, 2, "case", (f[1], self.counts[f[1]], f[2], args[0]))
        kinds = [v.kind for v in args]
        if kind == "length" and kinds == ["tuple"]:
            j = len(args[0].data)
            return formed(kind, 1 + bits(j), bits(j), "nat", j)
        if kind == "get" and kinds == ["tuple", "nat"]:
            fields, i = args[0].data, args[1].data
            self.event(d, site, kind, 2 + bits(i), 0, 0)
            return fields[i] if i < len(fields) else NONE
        if kind in ("add", "sub", "compare") and kinds == ["nat", "nat"]:
            x, y = args[0].data, args[1].data
            a, b = bits(x), bits(y)
            m, p = max(a, b), bits(2 * (a + b + 2))
            if kind == "add":
                return formed(kind, a + b + (m + 1) + 4 * p + 2 * (m + 1), bits(x + y), "nat", x + y)
            if kind == "sub":
                z = max(0, x - y)
                return formed(kind, a + b + a + 4 * p + 2 * (m + 1), bits(z), "nat", z)
            w = a + b + 3 + 4 * p + 1 + (2 * m if a == b else 0)
            j = 0 if x < y else 1 if x == y else 2
            return formed(kind, w, 2, "case", ("order", 3, j, EMPTY))
        self.event(d, site, kind, 1 + sum(map(h, args)), 0, 0)   # a wrong-kind row
        return NONE

    # ---- activations ---------------------------------------------------------

    def invoke(self, d, args):
        """Body of a call or entry that has committed. A jump comes back here, so a loop
        needs no Python stack. The new activation takes over the room of the old one."""
        act = Activation(d, self.room(d))
        self.activations.append(act)
        while True:
            act.bindings.clear()                          # a jump ends all old bindings
            result = self.body(act, args)
            if not isinstance(result, Jump):
                self.activations.pop()
                return result
            args = result.args

    def body(self, act, args):
        d, definition = act.definition, self.definitions[act.definition]
        if "rules" not in definition:
            root = definition["root"]
            for p, value in zip(definition["parameters"], args):
                self.bind(act, f"{d}.{p}", value, self.reads(d, root))
            return self.site(act, root, frozenset(), True)
        # By rules: the parameters are held only until the selection, and no event lies between.
        for n, rule in enumerate(definition["rules"]):
            found = {}
            if all([self.match(q, v, found) for q, v in zip(rule["patterns"], args)]):
                for x, value in found.items():
                    self.bind(act, f"{d}.r{n}.{x}", value, self.reads(d, rule["body"]))
                return self.site(act, rule["body"], frozenset(), True)
        raise End(["failure", d, [show(v) for v in args]])

    def match(self, pattern, value, found):
        if pattern[0] == "var":
            found[pattern[1]] = value
            return True
        _, name, j, inner = pattern
        if value.kind != "case" or value.data[:3] != (name, self.counts[name], j):
            return False
        payload = value.data[3]
        if not inner:                                     # payload must be the empty tuple
            return payload.kind == "tuple" and not payload.data
        return self.match(inner[0], payload, found)

    def run(self):
        entry = self.doc["program"]["entry"]
        offered = self.doc["offered"]                     # one handle: the input
        value = self.literal(self.doc["admissions"][offered if isinstance(offered, str) else offered[0]])
        try:
            self.event(entry, "entry", "entry", 1, 0, self.room(entry))
            end = ["return", show(self.invoke(entry, [value]))]
        except End as e:
            end = e.args[0]
        return {"end": end, "events": self.events, "largest": self.largest}


def evaluate(document):
    grant = document.get("grant", {})
    if any(g not in grant for g in "WCL"):                # L-a 1: one ground, no run
        return {"end": ["report"], "events": [], "largest": None}
    box = {}

    def work():
        try:
            box["result"] = Run(document).run()
        except BaseException as e:
            box["error"] = e

    # Recursion of the program that isn't a jump is recursion here: give it a large stack.
    old_limit, old_size = sys.getrecursionlimit(), threading.stack_size(512 * 1024 * 1024)
    sys.setrecursionlimit(1_000_000)
    sys.set_int_max_str_digits(0)                         # a natural may have any length
    try:
        thread = threading.Thread(target=work)
        thread.start()
        thread.join()
    finally:
        sys.setrecursionlimit(old_limit)
        threading.stack_size(old_size)
    if "error" in box:
        raise box["error"]
    return box["result"]
