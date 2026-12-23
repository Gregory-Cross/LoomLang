"""Own evaluator for the review of 0242: the E3 forms of the panel, run with real shares of blocks, cells and a terminal vector.

It reads start documents (the format of reference/ocaml/PROGRAM-INPUT.md). It follows E3 EDITION and S3 B02 to B13 (descriptor.json,
`contract`): stage, pay, transfer, heads, line, move 1..k, sweep, project, release k..1. Python only, nothing of the delivery is used.
Every event and structural step is one line; `fail_line=n` makes the n-th line fail to be sent. `plant` names one deliberate fault."""

PLANTS = ("heads-first", "fee", "dedupe", "creator-vector", "caller-name", "borrowed-vector", "early-move", "subject-first",
          "cut-on-failure", "last-rule-first", "partial-head", "duplicate-one-ticket", "sweep-skips-temporary")
MAX_EVENTS = 5000


class Fault(Exception):
    """An internal fault: a dead block was used, or a cell was wrong."""


class Block:
    def __init__(self, kind, tag=None, slots=(), n=None, pool=None):
        self.kind, self.tag, self.slots, self.n, self.pool, self.refs, self.dead = kind, tag, list(slots), n, pool, 0, False

    def use(self):
        if self.dead or self.refs <= 0:
            raise Fault("dead block used")
        return self


class Owner:
    """What one cell holds: one share of a block, with the ordinal of the event that paid for it."""
    def __init__(self, block, witness, activation, where):
        self.block, self.witness, self.activation, self.where, self.marked, self.live = block, witness, activation, where, False, True


class Stop(Exception):
    pass


class Failed(Exception):
    pass


class Unsent(Exception):
    pass


class Jump(Exception):
    pass


class Frame:
    def __init__(self, name, activation, creator, depth):
        self.name, self.activation, self.creator, self.incoming, self.depth = name, activation, creator, creator, depth
        self.params, self.binders, self.temps, self.env = [], [], [], {}


def width(n):
    return max(1, n.bit_length())


def h(b):
    return width(b.n) if b.kind == "nat" else 1


def text(b):
    b.use()
    if b.kind == "nat":
        return str(b.n)
    inner = ",".join(text(x) for x in b.slots)
    return "⟨" + inner + "⟩" if b.kind == "tuple" else "%s.%d(%s)" % (b.tag[0], b.tag[1], inner)


def shown(b):
    return b.n if b.use().kind == "nat" else text(b)


