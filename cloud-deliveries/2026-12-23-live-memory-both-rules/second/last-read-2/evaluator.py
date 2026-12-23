"""Evaluator written from TEXT.md and IFACE.md alone (Python 3.11, no imports but sys)."""
import sys

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)          # naturals are unbounded


# ---------------------------------------------------------------- values (L-f)
class Value:
    """kind 'nat' (data int), 'tuple' (data tuple of Value) or 'case' (data (name, count, j, payload)).
    cost is None for a value of the document, else the construction asked for it (L-c Cost)."""
    __slots__ = ("kind", "data", "cost")

    def __init__(self, kind, data, cost=None):
        self.kind, self.data, self.cost = kind, data, cost

    def parts(self):
        if self.kind == "tuple":
            return self.data
        return (self.data[3],) if self.kind == "case" else ()


UNIT = Value("tuple", ())                        # the empty tuple of the document
NONE = Value("case", ("option", 2, 0, UNIT))     # none is option.0(empty tuple)
BUILTIN = {"option": 2, "order": 3, "truth": 2}  # always there


def bits(x):
    return max(1, x.bit_length())                # bits(0) = 1


def h(v):
    return bits(v.data) if v.kind == "nat" else 1


def show(value):
    """Printed value, without recursion."""
    out, todo = [], [value]
    while todo:
        x = todo.pop()
        if isinstance(x, str):
            out.append(x)
        elif x.kind == "nat":
            out.append(str(x.data))
        elif x.kind == "tuple":
            todo.append("⟩")
            for i in range(len(x.data) - 1, -1, -1):
                todo.append(x.data[i])
                if i:
                    todo.append(",")
            todo.append("⟨")
        else:
            name, _, j, payload = x.data
            todo += [")", payload, f"{name}.{j}("]
    return "".join(out)


def load(pool, label):
    """Value of a pool label; parts first, without recursion."""
    done, todo = {}, [label]
    while todo:
        lab = todo[-1]
        entry = pool[lab]
        if lab in done:
            todo.pop()
            continue
        if not isinstance(entry, (list, tuple)):
            done[lab] = Value("nat", int(entry))
        elif entry[0] == "natural":              # lowest digit first
            done[lab] = Value("nat", int(entry[2][::-1], 2))
        else:
            subs = entry[1] if entry[0] == "tuple" else [entry[4]]
            missing = [s for s in subs if s not in done]
            if missing:
                todo += missing
                continue
            if entry[0] == "tuple":
                done[lab] = Value("tuple", tuple(done[s] for s in subs))
            else:
                done[lab] = Value("case", (entry[1], entry[2], entry[3], done[subs[0]]))
        todo.pop()
    return done[label]


# ------------------------------------------------- what is read off the text
def operands(form):
    """Children, in written order, of every form that isn't a let or an analysis."""
    tag = form[0]
    if tag in ("call", "prim"):
        return form[2]
    if tag == "tuple":
        return form[1]
    if tag == "case":
        return [form[3]]
    return form[1:] if tag in ("length", "get") else []     # local, literal: none


def pattern_vars(patterns):
    found, todo = [], list(patterns)
    while todo:
        p = todo.pop()
        if p[0] == "var":
            found.append(p[1])
        else:
            todo += p[3]
    return found


