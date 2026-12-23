#!/usr/bin/env python3
"""Second, independent implementation of profile a4-live, from EDITION.md alone.

stdin: one start document (JSON) per line.  stdout: one compact JSON line per document.
Option --check: at every quote and every step, recompute V by walking from all holders and
R from the open activations, and compare both with the running sums.

How V is kept.  Each formed value counts the references to it: one per holder of table L-b
and one per slot of a living value.  At 0 it is dead: its cost leaves V and its slots are
let go.  Values of the document cost nothing, contain only values of the document, and are
not counted.
"""
import json
import re
import sys

sys.set_int_max_str_digits(0)


def bits(x):
    return x.bit_length() or 1


# ---------------------------------------------------------------- values

NATURAL, TUPLE, CASE = "natural", "tuple", "case"


class Value:
    __slots__ = ("kind", "number", "slots", "choice", "j", "formed", "cost", "refs")

    def __init__(self, kind, number=None, slots=(), choice=None, j=None):
        self.kind = kind
        self.number = number    # of a natural
        self.slots = slots      # fields of a tuple; the one payload of a case
        self.choice = choice    # (name, count) of a case
        self.j = j
        self.formed = None      # k, if this is what formation k made
        self.cost = 0
        self.refs = 0


def natural(x):
    return Value(NATURAL, number=x)


def h(v):
    return bits(v.number) if v.kind == NATURAL else 1


EMPTY = Value(TUPLE)
NONE = Value(CASE, slots=(EMPTY,), choice=("option", 2), j=0)


def text(value):
    out, todo = [], [value]
    while todo:
        v = todo.pop()
        if isinstance(v, str):
            out.append(v)
        elif v.kind == NATURAL:
            out.append(str(v.number))
        elif v.kind == CASE:
            out.append("%s.%d(" % (v.choice[0], v.j))
            todo += [")", v.slots[0]]
        else:
            out.append("⟨")
            todo.append("⟩")
            for i in range(len(v.slots) - 1, -1, -1):
                todo.append(v.slots[i])
                if i:
                    todo.append(",")
    return "".join(out)


# ---------------------------------------------------------------- document

class DocumentError(Exception):
    pass


NUMERAL = re.compile(r"0|[1-9][0-9]*")


def read_natural(x):
    if type(x) is int and x >= 0:
        return x
    if type(x) is str and NUMERAL.fullmatch(x):
        return int(x)
    raise DocumentError(repr(x))


def read_grant(document):
    """[W, C, L], or None on the ground missing-required-grant."""
    grant = document.get("grant", {})
    if not isinstance(grant, dict) or set(grant) - {"W", "C", "L"}:
        raise DocumentError("grant")
    given = {key: read_natural(x) for key, x in grant.items()}
    if len(given) < 3:
        return None
    return [given["W"], given["C"], given["L"]]


def read_pool(pool):
    """All values of the pool, built from the leaves up without recursion."""
    done = {}

    def parts(entry):
        if isinstance(entry, list) and entry[0] == "tuple":
            return entry[1]
        if isinstance(entry, list) and entry[0] == "case":
            return [entry[4]]
        return []

    for start in pool:
        todo = [start]
        while todo:
            label = todo[-1]
            entry = pool[label]
            missing = [] if label in done else [p for p in parts(entry) if p not in done]
            if missing:
                todo += missing
                continue
            todo.pop()
            if label in done:
                continue
            slots = tuple(done[p] for p in parts(entry))
            if not isinstance(entry, list):
                done[label] = natural(read_natural(entry))
            elif entry[0] == "natural":
                digits = "".join(str(d) for d in entry[2])
                done[label] = natural(int(digits[::-1] or "0", 2))
            elif entry[0] == "tuple":
                done[label] = Value(TUPLE, slots=slots)
            elif entry[0] == "case":
                done[label] = Value(CASE, slots=slots, j=read_natural(entry[3]),
                                    choice=(entry[1], read_natural(entry[2])))
            else:
                raise DocumentError("pool")
    return done


# ---------------------------------------------------------------- text of a definition

def children(form):
    """The children of a form that has an event, in written order."""
    tag = form[0]
    if tag in ("local", "literal"):
        return []
    if tag in ("call", "prim"):
        return form[2]
    if tag == "tuple":
        return form[1]
    if tag == "case":
        return [form[3]]
    if tag == "length":
        return [form[1]]
    if tag == "get":
        return [form[1], form[2]]
    raise DocumentError("form " + str(tag))


