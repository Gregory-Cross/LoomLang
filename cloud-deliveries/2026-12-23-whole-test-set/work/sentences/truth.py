"""Is E3-h of EDITION.md true of the stored records?

  python3 -B truth.py FOLDER [PAGE]          every line of every record against what the page says of it
  python3 -B truth.py FOLDER [PAGE] planted  the same assertions on records with a planted change: each fault of faults.py that
                                             touches a record of a run must be contradicted here (in each of the three smallest such records)

FOLDER has documents/ and the records (loading as in faults.py). The page's own words are worked out here once more, by a small reckoner that
was written from the page, without the source of any evaluator: it takes the start document and says for each line every member and its value.
Each member of each object is one assertion: it is there, it has this value, and there is no other. So an assertion here is as strong as the
page read as below; where the page leaves a value open the reckoner has a line OPEN and says so.
With PAGE the example of E3-h is worked out too, and its three printed lines are compared.
Exit 0: no contradiction. Exit 1: some, each named with document, observer, line and member. Pre-entry reports are lines of E3-d: only their
members are checked here."""
import collections, json, multiprocessing, sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import faults

sys.setrecursionlimit(20000)
ZERO, EMPTY, NONE = ["canonical", "natural-zero"], ["builtin", "empty-tuple"], ["builtin", "none"]
bits = lambda x: max(1, x.bit_length())


class V:                                                       # a value: its name and its contents
    def __init__(self, ref, kind, body):
        self.ref, self.kind, self.body = ref, kind, body       # natural: number. tuple: list of V. case: (choice, count, alternative, V)

    h = property(lambda v: bits(v.body) if v.kind == "natural" else 1)

    def empty(v):
        return v.kind == "tuple" and not v.body

    def header(v):
        if v.kind == "natural":
            return {"kind": "natural"}
        if v.kind == "tuple":
            return {"kind": "tuple", "arity": len(v.body)}
        return {"kind": "case", "choice": v.body[0], "count": v.body[1], "alternative": v.body[2]}


class Stop(Exception):
    pass


class Fail(Exception):
    pass


