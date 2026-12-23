#!/usr/bin/env python3
"""Blind model of PAGE.md. stdin: JSONL starts; stdout: JSONL observer objects.

An explicit-stack machine (no Python recursion). V comes from holder tracking:
every owner is acquired/released one by one, a formed identity counts one
reference per owner and per reference from a live formed identity, and its cells
leave V when the count reaches zero. --check also recomputes V at every event as
reachability from the owner multiset and compares.
--visits=event numbers a visit at its event, not on reaching the site (see notes).
A harness stop prints {"harness": reason, "id": ...}, with no "outcome", exit 1.
"""
import json
import sys
from collections import Counter

CAP = 200000


class Harness(Exception):
    pass


class Stop(Exception):
    pass


def bw(n):
    return max(1, n.bit_length())


def children(e):
    k = e[0]
    if k in ("literal", "local"):
        return []
    if k == "let":
        return [e[2], e[3]]
    if k == "analysis":
        return [e[1]] + [a[2] for a in e[3]] + ([e[4]] if e[4] is not None else [])
    return operand_sites(e)


def operand_sites(e):
    k = e[0]
    if k in ("literal", "local"):
        return []
    if k == "tuple":
        return e[1]
    if k == "case":
        return [e[3]]
    if k == "length":
        return [e[1]]
    if k == "get":
        return [e[1], e[2]]
    if k in ("prim", "call"):
        return e[2]
    raise Harness("unknown expression " + repr(k))


def positions(sites, root):
    """r(root), by iterative postorder."""
    r, todo = {}, [(root, False)]
    while todo:
        s, ready = todo.pop()
        if s in r:
            continue
        e = sites[s]
        if not ready:
            todo.append((s, True))
            todo.extend((c, False) for c in children(e))
        elif e[0] == "let":
            r[s] = max(r[e[2]], 1 + r[e[3]])
        elif e[0] == "analysis":
            r[s] = max([1, r[e[1]]] + [1 + r[a[2]] for a in e[3]]
                       + ([r[e[4]]] if e[4] is not None else []))
        else:
            r[s] = max([1] + [i + r[c] for i, c in enumerate(operand_sites(e))])
    return r[root]


def pattern_vars(p):
    while p is not None and p[0] == "case":
        p = p[3]
    return 0 if p is None else 1


def reserve(d):
    n = 1 + len(d["params"])
    if "rules" in d:
        return n + max(sum(map(pattern_vars, u["patterns"])) + positions(d["sites"], u["body"])
                       for u in d["rules"])
    return n + positions(d["sites"], d["root"])