def places(sites, root, r):
    """r(root) of L-c.  r is the table of what is known already in this definition."""
    todo = [root]
    while todo:
        e = todo[-1]
        form = sites[e]
        # (places taken beside the child, child)
        if form[0] == "let":
            needs = [(0, form[1]), (1, form[2])]
        elif form[0] == "case_of":
            needs = [(0, form[1])] + [(1, b) for _, b in form[3]]
            if form[4] is not None:
                needs.append((0, form[4]))
        else:
            needs = list(enumerate(children(form)))
        missing = [c for _, c in needs if c not in r]
        if missing:
            todo += missing
        else:
            todo.pop()
            r[e] = max([1] + [beside + r[c] for beside, c in needs])
    return r[root]


def variables(patterns):
    """The names of the variables, from left to right."""
    names, todo = [], list(reversed(patterns))
    while todo:
        p = todo.pop()
        if p[0] == "var":
            names.append(p[1])
        else:
            todo += p[3]
    return names


def room(definition):
    r, k = {}, len(definition["parameters"])
    if "root" in definition:
        return 1 + k + places(definition["sites"], definition["root"], r)
    return 1 + k + max([len(variables(rule["patterns"])) +
                        places(definition["sites"], rule["body"], r)
                        for rule in definition["rules"]], default=0)


# ---------------------------------------------------------------- the run

class End(Exception):
    """The run ends; args[0] is E."""


class Activation:
    __slots__ = ("d", "room", "bindings", "base")

    def __init__(self, d, room, bindings, base):
        self.d = d
        self.room = room
        self.bindings = bindings    # [binder or None, value], parameters first
        self.base = base            # height of the frame stack at the start


# Frames: what waits for a returned value.
#   (OPERANDS, site, tail, children, values)   the values are holders
#   (LET, site, tail)       waits for the initializer
#   (SUBJECT, site, tail)   waits for the subject
#   (SCOPE,)                ends the last binding, passes the value on
#   (RETURN,)               ends the activation, passes the value on
OPERANDS, LET, SUBJECT, SCOPE, RETURN = range(5)