class Run:
    def __init__(self, doc, grant=None, fail_line=None, plant=None, tail_jump=True):
        self.doc, self.plant, self.fail_line, self.tail_jump = doc, plant, fail_line, tail_jump
        g = grant or (doc["grant"]["W"], doc["grant"]["C"])
        self.left, self.spent, self.paid = list(g), [0, 0], 0
        self.lines, self.events, self.visits, self.released = [], [], {}, []
        self.pool, self.contents, self.live, self.activation, self.terminal = {}, {}, set(), 0, []
        self.used, self.sample, self.subjects, self.deepest, self.peak = set(), None, [], 1, 0
        self.blocks = []
        for label in doc["pool"]:
            self.pooled(label)
        self.none = self.reserved()

    # Blocks.
    def pooled(self, label):
        if label in self.pool:
            return self.pool[label]
        e = self.doc["pool"][label]
        if isinstance(e, int):
            b = Block("nat", n=e, pool=label)
        elif e[0] == "tuple":
            b = Block("tuple", slots=[self.pooled(x) for x in e[1]], pool=label)
        else:
            b = Block("case", (e[1], e[3]), [self.pooled(e[4])], pool=label)
        for x in b.slots:
            x.refs += 1
        b.refs = 1  # the pool's own share
        self.pool[label] = b
        self.blocks.append(b)
        return b

    def reserved(self):
        for b in list(self.blocks):
            if b.kind == "case" and b.tag == ("option", 0) and text(b) == "option.0(⟨⟩)":
                return b
        e = next((b for b in self.blocks if b.kind == "tuple" and not b.slots), None)
        if e is None:
            e = Block("tuple", pool="(empty)")
            e.refs = 1
            self.blocks.append(e)
        b = Block("case", ("option", 0), [e], pool="(none)")
        e.refs += 1
        b.refs = 1
        self.blocks.append(b)
        return b

    def make(self, kind, tag=None, slots=(), n=None):
        b = Block(kind, tag, slots, n)
        self.blocks.append(b)
        return b

    def own(self, block, witness, f, where):
        if not block.dead:
            if block.refs == 0 and block.pool is None and block.slots:
                for x in block.slots:
                    x.use().refs += 1
            block.refs += 1
        else:
            raise Fault("retain of a dead block")
        o = Owner(block, witness, f.activation, where)
        self.live.add(o)
        self.peak = max(self.peak, len(self.live))
        return o

    def drop(self, o, why):
        if not o.live:
            raise Fault("released twice")
        o.live = False
        self.live.discard(o)
        self.released.append((why, o.where, o.witness))
        todo = [o.block]
        while todo:
            b = todo.pop()
            b.use().refs -= 1
            if b.refs == 0:
                b.dead = True
                todo.extend(b.slots)

    # Lines and events.
    def send(self, kind, **what):
        self.lines.append((kind, what))
        if len(self.lines) == self.fail_line:
            raise Unsent()

    def event(self, f, occ, op, q, ruled=False):
        if len(self.events) >= MAX_EVENTS:
            raise Fault("CAPPED events")
        key = f.name, occ
        self.visits[key] = v = self.visits.get(key, 0) + 1
        ok = q[0] <= self.left[0] and q[1] <= self.left[1]
        self.events.append(dict(site=f.name + "." + occ, visit=v, activation=f.activation, op=op, request=q, paid=ok))
        if not ok:
            axis = "work" if q[0] > self.left[0] else "construction"
            self.send("event", stop=axis)
            if ruled:
                self.send("rule-selection", selection="unreached")
            for s in reversed(self.subjects):
                self.send("analysis-subject-cut", site=s)
            self.end = dict(stop=axis)
            raise Stop()
        for j in 0, 1:
            self.left[j] -= q[j]
            self.spent[j] += q[j]
        self.paid += 1
        if [f.name, occ, v] == list(self.doc["selection"]):
            self.sample = list(q), list(self.left)
        self.send("event", ordinal=self.paid)
        return self.paid

    # One expression. The result is an owner in a temporary of f.
    def ev(self, f, occ, tail):
        item = self.doc["program"]["definitions"][f.name]["sites"][occ]
        op = item[0]
        if op in ("local", "literal"):
            b = f.env[item[1]].block.use() if op == "local" else self.pool[item[1]]
            o = self.own(b, self.event(f, occ, op, (1, 0)), f, "%s.%s" % (f.name, occ))
            f.temps.append(o)
            return o
        if op == "let":
            o = self.ev(f, item[1], False)
            self.send("let-extension")
            f.temps.remove(o)
            f.binders.append(o)
            f.env[f.name + "." + occ] = o
            r = self.ev(f, item[2], tail)
            f.binders.remove(o)
            self.drop(o, "scope")
            return r
        if op == "case_of":
            return self.analysis(f, occ, item, tail)
        children = item[2] if op in ("call", "prim") else item[1] if op == "tuple" else [item[3]]
        got = [self.ev(f, x, False) for x in children]
        if op == "call":
            return self.call(f, occ, item[1], got, tail)
        blocks = [o.block.use() for o in got]
        if op == "tuple":
            b, q = self.make("tuple", slots=blocks), (sum(map(h, blocks)) + len(blocks) + 1, len(blocks) + 1)
        elif op == "case":
            b, q = self.make("case", (item[1], item[2]), blocks), (h(blocks[0]) + 2, 2)
        else:
            assert item[1] == "add" and all(x.kind == "nat" for x in blocks), "only natural sums are modelled"
            x, y = (x.n for x in blocks)
            a, c = width(x), width(y)
            b = self.make("nat", n=x + y)
            q = a + c + 3 * (max(a, c) + 1) + 4 * width(2 * (a + c + 2)), width(x + y)
        r = self.own(b, self.event(f, occ, op, q), f, "%s.%s" % (f.name, occ))
        for o in reversed(got):
            f.temps.remove(o)
            self.drop(o, "operand")
        f.temps.append(r)
        return r

    def analysis(self, f, occ, item, tail):
        site = f.name + "." + occ
        self.send("analysis-enter", site=site)
        self.subjects.append(site)
        s = self.ev(f, item[1], False)
        self.subjects.pop()
        b = s.block.use()
        binder, r = None, None
        if b.kind == "case" and b.tag[0] == item[2]:
            k = next((k for k, (j, _) in enumerate(item[3]) if j == b.tag[1]), None)
            body = item[4] if k is None else item[3][k][1]
            self.send("analysis-select", path=k)
            if self.plant == "subject-first":
                f.temps.remove(s)
                self.drop(s, "subject")
            if k is not None:
                binder = self.own(b.slots[0], None, f, site + ".b%d" % k)
                f.binders.append(binder)
                f.env[site + ".b%d" % k] = binder
        else:
            self.send("analysis-select", path="none")
            r = self.own(self.none, s.witness, f, site)
            f.temps.append(r)
        if s.live:
            f.temps.remove(s)
            self.drop(s, "subject")
        if r is None:
            r = self.ev(f, body, tail)
            if binder:
                f.binders.remove(binder)
                self.drop(binder, "scope")
        return r

    def call(self, f, occ, target, got, tail):
        d = self.doc["program"]["definitions"][target]
        ruled = "rules" in d
        if self.plant == "heads-first" and ruled and all(self.try_head(rule, got) is None for rule in d["rules"]):
            for o in got:
                f.temps.remove(o)
            self.fail(f, target, got)
        for o in got:  # the check at the quote: each position its own live ticket, paid for, never used before
            if o.marked or not o.witness or o.witness in self.used or not o.live or o.activation != f.activation:
                raise Fault("argument check")
            o.marked = True
            self.used.add(o.witness)
        if self.plant == "duplicate-one-ticket" and len(got) == 2 and got[0].block is got[1].block:
            got = [got[0], got[0]]
        ordinal = self.event(f, occ, "call", (1, 0), ruled)
        self.activation += 1
        if tail and target == f.name and self.tail_jump:
            for o in got:
                f.temps.remove(o)
            f.staged = got
            for o in list(reversed(f.binders)):
                f.binders.remove(o)
                self.drop(o, "jump binder")
            f.old = [shown(o.block) for o in f.params]
            for o in list(reversed(f.params)):
                f.params.remove(o)
                self.drop(o, "jump parameter")
            f.activation, f.incoming, f.env = self.activation, ordinal, {}
            self.enter(f, d, got)
            raise Jump()
        g = Frame(target, self.activation, ordinal, f.depth + 1)
        self.deepest = max(self.deepest, g.depth)
        for o in got:
            if o in f.temps:
                f.temps.remove(o)
        self.enter(g, d, got)
        r = self.body(g, d)
        r.witness, r.activation, r.marked, r.where = g.creator, f.activation, False, f.name + "." + occ
        f.temps.append(r)
        return r

    def enter(self, f, d, got):
        for p, o in zip(d["parameters"], got):
            o.activation = f.activation
            f.params.append(o)
            f.env[f.name + "." + p] = o

    def body(self, f, d):
        try:
            while True:
                try:
                    r = self.ev(f, d["root"] if "root" in d else self.select(f, d), True)
                    break
                except Jump:
                    continue
        except (Stop, Failed, Unsent):
            self.sweep(f)
            raise
        f.temps.remove(r)
        for group in f.binders, f.params:
            for o in list(reversed(group)):
                group.remove(o)
                self.drop(o, "exit")
        assert not f.temps
        return r

    def sweep(self, f):
        """S3 B06: temporaries, binders, parameters, each group from the last acquired to the first."""
        if self.plant == "sweep-skips-temporary":
            f.temps.clear()
        for group in f.temps, f.binders, f.params:
            for o in reversed(group):
                self.drop(o, "sweep")
            group.clear()

    def matches(self, pattern, block):
        """The references a pattern binds, or None."""
        if pattern[0] == "var":
            return [(pattern[1], block.use())]
        block.use()
        if block.kind != "case" or block.tag != (pattern[1], pattern[2]):
            return None
        inner = block.slots[0].use()
        if not pattern[3]:
            return [] if inner.kind == "tuple" and not inner.slots else None
        return self.matches(pattern[3][0], inner)

    def try_head(self, rule, got):
        bound = []
        for p, o in zip(rule["patterns"], got):
            m = self.matches(p, o.block)
            if m is None and self.plant != "partial-head":
                return None
            bound += m or [(p[1], o.block)] * (p[0] == "var")
        return bound

    def select(self, f, d):
        rules = list(enumerate(d["rules"]))
        for r, rule in reversed(rules) if self.plant == "last-rule-first" else rules:
            bound = self.try_head(rule, f.params)
            if bound is not None:
                self.send("rule-selection", selection="matched", rule=r)
                for x, b in bound:
                    o = self.own(b, None, f, "%s.r%d.%s" % (f.name, r, x))
                    f.binders.append(o)
                    f.env[o.where] = o
                return rule["body"]
        self.fail(f, f.name, f.params)

    def fail(self, f, name, vector):
        names = [shown(o.block) for o in vector]
        if self.plant == "creator-vector" and f.incoming != f.creator:
            names = f.old
        if self.plant == "early-move":
            self.terminal = list(vector)
            vector.clear()
        self.send("rule-selection", selection="unmatched", definition=name, arguments=names)
        if self.plant == "cut-on-failure":
            for s in reversed(self.subjects):
                self.send("analysis-subject-cut", site=s)
        if self.plant == "fee":
            self.spent[0] += 1
            self.left[0] -= 1
        if self.plant == "borrowed-vector":
            self.borrowed = [o.block for o in vector]
        elif self.plant != "early-move":
            for o in list(vector):
                vector.remove(o)
                if self.plant == "dedupe" and any(o.block is t.block for t in self.terminal):
                    self.drop(o, "dedupe")
                    continue
                self.terminal.append(o)
        if self.plant == "caller-name":
            name = "main"
        self.end = dict(failure=name)
        raise Failed()

    def run(self):
        entry = self.doc["program"]["entry"]
        d = self.doc["program"]["definitions"][entry]
        f = Frame(entry, 0, 0, 1)
        out = {}
        try:
            try:
                ordinal = self.event(f, "entry", "entry", (1, 0))
                self.activation = f.activation = 1
                f.creator = f.incoming = ordinal
                block = self.pool[self.doc["admissions"][self.doc["offered"][0]]]
                self.enter(f, d, [self.own(block, ordinal, f, "input")])
                self.terminal = [self.body(f, d)]
                self.end = dict(result=True)
            except Stop:
                self.sweep(f)
            except Failed:
                pass
            blocks = self.borrowed if hasattr(self, "borrowed") else [o.block for o in self.terminal]
            if "result" in self.end:
                out = dict(result=shown(blocks[0]))
            elif "stop" in self.end:
                out = self.end
            else:
                out = dict(failure=dict(definition=self.end["failure"], arguments=[shown(b) for b in blocks], held=[]))
            self.send("projection")
        except Unsent:
            self.sweep(f)
            out = dict(incomplete=True)
        self.at_projection = [(o.where, o.witness) for o in self.terminal]
        while self.terminal:
            self.drop(self.terminal.pop(), "terminal")
        self.balance()
        debit, available = self.sample or ([0, 0], list(self.left))
        return dict(end=out, paid=self.paid, spent=list(self.spent), left=list(self.left), attempts=len(self.events),
                    refused=sum(not e["paid"] for e in self.events), sample=[debit, available], depth=self.deepest, peak=self.peak)

    def balance(self):
        """At S1 no owner is left, no run block lives, and each pool block has its pool share and the edges of its pool parents."""
        if self.live:
            raise Fault("owners left: " + ", ".join(sorted(o.where for o in self.live)))
        want = {b: 1 for b in self.blocks if b.pool}
        for b in self.blocks:
            for x in b.slots if b.pool else ():
                want[x] += 1
        for b in self.blocks:
            if b.refs != want.get(b, 0):
                raise Fault("shares do not balance")