class Run:
    def __init__(self, start, check=False, visits="reach"):
        self.s, self.check, self.at_event = start, check, visits == "event"
        self.defs = start["defs"]
        self.F = {}
        self.vals = {"empty": ("tuple", ()), "none": ("case", "option", 0, "empty")}
        for n, v in start["pool"].items():
            if isinstance(v, int):
                w = ("nat", v)
            elif v[0] == "tuple":
                w = ("tuple", tuple("doc:" + c for c in v[1]))
            else:
                w = ("case", v[1], v[2], "doc:" + v[3])
            self.vals["doc:" + n] = w
        self.size, self.refs = {}, {}   # live formed identities only
        self.owners = Counter()
        self.V = self.R = self.peak = self.w = self.c = self.formed = 0
        self.events, self.visits = [], Counter()

    # ---- holders
    def acquire(self, x):
        self.owners[x] += 1
        if x in self.refs:
            self.refs[x] += 1
        elif x.startswith("formed:"):
            raise AssertionError("owner of a dead identity " + x)
        return x

    def release(self, x):
        self.owners[x] -= 1
        if self.owners[x] <= 0:
            assert self.owners.pop(x) == 0, x
        todo = [x]
        while todo:
            y = todo.pop()
            if y in self.refs:
                self.refs[y] -= 1
                if self.refs[y] == 0:
                    del self.refs[y]
                    self.V -= self.size.pop(y)
                    todo.extend(self.out(y))

    def out(self, x):
        v = self.vals[x]
        return v[1] if v[0] == "tuple" else (v[3],) if v[0] == "case" else ()

    def form(self, value, cells):
        self.formed += 1
        x = "formed:%d" % self.formed
        self.vals[x], self.size[x], self.refs[x] = value, cells, 0
        self.V += cells
        for y in self.out(x):
            if y in self.refs:
                self.refs[y] += 1
        return self.acquire(x)

    def reachable(self):
        seen, todo = set(), list(self.owners)
        while todo:
            x = todo.pop()
            if x not in seen:
                seen.add(x)
                todo.extend(self.out(x))
        return sum(self.size[x] for x in seen if x.startswith("formed:"))

    # ---- events
    def reach(self, d, site):
        if self.at_event:
            return None
        self.visits[d, site] += 1
        return self.visits[d, site]

    def pay(self, d, site, visit, row, ops, W, C, g, act):
        """act performs the commit and returns the event's result identity or None."""
        if len(self.events) >= CAP:
            raise Harness("event cap %d" % CAP)
        if visit is None:
            self.visits[d, site] += 1
            visit = self.visits[d, site]
        if self.check:
            assert self.V == self.reachable(), (site, self.V, self.reachable())
        V, R, L = self.V, self.R, self.s["L"]
        out, deficit, result = "paid", None, None
        if W > self.s["W"] - self.w:
            out = "work"
        elif C > self.s["C"] - self.c:
            out = "construction"
        elif g > 0 and L is not None and V + R + g > L:
            out, deficit = "live", V + R + g - L
        else:
            self.w += W
            self.c += C
            self.peak = max(self.peak, V + R + g)
            result = act()
        self.events.append({"site": [d, site, visit], "row": row, "operands": list(ops),
                            "quote": [W, C], "V": V, "R": R, "g": g, "outcome": out,
                            "result": result, "deficit": deficit})
        if out != "paid":
            raise Stop(out)
        return result

    def frame(self, name):
        if name not in self.F:
            self.F[name] = reserve(self.defs[name])
        return self.F[name]

    def nat(self, x):
        v = self.vals[x]
        if v[0] != "nat":
            raise Harness("ill-typed: natural expected at " + x)
        return v[1]

    def fields(self, x):
        v = self.vals[x]
        if v[0] != "tuple":
            raise Harness("ill-typed: tuple expected at " + x)
        return v[1]

    def h(self, x):
        v = self.vals[x]
        return bw(v[1]) if v[0] == "nat" else 1

    def compute(self, d, site, visit, e, a):
        """Data rows with operands a; returns the held result."""
        k = e[0]
        if k == "tuple":
            row, W, C, v = k, 1 + len(a) + sum(map(self.h, a)), 1 + len(a), ("tuple", tuple(a))
        elif k == "case":
            row, W, C, v = k, 2 + self.h(a[0]), 2, ("case", e[1], e[2], a[0])
        elif k == "length":
            n = len(self.fields(a[0]))
            row, W, C, v = k, 1 + bw(n), bw(n), ("nat", n)
        elif k == "get":
            fs, i = self.fields(a[0]), self.nat(a[1])
            hit = fs[i] if i < len(fs) else "none"
            return self.pay(d, site, visit, k, a, 2 + bw(i), 0, 0, lambda: self.acquire(hit))
        else:
            row, x, y = e[1], self.nat(a[0]), self.nat(a[1])
            p, q = bw(x), bw(y)
            m, t = max(p, q), bw(2 * (p + q + 2))
            if row == "add":
                W, v = p + q + 3 * (m + 1) + 4 * t, ("nat", x + y)
                C = bw(x + y)
            elif row == "sub":
                W, v = p + q + p + 4 * t + 2 * (m + 1), ("nat", max(0, x - y))
                C = bw(max(0, x - y))
            elif row == "compare":
                W = p + q + 4 + 4 * t + (2 * m if p == q else 0)
                C, v = 2, ("case", "order", 0 if x < y else 1 if x == y else 2, "empty")
            else:
                raise Harness("unknown primitive " + repr(row))
        return self.pay(d, site, visit, row, a, W, C, C, lambda: self.form(v, C))

    # ---- activation
    def match(self, p, x, env):
        while True:
            if p is None:
                return self.vals[x] == ("tuple", ())
            if p[0] == "var":
                env[p[1]] = x
                return True
            v = self.vals[x]
            if v[0] != "case" or v[1] != p[1] or v[2] != p[2]:
                return False
            p, x = p[3], v[3]

    def activate(self, name, args):
        """args are already owned; returns (site, env, activation owners)."""
        d = self.defs[name]
        if len(args) != len(d["params"]):
            raise Harness("arity of " + name)
        if "rules" not in d:
            return d["root"], dict(zip(d["params"], args)), list(args)
        for u in d["rules"]:
            env = {}
            if all([self.match(p, x, env) for p, x in zip(u["patterns"], args)]):
                return u["body"], env, list(args) + [self.acquire(x) for x in env.values()]
        raise Stop("no-rule")

    def open(self, F):
        self.R += F

    def run(self):
        s, stack = self.s, []
        d = s["entry"]
        arg = self.acquire("doc:" + s["arg"])
        F = self.frame(d)
        self.pay(d, "$entry", self.reach(d, "$entry"), "entry", [arg], 1, 0, F,
                 lambda: self.open(F))
        site, env, held = self.activate(d, [arg])
        stack.append(("activation", None, F, held))
        tail, result = True, None       # result None: evaluate site; else return it
        while True:
            if result is None:
                e = self.defs[d]["sites"][site]
                k = e[0]
                if k == "let":
                    stack.append(("let", e[1], e[3], env, tail))
                    site, tail = e[2], False
                elif k == "analysis":
                    stack.append(("analysis", e, env, tail))
                    site, tail = e[1], False
                elif k in ("literal", "local"):
                    x = "doc:" + e[1] if k == "literal" else env[e[1]]
                    result = self.pay(d, site, self.reach(d, site), k, [], 1, 0, 0,
                                      lambda: self.acquire(x))
                else:
                    stack.append(("paid", site, self.reach(d, site), e, env, tail, []))
                    result = ""         # "" enters the operand loop with no operand
                continue
            if not stack:
                break
            top = stack[-1]
            kind = top[0]
            if kind == "paid":
                _, here, visit, e, oenv, otail, got = top
                if result:
                    got.append(result)
                kids = operand_sites(e)
                if len(got) < len(kids):
                    site, env, tail, result = kids[len(got)], oenv, False, None
                    continue
                stack.pop()
                if e[0] != "call":
                    result = self.compute(d, here, visit, e, got)
                    for x in got:
                        self.release(x)
                    continue
                name = e[1]
                if name == d and otail:
                    self.pay(d, here, visit, "jump", got, 1, 0, 0, lambda: None)
                    while stack[-1][0] == "binder":
                        self.release(stack.pop()[1])
                    _, caller, F, held = stack.pop()
                    for x in held:
                        self.release(x)
                else:
                    caller, F = d, self.frame(name)
                    self.pay(d, here, visit, "call", got, 1, 0, F, lambda: self.open(F))
                d = name
                site, env, held = self.activate(d, got)
                stack.append(("activation", caller, F, held))
                tail, result = True, None
            elif kind == "let":
                stack[-1] = ("binder", result)
                env = dict(top[3])
                env[top[1]] = result
                site, tail, result = top[2], top[4], None
            elif kind == "analysis":
                _, e, env, tail = top
                stack.pop()
                v = self.vals[result]
                right = v[0] == "case" and v[1] == e[2]
                arm = next((a for a in e[3] if right and a[0] == v[2]), None)
                if arm is not None:
                    self.acquire(v[3])
                    self.release(result)
                    stack.append(("binder", v[3]))
                    env = dict(env)
                    env[arm[1]] = v[3]
                    site, result = arm[2], None
                else:
                    self.release(result)
                    if right and e[4] is not None:
                        site, result = e[4], None
                    else:
                        result = self.acquire("none")
            elif kind == "binder":
                stack.pop()
                self.release(top[1])
            else:                       # activation returns; its result stays owned
                stack.pop()
                for x in top[3]:
                    self.release(x)
                self.R -= top[2]
                d = top[1]
        assert self.R == 0 and self.owners == Counter([result])
        return result

    def text(self, x):
        """JSON text of the decoded value, iteratively."""
        parts, todo = [], [(x, True)]
        while todo:
            y, is_id = todo.pop()
            if not is_id:
                parts.append(y)
                continue
            v = self.vals[y]
            if v[0] == "nat":
                parts.append(str(v[1]))
            elif v[0] == "case":
                parts.append('["case", %s, %s, ' % (json.dumps(v[1]), json.dumps(v[2])))
                todo += [("]", False), (v[3], True)]
            else:
                todo.append(("]", False))
                for i in range(len(v[1]) - 1, -1, -1):
                    todo.append((v[1][i], True))
                    if i:
                        todo.append((", ", False))
                todo.append(("[", False))
        return "".join(parts)

    def line(self):
        value = "null"
        try:
            value = self.text(self.run())
            outcome = "return"
        except Stop as stop:
            outcome = stop.args[0]
        head = json.dumps({"id": self.s["id"], "outcome": outcome, "peak": self.peak,
                           "paid": [self.w, self.c], "events": self.events}, sort_keys=True)
        return head[:-1] + ', "value": ' + value + "}"     # "value" sorts last


def main():
    if hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)
    check = "--check" in sys.argv
    visits = "event" if "--visits=event" in sys.argv else "reach"
    bad = 0
    for text in sys.stdin:
        if not text.strip():
            continue
        start = json.loads(text)
        try:
            print(Run(start, check, visits).line())
        except (Harness, KeyError) as x:
            bad = 1
            print(json.dumps({"harness": repr(x), "id": start["id"]}, sort_keys=True))
    return bad


if __name__ == "__main__":
    sys.exit(main())
