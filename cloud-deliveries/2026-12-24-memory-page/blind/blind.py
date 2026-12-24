"""A small evaluator for valid start documents of profile a4-live.

Written from PAGE.md (A-a..A-f), E4.md and E3.md alone. Standard library only.
It gives prices, the LiveChecks and the end of a run; it validates nothing and
writes no full record.  Interface: run(doc) -> dict, see the end of the file.

An explicit machine is used, so neither deep calls nor deep trees or values use
Python's own stack.
"""
import json
import sys

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)          # numbers of any length


# ---------------------------------------------------------------- values

class Value:
    """kind 'natural' (n), 'tuple' (parts) or 'case' (choice, count, j, parts=[payload]).

    `cells` is the share of the construction paid (A-c); 0 = never formed."""
    __slots__ = ("kind", "n", "choice", "count", "j", "parts", "cells")

    def __init__(self, kind, n=None, choice=None, count=None, j=None, parts=(), cells=0):
        self.kind, self.n = kind, n
        self.choice, self.count, self.j = choice, count, j
        self.parts, self.cells = parts, cells


def bits(n):
    return n.bit_length() or 1


def natural(n, cells=0):
    return Value("natural", n=n, cells=cells)


EMPTY = Value("tuple")                                                    # standing
NONE = Value("case", choice="option", count=2, j=0, parts=(EMPTY,))      # admitted none
ZERO = natural(0)                                                         # standing zero


def h(v):
    """Width of a number, 1 for a tuple or a case."""
    return bits(v.n) if v.kind == "natural" else 1


def read_pool(pool):
    """label -> Value (E4-a, values of these members). Acyclic; done without recursion."""
    done = {}

    def children(spec):
        if isinstance(spec, int) or spec[0] == "natural":
            return []
        return spec[1] if spec[0] == "tuple" else [spec[4]]

    for start in pool:
        todo = [start]
        while todo:
            label = todo[-1]
            if label in done:
                todo.pop()
                continue
            spec = pool[label]
            missing = [c for c in children(spec) if c not in done]
            if missing:
                todo.extend(missing)
                continue
            todo.pop()
            if isinstance(spec, int):
                done[label] = natural(spec)
            elif spec[0] == "natural":
                done[label] = natural(int(spec[2][::-1], 2))     # lowest digit first
            elif spec[0] == "tuple":
                done[label] = Value("tuple", parts=tuple(done[c] for c in spec[1]))
            else:
                done[label] = Value("case", choice=spec[1], count=spec[2], j=spec[3],
                                    parts=(done[spec[4]],))
    return done


# ---------------------------------------------------------------- owners

class Wait:
    """A tuple, case, primitive or call whose children are being obtained.
    `got` are the values that wait: row 1 of A-b."""
    __slots__ = ("site", "node", "children", "got")

    def __init__(self, site, node, children):
        self.site, self.node, self.children, self.got = site, node, children, []


class LetInit:
    __slots__ = ("site", "node")

    def __init__(self, site, node):
        self.site, self.node = site, node


class Subject:
    __slots__ = ("site", "node")

    def __init__(self, site, node):
        self.site, self.node = site, node


class Binder:
    """Binder of a let or of a branch, in force: rows 5 and 6 of A-b."""
    __slots__ = ("name", "value")

    def __init__(self, name, value):
        self.name, self.value = name, value


class Frame:
    """One open call.  A jump replaces the frame's content and keeps the call."""
    __slots__ = ("name", "params", "variables", "work")

    def __init__(self, name, params):
        self.name = name
        self.params = params          # row 3, also hidden ones
        self.variables = {}           # row 4: written binder name -> value
        self.work = []                # Wait / LetInit / Subject / Binder, outermost first

    def places(self):
        """Every logical place of this call, one item each, with its value."""
        out = list(self.params)
        out.extend(self.variables.values())
        for item in self.work:
            if type(item) is Binder:
                out.append(item.value)
            elif type(item) is Wait:
                out.extend(item.got)
        return out


def values_alive(frames):
    """Cells of all formed values that some owner reaches, each value once."""
    seen, total, todo = set(), 0, []
    for frame in frames:
        todo.extend(v for v in frame.places() if v.cells)
    while todo:
        v = todo.pop()
        if id(v) in seen:
            continue
        seen.add(id(v))
        total += v.cells
        # What was never formed holds nothing that was formed.
        todo.extend(p for p in v.parts if p.cells)
    return total


