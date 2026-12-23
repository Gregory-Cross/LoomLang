"""python3 -B desk.py DOCUMENT OBSERVER        prints the record (or the refusal)
Complete canonical records of edition 3. Front end and account: from the page (front.py, account.py).
Shapes marked G are guesses, S were learned (see SHAPES in FINDINGS.md). Names: the k-th formed value is ["formed",k]."""
import sys, os, json, hashlib
from front import *
from account import Node, End, store, possible, h, text, shown

sys.setrecursionlimit(1000000)
ZERO = [0, 0]
GUESSED = set()    # shapes used that neither the page nor an allowed source fixed


def site(d, o):
    return {"definition": d, "occurrence": o, "site": d + "." + o}


def header(v):
    if v.kind == "natural":
        return {"kind": "natural"}
    if v.kind == "tuple":
        return {"kind": "tuple", "arity": len(v.kids)}
    return {"kind": "case", "choice": v.choice, "count": v.count, "alternative": v.j}


class Ref:
    """v value, ev its origin object, paid : is it a Commit, sup the Commit object that supplies a call argument"""
    __slots__ = ("v", "ev", "paid", "sup")

    def __init__(s, v, ev, paid=True, sup=None):
        s.v, s.ev, s.paid, s.sup = v, ev, paid, sup or ev

    def origin(s):
        return {"paid_event": s.ev} if s.paid else {"origin": s.ev}

    def full(s):
        return {"paid_event": s.ev} if s.paid else {"paid_event": s.sup, "origin": s.ev}


class Env:
    __slots__ = ("d", "act", "b", "args", "form")

    def __init__(s, d, act, b, args, form):
        s.d, s.act, s.b, s.args, s.form = d, act, b, args, form

    def but(s, **k):
        e = Env(s.d, s.act, s.b, s.args, s.form)
        for a, v in k.items():
            setattr(e, a, v)
        return e


