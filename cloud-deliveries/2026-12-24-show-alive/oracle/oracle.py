"""Follow one run of a start document and say what is alive at each event.

ORACLE COPY with variant rules. Run(doc, names="scope" | "last", last_go=False, names_free=False).
  names="last"  LAST USE: a name's place counts only while a local that reads it can still be evaluated.
                Each eval gets `after`, the names readable once this site is done; at each event
                the running call's readable set is `after`, and a place whose name isn't in it is gone.
  last_go       a call in last place of any definition is treated as a jump.
  names_free    a call asks 1, a waiting caller counts 1; its places count nothing.
With no arguments: check the hand-made starts, run every start of shelfrec, write peaks.tsv.

Written from PAGE.md with the repairs of PAGE-FIXES.md, from edition 3 and from
table E4-b, before MERGE.md or any tool of the two earlier branches was opened.

What is alive is not counted up and down. The places (A-b) are kept as they are,
one list for each open call, and at each check everything formed that can be
reached from a place is added up anew. So an error of bookkeeping can't hide.

usage: python3 -I alive.py START.json [L]     one line for each event, then the end
"""
import glob, json, os, sys
from multiprocessing import Pool

if hasattr(sys, "set_int_max_str_digits"): sys.set_int_max_str_digits(0)
sys.setrecursionlimit(1_000_000)


class V:
    """A value. cells is its shallow size if a formation made it, else 0."""
    __slots__ = ("kind", "n", "slots", "tag", "cells")

    def __init__(self, kind, n=None, slots=(), tag=None, cells=0):
        self.kind, self.n, self.slots, self.tag, self.cells = kind, n, slots, tag, cells


class End(Exception):
    pass


JUMP = object()


def bits(n): return n.bit_length() or 1


def h(v): return bits(v.n) if v.kind == "nat" else 1