def calls_alive(frames):
    """1 for each open call, 1 more for each place of each call that waits for another."""
    return len(frames) + sum(len(f.places()) for f in frames[:-1])


# ---------------------------------------------------------------- prices

class Price:
    """kind: 'sized', 'paired' or 'work'.  w None = certified stop.  make() forms."""
    __slots__ = ("kind", "w", "c", "make")

    def __init__(self, kind, w, c, make):
        self.kind, self.w, self.c, self.make = kind, w, c, make


def order_case(x, y):
    j = 0 if x < y else 1 if x == y else 2
    return Value("case", choice="order", count=3, j=j, parts=(EMPTY,), cells=2)


def price_prim(op, vx, vy, W):
    if vx.kind != "natural" or vy.kind != "natural":
        return Price("work", h(vx) + h(vy) + 1, 0, lambda: NONE)
    x, y = vx.n, vy.n
    a, b = bits(x), bits(y)
    m = max(a, b)
    p = bits(2 * (a + b + 2))

    def number(kind, w, n):
        c = bits(n)
        return Price(kind, w, c, lambda: natural(n, c))

    if op == "add":
        return number("sized", a + b + (m + 1) + 4 * p + 2 * (m + 1), x + y)
    if op == "sub":
        return number("sized", a + b + a + 4 * p + 2 * (m + 1), max(x - y, 0))
    if op == "compare":
        w = a + b + 3 + 4 * p + 1 + (2 * m if a == b else 0)
        return Price("paired", w, 2, lambda: order_case(x, y))
    if op == "mul":
        R = a + b
        return number("sized", a + b + R + (R + 8 * p) + (a * b + 2 * R), x * y)
    if op == "divmod":
        if y == 0:
            return Price("paired", a + b + 3 + 0 + 1, 3,
                         lambda: Value("tuple", parts=(ZERO, vx), cells=3))
        R = a + 4
        q, r = divmod(x, y)
        if a < b:
            kind, T, gamma = "paired", 8 * p, R
        else:
            B, K = b + 1, max(1, a - b + 1)
            kind, T, gamma = "sized", B + K + 8 * p, B + K * (B + 1) + b + R

        def make():
            return Value("tuple", parts=(natural(q, bits(q)), natural(r, bits(r))), cells=3)
        return Price(kind, a + b + R + T + gamma, 3 + bits(q) + bits(r), make)
    if op == "shl":
        if x == 0:
            R = 1
            return Price("paired", a + b + R + 4 * bits(2 * (R + 2)) + 1, 1,
                         lambda: natural(0, 1))
        if b >= bits(W) + 2:
            return Price("sized", None, None, None)          # certified: 2^b is not built
        R = a + (1 << b) - 1
        w = a + b + R + 4 * bits(2 * (R + 2)) + (b + R)
        return Price("sized", w, a + y, lambda: natural(x << y, a + y))
    if op == "shr":
        T = 4 * bits(2 * (a + 2))
        if b > bits(a):
            return Price("sized", a + b + 1 + T + 1, 1, lambda: natural(0, 1))
        low = 0 if b == 1 else 1 << (b - 1)
        R = max(1, a - low)
        c = max(1, a - y)
        return Price("sized", a + b + R + T + (b + R), c, lambda: natural(x >> y, c))
    R = min(a, b) if op == "and" else m
    n = {"and": x & y, "or": x | y, "xor": x ^ y}[op]
    return number("sized", a + b + R + 4 * p + (R + 1), n)


def price_get(t, i):
    if t.kind == "tuple" and i.kind == "natural" and i.n < len(t.parts):
        return Price("work", 2 + bits(i.n), 0, lambda: t.parts[i.n])
    return Price("work", h(t) + h(i) + 1, 0, lambda: NONE)


def price_length(t):
    if t.kind != "tuple":
        return Price("work", h(t) + 1, 0, lambda: NONE)
    j = len(t.parts)
    return Price("paired", 1 + bits(j), bits(j), lambda: natural(j, bits(j)))


# ---------------------------------------------------------------- rules

def match(pattern, value, prefix, found):
    if pattern[0] == "var":
        found[prefix + pattern[1]] = value
        return True
    _, choice, j, children = pattern
    if value.kind != "case" or value.choice != choice or value.j != j:
        return False
    payload = value.parts[0]
    if not children:
        return payload.kind == "tuple" and not payload.parts
    return match(children[0], payload, prefix, found)