class Run:
    def __init__(self, doc, observer):
        self.doc, self.observer, self.lines = doc, observer, []
        ctx, prog = doc["context"], doc["program"]
        self.defs, self.profile = prog["definitions"], ctx["descriptors"]["profile"]
        decl = doc["declarations"]
        self.choices = {"option": 2, "order": 3, "truth": 2, **dict(decl.items() if isinstance(decl, dict) else decl)}
        self.catalogue()
        start = dict(ctx, offered=doc["offered"], selection=doc["selection"], choices=self.choices, entry=prog["entry"], grant=doc["grant"])
        self.input = self.pool(doc["admissions"][doc["offered"][0]])
        start["admitted_input"] = self.input.ref
        if self.has_zero:
            start["canonical_zero"] = ZERO
        if self.profile == "a3b-pair":
            cover = {n: "all-variable-head" if any(all(p[0] == "var" for p in r["patterns"]) for r in d["rules"]) else "coverage-unestablished"
                     for n, d in self.defs.items() if "rules" in d}
            start["meaning_manifest"] = {"head_coverage": cover, "possible_effects": ["unmatched-call"] if "coverage-unestablished" in cover.values() else []}
        self.head = {"batch": doc["batch"], "start": doc["start"], "observer": observer}
        self.start, self.scope = start, ctx["scope"]
        sch = ctx["schedule"]
        self.schedule = None if isinstance(sch, str) else (tuple(sch["selection"]), sch["after"], sch["cause"])
        self.W, self.C = self.grant = [doc["grant"]["W"], doc["grant"]["C"]]
        self.commits, self.acts, self.formed, self.debits, self.latest = 0, 0, 0, [0, 0], [0, 0]
        self.visits = collections.Counter()
        self.args, self.prims, self.cons, self.sample = [], [], [], None
        # what only the faults of faults.py ask for: which formed value has an equal one, which subject is dead when its binder is read, what a body ended in
        self.held, self.base, self.creator, self.keys, self.known = [], {1: 0}, {1: 1}, {}, []
        self.twins, self.dead_subjects, self.calls, self.jumped = [], set(), {}, set()

    # ---- constants
    def catalogue(self):
        doc, pool, made = self.doc, self.doc["pool"], {}

        def make(label):
            if label not in made:
                e = pool[label]
                if isinstance(e, int) or e[0] == "natural":
                    n = e if isinstance(e, int) else int(str(e[2])[::-1] or "0", 2) if isinstance(e[2], str) else sum(d << i for i, d in enumerate(e[2]))
                    made[label] = V(ZERO if n == 0 else label, "natural", n)
                elif e[0] == "tuple":
                    made[label] = V(label, "tuple", [make(x) for x in e[1]])
                else:
                    made[label] = V(label, "case", (e[1], e[2], e[3], make(e[4])))
            return made[label]
        self.pool = make
        roots = [doc["admissions"][h] for h in doc["offered"]] + list(doc["builtin_pool"])
        for d in self.defs.values():
            roots += [s[1] for s in d["sites"].values() if s[0] == "literal"]
        seen, todo = {}, list(roots)
        while todo:                                            # the rooted closure
            x = todo.pop()
            if x not in seen:
                seen[x] = make(x)
                e = pool[x]
                if not isinstance(e, int):
                    todo += e[1] if e[0] == "tuple" else [e[4]] if e[0] == "case" else []
        rooted = [seen[x] for x in sorted(seen)]
        self.empty = next((v for v in rooted if v.empty()), None) or V(EMPTY, "tuple", [])
        self.none = next((v for v in rooted if v.kind == "case" and v.body[:3] == ("option", 2, 0) and v.body[3].empty()), None) \
            or V(NONE, "case", ("option", 2, 0, self.empty))
        self.roots = rooted + [self.empty, self.none]
        self.has_zero = any(e == 0 or (isinstance(e, list) and e[0] == "natural" and make(x).body == 0) for x, e in pool.items())

    def key(self, v):
        """equal contents, equal key"""
        if not hasattr(v, "key"):
            body = v.body if v.kind == "natural" else tuple(map(self.key, v.body)) if v.kind == "tuple" else (*v.body[:3], self.key(v.body[3]))
            v.key = self.keys.setdefault((v.kind, body), len(self.keys))
        return v.key

    def alive(self):
        seen, todo = {}, list(self.held)
        while todo:
            v = todo.pop()
            if id(v) not in seen:
                seen[id(v)] = v
                todo += v.body if v.kind == "tuple" else [v.body[3]] if v.kind == "case" else []
        return seen

    # ---- lines
    def site(self, d, o):
        return {"definition": d, "occurrence": o, "site": d + "." + o}

    def structure(self, transition, d, o, act, **more):
        self.lines.append({**self.head, "kind": "private-structure", "start_context": self.start, "transition": transition, "available": [self.W, self.C],
                           "committed_prefix": self.commits, "activation": act, **self.site(d, o), **more})

    def frames(self, stage):
        """the open frames, outermost first; stage: is this a stop before the quote?"""
        out = {"pending_arguments": list(self.args)}
        if self.prims or stage:
            out["pending_primitives"] = list(self.prims)
        if self.cons:
            out["pending_construction"] = list(self.cons)
        if stage:
            out["pending_loops"] = []
        return json.loads(json.dumps(out))

    def event(self, event, d, o, act, source, price):
        """one priced event. price() gives a dict: w, c, pair (is the check a PairCheck), quote, stage (a function), and for sized arithmetic size and evidence"""
        s = self.site(d, o)
        self.visits[d, o] += 1
        visit = self.visits[d, o]
        paid = {**s, "visit": visit, "activation": 1 if event == "entry" else act, "commit_ordinal": self.commits + 1}
        due = self.schedule if self.schedule and self.schedule[0] == (d, o, visit) else None
        before = [self.W, self.C]
        line = {**self.head, "kind": "private-event", "start_context": self.start, **s, "visit": visit, "activation": act, "event": event, "source": source,
                "initial": self.grant, "balances_before": before, "requested": None, "deficits": None, "settled": before, "attempted_debit": None,
                "debit_attempted": False, "event_debit": [0, 0], "latest_debit": self.latest, "committed_prefix_before": self.commits,
                "committed_prefix_after": self.commits, "committed_pair": self.debits, "fragments": [], "holds_reached": [], "holds_released": [],
                "holds_consumed": [], "outstanding": [0, 0], "held_account": [], "request_prefix": [], "trail_prefix": []}
        self.lines.append(line)

        def host(after, outstanding, stage):
            stop = {"phase": "HostStop", "after": after, "cause": due[2], **s, "visit": visit, "committed_prefix": self.commits,
                    "committed_pair": self.debits, "outstanding_at_stop": outstanding}
            return dict(stop, scheduled_stage=stage) if stage else stop

        if due and due[1] == "before-quote":
            line.update(self.frames(True), phase="HostStop", terminal={"stop": host("before-quote", [0, 0], None)})
            raise Stop(line["terminal"]["stop"], {"cause": due[2]})
        line.update(self.frames(False))
        q = price()
        w, c, sized, F = q["w"], q["c"], "size" in q, line["fragments"]
        primitive = None
        if event in ("add", "sub", "compare"):
            primitive = line["primitive"] = {"position_check": "unreached", "result_source": "unreached", "route": "unreached"}
        F.append({"phase": "Quote", "requested": [w, None if sized else c], **q["quote"]})

        def refuse(check, requested, deficits):
            axis = "work" if deficits[0] else "construction"
            line.update(phase=check, requested=requested, deficits=deficits,
                        terminal={"stop": {**s, "visit": visit, "axis": axis, "phase": check, "limiting_scope": self.scope}})
            raise Stop(line["terminal"]["stop"], {"axis": axis})

        W, C = before
        if q["pair"]:
            F.append({"phase": "PairCheck", "work_affordable": w <= W, "construction_affordable": c <= C})
            if w > W or c > C:
                refuse("PairCheck", [w, c], [max(0, w - W), max(0, c - C)])
        else:
            F.append({"phase": "WorkCheck", "affordable": w <= W})
            if w > W:
                if sized:
                    ev = q["evidence"](visit, C)
                    F[-1].update(size_pass="unreached", width_evidence=ev)
                    refuse("WorkCheck", [w, ev["exact_width"]], [w - W, ev["exact_deficit"]])
                refuse("WorkCheck", [w, c], [w - W, max(0, c - C)])
        hold = {"phase": "FullHold", "pair": [w, c], "unreserved": [W - w, C - c]}
        if sized:
            F.append({"phase": "WorkHold", "pair": [w, 0], "unreserved": [W - w, C]})
            F.append({"phase": "SizePass", "construction": c, "digit_reads": q["size"]})
            line["holds_reached"].append([w, 0])
            if c > C:
                F.append({"phase": "ConstructionCheck", "affordable": False, "deficit": c - C})
                F.append({"phase": "Release", "pair": [w, 0]})
                line["holds_released"] = [[w, 0]]
                refuse("ConstructionCheck", [w, c], [0, c - C])
            hold["replaces"] = [w, 0]
        F.append(hold)
        line["holds_reached"].append([w, c])
        line.update(requested=[w, c], deficits=[0, 0])
        if due and due[1] == "hold":
            F.append({"phase": "HostStop", "after": "hold", "cause": due[2], "outstanding": [w, c]})
            F.append({"phase": "Release", "pair": [w, c]})
            if sized:
                primitive["route"] = "natural-" + event
            line.update(phase="HostStop", holds_released=[[w, c]], terminal={"stop": host("hold", [w, c], "after_full_hold")})
            raise Stop(line["terminal"]["stop"], {"cause": due[2]})
        if "position" in q:
            F.append({"phase": "PositionCheck", **q["position"]})
        stage, value = q["stage"]()
        F.append({"phase": "Stage", **stage})
        self.commits += 1
        self.W, self.C = W - w, C - c
        self.debits, self.latest = [self.debits[0] + w, self.debits[1] + c], [w, c]
        F.append({"phase": "Commit", "debit": [w, c], "paid_event": paid, "publication": stage})
        if primitive:
            route, kind = {"add": ("natural-add", "constructed-sum"), "sub": ("natural-sub", "constructed-difference"),
                           "compare": ("natural-compare", "order-case")}[event] if q["natural"] else ("wrong-kind", "admitted-none")
            primitive.update(route=route, result_source={"kind": kind, "reference": value.ref})
            if event == "compare" and q["natural"]:
                del primitive["position_check"]
        line.update(phase="Commit", settled=[self.W, self.C], attempted_debit=[w, c], debit_attempted=True, event_debit=[w, c], latest_debit=[w, c],
                    committed_prefix_after=self.commits, committed_pair=self.debits, holds_consumed=[[w, c]], terminal={"commit": paid})
        if self.doc["selection"] == [d, o, visit]:
            self.sample = ([w, c], [self.W, self.C])
        if due and due[1] == "commit":
            line["terminal"]["stop"] = host("commit", [0, 0], "after_commit")
            raise Stop(line["terminal"]["stop"], {"cause": due[2]})
        return value, {"paid": paid}

    def form(self, kind, body):
        self.formed += 1
        v, live = V(["formed", self.formed], kind, body), self.alive()
        equal = [x for x in self.known if self.key(x) == self.key(v)]
        first = lambda xs: next((x.ref for x in xs), None)
        self.twins.append({"alive": first(x for x in equal if id(x) in live), "dead": first(x for x in equal if id(x) not in live),
                           "catalogue": first(x for x in self.roots if self.key(x) == self.key(v)),
                           "what": "zero" if kind == "natural" and body == 0 else "empty" if v.empty() else
                           "none" if kind == "case" and body[:3] == ("option", 2, 0) and body[3].empty() else kind})
        self.known.append(v)
        return v

    # ---- sites. A result is (value, {"paid"}) or, for a bare none, (none, {"origin", "payment"})
    def children(self, d, o, act, kids, frame, stack, reads):
        got, done, site = [], [], self.site(d, o)
        for i, kid in enumerate(kids, 1):
            f = {**site, "activation": act, "position": i, "child": kid, "completed": list(done), **frame}
            if reads:
                f["contribution_reads"] = self.reads(got)
            stack.append(f)
            v, w = self.eval(d, kid, act)
            stack.pop()
            self.held.append(v)
            got.append((v, w))
            e = {"position": i, "reference": v.ref}
            e.update({"origin": w["origin"]} if "origin" in w else {"paid_event": w["paid"]})
            if "event" in frame:
                e["site"] = self.site(d, kid)
            done.append(e)
        return got, done

    def reads(self, got):
        return [{"access": "argument-contribution", "phase": "OperandObtained", "position": i, "reference": v.ref, "contribution": v.h}
                for i, (v, _) in enumerate(got, 1)]

    def eval(self, d, o, act, last=False):
        """last: is the value of this site the value of the whole body?"""
        s, env, mark = self.defs[d]["sites"][o], self.env[act], len(self.held)
        out = getattr(self, "do_" + s[0])(d, o, act, s, env, *([last] if s[0] in ("let", "case_of", "call") else []))
        del self.held[mark:]
        return out

    def do_local(self, d, o, act, s, env):
        value, source, *subject = env[s[1]]
        if subject and subject[0].ref[0] == "formed" and id(subject[0]) not in self.alive():
            self.dead_subjects.add(len(self.lines))
        return self.event("local", d, o, act, {"binder": s[1], "reference": value.ref, **source},
                          lambda: dict(w=1, c=0, pair=False, quote={}, stage=lambda: ({"reference": value.ref}, value)))

    def do_literal(self, d, o, act, s, env):
        value = self.pool(s[1])
        return self.event("literal", d, o, act, {"literal": s[1], "reference": value.ref},
                          lambda: dict(w=1, c=0, pair=False, quote={}, stage=lambda: ({"reference": value.ref}, value)))

    def do_let(self, d, o, act, s, env, last):
        value, w = self.eval(d, s[1], act)
        source = {"activation": act, "bound_at_prefix": self.commits, "let_site": self.site(d, o),
                  **({"initializer_origin": w["origin"]} if "origin" in w else {"initializer_paid_event": w["paid"]})}
        binder = d + "." + o
        self.structure("let-extension", d, o, act, binder=binder, reference=value.ref, **{k: x for k, x in source.items() if k != "activation"})
        env[binder] = (value, source)
        self.held.append(value)
        return self.eval(d, s[2], act, last)

    def do_case_of(self, d, o, act, s, env, last):
        _, subject, name, arms, other = s
        self.visits[d, o] += 1
        visit, count = self.visits[d, o], self.choices[name]
        four = {"visit": visit, "choice": [name, count], "subject_site": self.site(d, subject), "subject_prefix_before": self.commits}
        self.structure("analysis-enter", d, o, act, **four)
        try:
            v, w = self.eval(d, subject, act)
        except Stop as stop:
            self.structure("analysis-subject-cut", d, o, act, stop=stop.args[0], **four)
            raise
        origin = w.get("origin") or w["paid"]
        looks = [{"access": "subject-header", "phase": "AnalysisSelection", "reference": v.ref}]
        body = result = None
        if v.kind == "case" and v.body[:2] == (name, count):
            place = next((i for i, a in enumerate(arms) if a[0] == v.body[2]), None)
            if place is None:
                body = other
                selection = {"kind": "else", "body": self.site(d, other)}
            else:
                body, inner = arms[place][1], v.body[3]
                binding = {"binder": "%s.%s.b%d" % (d, o, place), "reference": inner.ref, "activation": act, "analysis_site": self.site(d, o),
                           "analysis_visit": visit, "branch_position": place, "bound_at_prefix": self.commits, "subject_reference": v.ref,
                           "subject_origin": origin}
                env[binding["binder"]] = (inner, binding, v)
                self.held.append(inner)
                looks.append({"access": "payload-reference", "phase": "AnalysisSelection", "reference": v.ref, "obtained_reference": inner.ref})
                selection = {"kind": "branch", "position": place, "binding": binding, "body": self.site(d, body)}
        else:
            selection = {"kind": "Q-CaseNone", "reference": self.none.ref}
            result = self.none, {"origin": {**self.site(d, o), "visit": visit, "activation": act, "origin": "Q-CaseNone"},
                                 "payment": w.get("payment") or w["paid"]}
        self.structure("analysis-select", d, o, act, accesses=looks, selection=selection, subject_header=v.header(), subject_origin=origin,
                       subject_reference=v.ref, **four)
        return result or self.eval(d, body, act, last)

    def do_tuple(self, d, o, act, s, env):
        got, done = self.children(d, o, act, s[1], {"event": "tuple"}, self.cons, True)

        def stage():
            v = self.form("tuple", [x for x, _ in got])
            return {"header": v.header(), "slots": [x.ref for x, _ in got], "reference": v.ref}, v
        j = len(got)
        return self.event("tuple", d, o, act, {"operands": done}, lambda: dict(
            w=sum(v.h for v, _ in got) + j + 1, c=j + 1, pair=True, quote={"arity": j, "contribution_reads": self.reads(got)}, stage=stage))

    def do_case(self, d, o, act, s, env):
        got, done = self.children(d, o, act, [s[3]], {"event": "case"}, self.cons, True)
        tag = {"choice": s[1], "count": self.choices[s[1]], "alternative": s[2]}

        def stage():
            v = self.form("case", (s[1], tag["count"], s[2], got[0][0]))
            return {"header": v.header(), "slots": [got[0][0].ref], "reference": v.ref}, v
        return self.event("case", d, o, act, {"operands": done, **tag}, lambda: dict(
            w=got[0][0].h + 2, c=2, pair=True, quote={"arity": 1, "contribution_reads": self.reads(got)}, stage=stage))

    def headers(self, got, arity=False):
        return [{"access": "operand-header", "phase": "Quote", "position": i, "reference": v.ref, "contribution": v.h, "kind": v.kind,
                 **({"width": v.h} if v.kind == "natural" else {}), **({"arity": len(v.body)} if arity and v.kind == "tuple" else {})}
                for i, (v, _) in enumerate(got, 1)]

    def do_prim(self, d, o, act, s, env):
        op = s[1]
        got, done = self.children(d, o, act, s[2], {"event": op}, self.prims, False)
        (x, _), (y, _) = got
        a, b = x.h, y.h
        m, p = max(a, b), bits(2 * (a + b + 2))
        quote = {"operand_headers": self.headers(got)}

        def digits(order, last, **more):
            return [{"position": k, "index": i, "digit": v.body >> i & 1, "reference": v.ref, **more}
                    for i in order if i >= last for k, v in ((1, x), (2, y)) if i < v.h]

        def price():
            if x.kind != "natural" or y.kind != "natural":
                quote[{"compare": "b8_price"}.get(op, "wrong_kind_%s_price" % op)] = {
                    "route": "wrong-kind", "contributions": [a, b], "alpha": a + b, "R": 0, "T": 0, "gamma": 1}
                return dict(w=a + b + 1, c=0, pair=False, quote=quote, natural=False,
                            stage=lambda: ({"construction": 0, "reference": self.none.ref}, self.none))
            if op == "compare":
                gamma = 1 + (2 * m if a == b else 0)
                quote["b8_price"] = {"route": "natural-compare", "a": a, "b": b, "m": m, "p": p, "alpha": a + b, "R": 3, "T": 4 * p, "gamma": gamma}
                return dict(w=a + b + 3 + 4 * p + gamma, c=2, pair=True, quote=quote, natural=True, stage=order)
            n = x.body + y.body if op == "add" else max(0, x.body - y.body)
            R = m + 1 if op == "add" else a
            w, c = a + b + R + 4 * p + 2 * (m + 1), bits(n)
            quote["natural_%s_price" % op] = {"left_width": a, "right_width": b, "m": m, "p": p, "T": 4 * p, "R": R, "work": w}

            def stage():
                v = self.form("natural", n)
                return {"natural": n, "width": c, "binary_digits": format(n, "b"), "reference": v.ref,
                        "accesses": [{"access": "natural-payload", "phase": "Stage", "position": k, "reference": z.ref} for k, z in ((1, x), (2, y))]}, v

            def evidence(visit, C):
                if op == "add":
                    S, plain = ([a + 1] if a == b >= 2 else [m, m + 1]), True
                else:
                    S, plain = ([1, 1] if a < b else [1, max(1, a - 1)] if a == b else [1, a] if a == b + 1 else [a - 1, a]), a >= b + 2
                write = lambda T: {"kind": "set", "members": sorted(set(T))} if plain else {"kind": "interval", "lower": T[0], "upper": T[-1]}
                D = [max(0, z - C) for z in S]
                return {"classification": "sufficient" if D[-1] == 0 else "short" if D[0] > 0 else "undetermined", "minimum": D[0],
                        "exact_width": S[0] if S[0] == S[-1] else None, "exact_deficit": D[0] if D[0] == D[-1] else None,
                        "possible_widths": write(S), "deficit_image": write(D),
                        "symbolic_deficit": {**self.site(d, o), "visit": visit, "C": C, "operands": [x.ref, y.ref], "profile": self.profile,
                                             "price_row": op, "expression": "max(0,bits(left+right)-C)" if op == "add" else
                                             "max(0,bits(max(left-right,0))-C)"}}
            return dict(w=w, c=c, pair=False, quote=quote, natural=True, size=digits(range(m), 0), stage=stage, evidence=evidence)

        def order():
            if a != b:
                witness = {"method": "width", "widths": [a, b], "digit_reads": []}
            else:
                differ = (x.body ^ y.body).bit_length() - 1
                witness = {"method": "digits", "first_difference": differ if differ >= 0 else None,
                           "digit_reads": digits(range(m - 1, -1, -1), max(differ, 0), sweep="compare")}
            v = self.form("case", ("order", 3, (x.body > y.body) + (x.body >= y.body), self.empty))
            return {"header": v.header(), "slots": [self.empty.ref], "reference": v.ref, "construction": 2, "order_witness": witness,
                    "payload_source": {"kind": "admitted-empty-tuple", "reference": self.empty.ref}}, v
        return self.event(op, d, o, act, {"operands": done}, price)

    def do_length(self, d, o, act, s, env):
        got, done = self.children(d, o, act, [s[1]], {"event": "length"}, self.prims, False)
        t = got[0][0]

        def price():
            quote = {"operand_headers": self.headers(got, True)}
            if t.kind != "tuple":
                return dict(w=t.h + 1, c=0, pair=False, quote=quote, stage=lambda: (self.outside("wrong-kind"), self.none))
            j = len(t.body)

            def stage():
                v = self.form("natural", j)
                return {"route": "tuple", "result_source": {"kind": "arity", "reference": v.ref}, "arity": j, "width": bits(j), "reference": v.ref,
                        "accesses": []}, v
            return dict(w=1 + bits(j), c=bits(j), pair=True, quote=quote, stage=stage)
        return self.event("length", d, o, act, {"operands": done}, price)

    def outside(self, route):
        return {"route": route, "result_source": {"kind": "admitted-none", "reference": self.none.ref}, "reference": self.none.ref, "accesses": []}

    def do_get(self, d, o, act, s, env):
        got, done = self.children(d, o, act, s[1:3], {"event": "get"}, self.prims, False)
        (t, _), (i, _) = got

        def price():
            q = dict(w=t.h + i.h + 1, c=0, pair=False, quote={"operand_headers": self.headers(got)})
            if t.kind != "tuple" or i.kind != "natural":
                return dict(q, stage=lambda: (self.outside("wrong-kind"), self.none))
            j, n = len(t.body), i.body
            looks = [{"access": "index-value", "phase": "PositionCheck", "position": 2, "reference": i.ref, "value": n}] if bits(n) <= bits(j) and j else []
            q["position"] = {"arity": j, "tuple": t.ref, "index": i.ref, "in_range": n < j, "accesses": looks}
            if n >= j:
                return dict(q, stage=lambda: (self.outside("out-of-range"), self.none))
            v = t.body[n]
            return dict(q, stage=lambda: ({"route": "in-range", "result_source": {"kind": "field-slot", "reference": v.ref}, "reference": v.ref, "accesses": [
                {"access": "field-slot", "phase": "Stage", "position": 1, "index": n, "reference": t.ref, "obtained_reference": v.ref}]}, v))
        return self.event("get", d, o, act, {"operands": done}, price)

    def do_call(self, d, o, act, s, env, last):
        target, kids = s[1], s[2]
        callee, mark = self.defs[target], len(self.held)
        got, _ = self.children(d, o, act, kids, {"target": target}, self.args, False)
        ready = [{"position": i, "reference": v.ref, "paid_event": w.get("payment") or w["paid"], **({"origin": w["origin"]} if "origin" in w else {})}
                 for i, (v, w) in enumerate(got, 1)]
        formals = ["%s.%s" % (target, p) for p in callee["parameters"]]
        ordinal, visit = self.commits + 1, self.visits[d, o] + 1

        def stage():
            self.acts += 1
            return {"activation": self.acts, "definition": target, "bindings": [
                {"binder": f, "bound_by_commit": ordinal, "reference": v.ref} for f, (v, _) in zip(formals, got)]}, None
        select = dict(visit=visit, target=target, ready_arguments=ready)
        try:
            self.event("call", d, o, act, {"target": target, "child_sites": list(kids), "formals": formals},
                       lambda: dict(w=1, c=0, pair=False, quote={"prepayment": ready}, stage=stage))
        except Stop as stop:
            if "rules" in callee and stop.args[0]["phase"] == "WorkCheck":
                self.structure("rule-selection", d, o, act, phase="WorkCheck", selection="unreached", **select)
            raise
        paid = {"paid": {**self.site(d, o), "visit": visit, "activation": act, "commit_ordinal": ordinal}}
        new = self.acts
        self.creator[new], self.base[new] = ordinal, mark
        if last and target == d:                               # a jump: the old activation's values go first
            del self.held[self.base[act]:mark]
            self.creator[new], self.base[new] = self.creator[act], self.base[act]
            self.jumped.add(self.creator[act])

        def back(result):
            v, self.calls[ordinal] = result
            return v, paid
        if "rules" not in callee:
            self.env[new] = {f: (v, {"bound_by_commit": ordinal}) for f, (v, _) in zip(formals, got)}
            return back(self.eval(target, callee["root"], new, True))
        select.update(phase="RuleSelection", callee_activation=new, call_commit_ordinal=ordinal, rejected=[])
        for r, rule in enumerate(callee["rules"]):
            looks, rows, bad = [], [], None
            for i, (pattern, arg) in enumerate(zip(rule["patterns"], ready), 1):
                bad = self.match(pattern, got[i - 1][0], 0, looks, rows, lambda depth, name, v: {
                    "binder": "%s.r%d.%s" % (target, r, name), "reference": v.ref, "rule": r, "parameter_position": i, "payload_depth": depth,
                    "activation": new, "bound_at_prefix": ordinal, "argument_reference": arg["reference"], "argument_paid_event": arg["paid_event"],
                    **({"argument_origin": arg["origin"]} if "origin" in arg else {})}, i)
                if bad:
                    break
            if not bad:
                body = rule["body"]
                self.structure("rule-selection", d, o, act, selection="matched", selected={
                    "rule": r, "body": self.site(target, body), "accesses": looks, "substitution": [x for x, _ in rows]}, **select)
                self.env[new] = {x["binder"]: (v, x) for x, v in rows}
                return back(self.eval(target, body, new, True))
            select["rejected"].append({"rule": r, "failing_position": i, "accesses": looks, "discarded_bindings": [x for x, _ in rows], "failure": bad})
        self.structure("rule-selection", d, o, act, selection="unmatched", failure={
            "definition": target, "argument_references": [v.ref for v, _ in got], "held": []}, **select)
        raise Fail(target, [v for v, _ in got])

    def match(self, pattern, v, depth, looks, rows, row, i):
        if pattern[0] == "var":
            rows.append((row(depth, pattern[1], v), v))
            return None
        look = {"phase": "RuleSelection", "parameter_position": i, "payload_depth": depth, "reference": v.ref}
        looks.append(dict(look, access="pattern-header", header=v.header()))
        if v.kind != "case":
            return {"payload_depth": depth, "reason": "non-case"}
        _, name, j, kids = pattern
        if v.body[:3] != (name, self.choices[name], j):
            return {"payload_depth": depth, "reason": "different-tag", "expected": [name, self.choices[name], j], "observed": list(v.body[:3])}
        inner = v.body[3]
        looks.append(dict(look, access="pattern-payload-reference", obtained_reference=inner.ref))
        if kids:
            return self.match(kids[0], inner, depth + 1, looks, rows, row, i)
        looks.append(dict(look, access="empty-payload-header", payload_depth=depth + 1, reference=inner.ref, header=inner.header()))
        return None if inner.empty() else {"payload_depth": depth + 1, "reason": "non-empty-payload"}

    # ---- the whole run
    def text(self, v):
        if v.kind == "natural":
            return str(v.body)
        return "⟨%s⟩" % ",".join(map(self.text, v.body)) if v.kind == "tuple" else "%s.%d(%s)" % (v.body[0], v.body[2], self.text(v.body[3]))

    def looks(self, v, more):
        base = {"phase": "Projection", "observer": self.observer, "reference": v.ref, **more}
        if v.kind == "natural":
            return [dict(base, access="natural-payload")]
        out = [dict(base, access="construction-header")]
        for i, x in enumerate(v.body if v.kind == "tuple" else [v.body[3]], 1):
            out += [dict(base, access="construction-slot", position=i, obtained_reference=x.ref)] + self.looks(x, more)
        return out

    def run(self):
        entry = self.doc["program"]["entry"]
        d, binder = self.defs[entry], entry + "." + self.defs[entry]["parameters"][0]
        self.env = {1: {binder: (self.input, {"bound_by_commit": 1})}}
        show, looks, projection = (lambda v: v.body if v.kind == "natural" else self.text(v)), [], {}

        def stage():
            self.acts = 1
            return {"activation": 1, "definition": entry, "bindings": [{"binder": binder, "bound_by_commit": 1, "reference": self.input.ref}]}, None
        try:
            self.event("entry", entry, "entry", None, {"binder": binder, "handle": self.doc["offered"][0], "reference": self.input.ref},
                       lambda: dict(w=1, c=0, pair=False, quote={}, stage=stage))
            self.held.append(self.input)
            v, _ = self.eval(entry, d["root"], 1, True)
            projection["result"], looks = show(v), self.looks(v, {})
        except Stop as stop:
            projection["stop"] = stop.args[1]
        except Fail as fail:
            projection["failure"] = {"held": [], "payload": {"definition": fail.args[0], "arguments": [show(v) for v in fail.args[1]]}}
            for k, v in enumerate(fail.args[1], 1):
                looks += self.looks(v, {"failure_argument": k})
        projection.update(public_actions=[], later_readable_state={})
        if self.observer == "linked-exact":
            projection["selected_debit"], projection["available"] = self.sample or ([0, 0], [self.W, self.C])
        self.lines.append({**self.head, "kind": "public-projection", "projection": projection, "private_projection_accesses": looks})
        return self.lines