def price(op, x, y, W):
    """(work, construction, checks both at once) of an operation, None as work only for E4 certified shl refusal at this W."""
    if x.kind != "nat" or y.kind != "nat": return h(x) + h(y) + 1, 0, False
    x, y = x.n, y.n
    a, b = bits(x), bits(y)
    m, p = max(a, b), bits(2 * (a + b + 2))
    if op == "add": return a + b + (m + 1) + 4 * p + 2 * (m + 1), bits(x + y), False
    if op == "sub": return a + b + a + 4 * p + 2 * (m + 1), bits(max(x - y, 0)), False
    if op == "compare": return a + b + 3 + 4 * p + 1 + (2 * m if a == b else 0), 2, True
    if op == "mul":
        r = a + b
        return a + b + r + (r + 8 * p) + (a * b + 2 * r), bits(x * y), False
    if op == "divmod":
        if y == 0: return a + b + 3 + 0 + 1, 3, True
        r = a + 4
        if a < b: return a + b + r + 8 * p + r, a + 4, True
        big, k = b + 1, max(1, a - b + 1)
        gamma = big + k * (big + 1) + b + r
        return a + b + r + big + k + 8 * p + gamma, 3 + bits(x // y) + bits(x % y), False
    if op == "shl":
        if x == 0: return a + b + 1 + 4 * bits(6) + 1, 1, False
        if b >= bits(W) + 2: return None, None, False
        r = a + 2 ** b - 1
        return a + b + r + 4 * bits(2 * (r + 2)) + b + r, a + y, False
    if op == "shr":
        t = 4 * bits(2 * (a + 2))
        if b > bits(a): return a + b + 1 + t + 1, 1, False
        r = max(1, a - (0 if b == 1 else 2 ** (b - 1)))
        return a + b + r + t + b + r, max(1, a - y), False
    r = min(a, b) if op == "and" else m
    z = {"and": x & y, "or": x | y, "xor": x ^ y}[op]
    return a + b + r + 4 * p + r + 1, bits(z), False


def operands(node):
    kind = node[0]
    return node[1] if kind == "tuple" else node[2] if kind in ("call", "prim") else [node[3]] if kind == "case" else node[1:]


class Run:
    def __init__(self, doc, limit=None, work=None, construction=None, names="scope", last_go=False, names_free=False):
        assert names in ("scope", "last") and not (names_free and (names == "last" or last_go))
        self.last_use, self.last_go, self.names_free = names == "last", last_go, names_free
        self.free = {}              # (definition, site) -> names read in it and bound outside it
        self.doc = doc
        grant = doc["grant"]
        self.W = grant["W"] if work is None else work
        self.C = grant["C"] if construction is None else construction
        self.L = grant.get("L") if limit is None else limit     # None: no limit
        self.count = {"option": 2, "order": 3, "truth": 2}
        declared = doc["declarations"]
        self.count.update(declared.items() if isinstance(declared, dict) else declared)
        self.pool, self.made = doc["pool"], {}
        self.empty = V("tuple")
        self.none = V("case", slots=(self.empty,), tag=("option", 2, 0))
        self.zero = V("nat", n=0)
        self.defs = doc["program"]["definitions"]
        self.calls = []             # the places (name or None, value) of each open call, the running one last
        self.readable = []          # for each open call, the names that a local can still read
        self.held = None            # the result on its way to its next owner
        self.visits, self.events = {}, []
        self.paid = [0, 0]
        self.commits, self.largest = 0, 0
        s = doc["context"]["schedule"]
        self.stop = None if isinstance(s, str) else (tuple(s["selection"]), s["after"], s["cause"])

    def start(self, label):
        """A value of the start. It is never formed, so it counts 0."""
        if label not in self.made:
            e = self.pool[label]
            if isinstance(e, int): v = V("nat", n=e)
            elif e[0] == "natural": v = V("nat", n=int(e[2][::-1], 2))
            elif e[0] == "tuple": v = V("tuple", slots=tuple(map(self.start, e[1])))
            else: v = V("case", slots=(self.start(e[4]),), tag=(e[1], e[2], e[3]))
            self.made[label] = v
        return self.made[label]

    # ---- what can still be read ------------------------------------------
    def reads(self, d, site):
        key = (d, site)
        if key not in self.free:
            node = self.defs[d]["sites"][site]
            kind, some = node[0], set()
            if kind == "local": some.add(node[1])
            elif kind == "literal": pass
            elif kind == "let": some |= self.reads(d, node[1]) | (self.reads(d, node[2]) - {f"{d}.{site}"})
            elif kind == "case_of": some |= self.reads(d, node[1]) | self.choices(d, site, node)
            else:
                for child in operands(node): some |= self.reads(d, child)
            self.free[key] = frozenset(some)
        return self.free[key]

    def choices(self, d, site, node):
        some = set() if node[4] is None else set(self.reads(d, node[4]))      # None: no else
        for k, (_, body) in enumerate(node[3]): some |= self.reads(d, body) - {f"{d}.{site}.b{k}"}
        return some

    def kept(self, i, upto=None):
        """The values in the places that open call i still keeps (among its first upto places)."""
        places = self.calls[i][:upto]
        return [v for name, v in places if name is None or not self.last_use or name in self.readable[i]]

    # ---- the count -------------------------------------------------------
    def alive(self):
        """(cells of formed values that a place reaches, cells of the open calls)"""
        kept = [self.kept(i) for i in range(len(self.calls))]
        seen, todo, cells = set(), [v for vs in kept for v in vs], 0
        if self.held is not None: todo.append(self.held)
        while todo:
            v = todo.pop()
            if v.cells and id(v) not in seen:      # what is of the start holds only what is of the start
                seen.add(id(v)); cells += v.cells; todo.extend(v.slots)
        waiting = sum(1 + (0 if self.names_free else len(vs)) for vs in kept[:-1])
        return cells, waiting + (1 if self.calls else 0)

    # ---- one event -------------------------------------------------------
    def event(self, d, site, kind, w, c, g=None, both=False):
        """Quote, the three checks in their order, the stops, the payment."""
        g = c if g is None else g
        key = (d, site)
        visit = self.visits[key] = self.visits.get(key, 0) + 1
        values, calls = self.alive()
        line = {"site": f"{d}.{site}", "visit": visit, "event": kind, "values": values, "calls": calls,
                "growth": g, "check": None, "paid": False}
        self.events.append(line)
        stop = self.stop and self.stop[0] == (d, site, visit) and self.stop[1]
        if stop == "before-quote": raise End({"stop": {"cause": self.stop[2]}})
        if w is None or w > self.W - self.paid[0]: raise End({"stop": {"axis": "work"}})
        if c > self.C - self.paid[1]: raise End({"stop": {"axis": "construction"}})
        if g > 0:
            asked = values + calls + g
            fits = self.L is None or asked <= self.L
            line["check"] = {"affordable": fits, "calls": calls, "growth": g, "values": values}
            if not fits: raise End({"stop": {"axis": "live"}})
            self.largest = max(self.largest, asked)
        if stop == "hold": raise End({"stop": {"cause": self.stop[2]}})
        self.paid[0] += w; self.paid[1] += c; self.commits += 1
        line["paid"], line["sum"] = True, tuple(self.paid)
        if stop == "commit": raise End({"stop": {"cause": self.stop[2]}})

    # ---- evaluation ------------------------------------------------------
    def eval(self, d, site, env, last, after=frozenset()):
        """The value of a site, or JUMP with the arguments left in self.args.

        env maps a binder to its value, as a chain (name, value, rest). The place of
        a binder stands in the list of the call. last: is this in last place?
        after: the names that can still be read in this activation once this site is done."""
        node = self.defs[d]["sites"][site]
        kind, places = node[0], self.calls[-1]
        if kind == "local":
            e = env
            while e[0] != node[1]: e = e[2]
            self.readable[-1] = after | {node[1]}
            self.event(d, site, "local", 1, 0)
            return e[1]
        if kind == "literal":
            self.readable[-1] = after
            self.event(d, site, "literal", 1, 0)
            return self.start(node[1])
        if kind == "let":
            first = self.eval(d, node[1], env, False, after | (self.reads(d, node[2]) - {f"{d}.{site}"}))
            depth = len(places)
            places.append((f"{d}.{site}", first))
            out = self.eval(d, node[2], (f"{d}.{site}", first, env), last, after)
            if out is not JUMP: del places[depth:]
            return out
        if kind == "case_of":
            subject = self.eval(d, node[1], env, False, after | self.choices(d, site, node))
            depth = len(places)
            if subject.kind != "case" or subject.tag[:2] != (node[2], self.count[node[2]]): return self.none
            for k, (j, body) in enumerate(node[3]):
                if j == subject.tag[2]:
                    payload = subject.slots[0]
                    places.append((f"{d}.{site}.b{k}", payload))          # the payload has its owner, the subject goes
                    out = self.eval(d, body, (f"{d}.{site}.b{k}", payload, env), last, after)
                    if out is not JUMP: del places[depth:]
                    return out
            return self.eval(d, node[4], env, last, after)
        depth = len(places)
        children = operands(node)
        later = [after]                             # later[-1-k]: readable once operand k is done
        for child in reversed(children[1:]): later.append(later[-1] | self.reads(d, child))
        for child in children: places.append((None, self.eval(d, child, env, False, later.pop())))
        got = [v for _, v in places[depth:]]
        self.readable[-1] = after
        if kind == "call":
            jump = last and (self.last_go or node[1] == d)
            asks = 0 if jump else 1 if self.names_free else 1 + len(self.kept(-1, depth))
            self.event(d, site, "call", 1, 0, g=asks)
            if jump:
                self.next, self.args = node[1], got
                return JUMP
            del places[depth:]
            return self.enter(node[1], got)
        out = self.operate(d, site, kind, node, got)
        self.held = out                             # the result has its owner before the operands go
        del places[depth:]
        self.held = None
        return out

    def operate(self, d, site, kind, node, got):
        if kind == "tuple":
            j = len(got)
            self.event(d, site, kind, sum(map(h, got)) + j + 1, j + 1, both=True)
            return V("tuple", slots=tuple(got), cells=j + 1)
        if kind == "case":
            self.event(d, site, kind, h(got[0]) + 2, 2, both=True)
            return V("case", slots=(got[0],), tag=(node[1], self.count[node[1]], node[2]), cells=2)
        if kind == "length":
            if got[0].kind != "tuple":
                self.event(d, site, kind, h(got[0]) + 1, 0)
                return self.none
            j = len(got[0].slots)
            self.event(d, site, kind, 1 + bits(j), bits(j))
            return V("nat", n=j, cells=bits(j))
        if kind == "get":
            t, i = got
            if t.kind == "tuple" and i.kind == "nat" and i.n < len(t.slots):
                self.event(d, site, kind, 2 + bits(i.n), 0)
                return t.slots[i.n]
            self.event(d, site, kind, h(t) + h(i) + 1, 0)
            return self.none
        op, (x, y) = node[1], got
        w, c, both = price(op, x, y, self.W - self.paid[0])
        self.event(d, site, op, w, c if c is not None else 0, both=both)
        if x.kind != "nat" or y.kind != "nat": return self.none
        x, y = x.n, y.n
        if op == "compare": return V("case", slots=(self.empty,), tag=("order", 3, (x > y) - (x < y) + 1), cells=2)
        if op == "divmod":
            if y == 0: return V("tuple", slots=(self.zero, got[0]), cells=3)
            q, r = divmod(x, y)
            return V("tuple", slots=(V("nat", n=q, cells=bits(q)), V("nat", n=r, cells=bits(r))), cells=3)
        n = {"add": lambda: x + y, "sub": lambda: max(x - y, 0), "mul": lambda: x * y, "shl": lambda: 0 if x == 0 else x << y,
             "shr": lambda: x >> y if y <= x.bit_length() else 0, "and": lambda: x & y, "or": lambda: x | y, "xor": lambda: x ^ y}[op]()
        return V("nat", n=n, cells=bits(n))

    def enter(self, name, args):
        """An open call, from its Commit to the return of its value; a jump stays inside."""
        self.calls.append([]); self.readable.append(frozenset())
        while True:
            definition = self.defs[name]
            places = self.calls[-1] = []
            if "rules" in definition:
                if not self.last_use: places += [(None, a) for a in args]    # no local reads these
                for r, rule in enumerate(definition["rules"]):
                    found = []
                    if all(self.match(p, a, found) for p, a in zip(rule["patterns"], args)):
                        body, env = rule["body"], None
                        for x, v in found:
                            places.append((f"{name}.r{r}.{x}", v)); env = (f"{name}.r{r}.{x}", v, env)
                        break
                else:
                    raise End({"failure": (name, args)})
            else:
                body, env = definition["root"], None
                for p, v in zip(definition["parameters"], args):
                    places.append((f"{name}.{p}", v)); env = (f"{name}.{p}", v, env)
            out = self.eval(name, body, env, True)
            if out is not JUMP:
                self.calls.pop(); self.readable.pop()
                return out
            name, args = self.next, self.args

    def match(self, p, v, found):
        while True:
            if p[0] == "var":
                found.append((p[1], v)); return True
            _, choice, j, below = p
            if v.kind != "case" or v.tag != (choice, self.count[choice], j): return False
            v = v.slots[0]
            if not below: return v.kind == "tuple" and not v.slots
            p = below[0]

    def run(self):
        doc = self.doc
        entry, x = doc["program"]["entry"], self.start(doc["admissions"][doc["offered"][0]])
        try:
            self.event(entry, "entry", "entry", 1, 0, g=1)
            value = self.enter(entry, [x])
            blocks, (at,) = parts([value])
            self.end = {"blocks": blocks, "result": at}
        except End as e:
            self.end = e.args[0]
            if "failure" in self.end:
                name, args = self.end["failure"]
                blocks, at = parts(args)
                self.end = {"blocks": blocks, "failure": {"arguments": at, "definition": name}}
        return self


def parts(roots):
    """Each different content once, the parts first, in the order in which a walk from the left finishes them."""
    table, by_id, blocks = {}, {}, []
    def finish(v):
        todo = [(v, 0)]
        while todo:
            v, k = todo.pop()
            if id(v) in by_id: continue
            if k < len(v.slots):
                todo.append((v, k + 1)); todo.append((v.slots[k], 0)); continue
            at = [by_id[id(s)] for s in v.slots]
            entry = ["natural", v.n] if v.kind == "nat" else ["tuple", at] if v.kind == "tuple" else ["case", *v.tag, at[0]]
            key = json.dumps(entry)
            if key not in table:
                table[key] = len(blocks); blocks.append(entry)
            by_id[id(v)] = table[key]
    out = []
    for r in roots:
        finish(r); out.append(by_id[id(r)])
    return blocks, out


HERE = os.path.dirname(os.path.abspath(__file__))
STARTS = os.path.join(os.path.dirname(HERE), "shelfrec")
VARIANTS = {"base": {}, "last_use": {"names": "last"}, "last_go": {"last_go": True},
            "last_use_and_go": {"names": "last", "last_go": True}, "names_free": {"names_free": True}}


def tiny(definitions, x, declarations=()):
    return {"grant": {"W": 10**6, "C": 10**6, "L": 10**6}, "declarations": dict(declarations), "pool": {"x": x},
            "program": {"entry": "f", "definitions": definitions}, "admissions": {"a": "x"}, "offered": ["a"],
            "context": {"schedule": "none"}}


def asked(doc, **how):
    """[(event, values, calls, growth)] of the events that have the live check."""
    run = Run(doc, **how).run()
    return [(e["event"], e["values"], e["calls"], e["growth"]) for e in run.events if e["check"]], run.largest


def hand():
    """Expected lines worked out on paper from the rule; x is of the start, so it counts 0."""
    # 1. let a = (x,x) in let b = (a) in (b).  a: 3 cells, b: 2, result 2. b holds a, so a stays by reach.
    #    let c = (x,x) in let d = (x) in (x): c and d are read by nothing and go directly.
    f = {"f": {"parameters": ["x"], "root": "r", "sites": {
        "x": ["local", "f.x"], "p": ["tuple", ["x", "x"]], "q": ["tuple", ["x"]], "o": ["tuple", ["x"]],
        "r": ["let", "p", "s"], "s": ["let", "q", "o"]}}}
    assert asked(tiny(f, 5)) == ([("entry", 0, 0, 1), ("tuple", 0, 1, 3), ("tuple", 3, 1, 2), ("tuple", 5, 1, 2)], 8)
    assert asked(tiny(f, 5), names="last") == (
        [("entry", 0, 0, 1), ("tuple", 0, 1, 3), ("tuple", 0, 1, 2), ("tuple", 0, 1, 2)], 4)

    # 2. A name read in only one of two branches. let a = (x,x) in case x of 0: (x) | 1: (a) | else x.
    #    Branch 0 chosen: a goes at the choice, 0+1+2. Branch 1: a is a waiting operand, 3+1+2.
    #    The subject is get((x), 0): its tuple is formed before the choice, so a still counts there: 3+1+2.
    for j, end in ((0, 0), (1, 3)):
        f = {"f": {"parameters": ["x"], "root": "r", "sites": {
            "x": ["local", "f.x"], "a": ["local", "f.r"], "p": ["tuple", ["x", "x"]], "r": ["let", "p", "k"],
            "t": ["tuple", ["x"]], "z": ["literal", "zero"], "g": ["get", "t", "z"],
            "k": ["case_of", "g", "truth", [[0, "u"], [1, "w"]], "x"], "u": ["tuple", ["x"]], "w": ["tuple", ["a"]]}}}
        doc = tiny(f, ["case", "truth", 2, j, "unit"])
        doc["pool"].update(zero=0, unit=["tuple", []])
        assert asked(doc, names="last") == (
            [("entry", 0, 0, 1), ("tuple", 0, 1, 3), ("tuple", 3, 1, 2), ("tuple", end, 1, 2)], 6), asked(doc, names="last")
        assert asked(doc)[0][-1] == ("tuple", 3, 1, 2)

    # 3. A call that waits, a needed afterwards and b (and x) not.
    #    let a = (x,x) in let b = (x) in (g(b), a);  g(y) = (y,y).
    #    call: a and argument b alive, 3+2; asks 1 + {a} = 2; peak 5+1+2 = 8.
    #    in g: caller 1+1, g 1; values a 3 + b 2; forms 3: 5+3+3 = 11.  Then (g(b), a): b lives in the result:
    #    3+2+3 values, 1 call, 3 = 12.   Base: names x a b wait: call asks 4, g's tuple is 5+(1+3+1)+3 = 13.
    f = {"f": {"parameters": ["x"], "root": "r", "sites": {
        "x": ["local", "f.x"], "a": ["local", "f.r"], "b": ["local", "f.s"], "p": ["tuple", ["x", "x"]], "q": ["tuple", ["x"]],
        "r": ["let", "p", "s"], "s": ["let", "q", "o"], "c": ["call", "g", ["b"]], "o": ["tuple", ["c", "a"]]}},
        "g": {"parameters": ["y"], "root": "o", "sites": {"y": ["local", "g.y"], "o": ["tuple", ["y", "y"]]}}}
    assert asked(tiny(f, 5), names="last") == ([("entry", 0, 0, 1), ("tuple", 0, 1, 3), ("tuple", 3, 1, 2),
        ("call", 5, 1, 2), ("tuple", 5, 3, 3), ("tuple", 8, 1, 3)], 12)
    assert asked(tiny(f, 5)) == ([("entry", 0, 0, 1), ("tuple", 0, 1, 3), ("tuple", 3, 1, 2),
        ("call", 5, 1, 4), ("tuple", 5, 5, 3), ("tuple", 8, 1, 3)], 13)
    assert asked(tiny(f, 5), names_free=True)[0][3:5] == [("call", 5, 1, 1), ("tuple", 5, 2, 3)]

    # 4. The same operand site twice: let a = (x) in add(c, c), c = g(a), g(y) = length y.
    #    First call: a is still to be read, asks 1+1. Second: only the waiting first operand, asks 1+1,
    #    but a is now gone from the caller: y alone holds it, then length's 1 cell: values 2+1, calls 1+1+1.
    f = {"f": {"parameters": ["x"], "root": "r", "sites": {
        "x": ["local", "f.x"], "a": ["local", "f.r"], "p": ["tuple", ["x"]], "r": ["let", "p", "o"],
        "c": ["call", "g", ["a"]], "o": ["prim", "add", ["c", "c"]]}},
        "g": {"parameters": ["y"], "root": "o", "sites": {"y": ["local", "g.y"], "o": ["length", "y"]}}}
    assert asked(tiny(f, 5), names="last")[0] == [("entry", 0, 0, 1), ("tuple", 0, 1, 2),
        ("call", 2, 1, 2), ("length", 2, 3, 1), ("call", 3, 1, 2), ("length", 3, 3, 1), ("add", 2, 1, 2)]

    # 5. A last call of another definition whose parameters have rules.
    #    f(x) = let a = (x,x) in h(a);  h | v = (x5).  Without last_go the call asks 1 (last use) or 3 (base).
    f = {"f": {"parameters": ["x"], "root": "r", "sites": {
        "x": ["local", "f.x"], "a": ["local", "f.r"], "p": ["tuple", ["x", "x"]], "r": ["let", "p", "c"], "c": ["call", "h", ["a"]]}},
        "h": {"parameters": ["y"], "rules": [{"patterns": [["var", "v"]], "body": "o"}],
              "sites": {"l": ["literal", "x"], "o": ["tuple", ["l"]]}}}
    d = tiny(f, 5)
    assert asked(d)[0][2:] == [("call", 3, 1, 3), ("tuple", 3, 4, 2)]
    assert asked(d, names="last")[0][2:] == [("call", 3, 1, 1), ("tuple", 0, 2, 2)]
    assert asked(d, last_go=True)[0][2:] == [("tuple", 3, 1, 2)]
    assert asked(d, names="last", last_go=True)[0][2:] == [("tuple", 0, 1, 2)]


def peaks(path):
    doc = json.load(open(path, encoding="utf-8"))
    out, same = [], None
    for how in VARIANTS.values():
        run = Run(doc, **how).run()
        assert run.end.get("stop", {}).get("axis") != "live", path
        what = (run.end, run.paid, [(e["site"], e["visit"], e["paid"]) for e in run.events])
        assert same is None or same == what, path       # the count must not change the run
        same = what
        out.append(run.largest)
    return os.path.basename(path)[:-len(".start.json")], out


def main():
    hand()
    paths = sorted(glob.glob(os.path.join(STARTS, "*.start.json")))
    assert len(paths) == 30, len(paths)
    with Pool(4) as pool: rows = pool.map(peaks, paths, chunksize=1)
    with open(os.path.join(HERE, "peaks.tsv"), "w", encoding="utf-8") as f:
        for row in [["name", *VARIANTS]] + [[n, *p] for n, p in rows]: print(*row, sep="\t", file=f)


if __name__ == "__main__":
    main()