class Definition:
    def __init__(self, name, d):
        self.name, self.params, self.sites = name, d["parameters"], d["sites"]
        self.root, self.rules = d.get("root"), d.get("rules")
        self.reads = {}       # site -> bindings made outside the site that a local at or below it reads
        self.r = {}           # site -> r(e) of L-c
        base = 1 + len(self.params)
        if self.rules is None:
            self.scan(self.root)
            self.room = base + self.r[self.root]
        else:                 # v + r(body), v the variables of the head, read or not; 0 without rules
            most = 0
            for rule in self.rules:
                self.scan(rule["body"])
                most = max(most, len(pattern_vars(rule["patterns"])) + self.r[rule["body"]])
            self.room = base + most

    def scan(self, root):
        """reads and r, children before parents, without recursion."""
        order, todo = [], [root]
        while todo:
            s = todo.pop()
            order.append(s)
            form = self.sites[s]
            if form[0] == "let":
                todo += [form[1], form[2]]
            elif form[0] == "case_of":
                todo += [form[1], *(b for _, b in form[3])]
                if form[4] is not None:
                    todo.append(form[4])
            else:
                todo += dict.fromkeys(operands(form))       # a child in both positions: once here
        reads, r, d = self.reads, self.r, self.name
        for s in reversed(order):
            form = self.sites[s]
            if form[0] == "local":
                reads[s], r[s] = frozenset([form[1]]), 1
            elif form[0] == "literal":
                reads[s], r[s] = frozenset(), 1
            elif form[0] == "let":
                reads[s] = reads[form[1]] | (reads[form[2]] - {f"{d}.{s}"})
                r[s] = max(r[form[1]], 1 + r[form[2]])
            elif form[0] == "case_of":
                got, size = reads[form[1]], r[form[1]]
                for n, (_, body) in enumerate(form[3]):
                    got = got | (reads[body] - {f"{d}.{s}.b{n}"})
                    size = max(size, 1 + r[body])
                if form[4] is not None:
                    got, size = got | reads[form[4]], max(size, r[form[4]])
                reads[s], r[s] = got, size
            else:             # the largest of 1 and (i-1) + r(e_i); both positions count
                kids = operands(form)
                reads[s] = frozenset().union(*(reads[k] for k in kids))
                r[s] = max([1] + [i + r[k] for i, k in enumerate(kids)])


class End(Exception):
    """The run ends here."""


class Jump:
    """A committed jump: the holders of its staged arguments."""
    def __init__(self, args):
        self.args = args


class Activation:
    def __init__(self, definition):
        self.d = definition
        self.bound = {}       # binder -> holder, of the bindings that haven't ended, outermost first


