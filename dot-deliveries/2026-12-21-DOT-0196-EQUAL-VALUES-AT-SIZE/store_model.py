"""0196 frozen reference and toy index. Compiler model, not deployed code.

The index routes to abstract named buckets (not a digest; no real hashing).
Its authoritative equality is exact structural content. A durable name can
outlive its current backing; pinning and counting backing are model choices.
"""
from dataclasses import dataclass
from fractions import Fraction

N = lambda n: ("N", n)
T = lambda *xs: ("T", tuple(xs))
C = lambda name, ordinal, payload: ("C", name, ordinal, payload)
EMPTY = T()
NONE = C("option", 0, EMPTY)
C0 = ("canonical", "natural-zero")
MAX_STEPS = 5000
MAX_CELLS = 4096

class Capped(Exception):
    pass

class BadStore(Exception):
    pass

@dataclass(frozen=True)
class Entry:
    name: tuple
    value: tuple


def children(v):
    if v[0] == "N":
        return ()
    if v[0] == "T":
        return v[1]
    assert v[0] == "C"
    return (v[3],)


def h(v):
    return max(1, v[1].bit_length()) if v[0] == "N" else 1


def width(v):
    if isinstance(v, int):
        return max(1, v.bit_length())
    return h(v)


def route_code(v, route):
    """Explicit abstract routing used only in this educational test model.

    Values tagged by order distinguish a representative spread and a crowded
    control. Constant routing is dependency injection, not a found collision.
    """
    if route == "crowd":
        return 0
    if route == "rear":
        return -1
    if route == "split":
        # Deliberately routes some keys across the old-capacity split.
        if isinstance(v, tuple):
            return 37 + sum((i + 3)*route_code(x, route) for i, x in enumerate(v))
        if isinstance(v, str):
            return sum(ord(x) for x in v)
        assert type(v) is int
        return v
    if route == "spread":
        if isinstance(v, tuple):
            return 41 + sum((i + 2)*route_code(x, route) for i, x in enumerate(v))
        if isinstance(v, str):
            return sum((i + 1)*ord(c) for i, c in enumerate(v))
        assert type(v) is int
        return 17*v + 3
    raise ValueError("unknown abstract route")


EMPTY_CELL = object()
TOMB = object()

