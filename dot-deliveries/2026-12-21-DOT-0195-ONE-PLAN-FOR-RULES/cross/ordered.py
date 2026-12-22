"""Independent scoped paper matcher and B14 evaluator (no repository imports)."""
from collections import Counter
from dataclasses import dataclass


BUILTINS = {"option": 2, "order": 3, "truth": 2}
PAID_FRAGMENTS = ["Quote", "WorkCheck", "Hold", "Stage", "Commit"]
REFUSAL_FRAGMENTS = ["Quote", "WorkCheck"]
MAX_HEADS = 8
MAX_PARAMETERS = 8
MAX_DEPTH = 16
MAX_EVENTS = 96
MAX_CATALOGUE = 64


class OutsideModel(Exception):
    """Reject input outside the sealed analysis subset, not a native diagnostic."""


class End(Exception):
    def __init__(self, fields):
        self.fields = fields


def require(ok, reason):
    if not ok:
        raise OutsideModel(reason)


def catalogue_value(pool, ref, trail=()):
    """Full content; use concrete labels separately for all trace reports."""
    require(len(trail) < MAX_DEPTH and ref not in trail, "catalogue depth/cycle")
    val = pool[ref]
    if type(val) is int:
        require(val >= 0, "non-natural")
        return val
    if val[0] == "tuple":
        return ["tuple", [catalogue_value(pool, c, trail + (ref,)) for c in val[1]]]
    require(len(val) == 5 and val[0] == "case", "unsupported value")
    return ["case", *val[1:4], catalogue_value(pool, val[4], trail + (ref,))]


def attempt(pool, counts, heads, args):
    """Return the source-ordered decision; accesses describe this model only.

    A tagged case exposes one held reference. A matching nullary pattern
    compares it to the admitted empty tuple (model uses content to implement
    that equality; no extra physical probe encoding is inferred).
    """
    require(0 < len(args) <= MAX_PARAMETERS and 0 < len(heads) <= MAX_HEADS,
            "head bounds")
    require(len(pool) <= MAX_CATALOGUE, "catalogue bound")
    rejected = []
    inspections = []
    visits = []
    chosen = None
    bindings = []
    for row, head in enumerate(heads):
        require(len(head) == len(args), "head arity")
        trail = []  # Tentative substitutions for just this written head.
        visits.append(row)
        bad = None
        for pos, (pat, ref) in enumerate(zip(head, args), 1):
            depth = 0
            while True:
                require(depth < MAX_DEPTH, "pattern depth")
                if pat[0] == "var":
                    require(not any(pat[1] == name for name, _ in trail), "duplicate variable")
                    trail.append((pat[1], ref))
                    break
                require(pat[0] == "con" and len(pat[3]) <= 1, "pattern shape")
                expected = [pat[1], counts[pat[1]], pat[2]]
                value = pool[ref]
                got = value[1:4] if isinstance(value, list) and value[0] == "case" else None
                inspections.append({"at": [row, pos, depth], "op": "header",
                                    "reference": ref, "expected_tag": expected, "actual_tag": got})
                if got != expected:
                    bad = (pos, depth, "non-case" if got is None else "tag")
                    break
                child = value[4]
                inspections.append({"at": [row, pos, depth], "op": "slot0",
                                    "reference": ref, "payload": child})
                if not pat[3]:
                    if pool[child] != ["tuple", []]:
                        bad = (pos, depth, "non-empty-payload")
                    break
                ref = child
                pat = pat[3][0]
                depth += 1
            if bad is not None:
                break
        if bad is None:
            chosen = row
            bindings = trail
            break
        rejected.append({"rule": row, "failure": list(bad), "discarded": trail})
    return {"first_rule": chosen, "attempted": visits, "bindings": bindings,
            "rejected": rejected, "inspections": inspections}


@dataclass(frozen=True)
class Supplied:
    ref: str
    commit: int