class Desk:
    def __init__(s, x, observer):
        s.x, s.observer = x, observer
        d = x.d
        g = d["grant"]
        s.grant = [g["W"], g["C"]]
        s.av = list(s.grant)
        s.done = [0, 0]
        s.last = [0, 0]
        s.commits = s.formed = s.acts = 0
        s.visits = {}
        s.node, s.empty, s.none, zero = store(x)
        s.input = s.node(d["admissions"][d["offered"][0]])
        s.sel = tuple(d["selection"]) if observer == "linked-exact" else None
        s.sample = None
        s.prims = []
        s.lines = []
        ctx = dict(d["context"], offered=d["offered"], selection=d["selection"], entry=x.prog["entry"], grant=g,
                   choices={**BUILTIN, **dict(x.decl)}, admitted_input=s.input.name)
        if zero:
            ctx["canonical_zero"] = ["canonical", "natural-zero"]
        if x.profile == "a3b-pair":
            cov = {n: "all-variable-head" if any(all(p[0] == "var" for p in r["patterns"]) for r in df["rules"]) else "coverage-unestablished"
                   for n, df in x.defs.items() if "rules" in df}
            ctx["meaning_manifest"] = {"head_coverage": cov, "possible_effects": ["unmatched-call"] if "coverage-unestablished" in cov.values() else []}
        s.lab = {"batch": d["batch"], "start": d["start"], "observer": observer}
        s.ctx = ctx

    # --- lines
    def out(s, o):
        s.lines.append(canon(o))

    def structure(s, transition, env, o, **k):
        s.out(dict(s.lab, kind="private-structure", start_context=s.ctx, transition=transition, available=s.av,
                   committed_prefix=s.commits, activation=env.act, **site(env.d, o), **k))

    def visit(s, dn, o):
        s.visits[dn, o] = s.visits.get((dn, o), 0) + 1
        return s.visits[dn, o]

    def scheduled(s, dn, o, v, after):
        k = s.x.hook
        return k[2] if k and k[0] == (dn, o, v) and k[1] == after else None

    # --- one paid site
    def event(s, env, dn, o, name, source, price, quote, checks, stage, sizing=None, primitive=None):
        """price (w,c); c None with sizing. checks: 'work' or 'pair'. stage() -> (extra fragments, publication, value, primitive member)"""
        act = env.act if env else None
        v = s.visit(dn, o)
        before = list(s.av)
        prefix = s.commits
        pend = {"pending_arguments": env.args if env else []}
        if env and env.form:
            pend["pending_construction"] = env.form
        base = dict(s.lab, kind="private-event", start_context=s.ctx, activation=act, **site(dn, o), visit=v, event=name,
                    source=source, initial=s.grant, balances_before=before, committed_prefix_before=prefix,
                    held_account=[], request_prefix=[], trail_prefix=[], **pend)

        def stopped(after, out, pre, pair, stage_name=None):
            z = dict(after=after, cause=s.scheduled(dn, o, v, after), phase="HostStop", **site(dn, o), visit=v,
                     committed_prefix=pre, committed_pair=pair, outstanding_at_stop=out)
            if stage_name:
                z["scheduled_stage"] = stage_name
            return z
        cause = s.scheduled(dn, o, v, "before-quote")
        if cause is not None:
            stop = stopped("before-quote", ZERO, prefix, list(s.done))
            s.out(dict(base, attempted_debit=None, committed_pair=s.done, committed_prefix_after=prefix, debit_attempted=False,
                       deficits=None, event_debit=ZERO, fragments=[], holds_consumed=[], holds_reached=[], holds_released=[],
                       latest_debit=s.last, outstanding=ZERO, pending_loops=[], pending_primitives=list(s.prims), phase="HostStop",
                       requested=None, settled=s.av, terminal={"stop": stop}))
            raise End("stop", stop)
        if s.prims:
            base["pending_primitives"] = list(s.prims)
        w, c = price
        frags = [dict(quote, phase="Quote", requested=[w, c])]

        def unpaid(phase, req, deficits, reached, released, stop, prim):
            r = dict(base, phase=phase, requested=req, deficits=deficits, attempted_debit=None, debit_attempted=False, event_debit=ZERO,
                     committed_pair=s.done, committed_prefix_after=prefix, latest_debit=s.last, settled=before, outstanding=ZERO,
                     fragments=frags, holds_consumed=[], holds_reached=reached, holds_released=released, terminal={"stop": stop})
            if prim is not None:
                r["primitive"] = prim
            s.out(r)

        UN = {"route": "unreached", "position_check": "unreached", "result_source": "unreached"} if primitive else None

        def refuse(axis, phase, req, deficits, reached=(), released=()):
            stop = dict(axis=axis, phase=phase, limiting_scope="serial-root", **site(dn, o), visit=v)
            unpaid(phase, req, deficits, list(reached), list(released), stop, UN)
            raise End("cut", stop)
        W, C = before
        work = None
        if sizing:
            S, shape, exact, digit_reads, symbolic = sizing
            if w > W:
                lack = [max(0, z - C) for z in S]
                lo, hi = min(lack), max(lack)
                one = S[0] if len(S) == 1 else None
                dc = lo if lo == hi else None

                def image(a):
                    if shape == "interval":
                        return {"kind": "interval", "lower": min(a), "upper": max(a)}
                    return {"kind": "set", "members": sorted(set(a))}
                frags.append(dict(phase="WorkCheck", affordable=False, size_pass="unreached", width_evidence=dict(
                    classification="sufficient" if hi == 0 else ("short" if lo > 0 else "undetermined"),
                    possible_widths=image(S), deficit_image=image(lack), exact_width=one, exact_deficit=dc, minimum=lo,
                    symbolic_deficit=dict(symbolic, C=C, **site(dn, o), visit=v, price_row=name, profile=s.x.profile))))
                refuse("work", "WorkCheck", [w, one], [w - W, dc])
            work = [w, 0]
            frags += [dict(phase="WorkCheck", affordable=True), dict(phase="WorkHold", pair=work, unreserved=[W - w, C]),
                      dict(phase="SizePass", construction=exact, digit_reads=digit_reads)]
            c = exact
            if c > C:
                frags += [dict(phase="ConstructionCheck", affordable=False, deficit=c - C), dict(phase="Release", pair=work)]
                refuse("construction", "ConstructionCheck", [w, c], [0, c - C], [work], [work])
        else:
            okw, okc = w <= W, c <= C
            phase = "PairCheck" if checks == "pair" else "WorkCheck"
            frags.append(dict(phase=phase, work_affordable=okw, construction_affordable=okc) if checks == "pair" else dict(phase=phase, affordable=okw))
            if not (okw and okc):
                refuse("construction" if okw else "work", phase, [w, c], [max(0, w - W), max(0, c - C)])
        q = [w, c]
        full = dict(phase="FullHold", pair=q, unreserved=[W - w, C - c])
        if work:
            full["replaces"] = work
        frags.append(full)
        reached = ([work] if work else []) + [q]
        cause = s.scheduled(dn, o, v, "hold")
        if cause is not None:
            stop = stopped("hold", q, prefix, list(s.done), "after_full_hold")
            frags += [dict(phase="HostStop", after="hold", cause=cause, outstanding=q), dict(phase="Release", pair=q)]
            unpaid("HostStop", q, ZERO, reached, [q], stop, dict(UN, route=primitive) if work else UN)
            raise End("stop", stop)
        s.commits += 1
        extra, pub, value, prim = stage()
        s.av = [W - w, C - c]
        s.done = [s.done[0] + w, s.done[1] + c]
        s.last = q
        paid = dict(activation=act if act is not None else 1, commit_ordinal=s.commits, **site(dn, o), visit=v)
        frags += extra + [dict(pub, phase="Stage"), dict(phase="Commit", debit=q, paid_event=paid, publication=pub)]
        term = {"commit": paid}
        stop = None
        if s.scheduled(dn, o, v, "commit") is not None:
            stop = term["stop"] = stopped("commit", ZERO, s.commits, s.done, "after_commit")
        r = dict(base, phase="Commit", requested=q, deficits=ZERO, attempted_debit=q, debit_attempted=True, event_debit=q,
                 committed_pair=s.done, committed_prefix_after=s.commits, latest_debit=q, settled=s.av, outstanding=ZERO,
                 fragments=frags, holds_consumed=[q], holds_reached=reached, holds_released=[], terminal=term)
        if prim is not None:
            r["primitive"] = prim
        s.out(r)
        if s.sel == (dn, o, v):
            s.sample = (q, s.av)
        if stop:
            raise End("stop", stop)
        return Ref(value, paid)

    def form(s, **k):
        s.formed += 1
        return Node(["formed", s.formed], **k)

    # --- operands
    def operand(s, env, i, o, r):
        return dict(position=i, reference=r.v.name, site=site(env.d, o), **r.origin())

    def children(s, env, o, name, kids, formation):
        got, reads = [], []
        for i, q in enumerate(kids, 1):
            f = dict(activation=env.act, child=q, completed=[s.operand(env, n, a, r) for n, (a, r) in enumerate(got, 1)],
                     event=name, position=i, **site(env.d, o))
            if formation:
                f["contribution_reads"] = list(reads)
                r = s.ev(env.but(form=env.form + [f]), q)
                reads.append(dict(access="argument-contribution", phase="OperandObtained", position=i, reference=r.v.name, contribution=h(r.v)))
            else:
                s.prims.append(f)
                r = s.ev(env, q)
                s.prims.pop()
            got.append((q, r))
        return [r for _, r in got], {"operands": [s.operand(env, n, a, r) for n, (a, r) in enumerate(got, 1)]}, reads

    def ev(s, env, o):
        dn = env.d
        node = s.x.defs[dn]["sites"][o]
        k = node[0]
        if k in ("local", "literal"):
            if k == "local":
                v, src = env.b[s.x.resolved[dn, o]]
            else:
                v = s.node(node[1])
                src = {"literal": node[1], "reference": v.name}
            return s.event(env, dn, o, k, src, (1, 0), {}, "work", lambda: ([], {"reference": v.name}, v, None))
        if k == "let":
            r = s.ev(env, node[1])
            who = dict(binder=dn + "." + o, bound_at_prefix=s.commits, let_site=site(dn, o), reference=r.v.name)
            who["initializer_paid_event" if r.paid else "initializer_origin"] = r.ev
            s.structure("let-extension", env, o, **who)
            return s.ev(env.but(b={**env.b, ("let", dn, o): (r.v, dict(who, activation=env.act))}), node[2])
        if k == "case_of":
            return s.analysis(env, o, node)
        if k == "call":
            return s.call(env, o, node)
        if k == "tuple" or k == "case":
            got, src, reads = s.children(env, o, k, children(node), True)
            vs = [r.v for r in got]
            if k == "tuple":
                price = (sum(map(h, vs)) + len(vs) + 1, len(vs) + 1)
                make = dict(kind="tuple", kids=tuple(vs))
            else:
                n = s.x.resolve(node[1])[1]
                price = (h(vs[0]) + 2, 2)
                make = dict(kind="case", kids=tuple(vs), choice=node[1], count=n, j=node[2])
                src.update(choice=node[1], count=n, alternative=node[2])

            def stage():
                v = s.form(**make)
                return [], {"header": header(v), "reference": v.name, "slots": [z.name for z in vs]}, v, None
            return s.event(env, dn, o, k, src, price, {"arity": len(vs), "contribution_reads": reads}, "pair", stage)
        name = node[1] if k == "prim" else k
        got, src, _ = s.children(env, o, name, children(node), False)
        vs = [r.v for r in got]
        hs = []
        for i, v in enumerate(vs, 1):
            q = dict(access="operand-header", phase="Quote", position=i, reference=v.name, contribution=h(v), kind=v.kind)
            if v.kind == "natural":
                q["width"] = h(v)
            hs.append(q)
        quote = {"operand_headers": hs}
        none = s.none
        if k in ("length", "get"):
            def publish(route, kind, v, accesses=(), extra=(), **more):
                return lambda: (list(extra), dict(route=route, reference=v.name, result_source={"kind": kind, "reference": v.name}, accesses=list(accesses), **more), v, None)
            t = vs[0]
            if k == "length":
                if t.kind != "tuple":
                    return s.event(env, dn, o, k, src, (h(t) + 1, 0), quote, "work", publish("wrong-kind", "admitted-none", none))
                j = len(t.kids)
                hs[0]["arity"] = j

                def stage():
                    v = s.form(kind="natural", nat=j)
                    return publish("tuple", "arity", v, arity=j, width=bits(j))()
                return s.event(env, dn, o, k, src, (1 + bits(j), bits(j)), quote, "pair", stage)
            i = vs[1]
            if t.kind != "tuple" or i.kind != "natural":
                return s.event(env, dn, o, k, src, (h(t) + h(i) + 1, 0), quote, "work", publish("wrong-kind", "admitted-none", none))
            j = len(t.kids)
            reads = []
            if j and bits(i.nat) <= bits(j):
                reads = [dict(phase="PositionCheck", access="index-value", position=2, reference=i.name, value=i.nat)]
            inside = i.nat < j
            chk = dict(phase="PositionCheck", arity=j, tuple=t.name, index=i.name, in_range=inside, accesses=reads)
            if not inside:
                return s.event(env, dn, o, k, src, (2 + bits(i.nat), 0), quote, "work", publish("out-of-range", "admitted-none", none, (), [chk]))
            f = t.kids[i.nat]
            read = dict(phase="Stage", access="field-slot", position=1, reference=t.name, index=i.nat, obtained_reference=f.name)
            return s.event(env, dn, o, k, src, (2 + bits(i.nat), 0), quote, "work", publish("in-range", "field-slot", f, [read], [chk]))
        a, b = vs
        if a.kind != "natural" or b.kind != "natural":
            x, y = h(a), h(b)
            field = {"add": "wrong_kind_add_price", "sub": "wrong_kind_sub_price", "compare": "b8_price"}[name]
            quote[field] = dict(route="wrong-kind", alpha=x + y, R=0, T=0, gamma=1, contributions=[x, y])
            return s.event(env, dn, o, name, src, (x + y + 1, 0), quote, "work",
                           lambda: ([], {"construction": 0, "reference": none.name}, none,
                                    dict(route="wrong-kind", position_check="unreached", result_source={"kind": "admitted-none", "reference": none.name})),
                           primitive="wrong-kind")
        A, B = bits(a.nat), bits(b.nat)
        m, p = max(A, B), bits(2 * (A + B + 2))

        def digit(i, idx, **more):
            v = vs[i - 1]
            return dict(position=i, index=idx, digit=v.nat >> idx & 1, reference=v.name, **more)
        if name == "compare":
            same = A == B
            gamma = 1 + 2 * m if same else 1
            quote["b8_price"] = dict(R=3, T=4 * p, a=A, b=B, alpha=A + B, gamma=gamma, m=m, p=p, route="natural-compare")
            j = 0 if a.nat < b.nat else (1 if a.nat == b.nat else 2)

            def stage():
                wit = {"digit_reads": [], "method": "width", "widths": [A, B]}
                if same:    # G: relation evidence of an equal-width scan
                    GUESSED.add("order_witness of equal widths")
                    x = a.nat ^ b.nat
                    low = x.bit_length() - 1 if x else 0
                    rs = [digit(i, n, sweep="compare") for n in range(m - 1, low - 1, -1) for i in (1, 2)]
                    wit = {"digit_reads": rs, "method": "digits", "first_difference": low if x else None}
                v = s.form(kind="case", kids=(s.empty,), choice="order", count=3, j=j)
                return [], {"construction": 2, "header": header(v), "order_witness": wit, "reference": v.name, "slots": [s.empty.name],
                            "payload_source": {"kind": "admitted-empty-tuple", "reference": s.empty.name}}, v, \
                    dict(route="natural-compare", result_source={"kind": "order-case", "reference": v.name})
            return s.event(env, dn, o, name, src, (A + B + 3 + 4 * p + gamma, 2), quote, "pair", stage, primitive="natural-compare")
        add = name == "add"
        z = a.nat + b.nat if add else max(a.nat - b.nat, 0)
        R = m + 1 if add else A
        w = A + B + R + 4 * p + 2 * (m + 1)
        quote["natural_%s_price" % name] = dict(R=R, T=4 * p, left_width=A, right_width=B, m=m, p=p, work=w)
        reads = [digit(i, n) for n in range(m) for i in (1, 2) if n < (A, B)[i - 1]]
        S = possible(name, A, B)
        shape = "interval" if not add and A in (B, B + 1) else "set"
        c = bits(z)

        def stage():
            v = s.form(kind="natural", nat=z)
            pub = dict(accesses=[dict(access="natural-payload", phase="Stage", position=i, reference=u.name) for i, u in enumerate(vs, 1)],
                       binary_digits=bin(z)[2:], natural=z, reference=v.name, width=c)
            return [], pub, v, dict(route="natural-" + name, position_check="unreached",
                                    result_source={"kind": "constructed-sum" if add else "constructed-difference", "reference": v.name})
        sym = dict(operands=[a.name, b.name], expression="max(0,bits(left+right)-C)" if add else "max(0,bits(max(left-right,0))-C)")
        return s.event(env, dn, o, name, src, (w, None), quote, "size", stage, (S, shape, c, reads, sym), primitive="natural-" + name)

    def analysis(s, env, o, node):
        dn = env.d
        v = s.visit(dn, o)
        four = dict(visit=v, choice=[node[2], s.x.resolve(node[2])[1]], subject_site=site(dn, node[1]), subject_prefix_before=s.commits)
        s.structure("analysis-enter", env, o, **four)
        try:
            r = s.ev(env, node[1])
        except End as z:
            if z.kind != "failure":
                s.structure("analysis-subject-cut", env, o, stop=z.info, **four)
            raise
        q = r.v
        acc = [dict(access="subject-header", phase="AnalysisSelection", reference=q.name)]
        com = dict(four, subject_header=header(q), subject_origin=r.ev, subject_reference=q.name)
        if q.kind == "case" and q.choice == node[2]:
            for i, (j, body) in enumerate(node[3]):
                if j == q.j:
                    GUESSED.add("binding and slot access of a selected branch")
                    pay = q.kids[0]
                    acc.append(dict(access="subject-payload-reference", phase="AnalysisSelection", reference=q.name, obtained_reference=pay.name))
                    bind = dict(activation=env.act, binder="%s.%s.b%d" % (dn, o, i), bound_at_prefix=s.commits, reference=pay.name,
                                branch=i, subject_reference=q.name, subject_origin=r.ev)
                    s.structure("analysis-select", env, o, accesses=acc, selection=dict(kind="branch", position=i, binding=bind, body=site(dn, body)), **com)
                    return s.ev(env.but(b={**env.b, ("branch", dn, o, i): (pay, bind)}), body)
            s.structure("analysis-select", env, o, accesses=acc, selection=dict(kind="else", body=site(dn, node[4])), **com)
            return s.ev(env, node[4])
        s.structure("analysis-select", env, o, accesses=acc, selection={"kind": "Q-CaseNone", "reference": s.none.name}, **com)
        return Ref(s.none, dict(origin="Q-CaseNone", activation=env.act, visit=v, **site(dn, o)), False, r.sup)

    def call(s, env, o, node):
        dn, f = env.d, node[1]
        got = []
        for i, q in enumerate(node[2], 1):
            fr = dict(activation=env.act, child=q, position=i, target=f, **site(dn, o),
                      completed=[dict(position=n, reference=r.v.name, **r.origin()) for n, r in enumerate(got, 1)])
            got.append(s.ev(env.but(args=env.args + [fr]), q))
        df = s.x.defs[f]
        names = [f + "." + p for p in df["parameters"]]
        ready = [dict(position=n, reference=r.v.name, **r.full()) for n, r in enumerate(got, 1)]
        ords = [r.sup["commit_ordinal"] for r in got]
        assert len(set(ords)) == len(ords)
        v0 = s.visits.get((dn, o), 0) + 1
        binds = []

        def stage():
            s.acts += 1
            binds[:] = [dict(binder=b, bound_by_commit=s.commits, reference=r.v.name) for b, r in zip(names, got)]
            return [], dict(activation=s.acts, bindings=list(binds), definition=f), None, None
        ruled = "rules" in df
        line = dict(target=f, visit=v0, ready_arguments=ready)
        try:
            me = s.event(env, dn, o, "call", {"child_sites": node[2], "formals": names, "target": f}, (1, 0), {"prepayment": ready}, "work", stage)
        except End as z:
            if ruled and z.kind == "cut":
                s.structure("rule-selection", env, o, phase="WorkCheck", selection="unreached", **line)
            raise
        act, n = s.acts, s.commits
        if not ruled:
            b = {("param", f, p): (r.v, e) for p, r, e in zip(df["parameters"], got, binds)}
            r = s.ev(Env(f, act, b, env.args, env.form), df["root"])
            return Ref(r.v, me.ev)    # contract 54 (A10): a call counts with its caller-site Commit, also when its body ends in a bare none
        line.update(phase="RuleSelection", callee_activation=act, call_commit_ordinal=n)
        rejected = []
        for i, rule in enumerate(df["rules"]):
            acc, bound, bad = [], [], None

            def a(kind, pos, dep, v, **more):
                acc.append(dict(access=kind, phase="RuleSelection", parameter_position=pos, payload_depth=dep, reference=v.name, **more))
            for pos, (p, r) in enumerate(zip(rule["patterns"], got), 1):
                v, dep = r.v, 0
                while True:
                    if p[0] == "var":
                        e = dict(activation=act, argument_paid_event=r.sup, argument_reference=r.v.name, binder="%s.r%d.%s" % (f, i, p[1]),
                                 bound_at_prefix=n, parameter_position=pos, payload_depth=dep, reference=v.name, rule=i)
                        if not r.paid:
                            e["argument_origin"] = r.ev
                        bound.append((("rule", f, i, p[1]), v, e))
                        break
                    a("pattern-header", pos, dep, v, header=header(v))
                    if v.kind != "case":
                        bad = dict(payload_depth=dep, reason="non-case")
                        break
                    if (v.choice, v.j) != (p[1], p[2]):
                        bad = dict(payload_depth=dep, reason="different-tag", expected=[p[1], s.x.resolve(p[1])[1], p[2]], observed=[v.choice, v.count, v.j])
                        break
                    pay = v.kids[0]
                    a("pattern-payload-reference", pos, dep, v, obtained_reference=pay.name)
                    if not p[3]:
                        a("empty-payload-header", pos, dep + 1, pay, header=header(pay))
                        if pay.kind != "tuple" or pay.kids:
                            bad = dict(payload_depth=dep + 1, reason="non-empty-payload")
                        break
                    p, v, dep = p[3][0], pay, dep + 1
                if bad:
                    break
            subst = [e for _, _, e in bound]
            if bad:
                rejected.append(dict(rule=i, failing_position=pos, accesses=acc, discarded_bindings=subst, failure=bad))
                continue
            s.structure("rule-selection", env, o, selection="matched", rejected=rejected,
                        selected=dict(rule=i, body=site(f, rule["body"]), accesses=acc, substitution=subst), **line)
            r = s.ev(Env(f, act, {b: (v, e) for b, v, e in bound}, env.args, env.form), rule["body"])
            return Ref(r.v, me.ev)    # contract 54 (A10): a call counts with its caller-site Commit, also when its body ends in a bare none
        s.structure("rule-selection", env, o, selection="unmatched", rejected=rejected,
                    failure=dict(definition=f, argument_references=[r.v.name for r in got], held=[]), **line)
        raise End("failure", (f, [r.v for r in got]))

    # --- projection
    def accesses(s, v, more):
        b = dict(more, observer=s.observer, phase="Projection", reference=v.name)
        if v.kind == "natural":
            return [dict(b, access="natural-payload")]
        out = [dict(b, access="construction-header")]
        for i, k in enumerate(v.kids, 1):
            out.append(dict(b, access="construction-slot", position=i, obtained_reference=k.name))
            out += s.accesses(k, more)
        return out

    def run(s):
        dn = s.x.prog["entry"]
        df = s.x.defs[dn]
        b = dn + "." + df["parameters"][0]
        v = s.input
        e = dict(binder=b, bound_by_commit=1, reference=v.name)
        acc = []

        def enter():
            s.acts += 1
            return [], dict(activation=s.acts, bindings=[e], definition=dn), v, None
        try:
            s.event(None, dn, "entry", "entry", dict(binder=b, handle=s.x.d["offered"][0], reference=v.name), (1, 0), {}, "work", enter)
            r = s.ev(Env(dn, 1, {("param", dn, df["parameters"][0]): (v, e)}, [], []), df["root"]).v
            kind, pr = "return", {"result": shown(r)}
            acc = s.accesses(r, {})
        except End as z:
            kind = z.kind
            if kind == "failure":
                f, vs = z.info
                pr = {"failure": {"held": [], "payload": {"definition": f, "arguments": [shown(q) for q in vs]}}}
                for i, q in enumerate(vs, 1):
                    acc += s.accesses(q, {"failure_argument": i})
            else:
                pr = {"stop": {"axis": z.info["axis"]} if kind == "cut" else {"cause": z.info["cause"]}}
                kind = "cut-" + z.info["axis"] if kind == "cut" else kind
        pr.update(later_readable_state={}, public_actions=[])
        if s.observer == "linked-exact":
            pr["selected_debit"], pr["available"] = s.sample or (ZERO, s.av)
        s.out(dict(s.lab, kind="public-projection", private_projection_accesses=acc, projection=pr))
        return kind