def differ(found, said, path=()):
    """the members in which a found line and what the page says differ"""
    if isinstance(found, dict) and isinstance(said, dict):
        for k in sorted(found.keys() | said.keys()):
            if k not in said:
                yield path + (k,), found[k], "no such member"
            elif k not in found:
                yield path + (k,), "no such member", said[k]
            else:
                yield from differ(found[k], said[k], path + (k,))
    elif isinstance(found, list) and isinstance(said, list) and len(found) == len(said):
        for i, (f, s) in enumerate(zip(found, said)):
            yield from differ(f, s, path + (i,))
    elif type(found) is not type(said) or found != said:
        yield path, found, said


def count(x):
    if isinstance(x, dict):
        return 1 + len(x) + sum(map(count, x.values()))        # one for "no other member", one for each value
    return sum(map(count, x)) + 1 if isinstance(x, list) else 0


LOCUS = {"export": "export", "selection": "selection", "handle": "admission_map offered", "declaration": "declaration_position", "input": "handle reference",
         "literal": "definition occurrence reference site", "builtin": "reference", "constructor": "definition occurrence", "occurrence": "definition occurrence",
         "definition": "definition", "rule-head": "definition rule parameter_position payload_depth"}


def report_members(line):
    r = line["report"]
    fixed = {"category", "cause", "detail", "phase", "subject", "locus"}
    extras = {"choice", "alternative", "catalogue_reference", "count", "path", "position", "expected", "observed", "variable", "operation", "profile"}
    kind = r["locus"]["kind"]
    if set(line) != {"batch", "start", "observer", "kind", "report"} or not fixed <= set(r) or set(r) - fixed - extras or r["detail"] != r["cause"] \
            or r["phase"] != "pre-entry" or set(r["locus"]) - {"kind"} - set(LOCUS[kind].split()):
        yield ("report",), r, "the members of E3-d"