def preentry(doc, observer):
    """Grounds relevant to these exact legacy B14 cases, not a general reader."""
    counts = dict(BUILTINS)
    counts.update(doc["declarations"])
    defs = doc["program"]["definitions"]
    ground = []
    if not {"W", "C"} <= doc["grant"].keys():
        ground.append(["missing-required-grant", "export", doc["context"]["export"]])
    if doc["offered"][0] not in doc["admissions"]:
        ground.append(["unadmitted-handle", "handle", doc["offered"][0]])
    if observer == "linked-exact":
        d, n, visit = doc["selection"]
        if visit == 0:
            ground.append(["visit-zero", "selection", d, n])
        if d not in defs or (n not in defs[d]["sites"] and n != "entry"):
            ground.append(["unknown-occurrence", "selection", d, n])
        elif n in defs[d]["sites"] and defs[d]["sites"][n][0] == "let":
            ground.append(["structural-selection", "selection", d, n])
    for name, f in defs.items():
        if "rules" not in f:
            continue
        if not f["rules"]:
            ground.append(["empty-rule-definition", "definition", name])
        for row, rule in enumerate(f["rules"]):
            pats = rule["patterns"]
            if len(pats) != len(f["parameters"]):
                ground.append(["rule-head-arity", "head", name, row])
            variables = set()
            for pos, pat in enumerate(pats, 1):
                depth = 0
                while True:
                    require(depth < MAX_DEPTH, "pattern depth")
                    if pat[0] == "var":
                        if pat[1] in variables:
                            ground.append(["duplicate-pattern-variable", "head", name, row, pos, depth])
                        variables.add(pat[1])
                        break
                    require(pat[0] == "con" and len(pat[3]) <= 1, "pattern shape")
                    if pat[1] not in counts:
                        ground.append(["undeclared-pattern-choice", "head", name, row, pos, depth])
                    elif not 0 <= pat[2] < counts[pat[1]]:
                        ground.append(["pattern-alternative-out-of-range", "head", name, row, pos, depth])
                    if not pat[3]:
                        break
                    pat = pat[3][0]
                    depth += 1
    return counts, ground


