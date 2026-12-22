"""0195 frozen source-ordered paper interpreter; not an E3 wire or native run.

The position/depth reads below are explicit model accesses, not REF
implementation observations. Normalized logical terms intentionally do not
assert their complete serialization. No repository executable is imported.
"""
from collections import Counter
from dataclasses import dataclass

BUILTINS = {"option": 2, "order": 3, "truth": 2}
EMPTY = ("tuple", ())
NONE = ("case", "option", 2, 0, EMPTY)
MAX_EVENTS = 256
MAX_DEPTH = 64
MAX_TABLE = 512

class Domain(Exception):
    pass

class Terminated(Exception):
    def __init__(self, value):
        self.value = value

def require(predicate, reason):
    if not predicate:
        raise Domain(reason)

def nat(x):
    return type(x) is int and 0 <= x

def header(value):
    if value[0] == "case":
        return value[:4]
    if value[0] == "tuple":
        return value[0], len(value[1])
    return value[:1]

def test(header_value, expected):
    """Check the case kind, then its full resolved descriptor and ordinal."""
    if header_value[0] != "case":
        return "kind"
    if header_value[1:3] != expected[:2]:
        return "choice"
    if header_value[3] != expected[2]:
        return "alternative"
    return "agree"

class Values:
    """Per-invocation physical-read model, with stable ordered identities."""
    def __init__(self, values):
        self.args = tuple(values)
        self.events = []

    def read(self, op, rule, parameter, depth, value):
        v = value[4] if op == "payload-slot" else header(value)
        self.events.append([op, rule, parameter, depth, v])
        return v

def linear(heads, args, choices):
    """MATCH 11–13, 36: source order exactly, paid transition is outside."""
    read = Values(args)
    attempts = []
    selected = None
    substitution = {}
    for rule, head in enumerate(heads):
        binding = {}
        tests = []

        def pattern(p, arg, pos, depth):
            require(depth <= MAX_DEPTH, "CAPPED pattern depth")
            if p[0] == "var":
                binding[p[1]] = arg
                tests.append(["bind", pos, depth, p[1], arg])
                return True
            expected = (p[1], choices[p[1]], p[2])
            h = read.read("case-header", rule, pos, depth, arg)
            reason = test(h, expected)
            tests.append(["tag", pos, depth, expected, h, reason])
            if reason != "agree":
                return False
            item = read.read("payload-slot", rule, pos, depth, arg)
            tests.append(["slot", pos, depth, 0, item])
            if not p[3]:
                h = read.read("empty-header", rule, pos, depth + 1, item)
                result = h == ("tuple", 0)
                tests.append(["empty", pos, depth + 1, h, result])
                return result
            return pattern(p[3][0], item, pos, depth + 1)

        fail = next((i for i, p in enumerate(head, 1)
                     if not pattern(p, args[i - 1], i, 0)), None)
        if fail is None:
            attempts.append({"rule": rule, "failed_position": None, "tests": tests})
            selected, substitution = rule, binding
            break
        attempts.append({"rule": rule, "failed_position": fail,
                         "discarded": binding, "tests": tests})
    return {"rule": selected, "bindings": substitution, "attempts": attempts,
            "accesses": read.events}

def pat_vars(p):
    if p[0] == "var":
        yield p[1]
    else:
        for q in p[3]:
            yield from pat_vars(q)

def render_value(v):
    """Tag values by structural identity; not REF's full-content wire spelling."""
    if v[0] == "natural":
        return v[1]
    if v[0] == "tuple":
        return {"tuple": [render_value(x) for x in v[1]]}
    return {"choice": v[1], "count": v[2], "alternative": v[3],
            "payload": render_value(v[4])}

@dataclass(frozen=True)
class Obtained:
    value: tuple
    producer: int