def answer(raw, observer):
    """(ending, exit, record text or None, words)"""
    try:
        x = check(raw)
    except DocError as z:
        return "document-error", 2, None, str(z)
    gs = grounds(x, observer)
    if len(gs) > 1:
        return "several-grounds", 2, None, len(gs)
    if gs:
        g = dict(gs[0])
        g.update(detail=g["cause"], phase="pre-entry", subject={"kind": "program", "program": x.d["context"]["program"]})
        return "report", 0, canon({"batch": x.d["batch"], "start": x.d["start"], "observer": observer, "kind": "pre-entry", "report": g}) + "\n", g["cause"]
    q = screen(x)
    if q:
        return "screen", 2, None, list(q)
    r = Desk(x, observer)
    k = r.run()
    return k, 0, "".join(l + "\n" for l in r.lines), None


def sha(t):
    return hashlib.sha256(t.encode()).hexdigest() if t is not None else None


def load(path):
    raw = open(path, "rb").read()
    return raw[:-1] if raw.endswith(b"\n") else raw


def batch(folder, names, out):
    with open(out, "w") as f:
        for n in names:
            for ob in ("ordinary", "linked-exact"):
                GUESSED.clear()
                e, c, t, w = answer(load(os.path.join(folder, n + ".json")), ob)
                f.write(json.dumps(dict(name=n, observer=ob, ending=e, exit=c, sha256=sha(t), words=w, guessed=sorted(GUESSED)), ensure_ascii=False) + "\n")


if __name__ == "__main__":
    if sys.argv[1] == "batch":
        folder, lst, out = sys.argv[2:5]
        names = [l.strip() for l in open(lst)] if lst != "all" else sorted(f[:-5] for f in os.listdir(folder))
        batch(folder, names, out)
    else:
        e, c, t, w = answer(load(sys.argv[1]), sys.argv[2])
        sys.stdout.write(t if t is not None else "%s %s\n" % (e, w))
        sys.exit(c)