class B14:
    def __init__(self, offer, observer):
        require(offer["batch"] == "B14" and observer in ("ordinary", "linked-exact"), "legacy route")
        context = offer["context"]
        require(context["descriptors"]["profile"] == "b4-pair"
                and context["schedule"] == "no-external-interruption"
                and offer["rule_mode"] == "guard-free-first-match", "legacy offer scope")
        self.offer = offer
        self.observer = observer
        self.pool = offer["pool"]
        self.funs = offer["program"]["definitions"]
        self.counts, self.grounds = preentry(offer, observer)
        self.start_w = offer["grant"].get("W")
        self.w = self.start_w
        self.c = offer["grant"].get("C")
        self.last_activation = 1
        self.paid = 0
        self.events = []
        self.visits = Counter()
        self.picked = None
        self.occupied_witnesses = set()

    def tick(self, fn, site, activation, op, data, frame=None, ruled=False):
        require(len(self.events) < MAX_EVENTS, "event bound")
        self.visits[(fn, site)] += 1
        point = [fn, site, self.visits[(fn, site)]]
        row = {"kind": op, "point": point, "activation": activation,
               "before": [self.w, self.c], "paid_prefix": self.paid,
               "request": [1, 0], **data}
        self.events.append(row)
        if self.w == 0:
            row.update(fragments=REFUSAL_FRAGMENTS, deficit=[1, 0], debit=[0, 0], after=[self.w, self.c])
            if ruled:
                self.events.append({"kind": "matcher", "point": point,
                                    "activation": activation, "phase": "unreached"})
            raise End({"kind": "stop", "axis": "work", "point": point, "activation": activation})
        self.w -= 1
        self.paid += 1
        row.update(fragments=PAID_FRAGMENTS, debit=[1, 0], after=[self.w, self.c],
                   ordinal=self.paid)
        if frame is not None:
            row["new_activation"] = frame
        if point == self.offer["selection"]:
            self.picked = [[1, 0], [self.w, self.c]]
        return point, self.paid

    def expression(self, fn, site, activation, env, depth):
        require(depth < 64, "expression-depth bound")
        f = self.funs[fn]
        n = f["sites"][site]
        t = n[0]
        if t == "let":
            initial = self.expression(fn, n[1], activation, env, depth+1)
            return self.expression(fn, n[2], activation, {**env, fn+"."+site: initial}, depth+1)
        if t in ("local", "literal"):
            ref = env[n[1]].ref if t == "local" else n[1]
            origin = {"binder": n[1], "binder_producer": env[n[1]].commit} if t == "local" else {}
            _, ord_ = self.tick(fn, site, activation, t, {"reference": ref, **origin})
            return Supplied(ref, ord_)
        require(t == "call", "unsupported B14 syntax")
        callee = n[1]
        f2 = self.funs[callee]
        args = [self.expression(fn, child, activation, env, depth+1) for child in n[2]]
        suppliers = [x.commit for x in args]
        require(len(args) == len(f2["parameters"]) and all(1 <= o <= self.paid for o in suppliers), "ready vector")
        require(len(set(suppliers)) == len(suppliers) and not set(suppliers) & self.occupied_witnesses,
                "non-injective assignments")
        self.occupied_witnesses.update(suppliers)
        next_activation = self.last_activation + 1
        point, ordinal = self.tick(fn, site, activation, "call", {"callee": callee,
                      "positions": [[i, x.ref, x.commit] for i, x in enumerate(args, 1)]},
                      frame=next_activation, ruled="rules" in f2)
        self.last_activation = next_activation
        refs = [x.ref for x in args]
        if "rules" in f2:
            heads = [z["patterns"] for z in f2["rules"]]
            result = attempt(self.pool, self.counts, heads, refs)
            chosen = result["first_rule"]
            self.events.append({"kind": "matcher", "point": point,
                                "activation": next_activation, "call_commit": ordinal,
                                "phase": "unmatched" if chosen is None else "selected",
                                "definition": callee, "arguments": [[x.ref, x.commit] for x in args],
                                **result})
            if chosen is None:
                raise End({"kind": "unmatched", "definition": callee,
                           "arguments": [catalogue_value(self.pool, r) for r in refs], "held": []})
            bind = {f"{callee}.r{chosen}.{k}": Supplied(ref, ordinal) for k, ref in result["bindings"]}
            body = f2["rules"][chosen]["body"]
        else:
            bind = {f"{callee}.{p}": a for p, a in zip(f2["parameters"], args)}
            body = f2["root"]
        returned = self.expression(callee, body, next_activation, bind, depth+1)
        return Supplied(returned.ref, ordinal)

    def run(self):
        if self.grounds:
            return {"preentry": self.grounds, "events": [], "observer": self.observer,
                    "projection": None}
        require(type(self.w) is int and 0 <= self.w < MAX_EVENTS, "grant bound")
        fn = self.offer["program"]["entry"]
        f = self.funs[fn]
        inp = self.offer["admissions"][self.offer["offered"][0]]
        try:
            _, ordinal = self.tick(fn, "entry", 1, "entry", {"reference": inp})
            r = self.expression(fn, f["root"], 1, {fn+"."+f["parameters"][0]: Supplied(inp, ordinal)}, 1)
            outcome = {"kind": "return", "value": catalogue_value(self.pool, r.ref)}
        except End as e:
            outcome = e.fields
        if outcome["kind"] == "stop":
            proj = {"stop": {"axis": outcome["axis"]}}
        elif outcome["kind"] == "unmatched":
            proj = {"failure": {"definition": outcome["definition"], "arguments": outcome["arguments"],
                                "held": []}}
        else:
            proj = {"result": outcome["value"]}
        proj.update(public_actions=[], later_readable_state={})
        if self.observer == "linked-exact":
            p = self.picked if self.picked is not None else [[0, 0], [self.w, self.c]]
            proj.update(selected_debit=p[0], available=p[1])
        return {"outcome": outcome, "events": self.events, "observer": self.observer,
                "paid": [self.paid, 0], "remaining": [self.w, self.c], "projection": proj}