class Run:
    def __init__(self, document, grant, check):
        self.w, self.c, self.limit = grant
        self.check = check
        self.pool = read_pool(document["pool"])
        self.choices = {"option": 2, "order": 3, "truth": 2}
        for name, count in document.get("declarations") or []:
            self.choices[name] = read_natural(count)
        program = document["program"]
        self.definitions = program["definitions"]
        self.entry = program["entry"]
        offered = document["offered"]
        if isinstance(offered, dict):
            offered = list(offered.values())
        if isinstance(offered, list):
            (offered,) = offered
        self.input = self.pool[document["admissions"][offered]]
        schedule = (document.get("context") or {}).get("schedule")
        self.schedule = schedule if isinstance(schedule, dict) else None
        self.rooms = {d: room(x) for d, x in self.definitions.items()}

        self.V = self.R = 0
        self.formations = 0
        self.largest = 0
        self.events = []
        self.visits = {}
        self.frames = []
        self.activations = []

    # ---- references

    def acquire(self, v):
        if v.formed is not None:
            v.refs += 1
        return v

    def release(self, value):
        todo = [value]
        while todo:
            v = todo.pop()
            if v.formed is None:
                continue
            v.refs -= 1
            if v.refs == 0:
                self.V -= v.cost
                todo += v.slots

    def form(self, v, cost):
        """Makes v a formed value that has one holder: the result."""
        self.formations += 1
        v.formed = self.formations
        v.cost = cost
        v.refs = 1
        self.V += cost
        for s in v.slots:
            self.acquire(s)
        return v

    def audit(self, result=None):
        todo = [] if result is None else [result]
        for f in self.frames:
            if f[0] == OPERANDS:
                todo += f[4]
        for a in self.activations:
            todo += [v for _, v in a.bindings]
        V, seen = 0, set()
        while todo:
            v = todo.pop()
            if id(v) not in seen:
                seen.add(id(v))
                if v.formed is not None:
                    V += v.cost
                todo += v.slots
        R = sum(room(self.definitions[a.d]) for a in self.activations)
        if (V, R) != (self.V, self.R):
            raise AssertionError("walk %r, sums %r" % ((V, R), (self.V, self.R)))

    # ---- one event, from its quote to its payment

    def event(self, d, occurrence, kind, w, c, g, forms=False):
        if self.check:
            self.audit()
        key = (d, occurrence)
        visit = self.visits[key] = self.visits.get(key, 0) + 1
        site = d + "." + occurrence

        def interrupt(after):
            s = self.schedule
            if s and s["after"] == after and list(s["selection"]) == [d, occurrence, visit]:
                raise End({"kind": "interrupted", "after": after, "cause": s["cause"],
                           "site": site, "visit": visit})

        def refuse(axis, live):
            raise End({"kind": "refused", "axis": axis, "site": site, "visit": visit,
                       "live": live})

        interrupt("before-quote")
        if w > self.w:
            refuse("work", None)
        if c > self.c:
            refuse("construction", None)
        live = None
        if g:
            live = [self.V, self.R, g]
            if sum(live) > self.limit:
                refuse("live", live)
        interrupt("hold")
        self.w -= w
        self.c -= c
        if live:
            self.largest = max(self.largest, sum(live))
        self.events.append([site, visit, kind, [w, c],
                            self.formations + 1 if forms else None, live])
        interrupt("commit")

    # ---- the events that aren't calls: each gives its result, held once

    def operation(self, d, site, form, xs):
        tag = form[0]
        if tag == "local":
            self.event(d, site, "local", 1, 0, 0)
            for binder, v in reversed(self.activations[-1].bindings):
                if binder == form[1]:
                    return self.acquire(v)
            raise DocumentError("binder " + form[1])
        if tag == "literal":
            self.event(d, site, "literal", 1, 0, 0)
            return self.pool[form[1]]
        kind = form[1] if tag == "prim" else tag
        if tag == "tuple":
            w, c = 1 + len(xs) + sum(map(h, xs)), 1 + len(xs)
            made = Value(TUPLE, slots=tuple(xs))
        elif tag == "case":
            w, c = h(xs[0]) + 2, 2
            made = Value(CASE, slots=(xs[0],), choice=(form[1], self.choices[form[1]]),
                         j=read_natural(form[2]))
        elif tag == "prim" and xs[0].kind == xs[1].kind == NATURAL:
            x, y = xs[0].number, xs[1].number
            a, b = bits(x), bits(y)
            m = max(a, b)
            p = bits(2 * (a + b + 2))
            if kind == "add":
                made = natural(x + y)
                w, c = a + b + (m + 1) + 4 * p + 2 * (m + 1), bits(made.number)
            elif kind == "sub":
                made = natural(max(x - y, 0))
                w, c = a + b + a + 4 * p + 2 * (m + 1), bits(made.number)
            else:
                made = Value(CASE, slots=(EMPTY,), choice=("order", 3),
                             j=0 if x < y else 1 if x == y else 2)
                w, c = a + b + 3 + 4 * p + 1 + (2 * m if a == b else 0), 2
        elif tag == "length" and xs[0].kind == TUPLE:
            made = natural(len(xs[0].slots))
            w, c = 1 + bits(made.number), bits(made.number)
        elif tag == "get" and xs[0].kind == TUPLE and xs[1].kind == NATURAL:
            fields, i = xs[0].slots, xs[1].number
            self.event(d, site, kind, 1 + 1 + bits(i), 0, 0)
            return self.acquire(fields[i] if i < len(fields) else NONE)
        else:
            self.event(d, site, kind, 1 + sum(map(h, xs)), 0, 0)
            return NONE
        self.event(d, site, kind, w, c, c, forms=True)
        return self.form(made, c)

    # ---- calls

    def begin(self, d, arguments):
        """After the Commit of a call: matches if there are rules. Gives the body's site."""
        definition = self.definitions[d]
        a = self.activations[-1]
        if "root" in definition:
            a.bindings = [["%s.%s" % (d, p), v]
                          for p, v in zip(definition["parameters"], arguments)]
            return definition["root"]
        a.bindings = [[None, v] for v in arguments]
        for n, rule in enumerate(definition["rules"]):
            found = self.match(rule["patterns"], arguments)
            if found is not None:
                a.bindings += [["%s.r%d.%s" % (d, n, x), self.acquire(v)]
                               for x, v in found]
                return rule["body"]
        raise End({"kind": "failure", "definition": d,
                   "arguments": [text(v) for v in arguments]})

    def match(self, patterns, arguments):
        found, todo = [], list(zip(patterns, arguments))[::-1]
        while todo:
            p, v = todo.pop()
            if p[0] == "var":
                found.append((p[1], v))
                continue
            _, name, j, inner = p
            if (v.kind != CASE or v.choice != (name, self.choices[name])
                    or v.j != read_natural(j)):
                return None
            payload = v.slots[0]
            if inner:
                todo.append((inner[0], payload))
            elif payload.kind != TUPLE or payload.slots:
                return None
        return found

    def open(self, d):
        self.activations.append(Activation(d, self.rooms[d], [], len(self.frames)))
        self.R += self.rooms[d]
        self.frames.append((RETURN,))

    def end_bindings(self, a):
        while a.bindings:
            self.release(a.bindings.pop()[1])

    # ---- the machine

    def go(self):
        try:
            self.steps()
        except End as end:
            return {"end": end.args[0], "events": self.events, "largest": self.largest}

    def steps(self):
        frames = self.frames
        self.event(self.entry, "entry", "entry", 1, 0, self.rooms[self.entry])
        self.open(self.entry)
        site, tail, result = self.begin(self.entry, [self.input]), True, None
        # Either site is to be evaluated (then result is None), or result has returned.
        while True:
            if self.check:
                self.audit(result)
            a = self.activations[-1]
            sites = self.definitions[a.d]["sites"]

            if result is None:
                form = sites[site]
                if form[0] == "let":
                    frames.append((LET, site, tail))
                    site, tail = form[1], False
                    continue
                if form[0] == "case_of":
                    frames.append((SUBJECT, site, tail))
                    site, tail = form[1], False
                    continue
                below, values = children(form), []
                frames.append((OPERANDS, site, tail, below, values))
                if below:
                    site, tail = below[0], False
                    continue
            else:
                frame = frames[-1]
                if frame[0] == SCOPE:
                    frames.pop()
                    self.release(a.bindings.pop()[1])
                    continue
                if frame[0] == RETURN:
                    frames.pop()
                    self.end_bindings(a)
                    self.R -= a.room
                    self.activations.pop()
                    if not self.activations:
                        raise End({"kind": "return", "result": text(result)})
                    continue
                if frame[0] == LET:
                    frames[-1] = (SCOPE,)
                    a.bindings.append(["%s.%s" % (a.d, frame[1]), result])
                    site, tail, result = sites[frame[1]][2], frame[2], None
                    continue
                if frame[0] == SUBJECT:
                    frames.pop()
                    subject, result = result, None
                    _, _, name, branches, other = sites[frame[1]]
                    if subject.kind != CASE or subject.choice != (name, self.choices[name]):
                        result = NONE
                    else:
                        for n, (j, body) in enumerate(branches):
                            if read_natural(j) == subject.j:
                                a.bindings.append(["%s.%s.b%d" % (a.d, frame[1], n),
                                                   self.acquire(subject.slots[0])])
                                frames.append((SCOPE,))
                                site, tail = body, frame[2]
                                break
                        else:
                            if other is None:
                                result = NONE
                            else:
                                site, tail = other, frame[2]
                    self.release(subject)
                    continue
                _, site, tail, below, values = frame
                values.append(result)
                result = None
                if len(values) < len(below):
                    site, tail = below[len(values)], False
                    continue
                form = sites[site]

            # All children have returned; the top frame holds the operands. The site is visited.
            if form[0] != "call":
                result = self.operation(a.d, site, form, values)
                frames.pop()
                for v in reversed(values):
                    self.release(v)
                continue
            callee = form[1]
            jump = tail and callee == a.d
            self.event(a.d, site, "call", 1, 0, 0 if jump else self.rooms[callee])
            frames.pop()
            if jump:
                self.end_bindings(a)
                if any(f[0] != SCOPE for f in frames[a.base + 1:]):
                    raise AssertionError("a jump over something that waits")
                del frames[a.base + 1:]
            else:
                self.open(callee)
            site, tail, result = self.begin(callee, values), True, None


def answer(line, check):
    document = json.loads(line)
    try:
        grant = read_grant(document)
        if grant is None:
            return {"report": "missing-required-grant"}
        return Run(document, grant, check).go()
    except DocumentError:
        return {"error": True}


def main():
    check = "--check" in sys.argv[1:]
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    for line in sys.stdin:
        if line.strip():
            print(json.dumps(answer(line, check), separators=(",", ":"),
                             ensure_ascii=False, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