# ---------------------------------------------------------------- the answer, A-e.5

def blocks_of(roots):
    """(blocks, places of the roots): post-order, each different content once."""
    blocks, by_content, place = [], {}, {}
    for root in roots:
        todo = [(root, 0)]
        while todo:
            v, k = todo.pop()
            if id(v) in place:
                continue
            if k < len(v.parts):                 # parts from left to right
                todo.append((v, k + 1))
                todo.append((v.parts[k], 0))
                continue
            inner = tuple(place[id(p)] for p in v.parts)
            if v.kind == "natural":
                key, block = ("natural", v.n), ["natural", v.n]
            elif v.kind == "tuple":
                key, block = ("tuple", inner), ["tuple", list(inner)]
            else:
                key = ("case", v.choice, v.count, v.j, inner[0])
                block = list(key)
            if key not in by_content:
                by_content[key] = len(blocks)
                blocks.append(block)
            place[id(v)] = by_content[key]
    return blocks, [place[id(r)] for r in roots]


# ---------------------------------------------------------------- the run

class End(Exception):
    def __init__(self, end):
        super().__init__()
        self.end = end


class Machine:
    def __init__(self, doc):
        self.pool = read_pool(doc["pool"])
        self.definitions = doc["program"]["definitions"]
        self.entry = doc["program"]["entry"]
        self.argument = self.pool[doc["admissions"][doc["offered"][0]]]
        self.counts = {"option": 2, "order": 3, "truth": 2}
        declared = doc.get("declarations") or []
        self.counts.update(declared if isinstance(declared, dict) else
                           {name: count for name, count in declared})
        grant = doc["grant"]
        self.W, self.C, self.L = grant["W"], grant["C"], grant.get("L")
        self.paid = [0, 0]
        self.frames = []
        self.visits = {}
        self.checks = []
        self.events = []
        self.largest = 0
        schedule = doc["context"].get("schedule", "no-external-interruption")
        self.plan = None if isinstance(schedule, str) else schedule

    # ---- one priced event, up to its Commit

    def event(self, definition, site, quote, growth=None):
        """The operands are obtained.  Returns quote's Price after the Commit was paid;
        the caller applies its effect and then calls after_commit()."""
        key = (definition, site)
        self.visits[key] = visit = self.visits.get(key, 0) + 1
        self.events.append([definition + "." + site, visit, False])
        self.here = [definition, site, visit]
        self.planned("before-quote")
        price = quote()
        if price.w is None or price.w > self.W:
            raise End({"stop": {"axis": "work"}})
        if price.c > self.C:
            raise End({"stop": {"axis": "construction"}})
        g = price.c if growth is None else growth
        if g > 0:
            self.live_check(g)
        self.planned("hold")
        self.W -= price.w
        self.C -= price.c
        self.paid[0] += price.w
        self.paid[1] += price.c
        self.events[-1][2] = True
        return price

    def planned(self, phase):
        if self.plan and self.plan["after"] == phase and self.plan["selection"] == self.here:
            raise End({"stop": {"cause": self.plan["cause"]}})

    def live_check(self, g):
        values, calls = values_alive(self.frames), calls_alive(self.frames)
        request = values + calls + g
        passed = self.L is None or request <= self.L
        self.checks.append([values, calls, g, passed])
        if not passed:
            raise End({"stop": {"axis": "live"}})
        self.largest = max(self.largest, request)

    # ---- the program

    def go(self):
        one = lambda: Price("work", 1, 0, None)
        self.event(self.entry, "entry", one, growth=1)
        frame = Frame(self.entry, [self.argument])
        self.frames.append(frame)
        self.planned("commit")
        site, value = self.enter(frame), None
        while True:
            if site is not None:
                site, value = self.evaluate(site)
            else:
                site, value = self.give(value)

    def enter(self, frame):
        """The body of a definition: its root, or the first rule whose heads all match."""
        d = self.definitions[frame.name]
        if "rules" not in d:
            return d["root"]
        for k, rule in enumerate(d["rules"]):
            found, prefix = {}, "%s.r%d." % (frame.name, k)
            if all(match(p, v, prefix, found) for p, v in zip(rule["patterns"], frame.params)):
                frame.variables = found
                return rule["body"]
        blocks, places = blocks_of(frame.params)
        raise End({"failure": {"definition": frame.name, "arguments": places},
                   "blocks": blocks})

    def evaluate(self, site):
        """Start a site.  Returns (next site, None) or (None, its value)."""
        frame = self.frames[-1]
        node = self.definitions[frame.name]["sites"][site]
        kind = node[0]
        if kind == "local" or kind == "literal":
            self.event(frame.name, site, lambda: Price("work", 1, 0, None))
            self.planned("commit")
            return None, (self.lookup(frame, node[1]) if kind == "local"
                          else self.pool[node[1]])
        if kind == "let":
            frame.work.append(LetInit(site, node))
            return node[1], None
        if kind == "case_of":
            frame.work.append(Subject(site, node))
            return node[1], None
        children = {"tuple": lambda: node[1], "case": lambda: [node[3]],
                    "prim": lambda: node[2], "length": lambda: [node[1]],
                    "get": lambda: [node[1], node[2]], "call": lambda: node[2]}[kind]()
        wait = Wait(site, node, children)
        frame.work.append(wait)
        return self.next_child(frame, wait)

    def lookup(self, frame, name):
        for item in reversed(frame.work):
            if type(item) is Binder and item.name == name:
                return item.value
        if name in frame.variables:
            return frame.variables[name]
        parameter = name.split(".")[1]
        return frame.params[self.definitions[frame.name]["parameters"].index(parameter)]

    def give(self, value):
        """The site just finished has given `value`; hand it to what is around it."""
        frame = self.frames[-1]
        if not frame.work:                       # return
            self.frames.pop()
            if not self.frames:
                blocks, places = blocks_of([value])
                raise End({"result": places[0], "blocks": blocks})
            return None, value
        item = frame.work[-1]
        if type(item) is Binder:                 # the body has given its value
            frame.work.pop()
            return None, value
        if type(item) is Wait:
            item.got.append(value)
            return self.next_child(frame, item)
        frame.work.pop()
        if type(item) is LetInit:
            frame.work.append(Binder(frame.name + "." + item.site, value))
            return item.node[2], None
        _, _, choice, arms, other = item.node    # the subject of an analysis
        if value.kind != "case" or value.choice != choice:
            return None, NONE                    # structural none, else is skipped
        for position, (j, body) in enumerate(arms):
            if j == value.j:
                name = "%s.%s.b%d" % (frame.name, item.site, position)
                frame.work.append(Binder(name, value.parts[0]))
                return body, None
        return other, None

    def next_child(self, frame, wait):
        if len(wait.got) < len(wait.children):
            return wait.children[len(wait.got)], None
        if wait.node[0] == "call":
            return self.call(frame, wait)
        price = self.event(frame.name, wait.site, lambda: self.quote(wait))
        value = price.make()
        frame.work.pop()                         # the operands go
        self.planned("commit")
        return None, value

    def quote(self, wait):
        node, got = wait.node, wait.got
        kind = node[0]
        if kind == "tuple":
            j = len(got)
            return Price("paired", sum(map(h, got)) + j + 1, j + 1,
                         lambda: Value("tuple", parts=tuple(got), cells=j + 1))
        if kind == "case":
            return Price("paired", h(got[0]) + 2, 2,
                         lambda: Value("case", choice=node[1], count=self.counts[node[1]],
                                       j=node[2], parts=(got[0],), cells=2))
        if kind == "prim":
            return price_prim(node[1], got[0], got[1], self.W)
        if kind == "length":
            return price_length(got[0])
        return price_get(got[0], got[1])

    def call(self, frame, wait):
        target = wait.node[1]
        # Last place: nothing around the call but bodies of lets and branches.
        last = all(type(item) is Binder for item in frame.work[:-1])
        jump = last and target == frame.name
        # What the caller keeps: all its places but the arguments, which move.
        kept = len(frame.places()) - len(wait.got)
        self.event(frame.name, wait.site, lambda: Price("work", 1, 0, None),
                   growth=0 if jump else 1 + kept)
        frame.work.pop()
        callee = Frame(target, list(wait.got))
        if jump:
            self.frames[-1] = callee
        else:
            self.frames.append(callee)
        self.planned("commit")
        return self.enter(callee), None


def run(doc):
    machine = Machine(doc)
    try:
        machine.go()
    except End as e:
        end = e.end
    return {"checks": machine.checks, "events": machine.events, "paid": machine.paid,
            "largest_alive": machine.largest, "end": end}


if __name__ == "__main__":
    print(json.dumps(run(json.load(open(sys.argv[1], encoding="utf-8"))), ensure_ascii=False))