class Run:
    def __init__(self, offer, observer, select):
        self.o = offer
        self.observer = observer
        self.selector = select
        self.profile = offer["context"]["descriptors"]["profile"]
        self.defs = offer["program"]["definitions"]
        self.root = offer["program"]["entry"]
        self.visits = Counter()
        self.entries = []
        self.matchers = []
        self.assigned = set()
        self.balance = []
        self.total = [0, 0]
        self.commits = 0
        self.nextact = 1
        self.logical_names = {}
        self.sample = None
        self.select = tuple(offer["selection"])
        self.pool = {}
        self.next_name = 1
        self.choices = dict(BUILTINS)
        self.schedule = offer["context"]["schedule"]
        self.pre = []

    def flag(self, kind, **fields):
        self.pre.append({"cause": kind, **fields})

    def name_value(self, v):
        if v not in self.logical_names:
            self.logical_names[v] = ["formed", self.next_name]
            self.next_name += 1
        return self.logical_names[v]

    def admit(self):
        # Profiles named in this task are kept separate. This screens the
        # frozen subset, not arbitrary external byte documents.
        require(self.profile in {"b4-pair", "a3a-pair", "a3b-pair"}, "profile out of scope")
        if self.profile == "b4-pair":
            require(self.schedule == "no-external-interruption", "B14 never buys a hook")
        require(len(self.defs) <= MAX_TABLE, "CAPPED declarations")
        decl = self.o["declarations"]
        for c, n in (decl.items() if isinstance(decl, dict) else decl):
            if c in self.choices:
                self.flag("duplicate-choice-declaration", name=c)
            else:
                self.choices[c] = n
        self.grant = self.o["grant"]
        if set(self.grant) != {"W", "C"}:
            self.flag("missing-required-grant", axis=sorted({"W", "C"} - set(self.grant)))
        require(all(nat(v) for v in self.grant.values()), "malformed grant")
        if not all(x in self.o["admissions"] for x in self.o["offered"]):
            self.flag("unadmitted-handle", offered=self.o["offered"])
        if self.observer == "linked-exact":
            d, n, t = self.select
            if t == 0:
                self.flag("visit-zero", selection=self.select)
            if d not in self.defs or (n != "entry" and n not in self.defs[d]["sites"]):
                self.flag("unknown-occurrence", selection=self.select)
            elif (n == "entry" and d != self.root) or (n != "entry" and self.defs[d]["sites"][n][0] == "let"):
                self.flag("structural-selection", selection=self.select)
        p = self.o["pool"]
        require(len(p) <= MAX_TABLE, "CAPPED pool")
        def resolve(key, active):
            if key in self.pool:
                return self.pool[key]
            require(key not in active and key in p and len(active) < MAX_DEPTH, "invalid or capped catalogue")
            v, a = p[key], (*active, key)
            if nat(v):
                out = ("natural", v)
            elif v[0] == "natural":
                require(nat(v[1]) and 0 < v[1] == len(v[2]) and set(v[2]) <= {"0", "1"}
                        and (v[1] == 1 or v[2][-1] == "1"), "invalid binary literal")
                out = ("natural", int(v[2][::-1], 2))
            elif v[0] == "tuple":
                out = ("tuple", tuple(resolve(x, a) for x in v[1]))
            elif v[0] == "case":
                out = ("case", *v[1:4], resolve(v[4], a))
            else:
                raise Domain("unknown value shape")
            self.pool[key] = out
            return out
        for k in p:
            v = resolve(k, ())
            self.logical_names.setdefault(v, ["pool", k])
        require(len(self.logical_names) == len(p), "nonunique catalogue content")
        if ("natural", 0) in self.logical_names and self.profile != "b4-pair":
            self.logical_names[("natural", 0)] = ["canonical", "natural-zero"]
        self.logical_names.setdefault(EMPTY, ["builtin", "empty-tuple"])
        self.logical_names.setdefault(NONE, ["builtin", "none"])
        reachable = set()
        def validate_root(key, active=0):
            require(key in p and active < MAX_DEPTH, "bad root")
            if key in reachable:
                return
            reachable.add(key)
            v = self.pool[key]
            if v[0] == "case":
                if v[1] not in self.choices or self.choices[v[1]] != v[2]:
                    self.flag("choice-descriptor-outside-program", reference=key)
                if not 0 <= v[3] < v[2]:
                    self.flag("root-case-number-out-of-range", reference=key)
                validate_root(p[key][4], active + 1)
            elif v[0] == "tuple":
                for child in p[key][1]:
                    validate_root(child, active + 1)
        for k in [*self.o.get("builtin_pool", []), *self.o["admissions"].values()]:
            validate_root(k)
        for d, obj in self.defs.items():
            sites = obj["sites"]
            require(len(sites) <= MAX_TABLE, "CAPPED sites")
            for s, node in sites.items():
                if node[0] == "literal":
                    validate_root(node[1])
                if node[0] == "case":
                    choice, ordinal = node[1:3]
                    if choice not in self.choices:
                        self.flag("undeclared-choice", definition=d, occurrence=s)
                    elif not 0 <= ordinal < self.choices[choice]:
                        self.flag("case-number-out-of-range", definition=d, occurrence=s)
            if "rules" not in obj:
                continue
            rs = obj["rules"]
            if self.profile == "a3a-pair":
                self.flag("missing-operation-row", definition=d)
            if not rs:
                self.flag("empty-rule-definition", definition=d)
            def head(pat, i, pos, depth, variables):
                require(depth <= MAX_DEPTH, "CAPPED written pattern")
                if pat[0] == "var":
                    if pat[1] in variables:
                        self.flag("duplicate-pattern-variable", definition=d, rule=i,
                                  parameter_position=pos, payload_depth=depth, variable=pat[1])
                    variables.add(pat[1])
                    return
                require(pat[0] == "con" and len(pat[3]) <= 1, "invalid head syntax")
                if pat[1] not in self.choices:
                    self.flag("undeclared-pattern-choice", definition=d, rule=i,
                              parameter_position=pos, payload_depth=depth)
                elif not 0 <= pat[2] < self.choices[pat[1]]:
                    self.flag("pattern-alternative-out-of-range", definition=d, rule=i,
                              parameter_position=pos, payload_depth=depth)
                for v in pat[3]:
                    head(v, i, pos, depth + 1, variables)
            for i, r in enumerate(rs):
                if len(r["patterns"]) != len(obj["parameters"]):
                    self.flag("rule-head-arity", definition=d, rule=i)
                seen = set()
                for j, row in enumerate(r["patterns"], 1):
                    head(row, i, j, 0, seen)

    def record_match(self, event, **kw):
        self.matchers.append({"site": event["site"], "caller_activation": event["activation"],
                              "after_phase": event["terminal"], **kw})

    def pay(self, d, site, act, kind, quote, args=(), callee=None, binder=None, formed=None):
        require(len(self.entries) < MAX_EVENTS, "CAPPED priced events")
        self.visits[d, site] += 1
        ident = [d, site, self.visits[d, site]]
        key = {"site": ident, "activation": act, "event": kind, "available_before": self.balance[:],
               "paid_prefix": self.commits}
        target = (self.schedule if isinstance(self.schedule, dict) and
                  self.schedule["selection"] == ident else None)

        def interrupt(after):
            if target is not None and target["after"] == after:
                key["scheduled"] = {"after": after, "cause": target["cause"]}
                self.entries.append(key)
                raise Terminated({"stop": {"cause": target["cause"]}})
        interrupt("before-quote")
        if callee is not None:
            ps = [a.producer for a in args]
            require(all(0 < p <= self.commits and p not in self.assigned for p in ps)
                    and len(set(ps)) == len(ps), "invalid call supplier")
            self.assigned.update(ps)
            key.update(callee=callee, ready=[{"position": i, "producer": a.producer,
                 "reference": self.logical_names[a.value]} for i, a in enumerate(args, 1)])
        key["request"] = list(quote)
        key["check"] = "PairCheck" if quote[1] else "WorkCheck"
        if binder is not None:
            key["binder"] = binder
        w, c = self.balance
        key["affordable"] = [w >= quote[0], c >= quote[1]]
        if not all(key["affordable"]):
            key.update(terminal=key["check"], debit=[0, 0], available_after=self.balance[:])
            key["deficits"] = [max(0, s-t) for s, t in zip(quote,self.balance)]
            self.entries.append(key)
            if callee is not None and "rules" in self.defs[callee]:
                self.record_match(key, state="unreached", callee=callee)
            raise Terminated({"stop": {"axis": "work" if not key["affordable"][0] else "construction"}})
        key["full_hold"] = list(quote)
        if target is not None and target["after"] == "hold":
            key.update(released=list(quote), terminal="HostStop", debit=[0, 0],
                       available_after=self.balance[:])
        interrupt("hold")
        if formed is not None:
            hit = formed in self.logical_names
            key.update(interned=hit, result_reference=self.name_value(formed))
        self.balance = [w - quote[0], c - quote[1]]
        self.total = [u + v for u, v in zip(self.total, quote)]
        self.commits += 1
        key.update(terminal="Commit", commit=self.commits, debit=list(quote),
                   available_after=self.balance[:])
        if tuple(ident) == self.select:
            self.sample = [list(quote),self.balance[:]]
        interrupt("commit")
        self.entries.append(key)
        return key

    def cost_value(self, v):
        if v[0] == "natural":
            return max(1, v[1].bit_length())
        if self.profile == "b4-pair" and v[0] == "case" and v != NONE:
            raise Domain("legacy formed argument contribution out of scope")
        return 1

    def expr(self, d, n, act, env, depth):
        require(depth < MAX_DEPTH, "CAPPED evaluation depth")
        obj = self.defs[d]
        x = obj["sites"][n]
        if x[0] in ("local", "literal"):
            val = env[x[1]] if x[0] == "local" else self.pool[x[1]]
            e = self.pay(d, n, act, x[0], (1, 0), binder=x[1])
            e["result_reference"] = self.logical_names[val]
            return Obtained(val, e["commit"])
        if x[0] == "let":
            first = self.expr(d,x[1],act,env,depth+1)
            return self.expr(d,x[2],act,{**env,f"{d}.{n}":first.value},depth+1)
        if x[0] == "tuple":
            values = tuple(self.expr(d,s,act,env,depth+1).value for s in x[1])
            v = ("tuple",values)
            k = 1 + len(values)
            e = self.pay(d,n,act,"tuple",(sum(self.cost_value(t) for t in values)+k,k),formed=v)
            return Obtained(v,e["commit"])
        if x[0] == "case":
            ch, alt, child = x[1:]
            v = self.expr(d,child,act,env,depth+1).value
            out = ("case", ch, self.choices[ch], alt, v)
            e = self.pay(d,n,act,"case",(self.cost_value(v)+2,2),formed=out)
            return Obtained(out,e["commit"])
        if x[0] == "call":
            f = x[1]
            info = self.defs[f]
            aa = [self.expr(d,s,act,env,depth+1) for s in x[2]]
            require(0 < len(aa) == len(info["parameters"]), "invalid written call arity")
            e = self.pay(d,n,act,"call",(1,0),aa,callee=f)
            self.nextact += 1
            v = [a.value for a in aa]
            if "root" in info:
                chosen = dict(zip((f"{f}.{s}" for s in info["parameters"]),v))
                body = info["root"]
            else:
                heads = [h["patterns"] for h in info["rules"]]
                evidence = self.selector(heads,v,self.choices)
                q = evidence["rule"]
                self.record_match(e, state="unmatched" if q is None else "matched",
                                  callee=f, callee_activation=self.nextact,
                                  ready=[self.logical_names[x] for x in v],
                                  **evidence)
                if q is None:
                    raise Terminated({"failure":{"held": [],
                        "payload":{"definition": f,"arguments":[render_value(x) for x in v]}}})
                chosen = {f"{f}.r{q}.{s}": u for s,u in evidence["bindings"].items()}
                body = info["rules"][q]["body"]
            result = self.expr(f,body,self.nextact,chosen,depth+1)
            return Obtained(result.value,e["commit"])
        raise Domain("unavailable expression "+x[0])

    def finish(self):
        self.admit()
        if self.pre:
            return {"status":"pre-entry", "grounds":self.pre,"trace":[],"matcher":[],
                    "projection":None,"paid":[0,0],"profile":self.profile}
        self.balance = [self.grant["W"],self.grant["C"]]
        entry = self.defs[self.root]
        inp = self.pool[self.o["admissions"][self.o["offered"][0]]]
        try:
            b = self.root+"."+entry["parameters"][0]
            self.pay(self.root,"entry",1,"entry",(1,0),binder=b)
            ob = self.expr(self.root,entry["root"],1,{b:inp},0)
            projection = {"result":render_value(ob.value)}
        except Terminated as stop:
            projection = stop.value
        projection.update(public_actions=[],later_readable_state={})
        if self.observer == "linked-exact":
            debit, available = self.sample or ([0,0],self.balance)
            projection.update(selected_debit=debit,available=available)
        return {"status":"classified","trace":self.entries,"matcher":self.matchers,
                "projection":projection,"paid":self.total,"commits":self.commits,
                "final":self.balance,"assignments":sorted(self.assigned),"profile":self.profile}

def evaluate(offer, observer="linked-exact", select=None):
    require(observer in {"ordinary","linked-exact"}, "unknown observer")
    try:
        return Run(offer,observer,select or linear).finish()
    except Domain as problem:
        disposition = str(problem)
        return {"status":"CAPPED" if disposition.startswith("CAPPED") else "NOT RUN",
                "reason":disposition,"profile":offer["context"]["descriptors"]["profile"]}
