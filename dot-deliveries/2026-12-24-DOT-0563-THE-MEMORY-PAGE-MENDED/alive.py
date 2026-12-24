"""Follow one run of a start document and say what is alive at each event.

Written from PAGE.md with the repairs of PAGE-FIXES.md, from edition 3 and from
table E4-b, before MERGE.md or any tool of the two earlier branches was opened.

What is alive is not counted up and down. The places (A-b) are kept as they are,
one list for each open call, and at each check everything formed that can be
reached from a place is added up anew. So an error of bookkeeping can't hide.

usage: python3 -I alive.py START.json [L]     one line for each event, then the end
"""
import json, sys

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


class Run:
    def __init__(self, doc, limit=None, work=None, construction=None, names="scope"):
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
        self.calls = []             # the places of each open call, the running one last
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

    # ---- the count -------------------------------------------------------
    def alive(self):
        """(cells of formed values that a place reaches, cells of the open calls)"""
        seen, todo, cells = set(), [v for places in self.calls for v in places], 0
        if self.held is not None: todo.append(self.held)
        while todo:
            v = todo.pop()
            if v.cells and id(v) not in seen:      # what is of the start holds only what is of the start
                seen.add(id(v)); cells += v.cells; todo.extend(v.slots)
        waiting = sum(1 + len(places) for places in self.calls[:-1])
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
    def eval(self, d, site, env, last):
        """The value of a site, or JUMP with the arguments left in self.args.

        env maps a binder to its value, as a chain (name, value, rest). The place of
        a binder stands in the list of the call. last: is this in last place?"""
        node = self.defs[d]["sites"][site]
        kind, places = node[0], self.calls[-1]
        if kind == "local":
            e = env
            while e[0] != node[1]: e = e[2]
            self.event(d, site, "local", 1, 0)
            return e[1]
        if kind == "literal":
            self.event(d, site, "literal", 1, 0)
            return self.start(node[1])
        if kind == "let":
            first = self.eval(d, node[1], env, False)
            depth = len(places)
            places.append(first)
            out = self.eval(d, node[2], (f"{d}.{site}", first, env), last)
            if out is not JUMP: del places[depth:]
            return out
        if kind == "case_of":
            subject = self.eval(d, node[1], env, False)
            depth = len(places)
            if subject.kind != "case" or subject.tag[:2] != (node[2], self.count[node[2]]): return self.none
            for k, (j, body) in enumerate(node[3]):
                if j == subject.tag[2]:
                    payload = subject.slots[0]
                    places.append(payload)          # the payload has its owner, the subject goes
                    out = self.eval(d, body, (f"{d}.{site}.b{k}", payload, env), last)
                    if out is not JUMP: del places[depth:]
                    return out
            return self.eval(d, node[4], env, last)
        depth = len(places)
        children = node[1] if kind == "tuple" else node[2] if kind in ("call", "prim") else \
            [node[3]] if kind == "case" else node[1:]
        for child in children: places.append(self.eval(d, child, env, False))
        got = places[depth:]
        if kind == "call":
            jump = last and node[1] == d
            self.event(d, site, "call", 1, 0, g=0 if jump else 1 + depth)
            if jump:
                self.args = got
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
        self.calls.append(list(args))
        while True:
            definition, places = self.defs[name], self.calls[-1]
            if "rules" in definition:
                for r, rule in enumerate(definition["rules"]):
                    found = []
                    if all(self.match(p, a, found) for p, a in zip(rule["patterns"], args)):
                        body, env = rule["body"], None
                        for x, v in found:
                            places.append(v); env = (f"{name}.r{r}.{x}", v, env)
                        break
                else:
                    raise End({"failure": (name, args)})
            else:
                body, env = definition["root"], None
                for p, v in zip(definition["parameters"], args): env = (f"{name}.{p}", v, env)
            out = self.eval(name, body, env, True)
            if out is not JUMP:
                self.calls.pop()
                return out
            args = self.args
            self.calls[-1] = list(args)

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


if __name__ == "__main__":
    run = Run(json.load(open(sys.argv[1], encoding="utf-8")), int(sys.argv[2]) if len(sys.argv) > 2 else None).run()
    for e in run.events:
        print(f"{e['site']:<24} {e['event']:<8} values {e['values']:>5}  calls {e['calls']:>5}  asks {e['growth']:>4}"
              + ("" if e["check"] else "  no check") + ("" if e["paid"] else "  NOT PAID"))
    print(json.dumps({"end": run.end, "largest_alive": run.largest, "paid": run.paid}, ensure_ascii=False))
