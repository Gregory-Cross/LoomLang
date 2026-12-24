"""An evaluator for starts of profile a4-pair, written from the pages of edition 4 alone.

    run(document, observer) -> list of record lines (no newline)
    price(op, x, y, W)      -> the price of one of the seven operations on two numbers
    use(variant)            -> which form of the page to follow: draft, c1, c2, c12
    judge(text, observer)   -> (exit, record text), or (None, reason) if it can't judge
    python3 ev4.py --variant V FILE.jsonl ordinary|linked-exact

run() assumes a valid document that is free of grounds (E4-d). judge() asks check4.py first.
"""
import argparse
import hashlib
import json
import sys
import threading

sys.set_int_max_str_digits(0)

PROFILE = "a4-pair"
SEVEN = ("mul", "divmod", "shl", "shr", "and", "or", "xor")
VARIANT = "draft"


def use(variant):
    global VARIANT
    if variant not in ("draft", "c1", "c2", "c12"):
        raise ValueError(variant)
    VARIANT = variant


def without_restoring():
    """Change 1: a round is one sweep of B places, that subtracts or adds, and one step."""
    return VARIANT in ("c1", "c12")


def digits_are_kept():
    """Change 2: the size pass of mul and of a funded division leaves the digits of the result
    in the workspace, and the emission reads no operand."""
    return VARIANT in ("c2", "c12")


RESULT_BIT_LIMIT = 4_000_000   # a limit of this build (E4-e), not a rule of the edition


