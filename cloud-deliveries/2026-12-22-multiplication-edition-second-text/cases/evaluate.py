"""Whole records of a start, line by line, for the profile a4-pair of EDITION.md.

run(start, observer) -> (exit code, list of lines). The members and their forms are those of MEMBERS.md.
E3=True writes the forms of edition 3 for the profiles a3a-pair and a3b-pair. It exists for one purpose: to compare the parts that E4 takes
over from E3, byte for byte, with the project's reference evaluator (check_against_reference.py). It is no part of E4.
"""
import json
import sys

import rows
from rows import bits

ZERO = ["canonical", "natural-zero"]
BUILT_IN = {"option": 2, "order": 3, "truth": 2}
sys.setrecursionlimit(20000)
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)


def compact(v):
    return json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


class End(Exception):
    """The run ends here: ("stop", {...}) or ("failure", {...})."""


class DocumentError(Exception):
    """Exit 2, no line."""


class Got:
    """An obtained value: its reference, the payment that supplied it, and the structural origin of a none that an analysis returned."""
    def __init__(self, ref, paid, origin=None):
        self.ref, self.paid, self.origin = ref, paid, origin


class Run:
    def __init__(self, start, observer, E3=False):
        self.start, self.observer, self.E3 = start, observer, E3
        self.key = {"batch": start["batch"], "observer": observer, "start": start["start"]}
        self.profile = start["context"]["descriptors"]["profile"]
        self.lines, self.content, self.sample = [], {}, None
        self.pool()
        self.formed = 0
        self.definitions = start["program"]["definitions"]

    # -- constants ----------------------------------------------------------------------------------------------------------------------
    def pool(self):
        pool = self.start["pool"]
        self.names, self.canonical = {}, False
        for label, e in pool.items():
            v = e if isinstance(e, int) else int(e[2][::-1], 2) if e[0] == "natural" else None
            if v is not None:
                ref = ZERO if v == 0 else label
                self.canonical |= v == 0
                self.names[label] = ref
                self.put(ref, ("natural", v))

        def name(label):
            if label not in self.names:
                e = pool[label]
                body = ("tuple", [name(k) for k in e[1]]) if e[0] == "tuple" else ("case", e[1], e[2], e[3], name(e[4]))
                self.names[label] = label
                self.put(label, body)
            return self.names[label]
        for label in list(self.start["admissions"].values()) + self.start["builtin_pool"]:
            name(label)
        for d in self.start["program"]["definitions"].values():
            for s in d["sites"].values():
                if s[0] == "literal":
                    name(s[1])
        self.name = name
        empty = next((json.loads(k) for k, v in self.content.items() if v == ("tuple", [])), None)
        if empty is None:
            empty = ["builtin", "empty-tuple"]
            self.put(empty, ("tuple", []))
        self.empty = empty
        none = next((json.loads(k) for k, v in self.content.items() if v[0] == "case" and v[1] == "option" and v[3] == 0 and self.of(v[4]) == ("tuple", [])), None)
        if none is None:
            none = ["builtin", "none"]
            self.put(none, ("case", "option", 2, 0, empty))
        self.none = none

    def put(self, ref, body):
        self.content[compact(ref)] = body

    def of(self, ref):
        return self.content[compact(ref)]

    def form(self, body):
        """The name of a value that the reached event forms, and what E3 calls `interned`. E4: value k, always."""
        if self.E3:
            same = next((json.loads(k) for k, v in self.content.items() if v == body), None)
            if same is not None:
                return same, {"interned": True}
        self.formed += 1
        ref = ["formed", self.formed]
        self.put(ref, body)
        return ref, {"interned": False} if self.E3 else {}

    # -- small forms ---------------------------------------------------------------------------------------------------------------------
    @staticmethod
    def place(d, o):
        return {"definition": d, "occurrence": o, "site": d + "." + o}

    def h(self, ref):
        v = self.of(ref)
        return bits(v[1]) if v[0] == "natural" else 1

    def header(self, ref):
        v = self.of(ref)
        return ({"kind": "natural"} if v[0] == "natural" else {"arity": len(v[1]), "kind": "tuple"} if v[0] == "tuple" else
                {"alternative": v[3], "choice": v[1], "count": v[2], "kind": "case"})

    def origin(self, d, o, visit):
        return dict(self.place(d, o), activation=self.act, origin="Q-CaseNone", visit=visit)

    @staticmethod
    def item(position, got, site=None, both=False):
        """One obtained operand. A bare none shows its origin; at the quote of a call also the payment that supplied it."""
        e = {"position": position, "reference": got.ref}
        if got.origin:
            e["origin"] = got.origin
        if both or not got.origin:
            e["paid_event"] = got.paid
        if site:
            e["site"] = site
        return e

    def available(self):
        return [self.W, self.C]

    def structure(self, d, o, transition, **members):
        self.lines.append(dict(self.key, kind="private-structure", start_context=self.context, transition=transition, activation=self.act,
                               available=self.available(), committed_prefix=self.count, **self.place(d, o), **members))

    # -- one priced event -----------------------------------------------------------------------------------------------------------------
    def event(self, d, o, name, source, plan=None, w=None, c=0, paired=False, extra={}, stage=None, primitive=None, sized=None):
        """Quote, checks, holds, Stage, Commit of E4-b. `plan` is called after the before-quote boundary and gives the other arguments."""
        visit = self.visits[d, o] = self.visits.get((d, o), 0) + 1
        place = self.place(d, o)
        due = None
        if isinstance(self.schedule, dict) and self.schedule["selection"] == [d, o, visit]:
            due = self.schedule["after"]
        before, prefix = self.available(), self.count
        line = dict(self.key, kind="private-event", event=name, visit=visit, **place, activation=None if name == "entry" else self.act,
                    balances_before=before, initial=self.initial, start_context=self.context, source=source, held_account=[], request_prefix=[], trail_prefix=[],
                    outstanding=[0, 0], pending_arguments=self.frames("arguments"), committed_prefix_before=prefix)
        for kind in ("primitives", "construction"):
            pending = self.frames(kind)
            if pending or (due == "before-quote" and kind == "primitives"):
                line["pending_" + kind] = pending
        stop_place = dict(place, visit=visit)

        def close(phase, fragments, requested, deficits, held, terminal, debit=None):
            released = [f["pair"] for f in fragments if f["phase"] == "Release"]
            if debit:
                self.W, self.C, self.count, self.last = self.W - debit[0], self.C - debit[1], self.count + 1, debit
                self.total = [self.total[0] + debit[0], self.total[1] + debit[1]]
            line.update(phase=phase, fragments=fragments, requested=requested, deficits=deficits, holds_reached=held, holds_released=released,
                        holds_consumed=[debit] if debit else [], attempted_debit=debit, debit_attempted=bool(debit), event_debit=debit or [0, 0], latest_debit=self.last,
                        settled=self.available(), committed_pair=self.total, committed_prefix_after=self.count, terminal=terminal)
            self.lines.append(line)

        def host(after, outstanding, stage_name=None):
            stop = dict(stop_place, after=after, cause=self.schedule["cause"], committed_pair=self.total, committed_prefix=self.count, outstanding_at_stop=outstanding, phase="HostStop")
            return dict(stop, scheduled_stage=stage_name) if stage_name else stop
        if due == "before-quote":
            line["pending_loops"] = []
            close("HostStop", [], None, None, [], {"stop": host("before-quote", [0, 0])})
            raise End("stop", {"cause": self.schedule["cause"]})
        if plan:
            p = plan()
            w, c, paired, extra = p["w"], p.get("c", 0), p.get("paired", False), p.get("extra", {})
            stage, primitive, sized = p["stage"], p.get("primitive"), p.get("sized")
        unreached = {"position_check": "unreached", "result_source": "unreached", "route": "unreached"}
        fragments = [dict(extra, phase="Quote", requested=[w, None if sized else c])]
        held = []

        def refuse(phase, axis, requested, deficits):
            if primitive:
                line["primitive"] = unreached
            close(phase, fragments, requested, deficits, held, {"stop": dict(stop_place, axis=axis, limiting_scope="serial-root", phase=phase)})
            raise End("stop", {"axis": axis})
        W, C = before
        if paired:
            fragments.append({"construction_affordable": c <= C, "phase": "PairCheck", "work_affordable": w <= W})
            if w > W or c > C:
                refuse("PairCheck", "work" if w > W else "construction", [w, c], [max(0, w - W), max(0, c - C)])
        elif sized and (w is None or w > W):
            fragments.append(sized["refusal"](place, visit, C))
            known = rows.sole(fragments[-1]["width_evidence"]["deficit_image"])
            refuse("WorkCheck", "work", [w, rows.sole(sized["S"])], [None if w is None else w - W, known])
        else:
            fragments.append({"affordable": w <= W, "phase": "WorkCheck"})
            if w > W:
                refuse("WorkCheck", "work", [w, c], [w - W, 0])
        full = {"phase": "FullHold"}
        check = plan and p.get("check")
        if sized:
            fragments.append({"pair": [w, 0], "phase": "WorkHold", "unreserved": [W - w, C]})
            held.append([w, 0])
            c, passed = sized["pass"]()
            if passed:
                fragments.append(passed)
            if c > C:
                fragments += [{"affordable": False, "deficit": c - C, "phase": "ConstructionCheck"}, {"pair": [w, 0], "phase": "Release"}]
                refuse("ConstructionCheck", "construction", [w, c], [0, c - C])
            full["replaces"] = [w, 0]
        pair = [w, c]
        fragments.append(dict(full, pair=pair, unreserved=[W - w, C - c]))
        held.append(pair)
        if due == "hold":
            fragments += [{"after": "hold", "cause": self.schedule["cause"], "outstanding": pair, "phase": "HostStop"}, {"pair": pair, "phase": "Release"}]
            if primitive:
                line["primitive"] = primitive(None)
            close("HostStop", fragments, pair, [0, 0], held, {"stop": host("hold", pair, "after_full_hold")})
            raise End("stop", {"cause": self.schedule["cause"]})
        if check:
            fragments.append(check)
        paid = dict(place, activation=self.next if name == "entry" else self.act, commit_ordinal=prefix + 1, visit=visit)
        staged, ref = stage()
        fragments.append(dict(staged, phase="Stage"))
        fragments.append({"debit": pair, "paid_event": paid, "phase": "Commit", "publication": staged})
        if primitive:
            line["primitive"] = primitive(ref)
        terminal = {"commit": paid}
        if [d, o, visit] == self.selection:
            self.sample = [pair, [W - w, C - c]]
        self.total_after = [self.total[0] + w, self.total[1] + c]
        if due == "commit":
            old, self.total, self.count = (self.total, self.count), self.total_after, self.count + 1
            terminal["stop"] = host("commit", [0, 0], "after_commit")
            self.total, self.count = old
        close("Commit", fragments, pair, [0, 0], held, terminal, pair)
        if due == "commit":
            raise End("stop", {"cause": self.schedule["cause"]})
        return Got(ref, paid)

    def frames(self, kind):
        return [dict(f["fixed"], completed=list(f["completed"]), child=f["child"], position=f["position"], **({"contribution_reads": list(f["reads"])} if kind == "construction" else {}))
                for f in self.pending if f["kind"] == kind]

    # -- operands ------------------------------------------------------------------------------------------------------------------------
    def children(self, kind, d, o, env, sites, **fixed):
        """The children in written order, with the open frame that every event below shows."""
        frame = {"kind": kind, "fixed": dict(self.place(d, o), activation=self.act, **fixed), "completed": [], "reads": [], "child": None, "position": 0}
        self.pending.append(frame)
        got = []
        for i, k in enumerate(sites, 1):
            frame.update(child=k, position=i)
            v = self.evaluate(d, env, k)
            got.append(v)
            frame["completed"].append(self.item(i, v, None if kind == "arguments" else self.place(d, k)))
            frame["reads"].append({"access": "argument-contribution", "contribution": self.h(v.ref), "phase": "OperandObtained", "position": i, "reference": v.ref})
        self.pending.pop()
        return got, frame["reads"]

    def operands(self, got, d, sites):
        return [self.item(i, v, self.place(d, k)) for i, (v, k) in enumerate(zip(got, sites), 1)]

    def operand_headers(self, got, arity=False):
        out = []
        for i, v in enumerate(got, 1):
            e = {"access": "operand-header", "contribution": self.h(v.ref), "kind": self.of(v.ref)[0], "phase": "Quote", "position": i, "reference": v.ref}
            if e["kind"] == "natural":
                e["width"] = e["contribution"]
            if arity and e["kind"] == "tuple":
                e["arity"] = len(self.of(v.ref)[1])
            out.append(e)
        return out

    # -- expressions ---------------------------------------------------------------------------------------------------------------------
    def evaluate(self, d, env, n):
        site = self.definitions[d]["sites"][n]
        form = site[0]
        if form == "literal":
            ref = self.name(site[1])
            return self.event(d, n, "literal", {"literal": site[1], "reference": ref}, w=1, stage=lambda: ({"reference": ref}, ref))
        if form == "local":
            source = env[site[1]]
            ref = source["reference"]
            return self.event(d, n, "local", dict(source, binder=site[1]), w=1, stage=lambda: ({"reference": ref}, ref))
        if form == "let":
            v = self.evaluate(d, env, site[1])
            binder = d + "." + n
            supplier = {"initializer_origin": v.origin} if v.origin else {"initializer_paid_event": v.paid}
            held = dict(supplier, bound_at_prefix=self.count, let_site=self.place(d, n), reference=v.ref)
            self.structure(d, n, "let-extension", binder=binder, **held)
            return self.evaluate(d, {**env, binder: dict(held, activation=self.act)}, site[2])
        if form == "call":
            return self.call(d, env, n, site)
        if form in ("tuple", "case"):
            kids = site[1] if form == "tuple" else [site[3]]
            got, reads = self.children("construction", d, n, env, kids, event=form)
            j = len(kids)
            source = {"operands": self.operands(got, d, kids)}
            refs = [v.ref for v in got]
            if form == "case":
                count = self.choices[site[1]]
                source.update(alternative=site[2], choice=site[1], count=count)
                header, body = {"alternative": site[2], "choice": site[1], "count": count, "kind": "case"}, ("case", site[1], count, site[2], refs[0])
            else:
                header, body = {"arity": j, "kind": "tuple"}, ("tuple", refs)

            def stage():
                ref, more = self.form(body)
                return dict(more, header=header, reference=ref, slots=refs), ref
            return self.event(d, n, form, source, w=sum(r["contribution"] for r in reads) + j + 1, c=j + 1, paired=True, extra={"arity": j, "contribution_reads": reads}, stage=stage)
        if form == "case_of":
            return self.analysis(d, env, n, site)
        if form == "prim":
            got, _ = self.children("primitives", d, n, env, site[2], event=site[1])
            return self.event(d, n, site[1], {"operands": self.operands(got, d, site[2])}, plan=lambda: self.primitive(site[1], got))
        kids = site[1:]
        got, _ = self.children("primitives", d, n, env, kids, event=form)
        return self.event(d, n, form, {"operands": self.operands(got, d, kids)}, plan=lambda: self.select(form, got))

    # -- length and get ------------------------------------------------------------------------------------------------------------------
    def select(self, form, got):
        heads = self.operand_headers(got, form == "length")
        extra = {"operand_headers": heads}
        t = self.of(got[0].ref)
        if t[0] != "tuple" or (form == "get" and heads[1]["kind"] != "natural"):
            return dict(w=sum(x["contribution"] for x in heads) + 1, extra=extra, stage=lambda: self.chosen("wrong-kind", self.none, "admitted-none", []))
        j = len(t[1])
        if form == "length":
            def stage():
                ref, more = self.form(("natural", j))
                return dict(more, accesses=[], arity=j, reference=ref, result_source={"kind": "arity", "reference": ref}, route="tuple", width=bits(j)), ref
            return dict(w=1 + bits(j), c=bits(j), paired=True, extra=extra, stage=stage)
        i = self.of(got[1].ref)[1]
        inside = i < j
        reads = [{"access": "index-value", "phase": "PositionCheck", "position": 2, "reference": got[1].ref, "value": i}] if j and bits(i) <= bits(j) else []
        check = {"accesses": reads, "arity": j, "in_range": inside, "index": got[1].ref, "phase": "PositionCheck", "tuple": got[0].ref}

        def stage():
            if not inside:
                return self.chosen("out-of-range", self.none, "admitted-none", [])
            ref = t[1][i]
            return self.chosen("in-range", ref, "field-slot", [{"access": "field-slot", "index": i, "obtained_reference": ref, "phase": "Stage", "position": 1, "reference": got[0].ref}])
        return dict(w=2 + bits(i), extra=extra, stage=stage, sized=None, check=check)

    def chosen(self, route, ref, kind, accesses):
        return {"accesses": accesses, "reference": ref, "result_source": {"kind": kind, "reference": ref}, "route": route}, ref

    # -- the binary operations -----------------------------------------------------------------------------------------------------------
    def digit_ranges(self, op, x, y, got, phase):
        return [{"first": f, "last": l, "position": k, "reference": got[k - 1].ref, "sweep": s} for k, f, l, s in rows.ranges(op, x, y, phase)]

    def primitive(self, op, got):
        heads = self.operand_headers(got)
        seven = op in rows.SEVEN
        price = "e4_price" if seven else "b8_price" if op == "compare" else None

        unreached = {"position_check": "unreached", "result_source": "unreached", "route": "unreached"}

        def show(route, kind, check=True, held=False):
            """The member `primitive` of a Commit, and (ref None) of a stop under the full hold. Only add and sub name their row there."""
            def of(ref):
                if ref is None:
                    return dict(unreached, route=route) if held else unreached
                out = {"result_source": {"kind": kind, "reference": ref}, "route": route}
                return dict(out, position_check="unreached") if check else out
            return of
        if any(x["kind"] != "natural" for x in heads):
            hs = [x["contribution"] for x in heads]
            route = op + ".wrong-kind" if seven else "wrong-kind"
            quoted = {"R": 0, "T": 0, "alpha": sum(hs), "contributions": hs, "gamma": 1, "route": route}
            return dict(w=sum(hs) + 1, extra={price or "wrong_kind_%s_price" % op: quoted, "operand_headers": heads}, stage=lambda: ({"construction": 0, "reference": self.none}, self.none),
                        primitive=show(route, "admitted-none"))
        x, y = (self.of(v.ref)[1] for v in got)
        a, b = bits(x), bits(y)
        if not seven:
            return self.old_primitive(op, got, heads, x, y, a, b, show)
        q = rows.quote(op, a, b, y == 0, self.W)
        names = ("R", "T", "a", "alpha", "b", "gamma", "p", "route", "K", "L")
        shown = {k: q[k] for k in names if k in q}
        if op == "divmod":
            shown["divisor_classification"] = {"classification": "zero" if y == 0 else "positive", "method": "zero-mark" if b == 1 else "validated-width", "reference": got[1].ref}
        extra = {"e4_price": shown, "operand_headers": heads}
        if q["headers"]:
            extra["header_size"] = {"basis": "headers", "construction": 1, "size_pass": "unreached"}
        kind = "formed-tuple" if op == "divmod" else "constructed-product" if op == "mul" else "constructed-shift" if op in ("shl", "shr") else "constructed-bits"
        plan = dict(w=q["w"], extra=extra, primitive=show(q["route"], kind), stage=lambda: self.stage_seven(op, x, y, got))
        if q["c"]:
            return dict(plan, c=q["c"], paired=True)
        return dict(plan, sized=self.sizing(op, q["route"], q["S"], got, x, y, q))

    def stage_seven(self, op, x, y, got):
        if op != "divmod":
            v = rows.result(op, x, y)
            ref, _ = self.form(("natural", v))
            return self.number(v, ref, digit_ranges=self.digit_ranges(op, x, y, got, "Stage")), ref
        out = {"header": {"arity": 2, "kind": "tuple"}, "construction": rows.width(op, x, y)}
        if y == 0:
            self.put(ZERO, ("natural", 0))
            slots = [ZERO, got[0].ref]
            out["slot_origins"] = [{"reference": ZERO, "source": "descriptor-canonical-zero"}, {"reference": got[0].ref, "source": "obtained-dividend"}]
        else:
            q, r = divmod(x, y)
            slots = [self.form(("natural", v))[0] for v in (q, r)]
            out.update(digit_ranges=self.digit_ranges(op, x, y, got, "Stage"), widths={"quotient": bits(q), "remainder": bits(r)},
                       natural_stages=[dict(self.number(v, ref), role=role) for v, ref, role in ((q, slots[0], "quotient"), (r, slots[1], "remainder"))])
        ref, _ = self.form(("tuple", slots))
        return dict(out, reference=ref, slots=slots), ref

    @staticmethod
    def number(v, ref, **more):
        return dict(more, binary_digits=bin(v)[2:], natural=v, reference=ref, width=bits(v))

    def sizing(self, op, row, S, got, x, y, q):
        """The parts of a row with a size pass: S, the refused WorkCheck and the pass."""
        def refusal(place, visit, C):
            D = rows.image(S, C)
            lo, hi = rows.least(D), rows.most(D)
            bound = dict(place, operands=[v.ref for v in got], price_row=row, profile=self.profile, visit=visit)
            evidence = {"classification": "sufficient" if hi == 0 else "undetermined" if lo == 0 else "short", "deficit_image": D, "exact_deficit": rows.sole(D),
                        "exact_width": rows.sole(S), "minimum": lo, "possible_widths": S,
                        "symbolic_deficit": dict(bound, C=C, expression="max(0,%s-C)" % rows.EXPRESSION[op])}
            out = {"affordable": False, "phase": "WorkCheck", "size_pass": "unreached", "width_evidence": evidence}
            if q.get("certificate"):
                out["work_certificate"] = dict(q["certificate"], symbolic_deficit=dict(bound, W=q["certificate"]["available"], expression="a+b+R+T+gamma-W"))
            return out

        def size():
            c = rows.width(op, x, y)
            if q.get("headers"):
                return c, None
            out = {"construction": c, "digit_ranges": self.digit_ranges(op, x, y, got, "SizePass"), "phase": "SizePass"}
            if op == "divmod":
                out["widths"] = {"quotient": bits(x // y), "remainder": bits(x % y)}
            return c, out
        return {"S": S, "refusal": refusal, "pass": size}

    def old_primitive(self, op, got, heads, x, y, a, b, show):
        """add, sub and compare. Their rows are E3's; E4 changes the digit lists, the name of the result and what follows from it."""
        q = rows.old_quote(op, a, b)

        def singles(phase):
            if op == "compare":
                spans = [r for r in rows.ranges(op, x, y, phase)]
                return [{"digit": v >> i & 1, "index": i, "position": k, "reference": got[k - 1].ref, "sweep": "compare"}
                        for i in (range(spans[0][1], spans[0][2] - 1, -1) if spans else ()) for k, v in ((1, x), (2, y))]
            return [{"digit": v >> i & 1, "index": i, "position": k, "reference": got[k - 1].ref} for i in range(max(a, b)) for k, v, n in ((1, x, a), (2, y, b)) if i < n]
        if op == "compare":
            j = 0 if x < y else 1 if x == y else 2

            def stage():
                ref, more = self.form(("case", "order", 3, j, self.empty))
                listed = {"digit_reads": singles("Stage")} if self.E3 else {"digit_ranges": self.digit_ranges(op, x, y, got, "Stage")}
                witness = dict(listed, method="width", widths=[a, b]) if a != b else dict(listed, method="digits", first_difference=bits(x ^ y) - 1 if x != y else None)
                return dict(more, construction=2, header={"alternative": j, "choice": "order", "count": 3, "kind": "case"}, order_witness=witness,
                            payload_source={"kind": "admitted-empty-tuple", "reference": self.empty}, reference=ref, slots=[self.empty]), ref
            shown = {k: q[k] for k in ("R", "T", "a", "alpha", "b", "gamma", "m", "p")}
            return dict(w=q["w"], c=2, paired=True, extra={"b8_price": dict(shown, route="natural-compare"), "operand_headers": heads}, stage=stage,
                        primitive=show("natural-compare", "order-case", check=False))

        def stage():
            v = rows.result(op, x, y)
            ref, more = self.form(("natural", v))
            if self.E3:
                more["accesses"] = [{"access": "natural-payload", "phase": "Stage", "position": k, "reference": got[k - 1].ref} for k in (1, 2)]
            else:
                more["digit_ranges"] = self.digit_ranges(op, x, y, got, "Stage")
            return self.number(v, ref, **more), ref
        sized = self.sizing(op, op, q["S"], got, x, y, {})
        if self.E3:
            sized["pass"] = lambda: (rows.width(op, x, y), {"construction": rows.width(op, x, y), "digit_reads": singles("SizePass"), "phase": "SizePass"})
        shown = {"R": q["R"], "T": q["T"], "left_width": a, "m": q["m"], "p": q["p"], "right_width": b, "work": q["w"]}
        return dict(w=q["w"], extra={"natural_%s_price" % op: shown, "operand_headers": heads}, stage=stage, sized=sized,
                    primitive=show("natural-" + op, "constructed-sum" if op == "add" else "constructed-difference", held=True))

    # -- calls, rules, analyses ----------------------------------------------------------------------------------------------------------
    def call(self, d, env, n, site):
        got, _ = self.children("arguments", d, n, env, site[2], target=site[1])
        f = self.definitions[site[1]]
        ruled = "rules" in f
        formals = [site[1] + "." + p for p in f["parameters"]]
        source = {"child_sites": site[2], "formals": formals, "target": site[1]}
        ready = [self.item(i, v, both=True) for i, v in enumerate(got, 1)]
        callee, commit = self.next, self.count + 1
        bindings = [{"binder": p, "bound_by_commit": commit, "reference": v.ref} for p, v in zip(formals, got)]
        visit = self.visits.get((d, n), 0) + 1
        try:
            paid = self.event(d, n, "call", source, w=1, extra={"prepayment": ready}, stage=lambda: ({"activation": callee, "bindings": bindings, "definition": site[1]}, None)).paid
        except End:
            if ruled and self.lines[-1]["phase"] == "WorkCheck":
                self.structure(d, n, "rule-selection", phase="WorkCheck", ready_arguments=ready, selection="unreached", target=site[1], visit=visit)
            raise
        caller, self.act, self.next = self.act, callee, callee + 1
        if ruled:
            env2, body = self.match(d, n, visit, site[1], f, got, ready, callee, commit, caller)
        else:
            env2, body = {b["binder"]: {"bound_by_commit": commit, "reference": b["reference"]} for b in bindings}, f["root"]
        v = self.evaluate(site[1], env2, body)
        self.act = caller
        return Got(v.ref, paid)

    def match(self, d, n, visit, target, f, got, ready, callee, commit, caller):
        rejected = []

        def line(**members):
            self.act = caller
            self.structure(d, n, "rule-selection", phase="RuleSelection", ready_arguments=ready, target=target, visit=visit, call_commit_ordinal=commit, callee_activation=callee, rejected=rejected, **members)
            self.act = callee
        for r, rule in enumerate(f["rules"]):
            accesses, bound, failure = [], [], None
            for i, (pattern, v) in enumerate(zip(rule["patterns"], got), 1):
                depth, ref = 0, v.ref
                while True:
                    if pattern[0] == "var":
                        b = {"activation": callee, "argument_paid_event": v.paid, "argument_reference": v.ref, "binder": "%s.r%d.%s" % (target, r, pattern[1]), "bound_at_prefix": self.count,
                             "parameter_position": i, "payload_depth": depth, "reference": ref, "rule": r}
                        if v.origin:
                            b["argument_origin"] = v.origin
                        bound.append(b)
                        break
                    head = self.header(ref)
                    accesses.append({"access": "pattern-header", "header": head, "parameter_position": i, "payload_depth": depth, "phase": "RuleSelection", "reference": ref})
                    want = [pattern[1], self.choices[pattern[1]], pattern[2]]
                    if head["kind"] != "case":
                        failure = {"payload_depth": depth, "reason": "non-case"}
                        break
                    seen = [head["choice"], head["count"], head["alternative"]]
                    if seen != want:
                        failure = {"expected": want, "observed": seen, "payload_depth": depth, "reason": "different-tag"}
                        break
                    below = self.of(ref)[4]
                    accesses.append({"access": "pattern-payload-reference", "obtained_reference": below, "parameter_position": i, "payload_depth": depth, "phase": "RuleSelection", "reference": ref})
                    ref, depth = below, depth + 1
                    if not pattern[3]:
                        head = self.header(ref)
                        accesses.append({"access": "empty-payload-header", "header": head, "parameter_position": i, "payload_depth": depth, "phase": "RuleSelection", "reference": ref})
                        if head != {"arity": 0, "kind": "tuple"}:
                            failure = {"payload_depth": depth, "reason": "non-empty-payload"}
                        break
                    pattern = pattern[3][0]
                if failure:
                    rejected.append({"accesses": accesses, "discarded_bindings": bound, "failing_position": i, "failure": failure, "rule": r})
                    break
            if not failure:
                line(selected={"accesses": accesses, "body": self.place(target, rule["body"]), "rule": r, "substitution": bound}, selection="matched")
                return {b["binder"]: {k: v for k, v in b.items() if k != "binder"} for b in bound}, rule["body"]
        line(failure={"argument_references": [v.ref for v in got], "definition": target, "held": []}, selection="unmatched")
        raise End("failure", {"definition": target, "references": [v.ref for v in got]})

    def analysis(self, d, env, n, site):
        subject, choice, branches, other = site[1:5]
        visit = self.visits[d, n] = self.visits.get((d, n), 0) + 1
        common = {"choice": [choice, self.choices[choice]], "subject_prefix_before": self.count, "subject_site": self.place(d, subject), "visit": visit}
        self.structure(d, n, "analysis-enter", **common)
        activation = self.act
        try:
            v = self.evaluate(d, env, subject)
        except End as end:
            if end.args[0] == "stop":
                self.act = activation
                self.structure(d, n, "analysis-subject-cut", stop=self.lines_stop(), **common)
            raise
        head, body = self.header(v.ref), self.of(v.ref)
        origin = v.origin or v.paid
        accesses = [{"access": "subject-header", "phase": "AnalysisSelection", "reference": v.ref}]
        got, then, env2 = None, None, env
        if head["kind"] != "case" or head["choice"] != choice:
            selection = {"kind": "Q-CaseNone", "reference": self.none}
            got = Got(self.none, v.paid, self.origin(d, n, visit))
        else:
            k = next((k for k, (j, _) in enumerate(branches) if j == head["alternative"]), None)
            if k is None:
                then, selection = other, {"body": self.place(d, other), "kind": "else"}
            else:
                then, binder = branches[k][1], "%s.%s.b%d" % (d, n, k)
                accesses.append({"access": "payload-reference", "obtained_reference": body[4], "phase": "AnalysisSelection", "reference": v.ref})
                binding = {"activation": self.act, "analysis_site": self.place(d, n), "analysis_visit": visit, "binder": binder, "bound_at_prefix": self.count, "branch_position": k,
                           "reference": body[4], "subject_origin": origin, "subject_reference": v.ref}
                selection = {"binding": binding, "body": self.place(d, then), "kind": "branch", "position": k}
                env2 = {**env, binder: {x: y for x, y in binding.items() if x != "binder"}}
        self.structure(d, n, "analysis-select", accesses=accesses, selection=selection, subject_header=head, subject_origin=origin, subject_reference=v.ref, **common)
        return got or self.evaluate(d, env2, then)

    def lines_stop(self):
        return next(x["terminal"]["stop"] for x in reversed(self.lines) if x["kind"] == "private-event")

    # -- the projection ------------------------------------------------------------------------------------------------------------------
    def expand(self, ref, accesses, more, top):
        v = self.of(ref)

        def read(access, **members):
            accesses.append(dict(members, access=access, observer=self.observer, phase="Projection", reference=ref, **more))
        if v[0] == "natural":
            read("natural-payload")
            return v[1] if top else str(v[1])
        read("construction-header")
        slots, out = v[1] if v[0] == "tuple" else [v[4]], []
        for i, k in enumerate(slots, 1):
            read("construction-slot", obtained_reference=k, position=i)
            out.append(self.expand(k, accesses, more, False))
        return "\u27e8%s\u27e9" % ",".join(out) if v[0] == "tuple" else "%s.%d(%s)" % (v[1], v[3], out[0])

    def project(self, kind, body):
        accesses, out = [], {"later_readable_state": {}, "public_actions": []}
        if kind == "result":
            out["result"] = self.expand(body, accesses, {}, True)
        elif kind == "stop":
            out["stop"] = body
        else:
            arguments = [self.expand(r, accesses, {"failure_argument": i}, True) for i, r in enumerate(body["references"], 1)]
            out["failure"] = {"held": [], "payload": {"arguments": arguments, "definition": body["definition"]}}
        if self.observer == "linked-exact":
            out["selected_debit"], out["available"] = self.sample or [[0, 0], self.available()]
        self.lines.append(dict(self.key, kind="public-projection", private_projection_accesses=accesses, projection=out))

    # -- the whole run -------------------------------------------------------------------------------------------------------------------
    def grounds(self):
        """The grounds before entry that this program knows: grants, handle, and the three faults of a selection."""
        s, out = self.start, []
        missing = [k for k in ("W", "C") if k not in s["grant"]]
        if missing:
            out.append(("configuration", "missing-required-grant", {"kind": "export", "export": s["context"]["export"]}))
        if any(o not in s["admissions"] for o in s["offered"]):
            out.append(("admission", "unadmitted-handle", {"kind": "handle", "admission_map": s["context"]["admission_map"], "offered": s["offered"]}))
        if self.observer == "linked-exact":
            d, o, v = s["selection"]
            at = {"kind": "selection", "selection": s["selection"]}
            if v == 0:
                out.append(("configuration", "visit-zero", at))
            f = self.definitions.get(d)
            if f is None or (o != "entry" and o not in f["sites"]):
                out.append(("configuration", "unknown-occurrence", at))
            elif (o == "entry" and d != s["program"]["entry"]) or (o != "entry" and f["sites"][o][0] in ("let", "case_of")):
                out.append(("admission", "structural-selection", at))
        return out

    def screen(self):
        """No live primitive takes an analysis as an operand, also behind lets."""
        seen, work = set(), [self.start["program"]["entry"]]
        while work:
            d = work.pop()
            if d in seen:
                continue
            seen.add(d)
            f = self.definitions[d]
            bodies = [f["root"]] if "root" in f else []
            for r in f.get("rules", []):
                bodies.append(r["body"])
                if all(p[0] == "var" for p in r["patterns"]):
                    break
            while bodies:
                s = f["sites"][bodies.pop()]
                kids = {"let": s[1:], "call": s[2] if s[0] == "call" else [], "tuple": s[1] if s[0] == "tuple" else [], "case": s[3:], "prim": s[2] if s[0] == "prim" else [],
                        "length": s[1:], "get": s[1:]}.get(s[0], [])
                if s[0] == "case_of":
                    kids = [s[1]] + [b for _, b in s[3]] + ([s[4]] if s[4] is not None else [])
                if s[0] == "call":
                    work.append(s[1])
                if s[0] in ("prim", "length", "get"):
                    for k in kids:
                        while f["sites"][k][0] == "let":
                            k = f["sites"][k][2]
                        if f["sites"][k][0] == "case_of":
                            raise DocumentError("analysis as a live primitive operand at %s.%s" % (d, k))
                bodies += kids

    def run(self):
        s, c = self.start, self.start["context"]
        self.choices = dict(BUILT_IN, **{n: k for n, k in s["declarations"]})
        grounds = self.grounds()
        if len(grounds) > 1:
            raise DocumentError("%d independent grounds" % len(grounds))
        if grounds:
            category, cause, locus = grounds[0]
            report = {"category": category, "cause": cause, "detail": cause, "locus": locus, "phase": "pre-entry", "subject": {"kind": "program", "program": c["program"]}}
            return [dict(self.key, kind="pre-entry", report=report)]
        self.screen()
        self.W, self.C = s["grant"]["W"], s["grant"]["C"]
        self.initial, self.total, self.last, self.count = [self.W, self.C], [0, 0], [0, 0], 0
        self.act, self.next, self.visits, self.pending = 1, 1, {}, []
        self.schedule, self.selection = c["schedule"], s["selection"]
        handle = s["offered"][0]
        ref = self.name(s["admissions"][handle])
        entry = s["program"]["entry"]
        self.context = dict(c, admitted_input=ref, choices=self.choices, entry=entry, grant=s["grant"], offered=s["offered"], selection=s["selection"])
        if self.canonical:
            self.context["canonical_zero"] = ZERO
        if self.profile != "a3a-pair":
            cover = {d: "all-variable-head" if any(all(p[0] == "var" for p in r["patterns"]) for r in f["rules"]) else "coverage-unestablished" for d, f in self.definitions.items() if "rules" in f}
            self.context["meaning_manifest"] = {"head_coverage": cover, "possible_effects": ["unmatched-call"] if "coverage-unestablished" in cover.values() else []}
        f = self.definitions[entry]
        binder = entry + "." + f["parameters"][0]
        bindings = [{"binder": binder, "bound_by_commit": 1, "reference": ref}]
        try:
            self.event(entry, "entry", "entry", {"binder": binder, "handle": handle, "reference": ref}, w=1, stage=lambda: ({"activation": 1, "bindings": bindings, "definition": entry}, None))
            self.next = 2
            v = self.evaluate(entry, {binder: {"bound_by_commit": 1, "reference": ref}}, f["root"])
            self.project("result", v.ref)
        except End as end:
            self.project(*end.args)
        return self.lines


def run(start, observer, E3=False):
    """The exit code and the lines as text, each without its line feed."""
    try:
        return 0, [compact(line) for line in Run(start, observer, E3).run()]
    except DocumentError as why:
        return 2, [str(why)]


if __name__ == "__main__":
    code, out = run(json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2] if len(sys.argv) > 2 else "linked-exact")
    if code:
        sys.exit("%s" % out[0])
    sys.stdout.buffer.write("".join(line + "\n" for line in out).encode())