class LinearIndex:
    split = True

    def __init__(self, size, threshold, routing):
        if size not in (1, 8, 16, 64):
            raise ValueError("unsupported size")
        self.capacity = size
        self.threshold = Fraction(threshold)
        self.route = routing
        self.cells = [EMPTY_CELL] * size
        self.count = 0
        self.grows = 0
        self.probes = 0
        self.stage_open = False

    def home(self, k, m=None):
        return route_code(k, self.route) % (self.capacity if m is None else m)

    def eq(self, k, v):
        return k == v

    def probe(self, k):
        p = self.home(k)
        deleted = None
        for n in range(self.capacity):
            self.probes += 1
            q = (p + n) % self.capacity
            e = self.cells[q]
            if e is EMPTY_CELL:
                return None, deleted if deleted is not None else q
            if e is TOMB:
                if deleted is None:
                    deleted = q
            elif self.eq(k, e.value):
                return e, q
        return None, deleted

    def lookup(self, v):
        return self.probe(v)[0]

    def fill_limit(self):
        return max(1, self.capacity * self.threshold.numerator // self.threshold.denominator)

    def grow(self):
        prev = self.cells
        self.capacity *= 2
        if self.capacity > MAX_CELLS:
            raise Capped("table cells")
        self.grows += 1
        self.cells = [EMPTY_CELL] * self.capacity
        self.count = 0
        for e in prev:
            if isinstance(e, Entry):
                self.add(e, in_grow=True)

    def add(self, e, in_grow=False):
        hit, pos = self.probe(e.value)
        if hit is not None:
            raise BadStore("duplicate index insertion")
        if not in_grow and self.count + 1 > self.fill_limit():
            self.grow()
            hit, pos = self.probe(e.value)
        if hit is not None or pos is None:
            raise BadStore("no available insertion cell")
        self.cells[pos] = e
        self.count += 1

    def erase(self, v):
        e, pos = self.probe(v)
        if e is None:
            raise BadStore("lost removal key")
        self.cells[pos] = TOMB
        self.count -= 1


class FullContentOracle:
    """Independent direct comparison: no route code, probing or table growth."""
    def __init__(self, *_):
        self.rows = []
        self.grows = 0
        self.probes = 0
        self.capacity = None

    def lookup(self, value):
        return next((e for e in self.rows if e.value == value), None)

    def add(self, e, in_grow=False):
        # Callers establish absence before add. Duplicate starting content is
        # still refused by seed() before entering either implementation.
        self.rows.append(e)

    def erase(self, v):
        e = self.lookup(v)
        if e is None:
            raise BadStore("lost removal key")
        self.rows.remove(e)


class Machine:
    def __init__(self, settings, *, index=LinearIndex, lifetime="durable", impl="ok"):
        self.names = {}
        self.live = {}
        self.links = {}
        self.vars = {}
        self.pins = set()
        self.i = index(*settings)
        self.lifetime = lifetime
        self.impl = impl
        self.formed = 0
        self.peak_live = 0
        self.peak_holders = 0
        self.records = []
        self.count = 0
        self.w = 0
        self.c = 0
        self.stopped = None

    def hooks(self, kind, *args):
        # Mutation modules override precisely one model seam.
        return None

    def seed(self, label, value):
        name = ("pool", label)
        if value == N(0):
            name = self.hooks("zero-name", name) or C0
        if self.i.lookup(value) is not None:
            raise BadStore("duplicate seed")
        e = Entry(name, value)
        self.names[name] = value
        self.links[name] = tuple(self.child_name(v) for v in children(value))
        self.i.add(e)
        self.retain(name)
        self.pins.add(name)
        self.vars[label] = name

    def seed_all(self, seeds):
        for label, v in seeds:
            self.seed(label, v)
        for label, value in (("empty-tuple", EMPTY), ("none", NONE)):
            e = self.i.lookup(value)
            if e is None:
                name = ("builtin", label)
                self.names[name] = value
                self.links[name] = tuple(self.child_name(v) for v in children(value))
                e = Entry(name, value)
                self.i.add(e)
                self.retain(name)
                self.pins.add(name)
            self.vars["@" + label] = e.name

    def child_name(self, v):
        e = self.i.lookup(v)
        if e is None:
            raise BadStore("missing seeded child")
        return e.name

    def retain(self, name):
        if name not in self.names:
            raise BadStore("name lacks durable content")
        first = name not in self.live
        self.live[name] = self.live.get(name, 0) + 1
        self.peak_live = max(self.peak_live, len(self.live))
        self.peak_holders = max(self.peak_holders, self.live[name])
        if first:
            refs = self.links[name]
            if self.hooks("dedup-retains"):
                refs = tuple(dict.fromkeys(refs))
            for ch in refs:
                self.retain(ch)

    def drop(self, name):
        if self.hooks("skip-drop"):
            return
        if name not in self.live:
            raise BadStore("release without live use")
        n = self.live[name]-1
        if n:
            self.live[name] = n
            return
        del self.live[name]
        val = self.names[name]
        for ch in self.links[name]:
            self.drop(ch)
        if self.lifetime == "evict" or self.hooks("forget-key"):
            self.i.erase(val)
            del self.names[name]
            del self.links[name]

    def allocate_name(self, value):
        name = self.hooks("miss-name", self.formed)
        self.formed += 1
        return ("formed", self.formed) if name is None else name

    def make(self, v, out, op, req, inputs, paid=True, terminal="commit"):
        # Inputs name the actual ordered occurrences even when content aliases.
        q = [req[0], req[1]]
        r = {"kind": op, "requested": q, "input": list(inputs),
             "phase": "Commit" if paid else terminal}
        if not paid:
            if self.hooks("publish-before-commit"):
                self.install(v, inputs)
            r.update(debit=[0,0], next_ordinal=self.formed+1)
            self.records.append(r)
            self.stopped = terminal
            return
        e = self.i.lookup(v)
        hit = e is not None
        was_live = hit and e.name in self.live
        if not hit or self.hooks("duplicate-hit", hit):
            e = self.install(v, inputs, known_hit=hit)
        elif self.hooks("advance-on-hit", hit):
            self.formed += 1
        if hit and not was_live and self.hooks("stale-backing"):
            raise BadStore("used dropped backing")
        if not self.hooks("skip-owner", hit):
            self.retain(e.name)
        self.vars[out] = e.name
        debit = [0,0] if self.hooks("skip-hit-debit", hit) else q
        self.w += debit[0]
        self.c += debit[1]
        self.count += 1
        r.update(name=list(e.name), interned=(hit and not self.hooks("false-hit-mark", hit)),
                 fresh_stage_backing=not bool(self.hooks("skip-hit-stage", hit)),
                 debit=debit, owners=self.live.get(e.name,0),
                 observed_content=e.value, next_ordinal=self.formed+1)
        self.records.append(r)

    def install(self, v, names, known_hit=False):
        name = self.allocate_name(v)
        e = Entry(name, v)
        self.names[name] = v
        self.links[name] = tuple(names) if v[0] != "N" else ()
        if not self.hooks("skip-insert") and not known_hit:
            self.i.add(e)
        return e

    def name(self, label):
        name = self.vars[label]
        if name not in self.live:
            raise BadStore("use of non-held value")
        return name

    def value(self, label):
        return self.names[self.name(label)]

    def execute(self, data):
        self.seed_all(data["seed"])
        self.hooks("arm")
        admit_grows = self.i.grows
        admit_capacity = self.i.capacity
        for steps, (op, *x) in enumerate(data["ops"], 1):
            if steps > MAX_STEPS:
                raise Capped("recipe steps")
            if self.stopped:
                break
            if op == "entry":
                pn = self.name(data["seed"][0][0])
                self.retain(pn)
                self.vars["@parameter"] = pn
                self.w += 1
                self.count += 1
                self.records.append({"kind": "entry", "debit": [1,0]})
            elif op in ("read","get"):
                child, out = x
                name = self.name(child)
                self.retain(name)
                self.vars[out] = name
                self.w += 1
                self.count += 1
                self.records.append({"kind":"read", "name": list(name), "debit":[1,0]})
            elif op == "drop":
                lab, = x
                name = self.name(lab)
                del self.vars[lab]
                self.drop(name)
                self.records.append({"kind":"drop", "name": list(name), "owners": self.live.get(name,0)})
            else:
                out, args, *rest = x
                vals = [self.value(a) for a in args]
                names = [self.name(a) for a in args]
                cut = op == "cut"
                if op == "case":
                    choice, alternative = rest
                    v = C(choice, alternative, vals[0])
                    q = (2+h(vals[0]),2)
                elif op == "add":
                    a,b = map(h, vals)
                    m = max(a,b)
                    p = width(2*(a+b+2))
                    v = N(vals[0][1] + vals[1][1])
                    q = (a+b+3*(m+1)+4*p, h(v))
                elif op == "length":
                    assert vals[0][0] == "T"
                    m = len(vals[0][1])
                    v = N(m)
                    q = (1+width(m), width(m))
                elif op in ("tuple","cut"):
                    v = T(*vals)
                    q = (sum(map(h,vals))+len(vals)+1, len(vals)+1)
                else:
                    raise BadStore("unknown operation")
                self.make(v,out,op,q,names,not cut,"HostStopHold")
        return {"records": self.records,
                "paid_steps": self.count, "paid":[self.w,self.c],
                "peak_live":self.peak_live,"peak_holders_one":self.peak_holders,
                "terminal":self.stopped or "complete-recipe",
                "formed_misses":self.formed,
                "metrics":{"initial_seed_growths":admit_grows,"initial_seed_capacity":admit_capacity,
                           "post_seed_growths":self.i.grows-admit_grows,"final_capacity":self.i.capacity,
                           "probe_cells":self.i.probes}}


def semantic(report):
    """Only explicitly modeled evidence, not physical counters."""
    return {k: v for k, v in report.items() if k != "metrics"}