def dumps(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


# ---------------------------------------------------------------- values

class Nat:
    __slots__ = ("name", "n")
    kind = "natural"

    def __init__(self, name, n):
        self.name, self.n = name, n

    def h(self):
        return bits(self.n)

    def header(self):
        return {"kind": "natural"}


class Tup:
    __slots__ = ("name", "slots")
    kind = "tuple"

    def __init__(self, name, slots):
        self.name, self.slots = name, slots

    def h(self):
        return 1

    def header(self):
        return {"kind": "tuple", "arity": len(self.slots)}


class Case:
    __slots__ = ("name", "tag", "slots")
    kind = "case"

    def __init__(self, name, tag, payload):
        self.name, self.tag, self.slots = name, tag, [payload]   # tag: [choice, count, alternative]

    def h(self):
        return 1

    def header(self):
        return {"kind": "case", "choice": self.tag[0], "count": self.tag[1],
                "alternative": self.tag[2]}


class Got:
    """An obtained value. `paid` is the payment that goes with it; `origin` is set
    exactly if the value is a bare none."""
    __slots__ = ("value", "paid", "origin")

    def __init__(self, value, paid, origin=None):
        self.value, self.paid, self.origin = value, paid, origin

    def supplier(self):
        return self.origin if self.origin else self.paid

    def item(self, position, place=None):
        """An operand (with a place) or a completed argument (without one)."""
        out = {"position": position, "reference": self.value.name}
        out["origin" if self.origin else "paid_event"] = self.supplier()
        if place:
            out["site"] = place
        return out

    def ready(self, position):
        """An item of prepayment or ready_arguments: a bare none has both members."""
        out = {"position": position, "reference": self.value.name, "paid_event": self.paid}
        if self.origin:
            out["origin"] = self.origin
        return out


# ---------------------------------------------------------------- prices

def bits(n):
    return n.bit_length() or 1


def digits(n):
    return format(n, "b")


def num_set(*members):
    return {"kind": "set", "members": sorted(set(members))}


def interval(lower, upper):
    return {"kind": "interval", "lower": lower, "upper": upper}


def point_interval(point, lower, upper):
    return {"kind": "point-interval", "point": point, "lower": lower, "upper": upper}


def possible_widths(row, a, b, certified=False):
    """S of table 'S and D'."""
    m = max(a, b)
    if row == "add.natural":
        return num_set(a + 1) if a == b >= 2 else num_set(m, m + 1)
    if row == "sub.natural":
        if a < b:
            return interval(1, 1)
        if a == b:
            return interval(1, max(1, a - 1))
        return interval(1, a) if a == b + 1 else num_set(a - 1, a)
    if row == "mul.natural":
        return num_set(1, m) if min(a, b) == 1 else num_set(a + b - 1, a + b)
    if row == "divmod.funded":
        return interval(a + 4, a + 4) if b == 1 else interval(max(5, a - b + 4), a + 4)
    if row == "shl.natural":
        if certified:
            low = {"minus": 0, "plus": a, "power": b - 1}
            high = {"minus": 1, "plus": a, "power": b}
        elif b == 1:
            return interval(a, a + 1) if a >= 2 else interval(1, 2)
        else:
            low, high = a + (1 << (b - 1)), a + (1 << b) - 1
        return interval(low, high) if a >= 2 else point_interval(1, low, high)
    if row == "shr.natural":
        if b > bits(a):
            return interval(1, 1)
        low = 0 if b == 1 else 1 << (b - 1)
        return interval(max(1, a - ((1 << b) - 1)), max(1, a - low))
    if row == "and.natural":
        return num_set(a) if a == b else interval(1, min(a, b))
    if row == "or.natural":
        return num_set(m)
    if row == "xor.natural":
        return num_set(m) if a != b else interval(1, max(1, a - 1))
    return None


def end_image(end, C):
    """The image of one number of S under s -> max(0, s-C), written as D writes it."""
    if isinstance(end, int):
        return max(0, end - C)
    if (1 << end["power"]) + end["plus"] <= end["minus"] + C:
        return 0
    return {"minus": end["minus"] + C, "plus": end["plus"], "power": end["power"]}


def deficit_image(S, C):
    if S["kind"] == "set":
        return num_set(*(end_image(s, C) for s in S["members"]))
    low, high = end_image(S["lower"], C), end_image(S["upper"], C)
    if S["kind"] == "interval":
        return interval(low, high)
    point = end_image(S["point"], C)
    if point == 0 and low == 0:
        return interval(0, high)
    return point_interval(point, low, high)


def ends(D):
    """Least and greatest number, as written."""
    if D["kind"] == "set":
        return D["members"][0], D["members"][-1]
    return (D["point"] if D["kind"] == "point-interval" else D["lower"]), D["upper"]


def only_member(D):
    low, high = ends(D)
    return low if isinstance(low, int) and low == high else None


def natural_price(op, x, y, W):
    """Row, letters and work of an operation of prim (compare excepted) on two numbers.
    Uses the headers of x and y and, for shl, W."""
    a, b = bits(x), bits(y)
    m = max(a, b)
    out = {"a": a, "b": b, "R": None, "p": None, "T": None, "gamma": None, "w": None}
    out["row"] = op + ".natural"
    p = bits(2 * (a + b + 2))
    if op == "add":
        R, T, gamma = m + 1, 4 * p, 2 * (m + 1)
    elif op == "sub":
        R, T, gamma = a, 4 * p, 2 * (m + 1)
    elif op == "mul":
        R = a + b
        if digits_are_kept():
            T, gamma = R + 8 * p, a * b + 2 * R
        else:
            T, gamma = 8 * p, 2 * (a * b + R)
    elif op == "divmod":
        if y == 0:
            out["row"] = "divmod.zero"
            R, T, gamma = 3, 0, 1
        else:
            out["K"], out["L"] = max(1, a - b + 1), min(a, b)
            R = a + 4
            if a < b:
                out["row"] = "divmod.short"
                T, gamma = 8 * p, R
            else:
                out["row"] = "divmod.funded"
                B, K = b + 1, out["K"]
                T, gamma = {
                    "draft": (B + 8 * p, 6 * K * B + 2 * K + 4 * B + 1),
                    "c1": (B + 8 * p, 2 * K * B + 2 * K + 4 * B + 1),
                    "c2": (B + K + 8 * p, 3 * K * B + 2 * K + 3 * B + 1),
                    "c12": (B + K + 8 * p, K * B + 2 * K + 3 * B + 1)}[VARIANT]
    elif op == "shl":
        if b >= bits(W) + 2:
            return out                               # certified: w > 2^(b-1) > W
        R = a + (1 << b) - 1
        p = bits(2 * (R + 2))
        T, gamma = 4 * p, b + 1 + R
    elif op == "shr":
        p = bits(2 * (a + 2))
        T = 4 * p
        if b <= bits(a):
            R = max(1, a - (0 if b == 1 else 1 << (b - 1)))
            gamma = b + R
        else:
            R = gamma = 1
    else:
        R = min(a, b) if op == "and" else m
        T, gamma = 4 * p, R + 1
    out.update(R=R, p=p, T=T, gamma=gamma, w=a + b + R + T + gamma)
    return out


def construction(op, x, y):
    """c of a natural row; a shift is not formed for it."""
    if op == "add":
        return bits(x + y)
    if op == "sub":
        return bits(max(x - y, 0))
    if op == "mul":
        return bits(x * y)
    if op == "divmod":
        return 3 if y == 0 else 3 + bits(x // y) + bits(x % y)
    if op == "shl":
        return bits(x) + y if x else 1
    if op == "shr":
        return max(1, bits(x) - y)
    return bits(bitwise(op, x, y))


def bitwise(op, x, y):
    return x & y if op == "and" else x | y if op == "or" else x ^ y


def price(op, x, y, W):
    """Price of one of the seven operations on two numbers with W work left. In a certified
    stop R, p, T, gamma, w and c are None. S is in the form of the record, None if the row
    isn't sized."""
    if op not in SEVEN:
        raise ValueError(op)
    q = natural_price(op, x, y, W)
    certified = q["w"] is None
    out = {k: q[k] for k in ("row", "a", "b", "R", "p", "T", "gamma", "w")}
    out["c"] = None if certified else construction(op, x, y)
    out["S"] = possible_widths(q["row"], q["a"], q["b"], certified)
    return out


# ---------------------------------------------------------------- digit ranges

def size_ranges(op, x, y, c):
    """(position, first, last, sweep) of the size pass."""
    a, b = bits(x), bits(y)
    if op in ("add", "sub", "mul"):
        return [(1, 0, a - 1, "column"), (2, 0, b - 1, "column")]
    if op == "divmod" and without_restoring():
        return [(1, a - 1, 0, "dividend"), (2, 0, b - 1, "divisor")]
    if op == "divmod":
        out = [(1, a - 1, 0, "dividend"), (2, b - 1, 0, "compare")]
        return out + [(2, 0, b - 1, "subtract")] if x >= y else out
    if op == "shl":
        out = [(2, b - 1, 0, "amount")]
        return out + [(1, 0, 0, "zero-test")] if a == 1 else out
    if op == "shr":
        return [(2, b - 1, 0, "amount")]
    t = min(a, b) if op == "and" else max(a, b)
    return [(pos, min(t, v) - 1, c - 1, "column")
            for pos, v in ((1, a), (2, b)) if min(t, v) >= c]


def stage_ranges(op, x, y, c):
    a, b = bits(x), bits(y)
    if op in ("mul", "divmod") and digits_are_kept():
        return []
    if op in ("add", "sub", "divmod"):
        return size_ranges(op, x, y, c)
    if op == "shl":
        return [(1, 0, a - 1, "copy")] if x else []
    if op == "shr":
        return [(1, y, a - 1, "copy")] if y < a else []
    return [(1, 0, min(a, c) - 1, "column"), (2, 0, min(b, c) - 1, "column")]


def written_ranges(ranges, operands):
    return [{"first": first, "last": last, "position": pos,
             "reference": operands[pos - 1].name, "sweep": sweep}
            for pos, first, last, sweep in ranges]


# ---------------------------------------------------------------- the machine

EXPRESSION = {
    "add": "bits(left+right)", "sub": "bits(max(left-right,0))", "mul": "bits(left*right)",
    "divmod": "3+bits(quotient)+bits(remainder)", "shl": "bits(left<<right)",
    "shr": "bits(left>>right)", "and": "bits(left&right)", "or": "bits(left|right)",
    "xor": "bits(left^right)"}

RESULT_KIND = {
    "add": "constructed-sum", "sub": "constructed-difference", "compare": "order-case",
    "mul": "constructed-product", "divmod": "formed-tuple", "shl": "constructed-shift",
    "shr": "constructed-shift", "and": "constructed-bits", "or": "constructed-bits",
    "xor": "constructed-bits"}


class Stopped(Exception):
    """A refusal or an interruption; `stop` is terminal.stop."""
    def __init__(self, stop, public):
        self.stop, self.public = stop, public


class Unmatched(Exception):
    def __init__(self, definition, arguments):
        self.definition, self.arguments = definition, arguments


class Incomplete(Exception):
    """A limit of this build was met; `lines` are the whole lines written before."""
    lines = ()


class Plan:
    """What an event does once it is quoted. `kind` is 'sized', 'paired' or 'work'."""
    def __init__(self, kind, w, c, quote, stage, size=None, evidence=None, position=None,
                 primitive=None):
        self.kind = kind            # sized | paired | work
        self.w = w                  # None: certified stop
        self.c = c                  # a number, or for a sized row a function giving it
        self.quote = quote          # members of the Quote besides phase
        self.stage = stage          # () -> (members of Stage, result)
        self.size = size            # c -> members of SizePass; None: no size pass
        self.evidence = evidence    # visit -> (members of a refused WorkCheck, width, deficit)
        self.position = position    # members of PositionCheck
        self.primitive = primitive  # (route, kind, route kept at a hold)


class Machine:
    def __init__(self, doc, observer, write):
        self.doc, self.observer = doc, observer
        self.write = write          # takes each whole line as it is made
        self.definitions = doc["program"]["definitions"]
        self.entry = doc["program"]["entry"]
        self.initial = [doc["grant"]["W"], doc["grant"]["C"]]
        self.left = list(self.initial)
        self.paid_sum = [0, 0]
        self.latest = [0, 0]
        self.commits = self.activations = self.formed = 0
        self.visits = {}
        self.calls, self.primitives, self.constructions = [], [], []   # pending frames
        self.analyses = []                                             # entered, not selected
        self.sample = None
        schedule = doc["context"]["schedule"]
        self.schedule = schedule if isinstance(schedule, dict) else None
        decls = doc["declarations"]
        self.choices = dict(decls.items() if isinstance(decls, dict) else decls)
        self.choices.update(option=2, order=3, truth=2)
        self.load_pool()
        self.context = self.start_context()

    # ---- pool, names, context (E4-c)

    def load_pool(self):
        pool, built = self.doc["pool"], {}

        def build(label):
            if label in built:
                return built[label]
            e = pool[label]
            if isinstance(e, int) or e[0] == "natural":
                n = e if isinstance(e, int) else int(e[2][::-1], 2)
                value = self.zero if n == 0 else Nat(label, n)
            elif e[0] == "tuple":
                value = Tup(label, [build(x) for x in e[1]])
            else:
                value = Case(label, [e[1], e[2], e[3]], build(e[4]))
            built[label] = value
            return value

        self.zero = Nat(["canonical", "natural-zero"], 0)
        for label in pool:
            build(label)
        self.pool = built
        self.has_zero = any(v is self.zero for v in built.values())

        roots = [self.doc["admissions"][self.doc["offered"][0]]] + self.doc["builtin_pool"]
        for d in self.definitions.values():
            roots += [node[1] for node in d["sites"].values() if node[0] == "literal"]
        used, todo = {}, [built[label] for label in roots]
        while todo:
            v = todo.pop()
            if id(v) not in used:
                used[id(v)] = v
                if v.kind != "natural":
                    todo += v.slots
        self.empty = next((v for v in used.values() if is_empty(v)), None) \
            or Tup(["builtin", "empty-tuple"], [])
        self.none = next((v for v in used.values() if v.kind == "case"
                          and v.tag == ["option", 2, 0] and is_empty(v.slots[0])), None) \
            or Case(["builtin", "none"], ["option", 2, 0], self.empty)

    def start_context(self):
        doc, coverage = self.doc, {}
        for name, d in self.definitions.items():
            if "rules" in d:
                full = any(all(p[0] == "var" for p in r["patterns"]) for r in d["rules"])
                coverage[name] = "all-variable-head" if full else "coverage-unestablished"
        effects = ["unmatched-call"] if "coverage-unestablished" in coverage.values() else []
        self.handle = doc["offered"][0]
        self.offered = self.pool[doc["admissions"][self.handle]]
        out = dict(doc["context"])
        out.update(admitted_input=self.offered.name, choices=self.choices, entry=self.entry,
                   grant=doc["grant"], offered=doc["offered"], selection=doc["selection"],
                   meaning_manifest={"head_coverage": coverage, "possible_effects": effects})
        if self.has_zero:
            out["canonical_zero"] = self.zero.name
        return out

    def new(self, make, *contents):
        """Form a value: it takes the next number."""
        self.formed += 1
        return make(["formed", self.formed], *contents)

    # ---- lines

    def reach(self, d, occ):
        key = (d, occ)
        self.visits[key] = self.visits.get(key, 0) + 1
        return self.visits[key]

    def emit(self, line):
        line.update(batch=self.doc["batch"], start=self.doc["start"], observer=self.observer)
        self.write(dumps(line))

    def structure(self, transition, d, occ, activation, **members):
        line = dict(members, **place(d, occ))
        line.update(transition=transition, kind="private-structure", activation=activation,
                    available=self.left, committed_prefix=self.commits,
                    start_context=self.context)
        self.emit(line)

    # ---- one event (E4-b, E4-e)

    def event(self, name, d, occ, activation, source, make_plan):
        """Runs one event and writes its line. Gives (result, paid_event), or raises Stopped."""
        visit = self.reach(d, occ)
        W, C = before = list(self.left)
        where = place(d, occ)
        after = None
        if self.schedule and self.schedule["selection"] == [d, occ, visit]:
            after = self.schedule["after"]
        fragments, reached, released = [], [], []
        line = {
            "activation": activation, "attempted_debit": None, "balances_before": before,
            "committed_prefix_before": self.commits, "debit_attempted": False,
            "event": name, "event_debit": [0, 0], "fragments": fragments, "held_account": [],
            "holds_consumed": [], "holds_reached": reached, "holds_released": released,
            "initial": self.initial, "kind": "private-event", "outstanding": [0, 0],
            "pending_arguments": self.calls, "request_prefix": [], "source": source,
            "start_context": self.context, "trail_prefix": [], "visit": visit, **where}
        if self.constructions:
            line["pending_construction"] = self.constructions
        if self.primitives:
            line["pending_primitives"] = self.primitives

        def finish(phase, terminal, public=None):
            line.update(phase=phase, terminal=terminal, settled=self.left,
                        committed_pair=self.paid_sum, committed_prefix_after=self.commits,
                        latest_debit=self.latest)
            self.emit(line)
            if public:
                raise Stopped(terminal["stop"], public)

        def interrupted(outstanding, stage=None):
            stop = {"after": after, "cause": self.schedule["cause"], "phase": "HostStop",
                    "committed_pair": list(self.paid_sum), "committed_prefix": self.commits,
                    "outstanding_at_stop": outstanding, "visit": visit, **where}
            if stage:
                stop["scheduled_stage"] = stage
            return stop

        def refused(check, axis, requested, deficits):
            line.update(requested=requested, deficits=deficits)
            stop = {"axis": axis, "limiting_scope": "serial-root", "phase": check,
                    "visit": visit, **where}
            finish(check, {"stop": stop}, {"axis": axis})

        if after == "before-quote":
            line.update(requested=None, deficits=None, pending_loops=[],
                        pending_primitives=self.primitives)
            finish("HostStop", {"stop": interrupted([0, 0])}, {"cause": self.schedule["cause"]})

        plan = make_plan(W)
        w, c, sized = plan.w, plan.c, plan.kind == "sized"
        if plan.primitive:
            line["primitive"] = {"position_check": "unreached", "result_source": "unreached",
                                 "route": "unreached"}
        fragments.append(dict(plan.quote, phase="Quote", requested=[w, None if sized else c]))

        # the check
        funded = w is not None and w <= W
        if plan.kind == "paired":
            fragments.append({"phase": "PairCheck", "work_affordable": funded,
                              "construction_affordable": c <= C})
            if not funded or c > C:
                refused("PairCheck", "construction" if funded else "work", [w, c],
                        [max(0, w - W), max(0, c - C)])
        else:
            check = {"phase": "WorkCheck", "affordable": funded}
            fragments.append(check)
            if not funded and sized:
                evidence, width, deficit = plan.evidence(visit)
                check.update(evidence)
                refused("WorkCheck", "work", [w, width],
                        [None if w is None else w - W, deficit])
            elif not funded:
                refused("WorkCheck", "work", [w, c], [w - W, 0])

        # the holds
        if sized:
            fragments.append({"phase": "WorkHold", "pair": [w, 0], "unreserved": [W - w, C]})
            reached.append([w, 0])
            c = c()
            if plan.size:
                fragments.append(dict(plan.size(c), phase="SizePass", construction=c))
            if c > C:
                fragments.append({"phase": "ConstructionCheck", "affordable": False,
                                  "deficit": c - C})
                fragments.append({"phase": "Release", "pair": [w, 0]})
                released.append([w, 0])
                refused("ConstructionCheck", "construction", [w, c], [0, c - C])
        pair = [w, c]
        line.update(requested=pair, deficits=[0, 0])
        hold = {"phase": "FullHold", "pair": pair, "unreserved": [W - w, C - c]}
        if sized:
            hold["replaces"] = [w, 0]
        fragments.append(hold)
        reached.append(pair)
        if after == "hold":
            fragments.append({"phase": "HostStop", "after": "hold", "outstanding": pair,
                              "cause": self.schedule["cause"]})
            fragments.append({"phase": "Release", "pair": pair})
            released.append(pair)
            if plan.primitive and plan.primitive[2]:
                line["primitive"]["route"] = plan.primitive[0]
            finish("HostStop", {"stop": interrupted(pair, "after_full_hold")},
                   {"cause": self.schedule["cause"]})

        # Stage and Commit
        if plan.position:
            fragments.append(dict(plan.position, phase="PositionCheck"))
        stage, result = plan.stage()
        fragments.append(dict(stage, phase="Stage"))
        self.commits += 1
        self.left = [W - w, C - c]
        self.paid_sum = [self.paid_sum[0] + w, self.paid_sum[1] + c]
        self.latest = pair
        paid = {"activation": 1 if activation is None else activation,
                "commit_ordinal": self.commits, "visit": visit, **where}
        fragments.append({"phase": "Commit", "debit": pair, "paid_event": paid,
                          "publication": stage})
        if self.doc["selection"] == [d, occ, visit]:
            self.sample = (pair, self.left)
        line.update(attempted_debit=pair, debit_attempted=True, event_debit=pair,
                    holds_consumed=[pair])
        if plan.primitive:
            route, kind, _ = plan.primitive
            line["primitive"] = {"route": route,
                                 "result_source": {"kind": kind, "reference": result.name}}
            if route != "natural-compare":
                line["primitive"]["position_check"] = "unreached"
        terminal = {"commit": paid}
        if after == "commit":
            terminal["stop"] = interrupted([0, 0], "after_commit")
            finish("Commit", terminal, {"cause": self.schedule["cause"]})
        finish("Commit", terminal)
        return result, paid

    # ---- plans

    def read_plan(self, value):
        return lambda W: Plan("work", 1, 0, {}, lambda: ({"reference": value.name}, value))

    def enter_plan(self, target, values, quote):
        """top.entry and call.ordinary; the result is the new activation."""
        def stage():
            self.activations += 1
            bindings = [{"binder": target + "." + p, "bound_by_commit": self.commits + 1,
                         "reference": v.name}
                        for p, v in zip(self.definitions[target]["parameters"], values)]
            return {"activation": self.activations, "bindings": bindings,
                    "definition": target}, self.activations
        return lambda W: Plan("work", 1, 0, quote, stage)

    def form_plan(self, values, tag=None):
        def stage():
            v = self.new(Case, tag, values[0]) if tag else self.new(Tup, values)
            return {"header": v.header(), "reference": v.name,
                    "slots": [s.name for s in values]}, v
        j = len(values)
        quote = {"arity": j, "contribution_reads": contributions(values)}
        w = sum(v.h() for v in values) + (2 if tag else j + 1)
        return lambda W: Plan("paired", w, j + 1, quote, stage)

    def handed_on(self, route, value, kind, accesses=()):
        return lambda: ({"accesses": list(accesses), "reference": value.name, "route": route,
                         "result_source": {"kind": kind, "reference": value.name}}, value)

    def length_plan(self, t):
        quote = {"operand_headers": operand_headers([t], True)}
        if t.kind != "tuple":
            stage = self.handed_on("wrong-kind", self.none, "admitted-none")
            return lambda W: Plan("work", t.h() + 1, 0, quote, stage)
        j = len(t.slots)

        def stage():
            v = self.new(Nat, j)
            return {"accesses": [], "arity": j, "reference": v.name, "route": "tuple",
                    "width": bits(j),
                    "result_source": {"kind": "arity", "reference": v.name}}, v
        return lambda W: Plan("paired", 1 + bits(j), bits(j), quote, stage)

    def get_plan(self, t, i):
        quote = {"operand_headers": operand_headers([t, i])}
        w = t.h() + i.h() + 1
        if t.kind != "tuple" or i.kind != "natural":
            stage = self.handed_on("wrong-kind", self.none, "admitted-none")
            return lambda W: Plan("work", w, 0, quote, stage)
        j, n = len(t.slots), i.n
        looks = []
        if j >= 1 and bits(n) <= bits(j):
            looks.append({"access": "index-value", "phase": "PositionCheck", "position": 2,
                          "reference": i.name, "value": n})
        position = {"accesses": looks, "arity": j, "in_range": n < j, "index": i.name,
                    "tuple": t.name}
        if n < j:
            field = t.slots[n]
            access = {"access": "field-slot", "index": n, "obtained_reference": field.name,
                      "phase": "Stage", "position": 1, "reference": t.name}
            stage = self.handed_on("in-range", field, "field-slot", [access])
        else:
            stage = self.handed_on("out-of-range", self.none, "admitted-none")
        return lambda W: Plan("work", w, 0, quote, stage, position=position)

    def prim_plan(self, op, left, right, d, occ):
        quote = {"operand_headers": operand_headers([left, right])}
        if left.kind != "natural" or right.kind != "natural":
            return self.wrong_kind_plan(op, left, right, quote)
        if op == "compare":
            return self.compare_plan(left, right, quote)
        return lambda W: self.arithmetic_plan(op, left, right, d, occ, W, quote)

    def wrong_kind_plan(self, op, left, right, quote):
        hs = [left.h(), right.h()]
        route = op + ".wrong-kind" if op in SEVEN else "wrong-kind"
        member = "e4_price" if op in SEVEN else \
            "b8_price" if op == "compare" else "wrong_kind_%s_price" % op
        quote[member] = {"R": 0, "T": 0, "alpha": sum(hs), "contributions": hs, "gamma": 1,
                         "route": route}
        return lambda W: Plan(
            "work", sum(hs) + 1, 0, quote,
            lambda: ({"construction": 0, "reference": self.none.name}, self.none),
            primitive=(route, "admitted-none", False))

    def compare_plan(self, left, right, quote):
        x, y = left.n, right.n
        a, b = bits(x), bits(y)
        m, p = max(a, b), bits(2 * (a + b + 2))
        gamma = 1 + 2 * m if a == b else 1
        quote["b8_price"] = {"R": 3, "T": 4 * p, "a": a, "alpha": a + b, "b": b,
                             "gamma": gamma, "m": m, "p": p, "route": "natural-compare"}

        def stage():
            if a != b:
                witness = {"digit_ranges": [], "method": "width", "widths": [a, b]}
            else:
                first = None if x == y else (x ^ y).bit_length() - 1
                last = first or 0
                witness = {"method": "digits", "first_difference": first,
                           "digit_ranges": written_ranges(
                               [(1, a - 1, last, "compare"), (2, a - 1, last, "compare")],
                               [left, right])}
            v = self.new(Case, ["order", 3, 0 if x < y else 1 if x == y else 2], self.empty)
            return {"construction": 2, "header": v.header(), "order_witness": witness,
                    "payload_source": {"kind": "admitted-empty-tuple",
                                       "reference": self.empty.name},
                    "reference": v.name, "slots": [self.empty.name]}, v
        return lambda W: Plan("paired", a + b + 3 + 4 * p + gamma, 2, quote, stage,
                              primitive=("natural-compare", "order-case", False))

    def arithmetic_plan(self, op, left, right, d, occ, W, quote):
        x, y = left.n, right.n
        q = natural_price(op, x, y, W)
        row, a, b, w = q["row"], q["a"], q["b"], q["w"]
        certified = w is None
        far = op == "shr" and b > bits(a)
        if op in SEVEN:
            shown = {k: q[k] for k in ("K", "L", "R", "T", "a", "b", "gamma", "p")
                     if q.get(k) is not None}
            shown.update(alpha=a + b, route=row)
            if op == "divmod":
                shown["divisor_classification"] = {
                    "classification": "positive" if y else "zero",
                    "method": "validated-width" if b >= 2 else "zero-mark",
                    "reference": right.name}
            quote["e4_price"] = shown
            if far:
                quote["header_size"] = {"basis": "headers", "construction": 1,
                                        "size_pass": "unreached"}
            route = row
        else:
            quote["natural_%s_price" % op] = {
                "R": q["R"], "T": q["T"], "left_width": a, "m": max(a, b), "p": q["p"],
                "right_width": b, "work": w}
            route = "natural-" + op
        primitive = (route, RESULT_KIND[op], op not in SEVEN)

        def widths():
            return {"widths": {"quotient": bits(x // y), "remainder": bits(x % y)}} \
                if row in ("divmod.short", "divmod.funded") else {}

        def size(c):
            return dict(widths(),
                        digit_ranges=written_ranges(size_ranges(op, x, y, c), [left, right]))

        def evidence(visit):
            C = self.left[1]
            S = possible_widths(row, a, b, certified)
            D = deficit_image(S, C)
            least, greatest = ends(D)
            about = {"operands": [left.name, right.name], "profile": PROFILE, "visit": visit,
                     "price_row": row if op in SEVEN else op, **place(d, occ)}
            out = {"size_pass": "unreached", "width_evidence": {
                "classification": "sufficient" if greatest == 0 else
                                  "undetermined" if least == 0 else "short",
                "deficit_image": D, "exact_deficit": only_member(D),
                "exact_width": only_member(S), "minimum": least, "possible_widths": S,
                "symbolic_deficit": dict(about, C=C,
                                         expression="max(0,%s-C)" % EXPRESSION[op])}}
            if certified:
                out["work_certificate"] = {
                    "available": W, "power": b - 1, "row": row, "width": b,
                    "symbolic_deficit": dict(about, W=W, expression="a+b+R+T+gamma-W")}
            return out, only_member(S), only_member(D)

        def stage_number():
            c = construction(op, x, y)
            if c > RESULT_BIT_LIMIT:
                raise Incomplete("result of %d digits at %s.%s" % (c, d, occ))
            n = x + y if op == "add" else max(x - y, 0) if op == "sub" else \
                x * y if op == "mul" else (x << y if x else 0) if op == "shl" else \
                x >> y if op == "shr" else bitwise(op, x, y)
            v = self.new(Nat, n)
            ranges = written_ranges(stage_ranges(op, x, y, c), [left, right])
            return {"binary_digits": digits(n), "digit_ranges": ranges, "natural": n,
                    "reference": v.name, "width": c}, v

        def stage_zero_division():
            v = self.new(Tup, [self.zero, left])
            return {"construction": 3, "header": v.header(), "reference": v.name,
                    "slot_origins": [
                        {"reference": self.zero.name, "source": "descriptor-canonical-zero"},
                        {"reference": left.name, "source": "obtained-dividend"}],
                    "slots": [self.zero.name, left.name]}, v

        def stage_division():
            quotient, remainder = self.new(Nat, x // y), self.new(Nat, x % y)
            v = self.new(Tup, [quotient, remainder])
            ranges = [(1, a - 1, 0, "remainder-emission")] if a < b \
                else stage_ranges(op, x, y, None)
            return dict(widths(), construction=construction(op, x, y), header=v.header(),
                        digit_ranges=written_ranges(ranges, [left, right]),
                        natural_stages=[
                            {"binary_digits": digits(part.n), "natural": part.n,
                             "reference": part.name, "role": role, "width": bits(part.n)}
                            for role, part in (("quotient", quotient),
                                               ("remainder", remainder))],
                        reference=v.name, slots=[quotient.name, remainder.name]), v

        if row == "divmod.zero":
            return Plan("paired", w, 3, quote, stage_zero_division, primitive=primitive)
        if row == "divmod.short":
            return Plan("paired", w, a + 4, quote, stage_division, primitive=primitive)
        return Plan("sized", w, lambda: construction(op, x, y), quote,
                    stage_division if op == "divmod" else stage_number,
                    size=None if far else size, evidence=evidence, primitive=primitive)

    # ---- expressions

    def children(self, stack, d, occ, activation, env, names, **members):
        """Evaluate the written children of one site, left to right, inside a pending frame."""
        frame = {"activation": activation, "completed": [], **place(d, occ), **members}
        reads = stack is self.constructions
        if reads:
            frame["contribution_reads"] = []
        got = []
        stack.append(frame)
        for position, child in enumerate(names, 1):
            frame.update(child=child, position=position)
            g = self.evaluate(d, child, activation, env)
            got.append(g)
            if stack is self.calls:
                frame["completed"].append(g.item(position))
            else:
                frame["completed"].append(g.item(position, place(d, child)))
            if reads:
                frame["contribution_reads"] = contributions([x.value for x in got])
        stack.pop()
        return got

    def evaluate(self, d, occ, activation, env):
        """Let bodies, chosen bodies and bodies of calls are continued in this loop, so only
        operands, arguments, initializers and subjects nest. The first call entered here
        supplies the value, whatever its body ends in."""
        call_paid = None
        while True:
            node = self.definitions[d]["sites"][occ]
            form = node[0]
            here = place(d, occ)

            if form == "let":
                got = self.evaluate(d, node[1], activation, env)
                facts = {"binder": here["site"], "bound_at_prefix": self.commits,
                         "let_site": here, "reference": got.value.name,
                         ("initializer_origin" if got.origin else "initializer_paid_event"):
                             got.supplier()}
                self.structure("let-extension", d, occ, activation, **facts)
                env = dict(env)
                env[here["site"]] = (got.value, dict(facts, activation=activation))
                occ = node[2]
                continue

            if form == "case_of":
                chosen = self.analyse(d, occ, node, activation, env)
                if isinstance(chosen, Got):
                    result = chosen
                    break
                occ, env = chosen
                continue

            if form == "call":
                got = self.children(self.calls, d, occ, activation, env, node[2],
                                    target=node[1])
                paid, chosen = self.call(d, occ, node, activation, got)
                call_paid = call_paid or paid
                d, occ, activation, env = chosen
                continue

            result = self.operation(d, occ, node, activation, env)
            break
        return Got(result.value, call_paid) if call_paid else result

    def operation(self, d, occ, node, activation, env):
        form = node[0]
        if form == "local":
            value, source = env[node[1]]
            name, plan = "local", self.read_plan(value)
            source = dict(source, binder=node[1], reference=value.name)
        elif form == "literal":
            value = self.pool[node[1]]
            name, plan = "literal", self.read_plan(value)
            source = {"literal": node[1], "reference": value.name}
        else:
            name = node[1] if form == "prim" else form
            written = {"tuple": lambda: node[1], "case": lambda: [node[3]],
                       "prim": lambda: node[2], "length": lambda: [node[1]],
                       "get": lambda: node[1:3]}[form]()
            stack = self.constructions if form in ("tuple", "case") else self.primitives
            got = self.children(stack, d, occ, activation, env, written, event=name)
            values = [g.value for g in got]
            source = {"operands": [g.item(i, place(d, child))
                                   for i, (g, child) in enumerate(zip(got, written), 1)]}
            if form == "tuple":
                plan = self.form_plan(values)
            elif form == "case":
                tag = [node[1], self.choices[node[1]], node[2]]
                source.update(choice=tag[0], count=tag[1], alternative=tag[2])
                plan = self.form_plan(values, tag)
            elif form == "length":
                plan = self.length_plan(*values)
            elif form == "get":
                plan = self.get_plan(*values)
            else:
                plan = self.prim_plan(name, *values, d, occ)
        return Got(*self.event(name, d, occ, activation, source, plan))

    def analyse(self, d, occ, node, activation, env):
        """Gives a bare none, or the chosen body with its environment."""
        _, subject, choice, branches, otherwise = node
        visit = self.reach(d, occ)
        tag = [choice, self.choices[choice]]
        common = {"choice": tag, "subject_prefix_before": self.commits, "visit": visit,
                  "subject_site": place(d, subject)}
        self.structure("analysis-enter", d, occ, activation, **common)
        self.analyses.append((d, occ, activation, common))
        got = self.evaluate(d, subject, activation, env)
        self.analyses.pop()
        value = got.value
        accesses = [{"access": "subject-header", "phase": "AnalysisSelection",
                     "reference": value.name}]
        here = place(d, occ)
        if value.kind == "case" and value.tag[:2] == tag:
            position = next((k for k, br in enumerate(branches) if br[0] == value.tag[2]), None)
            if position is None:
                selection = {"kind": "else", "body": place(d, otherwise)}
                chosen = otherwise, env
            else:
                payload, body = value.slots[0], branches[position][1]
                accesses.append({"access": "payload-reference", "phase": "AnalysisSelection",
                                 "obtained_reference": payload.name, "reference": value.name})
                binder = "%s.b%d" % (here["site"], position)
                binding = {"activation": activation, "analysis_site": here,
                           "analysis_visit": visit, "binder": binder,
                           "bound_at_prefix": self.commits, "branch_position": position,
                           "reference": payload.name, "subject_origin": got.supplier(),
                           "subject_reference": value.name}
                selection = {"kind": "branch", "position": position, "binding": binding,
                             "body": place(d, body)}
                env = dict(env)
                env[binder] = (payload, binding)
                chosen = body, env
        else:
            selection = {"kind": "Q-CaseNone", "reference": self.none.name}
            chosen = Got(self.none, got.paid,
                         {"activation": activation, "origin": "Q-CaseNone", "visit": visit,
                          **here})
        self.structure("analysis-select", d, occ, activation, accesses=accesses,
                       selection=selection, subject_header=value.header(),
                       subject_origin=got.supplier(), subject_reference=value.name, **common)
        return chosen

    # ---- calls and rules

    def call(self, d, occ, node, activation, got):
        """The event of a call, then its rules. Gives the payment and where to go on."""
        target = node[1]
        definition = self.definitions[target]
        values = [g.value for g in got]
        ready = [g.ready(i) for i, g in enumerate(got, 1)]
        source = {"child_sites": node[2], "target": target,
                  "formals": [target + "." + p for p in definition["parameters"]]}
        line = {"target": target, "ready_arguments": ready}
        try:
            callee, paid = self.event("call", d, occ, activation, source,
                                      self.enter_plan(target, values, {"prepayment": ready}))
        except Stopped as s:
            if "axis" in s.public and "rules" in definition:
                self.structure("rule-selection", d, occ, activation, phase="WorkCheck",
                               selection="unreached", visit=s.stop["visit"], **line)
            raise
        if "rules" not in definition:
            return paid, (target, definition["root"], callee,
                          parameters(target, definition, values, paid["commit_ordinal"]))

        rejected = []
        line.update(phase="RuleSelection", visit=paid["visit"], callee_activation=callee,
                    call_commit_ordinal=paid["commit_ordinal"], rejected=rejected)
        for index, rule in enumerate(definition["rules"]):
            accesses, rows, env, failure = self.match(target, index, rule, got, callee)
            if failure is None:
                self.structure("rule-selection", d, occ, activation, selection="matched",
                               selected={"accesses": accesses, "rule": index,
                                         "body": place(target, rule["body"]),
                                         "substitution": rows}, **line)
                return paid, (target, rule["body"], callee, env)
            position, failure = failure
            rejected.append({"accesses": accesses, "discarded_bindings": rows,
                             "failing_position": position, "failure": failure, "rule": index})
        self.structure("rule-selection", d, occ, activation, selection="unmatched",
                       failure={"argument_references": [v.name for v in values],
                                "definition": target, "held": []}, **line)
        raise Unmatched(target, values)

    def match(self, target, index, rule, got, callee):
        accesses, rows, env = [], [], {}
        for position, (pattern, argument) in enumerate(zip(rule["patterns"], got), 1):
            value, depth = argument.value, 0

            def look(access, value, depth, **more):
                accesses.append(dict(more, access=access, phase="RuleSelection",
                                     parameter_position=position, payload_depth=depth,
                                     reference=value.name))

            def fail(reason, depth, **more):
                return accesses, rows, env, (position, dict(more, reason=reason,
                                                            payload_depth=depth))
            while pattern[0] == "con":
                _, choice, alternative, inner = pattern
                look("pattern-header", value, depth, header=value.header())
                if value.kind != "case":
                    return fail("non-case", depth)
                expected = [choice, self.choices[choice], alternative]
                if value.tag != expected:
                    return fail("different-tag", depth, expected=expected, observed=value.tag)
                payload = value.slots[0]
                look("pattern-payload-reference", value, depth,
                     obtained_reference=payload.name)
                value, depth = payload, depth + 1
                if not inner:
                    look("empty-payload-header", value, depth, header=value.header())
                    if not is_empty(value):
                        return fail("non-empty-payload", depth)
                    break
                pattern = inner[0]
            else:
                binder = "%s.r%d.%s" % (target, index, pattern[1])
                row = {"activation": callee, "argument_paid_event": argument.paid,
                       "argument_reference": argument.value.name, "binder": binder,
                       "bound_at_prefix": self.commits, "parameter_position": position,
                       "payload_depth": depth, "reference": value.name, "rule": index}
                if argument.origin:
                    row["argument_origin"] = argument.origin
                rows.append(row)
                env[binder] = (value, row)
        return accesses, rows, env, None

    # ---- the run

    def run(self):
        d, definition = self.entry, self.definitions[self.entry]
        accesses = []
        try:
            source = {"binder": d + "." + definition["parameters"][0], "handle": self.handle,
                      "reference": self.offered.name}
            activation, paid = self.event("entry", d, "entry", None, source,
                                          self.enter_plan(d, [self.offered], {}))
            env = parameters(d, definition, [self.offered], paid["commit_ordinal"])
            value = self.evaluate(d, definition["root"], activation, env).value
            projection = {"result": shown(value)}
            self.look(value, accesses, {})
        except Stopped as s:
            for ad, aocc, activation, common in reversed(self.analyses):
                self.structure("analysis-subject-cut", ad, aocc, activation, stop=s.stop,
                               **common)
            projection = {"stop": s.public}
        except Unmatched as u:
            projection = {"failure": {"held": [], "payload": {
                "arguments": [shown(v) for v in u.arguments], "definition": u.definition}}}
            for i, v in enumerate(u.arguments, 1):
                self.look(v, accesses, {"failure_argument": i})
        projection.update(later_readable_state={}, public_actions=[])
        if self.observer == "linked-exact":
            debit, available = self.sample or ([0, 0], self.left)
            projection.update(selected_debit=debit, available=available)
        self.emit({"kind": "public-projection", "private_projection_accesses": accesses,
                   "projection": projection})

    def look(self, value, accesses, extra):
        """The accesses of the projection, from the top."""
        common = dict(extra, observer=self.observer, phase="Projection", reference=value.name)
        if value.kind == "natural":
            accesses.append(dict(common, access="natural-payload"))
            return
        accesses.append(dict(common, access="construction-header"))
        for position, slot in enumerate(value.slots, 1):
            accesses.append(dict(common, access="construction-slot", position=position,
                                 obtained_reference=slot.name))
            self.look(slot, accesses, extra)


# ---------------------------------------------------------------- small helpers

def place(d, occ):
    return {"definition": d, "occurrence": occ, "site": d + "." + occ}


def is_empty(v):
    return v.kind == "tuple" and not v.slots


def contributions(values):
    return [{"access": "argument-contribution", "contribution": v.h(),
             "phase": "OperandObtained", "position": i, "reference": v.name}
            for i, v in enumerate(values, 1)]


def operand_headers(values, with_arity=False):
    out = []
    for i, v in enumerate(values, 1):
        item = {"access": "operand-header", "contribution": v.h(), "kind": v.kind,
                "phase": "Quote", "position": i, "reference": v.name}
        if v.kind == "natural":
            item["width"] = v.h()
        elif v.kind == "tuple" and with_arity:
            item["arity"] = len(v.slots)
        out.append(item)
    return out


def parameters(target, definition, values, ordinal):
    return {target + "." + p: (v, {"bound_by_commit": ordinal})
            for p, v in zip(definition["parameters"], values)}


def text(v):
    if v.kind == "natural":
        return str(v.n)
    if v.kind == "tuple":
        return "\u27e8" + ",".join(text(s) for s in v.slots) + "\u27e9"
    return "%s.%d(%s)" % (v.tag[0], v.tag[2], text(v.slots[0]))


def shown(v):
    return v.n if v.kind == "natural" else text(v)


def big_stack(work):
    """Run work() in a thread with a large stack and hand on its result or exception."""
    box = {}

    def target():
        try:
            box["result"] = work()
        except BaseException as e:
            box["error"] = e
    limit, size = sys.getrecursionlimit(), threading.stack_size(512 * 1024 * 1024)
    sys.setrecursionlimit(max(limit, 1_000_000))
    try:
        thread = threading.Thread(target=target)
        thread.start()
        thread.join()
    finally:
        threading.stack_size(size)
        sys.setrecursionlimit(limit)
    if "error" in box:
        raise box["error"]
    return box["result"]


def run_to(document, observer, write):
    """Run one start, giving each line to write(). A record grows with the square of the
    number of open frames, so a long one is better written than kept."""
    big_stack(lambda: Machine(document, observer, write).run())


def run(document, observer):
    lines = []
    try:
        run_to(document, observer, lines.append)
    except Incomplete as e:
        e.lines = lines
        raise
    return lines


def judge(text, observer):
    import check4
    verdict = check4.check(text, observer)
    if verdict == "refused":
        return 2, ""
    if isinstance(verdict, dict):
        return 0, dumps(verdict) + "\n"
    try:
        return 0, "".join(line + "\n" for line in run(json.loads(text), observer))
    except Incomplete as e:
        return None, str(e)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--variant", default="draft", choices=["draft", "c1", "c2", "c12"])
    p.add_argument("--records", action="store_true", help="the record text in place of its digest")
    p.add_argument("file")
    p.add_argument("observer", choices=["ordinary", "linked-exact"])
    a = p.parse_args()
    use(a.variant)
    for raw in open(a.file, encoding="utf-8", newline="\n"):
        if not raw.strip():
            continue
        code, text = judge(raw, a.observer)
        shown = None if code is None else text if a.records else \
            hashlib.sha256(text.encode()).hexdigest()
        print(json.dumps([json.loads(raw)["start"], a.observer, shown, code],
                         ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