# ------------------------------------------------------------------- the run
class Run:
    def __init__(self, doc):
        self.doc, self.pool = doc, doc["pool"]
        grant = doc["grant"]
        self.W, self.C, self.L = int(grant["W"]), int(grant["C"]), int(grant["L"])
        self.counts = dict(BUILTIN, **{n: c for n, c in doc.get("declarations", [])})
        self.defs = {n: Definition(n, d) for n, d in doc["program"]["definitions"].items()}
        self.holders = {}     # all current holders (table L-b): token -> value
        self.next = 0
        self.open = []        # the open activations
        self.visits, self.events, self.formed, self.largest = {}, [], 0, 0
        self.literals = {}
        sched = doc.get("context", {}).get("schedule", "no-external-interruption")
        self.stop = None if isinstance(sched, str) else sched

    # -- holders
    def hold(self, value):
        self.next += 1
        self.holders[self.next] = value
        return self.next

    def drop(self, token):
        return self.holders.pop(token)

    def bind(self, act, binder, token, scope_reads):
        """A binding begins; moment 1: it ends at once if its scope doesn't read it."""
        if binder in scope_reads:
            assert binder not in act.bound
            act.bound[binder] = token
        else:
            self.drop(token)

    # -- the amount alive
    def V(self):
        """Costs of all formed values reached from the holders, each once; the document's cost 0."""
        seen, total, todo = set(), 0, list(self.holders.values())
        while todo:
            v = todo.pop()
            if id(v) not in seen:
                seen.add(id(v))
                total += v.cost or 0
                todo.extend(v.parts())
        return total

    def R(self):
        return sum(a.d.room for a in self.open)

    # -- one priced event, from its visit to its Commit
    def event(self, d, s, kind, w, c, g):
        n = self.visits[d, s] = self.visits.get((d, s), 0) + 1       # visited: children have returned
        site, check, stop = f"{d}.{s}", None, None
        if self.stop is not None and list(self.stop["selection"]) == [d, s, n]:
            stop = self.stop["after"]

        def interrupted(chk):
            return End(["interrupted", stop, self.stop["cause"], site, n, chk])
        if stop == "before-quote":                                   # before every check
            raise interrupted(None)
        if w > self.W:                                               # W first, then C, then L
            raise End(["refused", "work", site, n, None])
        if c > self.C:
            raise End(["refused", "construction", site, n, None])
        if g:                                                        # only growth is checked
            v, r = self.V(), self.R()
            check = [v, r, g, self.L, max(0, v + r + g - self.L), v + r + g <= self.L]
            if not check[5]:
                raise End(["refused", "live", site, n, check])
        if stop == "hold":                                           # after all checks, unpaid
            raise interrupted(check)
        self.W -= w                                                  # Commit: the price is paid
        self.C -= c
        name = None
        if c:                                                        # one value formed, the k-th
            self.formed += 1
            name = ["formed", self.formed]
        if check:
            self.largest = max(self.largest, v + r + g)
        self.events.append([site, n, kind, [w, c], name, check])
        if stop == "commit":
            raise interrupted(None)

    # -- operations: (w, c, result); c = 0 gives a value that isn't new (table Prices)
    def operation(self, form, vals):
        tag = form[0]
        if tag == "tuple":
            j = len(vals)
            return 1 + j + sum(map(h, vals)), 1 + j, Value("tuple", tuple(vals), 1 + j)
        if tag == "case":
            return h(vals[0]) + 2, 2, Value("case", (form[1], self.counts[form[1]], form[2], vals[0]), 2)
        if tag == "prim" and vals[0].kind == vals[1].kind == "nat":
            x, y = vals[0].data, vals[1].data
            a, b = bits(x), bits(y)
            m, p = max(a, b), bits(2 * (a + b + 2))
            if form[1] == "compare":
                w = a + b + 3 + 4 * p + 1 + (2 * m if a == b else 0)
                return w, 2, Value("case", ("order", 3, 0 if x < y else 1 if x == y else 2, UNIT), 2)
            z = x + y if form[1] == "add" else max(0, x - y)
            w = a + b + (m + 1 if form[1] == "add" else a) + 4 * p + 2 * (m + 1)
            return w, bits(z), Value("nat", z, bits(z))
        if tag == "length" and vals[0].kind == "tuple":
            j = len(vals[0].data)
            return 1 + bits(j), bits(j), Value("nat", j, bits(j))
        if tag == "get" and vals[0].kind == "tuple" and vals[1].kind == "nat":
            i, fields = vals[1].data, vals[0].data
            return 2 + bits(i), 0, fields[i] if i < len(fields) else NONE
        return 1 + sum(map(h, vals)), 0, NONE                        # wrong kinds

    # -- evaluation of a site: a generator that yields sub-evaluations and returns the result's holder
    #    after: the bindings that can be read after the site; whole: whole-result position
    def site(self, act, s, after, whole):
        d, form = act.d, act.d.sites[s]
        reads, tag = d.reads, form[0]
        if tag == "local":
            self.event(d.name, s, "local", 1, 0, 0)
            result = self.hold(self.holders[act.bound[form[1]]])     # another holder, same value
            if form[1] not in after:                                 # moment 2
                self.drop(act.bound.pop(form[1]))
            return result
        if tag == "literal":
            self.event(d.name, s, "literal", 1, 0, 0)
            if form[1] not in self.literals:
                self.literals[form[1]] = load(self.pool, form[1])
            return self.hold(self.literals[form[1]])
        if tag == "let":
            binder, body = f"{d.name}.{s}", form[2]
            init = yield self.site(act, form[1], after | (reads[body] - {binder}), False)
            self.bind(act, binder, init, reads[body])
            result = yield self.site(act, body, after, whole)
            assert binder not in act.bound                           # at the latest here
            return result
        if tag == "case_of":
            self.visits[d.name, s] = self.visits.get((d.name, s), 0) + 1    # counted when it starts
            _, sub, choice, branches, other = form
            subject = yield self.site(act, sub, after | self.arms(d, s), False)
            v = self.holders[subject]
            chosen, binder = None, None
            none = v.kind != "case" or v.data[:2] != (choice, self.counts[choice])
            if not none:
                for n, (j, body) in enumerate(branches):
                    if j == v.data[2]:
                        chosen, binder = body, f"{d.name}.{s}.b{n}"
                        break
                else:
                    chosen = other
            payload = self.hold(NONE if none else v.data[3]) if none or binder else None
            self.drop(subject)                                       # once payload or none is held
            still = after if none else after | (reads[chosen] - {binder})
            for b in [b for b in act.bound if b not in still]:       # moment 3
                self.drop(act.bound.pop(b))
            if none:                                                 # no price, also with an else
                return payload
            if binder:
                self.bind(act, binder, payload, reads[chosen])
            return (yield self.site(act, chosen, after, whole))
        # every other form: children in written order, then the event
        kids, held = operands(form), []
        for i, k in enumerate(kids):                                 # later children may be k itself
            later = after.union(*(reads[x] for x in kids[i + 1:]))
            held.append((yield self.site(act, k, later, False)))
        if tag == "call":
            callee = self.defs[form[1]]
            if whole:                                                # its bindings have all ended
                assert not act.bound
            jump = whole and callee is d
            self.event(d.name, s, "call", 1, 0, 0 if jump else callee.room)
            if jump:
                return Jump(held)
            return (yield self.activation(callee, held))
        vals = [self.holders[t] for t in held]
        w, c, value = self.operation(form, vals)
        self.event(d.name, s, form[1] if tag == "prim" else tag, w, c, c)
        result = self.hold(value)                                    # result before operands go
        for t in held:
            self.drop(t)
        return result

    @staticmethod
    def arms(d, s):
        """What any branch or the else of analysis s reads, whichever the run will take."""
        form, got = d.sites[s], frozenset()
        for n, (_, body) in enumerate(form[3]):
            got |= d.reads[body] - {f"{d.name}.{s}.b{n}"}
        return got if form[4] is None else got | d.reads[form[4]]

    # -- an activation, and the chain of its jumps, which keep its room
    def activation(self, d, args):
        act = Activation(d)
        self.open.append(act)
        while True:
            if d.rules is None:
                for p, t in zip(d.params, args):                     # arguments become parameters
                    self.bind(act, f"{d.name}.{p}", t, d.reads[d.root])
                body = d.root
            else:
                body = self.select(act, args)
            result = yield self.site(act, body, frozenset(), True)
            assert not act.bound
            if not isinstance(result, Jump):
                assert self.open.pop() is act
                return result
            args = result.args

    def select(self, act, args):
        """Rules in order; parameters are held until a rule is selected (moment 4)."""
        d, vals = act.d, [self.holders[t] for t in args]
        for n, rule in enumerate(d.rules):
            found, todo, ok = {}, list(zip(rule["patterns"], vals)), True
            while todo and ok:
                p, v = todo.pop()
                if p[0] == "var":
                    found[p[1]] = v
                    continue
                ok = v.kind == "case" and v.data[:3] == (p[1], self.counts[p[1]], p[2])
                if ok and p[3]:
                    todo.append((p[3][0], v.data[3]))
                elif ok:                                             # [] is: payload the empty tuple
                    ok = v.data[3].kind == "tuple" and not v.data[3].data
            if ok:
                for x, v in found.items():
                    self.bind(act, f"{d.name}.r{n}.{x}", self.hold(v), d.reads[rule["body"]])
                for t in args:
                    self.drop(t)
                return rule["body"]
        raise End(["failure", d.name, [show(v) for v in vals]])      # the call stays paid

    def main(self):
        doc = self.doc
        given = load(self.pool, doc["admissions"][doc["offered"][0]])
        entry = self.defs[doc["program"]["entry"]]
        self.event(entry.name, "entry", "entry", 1, 0, entry.room)   # A was 0 before
        stack, sent = [self.activation(entry, [self.hold(given)])], None
        while stack:                                                 # own stack, no recursion limit
            try:
                stack.append(stack[-1].send(sent))
                sent = None
            except StopIteration as done:
                stack.pop()
                sent = done.value
        return ["return", show(self.holders[sent])]


def evaluate(document):
    if any(k not in document["grant"] for k in "WCL"):               # missing-required-grant
        return {"end": ["report"], "events": [], "largest": None}
    run = Run(document)
    try:
        end = run.main()
    except End as e:
        end = e.args[0]
    return {"end": end, "events": run.events, "largest": run.largest}