def contradictions(lines, doc, observer):
    """(line from one, path, found, said)"""
    if lines[0].get("kind") == "pre-entry":
        yield from ((1, *x) for x in report_members(lines[0]))
        return
    said = Run(doc, observer).run()
    for i in range(max(len(lines), len(said))):
        if i >= len(lines) or i >= len(said):
            yield i + 1, (), "%d lines" % len(lines), "%d lines" % len(said)
            return
        yield from ((i + 1, *x) for x in differ(lines[i], said[i]))


def bytes_wrong(text):
    """the byte convention: members in the order of their UTF-8 bytes, no other space, one LF at the end of each line"""
    return faults.printed(faults.parse(text)) != text


def work(job):
    name, observer, text, doc = job
    lines = faults.parse(text)
    wrong = [(0, ("bytes",), "another order or form", "the convention of E3-d")] if bytes_wrong(text) else []
    return name, observer, wrong + list(contradictions(lines, doc, observer)), sum(map(count, lines)), len(lines)


def example(page):
    """the start and the printed lines of E3-h against the reckoner"""
    text = Path(page).read_text(encoding="utf-8").split("## E3-h", 1)[1]
    doc, *printed = [json.loads(b.split("~~~")[0]) for b in text.split("~~~json\n")[1:]]
    said, bad = Run(doc, "ordinary").run(), 0
    if len(said) != 10:
        bad += 1
        print("example: the page says ten lines, the reckoner %d" % len(said))
    for number, line in zip((5, 8, 9), printed):
        for path, f, s in differ(line, said[number - 1]):
            bad += 1
            print("example, line %d: /%s: printed %.200r, by the rules %.200r" % (number, "/".join(map(str, path)), f, s))
    print("example of the page: %d printed lines, %d contradictions" % (len(printed), bad))
    return bad


def planted_job(k):
    """fault k in the three smallest records that it changes: (tried, those where nothing is contradicted, one contradiction)"""
    f, small, missed, shown = faults.FAULTS[k], faults.notice(k), [], None
    small = {n: s for n, s in sorted(small.items(), key=lambda x: (x[1], x[0]))[:3]}
    for r in faults.DATA:
        if r.refusal or r.name not in small or r.has.lines[0]["kind"] == "pre-entry":
            continue
        after = f.broken(r.text, r.doc, r)
        if after is None:                                      # this observer's record shows nothing
            continue
        found = ((0, ("bytes",), "another form", "E3-d") if bytes_wrong(after) else None) or next(contradictions(faults.parse(after), r.doc, r.observer), None)
        if not found:
            missed.append(r.name + "/" + r.observer)
        shown = shown or found and (r.name, *found[:2])
    return k, shown, missed


def main(argv):
    planted = argv[-1:] == ["planted"]
    argv = argv[:-1] if planted else argv
    if len(argv) not in (1, 2):
        raise SystemExit(__doc__)
    folder = Path(argv[0])
    records, _ = faults.load(folder)
    jobs = [(r.name, r.observer, r.text, r.doc) for r in records]
    if planted:
        faults.prepare(folder, "")
    with multiprocessing.get_context("fork").Pool(4) as pool:
        if planted:
            bad = seen = 0
            for k, shown, missed in pool.imap(planted_job, [k for k, f in enumerate(faults.FAULTS) if not f.refusal], 4):
                f = faults.FAULTS[k]
                seen += bool(shown)
                if shown and seen % 100 == 1:
                    print("for example  %s: %s, line %d: /%s" % (f.name, shown[0], shown[1], "/".join(map(str, shown[2]))))
                if missed:
                    bad += 1
                    print("NOT CONTRADICTED  %s: %s" % (f.name, " ".join(missed)))
            print("%d planted faults of a run are contradicted here, %d are not" % (seen, bad))
            return int(bool(bad) or not seen)
        total = checks = lines = 0
        for name, observer, found, n, k in pool.imap(work, jobs, 4):
            checks, lines, total = checks + n, lines + k, total + len(found)
            for line, path, f, s in found[:5]:
                print("CONTRADICTION  %s, %s, line %d: /%s: found %.160r, the page says %.160r" % (name, observer, line, "/".join(map(str, path)), f, s))
    print("%d records, %d lines, %d members and values checked, %d contradictions" % (len(jobs), lines, checks, total))
    if len(argv) == 2:
        total += example(argv[1])
    return int(bool(total) or not jobs)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
