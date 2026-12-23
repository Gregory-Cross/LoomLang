"""Records of a start of a4-pair, written from the page alone (0430 page/EDITION.md, MEMBERS.md, E3).
No evaluator, model or earlier record was open when this was written."""
import json, sys
def J(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
bits = lambda x: max(1, x.bit_length())
class V:
    def __init__(s, kind, name, n=0, slots=(), tag=None):
        s.kind, s.name, s.n, s.slots, s.tag = kind, name, n, list(slots), tag
    def h(s): return bits(s.n) if s.kind == "natural" else 1
    def header(s):
        if s.kind == "natural": return {"kind": "natural"}
        if s.kind == "tuple": return {"kind": "tuple", "arity": len(s.slots)}
        return {"kind": "case", "choice": s.tag[0], "count": s.tag[1], "alternative": s.tag[2]}
    def text(s):
        if s.kind == "natural": return str(s.n)
        if s.kind == "tuple": return "⟨" + ",".join(v.text() for v in s.slots) + "⟩"
        return "%s.%d(%s)" % (s.tag[0], s.tag[2], s.slots[0].text())
class R:  # an obtained value: value, payment, origin of a bare none
    def __init__(s, v, pay, origin=None): s.v, s.pay, s.origin = v, pay, origin
class Stop(Exception):
    def __init__(s, stop, public): s.stop, s.public = stop, public
class Fail(Exception):
    def __init__(s, d, args): s.d, s.args_ = d, args
SIZED = "add sub mul shl shr and or xor".split()
RES = {"add": "constructed-sum", "sub": "constructed-difference", "mul": "constructed-product", "divmod": "formed-tuple",
       "shl": "constructed-shift", "shr": "constructed-shift", "and": "constructed-bits", "or": "constructed-bits", "xor": "constructed-bits"}
EXPR = {"add": "bits(left+right)", "sub": "bits(max(left-right,0))", "mul": "bits(left*right)", "divmod": "3+bits(quotient)+bits(remainder)",
        "shl": "bits(left<<right)", "shr": "bits(left>>right)", "and": "bits(left&right)", "or": "bits(left|right)", "xor": "bits(left^right)"}
class Run:
    def __init__(r, doc, observer):
        r.d, r.obs, r.out = doc, observer, []
        r.W, r.C = doc["grant"]["W"], doc["grant"]["C"]
        r.n = 0; r.sum = [0, 0]; r.latest = [0, 0]; r.act = 0; r.formed = 0
        r.visits = {}; r.frames = []; r.open = []; r.sample = None
        r.choices = {"option": 2, "order": 3, "truth": 2, **dict(doc["declarations"])}
        r.pool = {}
        for k in doc["pool"]: r.load(k)
        used, defs = {}, doc["program"]["definitions"]
        roots = [doc["admissions"][h] for h in doc["offered"]] + doc["builtin_pool"]
        roots += [s[1] for d in defs.values() for s in d["sites"].values() if s[0] == "literal"]
        def walk(v):
            used[v.text()] = v
            for w in v.slots: walk(w)
        for k in roots: walk(r.pool[k])
        r.empty = used.get("⟨⟩") or V("tuple", ["builtin", "empty-tuple"])
        r.none = used.get("option.0(⟨⟩)") or V("case", ["builtin", "none"], slots=[r.empty], tag=("option", 2, 0))
        r.zero = V("natural", ["canonical", "natural-zero"])
        c = doc["context"]; x = dict(c)
        x.update(admitted_input=r.pool[doc["admissions"][doc["offered"][0]]].name, choices=r.choices, entry=doc["program"]["entry"],
                 grant=doc["grant"], offered=doc["offered"], selection=doc["selection"])
        cov = {k: "all-variable-head" if any(all(p[0] == "var" for p in q["patterns"]) for q in d["rules"]) else "coverage-unestablished"
               for k, d in defs.items() if "rules" in d}
        x["meaning_manifest"] = {"head_coverage": cov, "possible_effects": ["unmatched-call"] if "coverage-unestablished" in cov.values() else []}
        if any(v.kind == "natural" and v.n == 0 for v in r.pool.values()): x["canonical_zero"] = ["canonical", "natural-zero"]
        r.ctx = x; s = c["schedule"]; r.sched = s if isinstance(s, dict) else None
    def load(r, k):
        if k in r.pool: return r.pool[k]
        e = r.d["pool"][k]
        if isinstance(e, int) or e[0] == "natural":
            n = e if isinstance(e, int) else sum(b << i for i, b in enumerate(e[2])); v = V("natural", k if n else ["canonical", "natural-zero"], n)
        elif e[0] == "tuple": v = V("tuple", k, slots=[r.load(l) for l in e[1]])
        else: v = V("case", k, slots=[r.load(e[4])], tag=(e[1], e[2], e[3]))
        r.pool[k] = v; return v
    def base(r, kind, d, o):
        return {"batch": r.d["batch"], "start": r.d["start"], "observer": r.obs, "kind": kind, "start_context": r.ctx, **place(d, o)}
    def name(r): r.formed += 1; return ["formed", r.formed]
    # ---- one priced event -------------------------------------------------------------------------------------------
    def event(r, d, o, act, ev, source, quote, w, c, cls, stage, sized=None):
        """cls: work, pair, sized. stage() -> (Stage members, result). sized: S, size pass, certificate."""
        key = (d, o); r.visits[key] = visit = r.visits.get(key, 0) + 1
        L = r.base("private-event", d, o)
        binop = ev in RES or ev == "compare"
        L.update(visit=visit, activation=act, event=ev, source=source, initial=[r.d["grant"]["W"], r.d["grant"]["C"]], balances_before=[r.W, r.C],
                 committed_prefix_before=r.n, held_account=[], request_prefix=[], trail_prefix=[], outstanding=[0, 0], attempted_debit=None,
                 debit_attempted=False, event_debit=[0, 0], holds_reached=[], holds_released=[], holds_consumed=[], deficits=[0, 0])
        L["pending_arguments"] = [f for k, f in r.frames if k == "call"]
        pp = [f for k, f in r.frames if k == "prim"]; pc = [f for k, f in r.frames if k == "con"]
        if pp: L["pending_primitives"] = pp
        if pc: L["pending_construction"] = pc
        L = json.loads(J(L)); F = L["fragments"] = []
        hit = r.sched and r.sched["selection"] == [d, o, visit] and r.sched["after"]
        prim = {"position_check": "unreached", "result_source": "unreached", "route": "unreached"}
        def close(stop=None, public=None, commit=None):
            L.update(settled=[r.W, r.C], committed_prefix_after=r.n, committed_pair=list(r.sum), latest_debit=list(r.latest))
            L["terminal"] = {**({"commit": commit} if commit else {}), **({"stop": stop} if stop else {})}
            if binop and hit_not_bq: L["primitive"] = prim
            r.out.append(L)
            if stop: raise Stop(stop, public)
        def host(after, outst):
            s = {**place(d, o), "visit": visit, "after": after, "cause": r.sched["cause"], "committed_pair": list(r.sum), "committed_prefix": r.n,
                 "outstanding_at_stop": outst, "phase": "HostStop"}
            if after != "before-quote": s["scheduled_stage"] = {"hold": "after_full_hold", "commit": "after_commit"}[after]
            return s, {"cause": r.sched["cause"]}
        hit_not_bq = hit != "before-quote"
        if not hit_not_bq:
            L.update(requested=None, deficits=None, phase="HostStop", pending_loops=[]); L.setdefault("pending_primitives", [])
            close(*host("before-quote", [0, 0]))
        def refuse(phase, axis):
            L["phase"] = phase
            close({**place(d, o), "visit": visit, "axis": axis, "phase": phase, "limiting_scope": "serial-root"}, {"axis": axis})
        cert = sized and sized.get("cert")
        F.append({"phase": "Quote", "requested": [None, None] if cert else [w, None if cls == "sized" else c], **quote})
        W, C = r.W, r.C
        if cls == "pair":
            F.append({"phase": "PairCheck", "work_affordable": w <= W, "construction_affordable": c <= C})
            L["requested"] = [w, c]
            if w > W or c > C:
                L["deficits"] = [max(0, w - W), max(0, c - C)]; refuse("PairCheck", "work" if w > W else "construction")
        elif cls == "work":
            F.append({"phase": "WorkCheck", "affordable": w <= W}); L["requested"] = [w, c]
            if w > W: L["deficits"] = [w - W, 0]; refuse("WorkCheck", "work")
        else:
            if cert or w > W:
                ev_, s1, d1 = evidence(sized["S"], C)
                ops = sized["ops"]; sym = {**place(d, o), "visit": visit, "operands": ops, "profile": "a4-pair", "price_row": sized["row"]}
                ev_["symbolic_deficit"] = {**sym, "C": C, "expression": "max(0,%s-C)" % EXPR[ev]}
                f = {"phase": "WorkCheck", "affordable": False, "size_pass": "unreached", "width_evidence": ev_}
                if cert:
                    f["work_certificate"] = {"available": W, "power": cert - 1, "row": "shl.natural", "width": cert,
                                             "symbolic_deficit": {**sym, "W": W, "expression": "a+b+R+T+gamma-W"}}
                F.append(f); L["requested"] = [None, None] if cert else [w, s1]; L["deficits"] = [None if cert else w - W, d1]
                refuse("WorkCheck", "work")
            F.append({"phase": "WorkCheck", "affordable": True})
            F.append({"phase": "WorkHold", "pair": [w, 0], "unreserved": [W - w, C]}); L["holds_reached"].append([w, 0]); L["requested"] = [w, c]
            if sized["pass"] is not None: F.append({"phase": "SizePass", "construction": c, **sized["pass"]})
            if c > C:
                F.append({"phase": "ConstructionCheck", "affordable": False, "deficit": c - C}); F.append({"phase": "Release", "pair": [w, 0]})
                L["holds_released"] = [[w, 0]]; L["deficits"] = [0, c - C]; refuse("ConstructionCheck", "construction")
        fh = {"phase": "FullHold", "pair": [w, c], "unreserved": [W - w, C - c]}
        if cls == "sized": fh["replaces"] = [w, 0]
        F.append(fh); L["holds_reached"].append([w, c])
        if hit == "hold":
            F.append({"phase": "HostStop", "after": "hold", "cause": r.sched["cause"], "outstanding": [w, c]}); F.append({"phase": "Release", "pair": [w, c]})
            L["holds_released"] = [[w, c]]; L["phase"] = "HostStop"
            if ev in ("add", "sub") and cls == "sized": prim["route"] = "natural-" + ev
            close(*host("hold", [w, c]))
        r.n += 1
        st, res = stage()
        if ev in ("entry", "call"): r.act += 1; st["activation"] = r.act
        pay = {**place(d, o), "visit": visit, "activation": act if act is not None else 1, "commit_ordinal": r.n}
        F.append({"phase": "Stage", **st}); F.append({"phase": "Commit", "debit": [w, c], "paid_event": pay, "publication": st})
        r.W -= w; r.C -= c; r.sum = [r.sum[0] + w, r.sum[1] + c]; r.latest = [w, c]
        L.update(phase="Commit", attempted_debit=[w, c], debit_attempted=True, event_debit=[w, c], holds_consumed=[[w, c]])
        if binop:
            natural = cls != "work"
            prim.update(result_source={"kind": (RES.get(ev, "order-case") if natural else "admitted-none"), "reference": res.name},
                        route=quote["e4_price"]["route"] if "e4_price" in quote else ("natural-" + ev if natural else "wrong-kind"))
            if ev == "compare" and natural: del prim["position_check"]
        if r.d["selection"] == [d, o, visit]: r.sample = ([w, c], [r.W, r.C])
        close(*(host("commit", [0, 0]) if hit == "commit" else (None, None)), commit=pay)
        return R(res, pay)
    # ---- expressions ------------------------------------------------------------------------------------------------
    def ev(r, d, o, act, env):
        s = r.d["program"]["definitions"][d]["sites"][o]; k = s[0]
        if k == "local":
            v, src = env[s[1]]
            return r.event(d, o, act, "local", src, {}, 1, 0, "work", lambda: ({"reference": v.name}, v))
        if k == "literal":
            v = r.pool[s[1]]
            return r.event(d, o, act, "literal", {"literal": s[1], "reference": v.name}, {}, 1, 0, "work", lambda: ({"reference": v.name}, v))
        if k == "let":
            i = r.ev(d, s[1], act, env); b = d + "." + o
            src = {"binder": b, "let_site": place(d, o), "bound_at_prefix": r.n, "reference": i.v.name,
                   **({"initializer_origin": i.origin} if i.origin else {"initializer_paid_event": i.pay})}
            r.structure("let-extension", d, o, act, src)
            return r.ev(d, s[2], act, {**env, b: (i.v, {**src, "activation": act})})
        if k == "case_of": return r.analysis(d, o, act, env, s)
        if k == "call": return r.call(d, o, act, env, s)
        kids = {"tuple": lambda: s[1], "case": lambda: [s[3]], "prim": lambda: s[2], "length": lambda: [s[1]], "get": lambda: s[1:]}[k]()
        ev = s[1] if k == "prim" else k
        con = k in ("tuple", "case")
        got = r.children(d, o, act, env, kids, "con" if con else "prim", {"event": ev})
        src = {"operands": [operand(d, kids[i], i, g) for i, g in enumerate(got)]}
        if con:
            q = {"arity": len(got), "contribution_reads": [contrib(i, g) for i, g in enumerate(got)]}
            tag = (s[1], r.choices[s[1]], s[2]) if k == "case" else None
            if tag: src.update(choice=tag[0], count=tag[1], alternative=tag[2])
            j = len(got)
            def st():
                v = V(k, r.name(), slots=[g.v for g in got], tag=tag); return {"header": v.header(), "slots": [x.name for x in v.slots], "reference": v.name}, v
            return r.event(d, o, act, ev, src, q, sum(g.v.h() for g in got) + j + 1, j + 1, "pair", st)
        return r.prim(d, o, act, ev, src, got[0].v, got[1].v)
    def children(r, d, o, act, env, kids, kind, extra):
        f = {**place(d, o), "activation": act, "completed": [], **extra}
        if kind == "con": f["contribution_reads"] = []
        r.frames.append((kind, f)); got = []
        for i, c in enumerate(kids):
            f["child"] = c; f["position"] = i + 1
            g = r.ev(d, c, act, env); got.append(g)
            f["completed"] = f["completed"] + [operand(d, c, i, g) if kind != "call" else {k: v for k, v in operand(d, c, i, g).items() if k != "site"}]
            if kind == "con": f["contribution_reads"] = f["contribution_reads"] + [contrib(i, g)]
        r.frames.pop(); return got
    def structure(r, tr, d, o, act, more):
        r.out.append(json.loads(J({**r.base("private-structure", d, o), "transition": tr, "activation": act, "available": [r.W, r.C], "committed_prefix": r.n, **more})))
    def analysis(r, d, o, act, env, s):
        key = (d, o); r.visits[key] = visit = r.visits.get(key, 0) + 1
        ch = [s[2], r.choices[s[2]]]
        four = {"visit": visit, "choice": ch, "subject_site": place(d, s[1]), "subject_prefix_before": r.n}
        r.structure("analysis-enter", d, o, act, four); r.open.append((d, o, act, four))
        g = r.ev(d, s[1], act, env); r.open.pop(); v = g.v
        acc = [{"access": "subject-header", "phase": "AnalysisSelection", "reference": v.name}]
        more = {**four, "accesses": acc, "subject_header": v.header(), "subject_origin": g.origin or g.pay, "subject_reference": v.name}
        if v.kind != "case" or list(v.tag[:2]) != ch:
            r.structure("analysis-select", d, o, act, {**more, "selection": {"kind": "Q-CaseNone", "reference": r.none.name}})
            return R(r.none, g.pay, {**place(d, o), "visit": visit, "activation": act, "origin": "Q-CaseNone"})
        for i, (j, body) in enumerate(s[3]):
            if j == v.tag[2]:
                p = v.slots[0]; acc.append({"access": "payload-reference", "phase": "AnalysisSelection", "reference": v.name, "obtained_reference": p.name})
                b = "%s.%s.b%d" % (d, o, i)
                bind = {"activation": act, "analysis_site": place(d, o), "analysis_visit": visit, "binder": b, "bound_at_prefix": r.n, "branch_position": i,
                        "reference": p.name, "subject_origin": g.origin or g.pay, "subject_reference": v.name}
                r.structure("analysis-select", d, o, act, {**more, "selection": {"kind": "branch", "position": i, "binding": bind, "body": place(d, body)}})
                return r.ev(d, body, act, {**env, b: (p, bind)})
        r.structure("analysis-select", d, o, act, {**more, "selection": {"kind": "else", "body": place(d, s[4])}})
        return r.ev(d, s[4], act, env)
    def call(r, d, o, act, env, s):
        t = s[1]; D = r.d["program"]["definitions"][t]
        got = r.children(d, o, act, env, s[2], "call", {"target": t})
        ready = [{"position": i + 1, "reference": g.v.name, "paid_event": g.pay, **({"origin": g.origin} if g.origin else {})} for i, g in enumerate(got)]
        forms = [t + "." + p for p in D["parameters"]]; new = r.act + 1
        def st(): return {"definition": t, "bindings": [{"binder": b, "bound_by_commit": r.n, "reference": g.v.name} for b, g in zip(forms, got)]}, None
        class_ = "work"; vis = r.visits.get((d, o), 0) + 1
        try: c = r.event(d, o, act, "call", {"target": t, "child_sites": s[2], "formals": forms}, {"prepayment": ready}, 1, 0, class_, st)
        except Stop as e:
            if "axis" in e.stop and "rules" in D:
                r.structure("rule-selection", d, o, act, {"visit": vis, "target": t, "phase": "WorkCheck", "ready_arguments": ready, "selection": "unreached"})
            raise
        env2 = {b: (g.v, {"binder": b, "bound_by_commit": c.pay["commit_ordinal"], "reference": g.v.name}) for b, g in zip(forms, got)}
        if "rules" in D: res = r.rules(d, o, act, vis, t, D, got, ready, c, new)
        else: res = r.ev(t, D["root"], new, env2)
        return R(res.v, c.pay)
    def rules(r, d, o, act, vis, t, D, got, ready, c, new):
        n = c.pay["commit_ordinal"]; rej = []
        more = {"visit": vis, "target": t, "phase": "RuleSelection", "ready_arguments": ready, "callee_activation": new, "call_commit_ordinal": n, "rejected": rej}
        for i, q in enumerate(D["rules"]):
            acc, sub, fail, env = [], [], None, {}
            for pos, (p, g) in enumerate(zip(q["patterns"], got), 1):
                v, depth = g.v, 0
                while True:
                    a = {"phase": "RuleSelection", "parameter_position": pos, "payload_depth": depth}
                    if p[0] == "var":
                        b = {"binder": "%s.r%d.%s" % (t, i, p[1]), "reference": v.name, "rule": i, "parameter_position": pos, "payload_depth": depth, "activation": new,
                             "bound_at_prefix": n, "argument_reference": g.v.name, "argument_paid_event": g.pay, **({"argument_origin": g.origin} if g.origin else {})}
                        sub.append(b); env[b["binder"]] = (v, b); break
                    acc.append({**a, "access": "pattern-header", "reference": v.name, "header": v.header()})
                    want = (p[1], r.choices[p[1]], p[2])
                    if v.kind != "case": fail = {"payload_depth": depth, "reason": "non-case"}; break
                    if v.tag != want: fail = {"payload_depth": depth, "reason": "different-tag", "expected": list(want), "observed": list(v.tag)}; break
                    acc.append({**a, "access": "pattern-payload-reference", "reference": v.name, "obtained_reference": v.slots[0].name}); v = v.slots[0]; depth += 1
                    if not p[3]:
                        acc.append({**a, "payload_depth": depth, "access": "empty-payload-header", "reference": v.name, "header": v.header()})
                        if v.kind != "tuple" or v.slots: fail = {"payload_depth": depth, "reason": "non-empty-payload"}
                        break
                    p = p[3][0]
                if fail: break
            if fail: rej.append({"rule": i, "failing_position": pos, "accesses": acc, "discarded_bindings": sub, "failure": fail}); continue
            r.structure("rule-selection", d, o, act, {**more, "selection": "matched", "selected": {"rule": i, "body": place(t, q["body"]), "accesses": acc, "substitution": sub}})
            return r.ev(t, q["body"], new, env)
        args = [g.v for g in got]
        r.structure("rule-selection", d, o, act, {**more, "selection": "unmatched", "failure": {"definition": t, "argument_references": [v.name for v in args], "held": []}})
        raise Fail(t, args)
    def prim(r, d, o, act, op, src, x, y):
        heads = []
        for i, v in enumerate((x, y)):
            h = {"access": "operand-header", "phase": "Quote", "position": i + 1, "reference": v.name, "contribution": v.h(), "kind": v.kind}
            if v.kind == "natural": h["width"] = v.h()
            heads.append(h)
        go = lambda *a, **k: r.event(d, o, act, op, src, *a, **k)
        rg = lambda pos, f, l, sw: {"position": pos, "reference": (x, y)[pos - 1].name, "first": f, "last": l, "sweep": sw}
        old = {"add": "natural_add_price", "sub": "natural_sub_price", "compare": "b8_price"}.get(op)
        if op == "get": raise NotImplementedError
        if "natural" != x.kind or "natural" != y.kind:
            cs = [x.h(), y.h()]
            price = {"R": 0, "T": 0, "alpha": sum(cs), "contributions": cs, "gamma": 1, "route": "wrong-kind" if old else op + ".wrong-kind"}
            if op in ("add", "sub"): old = "wrong_kind_%s_price" % op
            return go({"operand_headers": heads, old or "e4_price": price}, sum(cs) + 1, 0, "work", lambda: ({"construction": 0, "reference": r.none.name}, r.none))
        a, b, m = x.h(), y.h(), max(x.h(), y.h()); p = bits(2 * (a + b + 2))
        if op == "compare":
            g = 1 + (2 * m if a == b else 0); T = 4 * p; w = a + b + 3 + T + g
            q = {"route": "natural-compare", "a": a, "b": b, "m": m, "p": p, "alpha": a + b, "R": 3, "T": T, "gamma": g}
            def st():
                j = (x.n > y.n) - (x.n < y.n) + 1; v = V("case", r.name(), slots=[r.empty], tag=("order", 3, j))
                if a != b: wit = {"method": "width", "widths": [a, b], "digit_ranges": []}
                else:
                    f = None if x.n == y.n else (x.n ^ y.n).bit_length() - 1
                    wit = {"method": "digits", "first_difference": f, "digit_ranges": [rg(1, a - 1, f or 0, "compare"), rg(2, a - 1, f or 0, "compare")]}
                return {"construction": 2, "header": v.header(), "slots": [r.empty.name], "reference": v.name, "order_witness": wit,
                        "payload_source": {"kind": "admitted-empty-tuple", "reference": r.empty.name}}, v
            return go({"operand_headers": heads, "b8_price": q}, w, 2, "pair", st)
        S = None; row = op + ".natural"; ps = {}; I = lambda l, u: {"kind": "interval", "lower": l, "upper": u}
        Set = lambda *xs: {"kind": "set", "members": sorted(set(xs))}; N = {}
        if op == "divmod":
            N = {"K": max(1, a - b + 1), "L": min(a, b), "divisor_classification": {"classification": "positive" if y.n else "zero", "method": "validated-width" if b >= 2 else "zero-mark", "reference": y.name}}
            if y.n == 0:
                del N["K"], N["L"]
                def st():
                    v = V("tuple", r.name(), slots=[r.zero, x])
                    return {"construction": 3, "header": v.header(), "reference": v.name, "slots": [z.name for z in v.slots],
                            "slot_origins": [{"reference": r.zero.name, "source": "descriptor-canonical-zero"}, {"reference": x.name, "source": "obtained-dividend"}]}, v
                Q = {"a": a, "b": b, "alpha": a + b, "R": 3, "T": 0, "gamma": 1, "p": p, "route": "divmod.zero", **N}
                return go({"operand_headers": heads, "e4_price": Q}, a + b + 4, 3, "pair", st)
            q, rem = divmod(x.n, y.n); Rr = a + 4; wd = {"quotient": bits(q), "remainder": bits(rem)}; c = 3 + bits(q) + bits(rem)
            if a < b: row, T, g, rs = "divmod.short", 8 * p, 2 * Rr, [rg(1, a - 1, 0, "remainder-emission")]
            else:
                B, K = b + 1, a - b + 1; row, T, g = "divmod.funded", B + 8 * p, 2 * B + 2 * K * (3 * B + 1) + 2 * b + 3
                rs = [rg(1, a - 1, 0, "dividend"), rg(2, b - 1, 0, "compare")] + ([rg(2, 0, b - 1, "subtract")] if q else [])
                S = I(a + 4, a + 4) if b == 1 else I(5, Rr); ps = {"digit_ranges": rs, "widths": wd}
            def st():
                vs = [V("natural", r.name(), q), V("natural", r.name(), rem)]; v = V("tuple", r.name(), slots=vs)
                ns = [{"binary_digits": format(z.n, "b"), "natural": z.n, "reference": z.name, "role": ro, "width": z.h()} for z, ro in zip(vs, ("quotient", "remainder"))]
                return {"construction": c, "digit_ranges": rs, "header": v.header(), "natural_stages": ns, "reference": v.name, "slots": [z.name for z in vs], "widths": wd}, v
        else:
            col = lambda u, v: [rg(1, 0, u - 1, "column"), rg(2, 0, v - 1, "column")]
            T = 4 * p
            if op == "add": z = x.n + y.n; Rr = m + 1; g = 2 * (m + 1); S = Set(a + 1) if a == b >= 2 else Set(m, m + 1); ps = em = col(a, b)
            if op == "sub":
                z = max(x.n - y.n, 0); Rr = a; g = 2 * (m + 1); ps = em = col(a, b)
                S = I(1, 1) if a < b else I(1, max(1, a - 1)) if a == b else I(1, a) if a == b + 1 else Set(a - 1, a)
            if op == "mul":
                z = x.n * y.n; Rr = a + b; T = 8 * p; g = 2 * (a * b + Rr); S = Set(1, m) if min(a, b) == 1 else Set(a + b - 1, a + b)
                ps = col(a, b); em = col(min(a, bits(z)), min(b, bits(z)))
            if op == "shl":
                l, U = (2 ** (b - 1) if b > 1 else 0), 2 ** b - 1
                S = I(a + l, a + U) if a >= 2 else I(1, 2) if b == 1 else {"kind": "point-interval", "point": 1, "lower": 1 + l, "upper": 1 + U}
                if b >= bits(r.W) + 2:
                    e = lambda mi, po: {"minus": mi, "plus": a, "power": po}
                    S = {**S, "lower": e(0, b - 1), "upper": e(1, b)}
                    return go({"operand_headers": heads, "e4_price": {"a": a, "alpha": a + b, "b": b, "route": row}}, None, None, "sized", None,
                              sized={"S": S, "cert": b, "ops": [x.name, y.name], "row": row})
                z = x.n << y.n; Rr = a + U; p = bits(2 * (Rr + 2)); T = 4 * p; g = b + 1 + Rr
                ps = [rg(2, b - 1, 0, "amount")] + ([rg(1, 0, 0, "zero-test")] if a == 1 else []); em = [rg(1, 0, a - 1, "copy")] if x.n else []
            if op == "shr":
                l, U = (2 ** (b - 1) if b > 1 else 0), 2 ** b - 1; p = bits(2 * (a + 2)); T = 4 * p; z = x.n >> y.n
                if b > bits(a): Rr, g, S, ps = 1, 1, I(1, 1), None
                else: Rr = max(1, a - l); g = b + Rr; S = I(max(1, a - U), max(1, a - l)); ps = [rg(2, b - 1, 0, "amount")]
                em = [rg(1, y.n, a - 1, "copy")] if y.n < a else []
            if op in ("and", "or", "xor"):
                z = {"and": x.n & y.n, "or": x.n | y.n, "xor": x.n ^ y.n}[op]; t = min(a, b) if op == "and" else m; Rr = t; g = Rr + 1; cc = bits(z)
                S = {"and": Set(a) if a == b else I(1, t), "or": Set(m), "xor": Set(m) if a != b else I(1, max(1, a - 1))}[op]
                ps = [rg(k, min(t, v) - 1, cc - 1, "column") for k, v in ((1, a), (2, b)) if min(t, v) >= cc]
                em = [rg(k, 0, min(cc, v) - 1, "column") for k, v in ((1, a), (2, b))]
            c = bits(z); ps = None if ps is None else {"digit_ranges": ps}
            def st():
                v = V("natural", r.name(), z); return {"binary_digits": format(z, "b"), "digit_ranges": em, "natural": z, "reference": v.name, "width": bits(z)}, v
        w = a + b + Rr + T + g
        if old: price = {"left_width": a, "right_width": b, "m": m, "p": p, "T": T, "R": Rr, "work": w}
        else: price = {"a": a, "b": b, "alpha": a + b, "R": Rr, "T": T, "gamma": g, "p": p, "route": row, **N}
        quote = {"operand_headers": heads, old or "e4_price": price}
        if ps is None: quote["header_size"] = {"basis": "headers", "construction": 1, "size_pass": "unreached"}
        if row == "divmod.short": return go(quote, w, c, "pair", st)
        return go(quote, w, c, "sized", st, sized={"S": S, "pass": ps, "ops": [x.name, y.name], "row": op if old else row})
    # ---- a run --------------------------------------------------------------------------------------------------------
    def run(r):
        doc = r.d; e = doc["program"]["entry"]; D = doc["program"]["definitions"][e]; p = e + "." + D["parameters"][0]; h = doc["offered"][0]; v = r.pool[doc["admissions"][h]]
        proj = {"public_actions": [], "later_readable_state": {}}; acc = []
        def look(v, more):
            a = {"phase": "Projection", "observer": r.obs, "reference": v.name, **more}
            if v.kind == "natural": acc.append({**a, "access": "natural-payload"}); return
            acc.append({**a, "access": "construction-header"})
            for i, w in enumerate(v.slots): acc.append({**a, "access": "construction-slot", "position": i + 1, "obtained_reference": w.name}); look(w, more)
        show = lambda v: v.n if v.kind == "natural" else v.text()
        try:
            c = r.event(e, "entry", None, "entry", {"binder": p, "handle": h, "reference": v.name}, {}, 1, 0, "work",
                        lambda: ({"definition": e, "bindings": [{"binder": p, "bound_by_commit": r.n, "reference": v.name}]}, None))
            res = r.ev(e, D["root"], 1, {p: (v, {"binder": p, "bound_by_commit": 1, "reference": v.name})}).v
            proj["result"] = show(res); look(res, {})
        except Stop as s:
            for d, o, act, four in reversed(r.open): r.structure("analysis-subject-cut", d, o, act, {**four, "stop": s.stop})
            proj["stop"] = s.public
        except Fail as f:
            proj["failure"] = {"held": [], "payload": {"definition": f.d, "arguments": [show(x) for x in f.args_]}}
            for i, x in enumerate(f.args_): look(x, {"failure_argument": i + 1})
        if r.obs == "linked-exact": proj["selected_debit"], proj["available"] = r.sample or ([0, 0], [r.W, r.C])
        r.out.append({"batch": doc["batch"], "start": doc["start"], "observer": r.obs, "kind": "public-projection", "projection": proj, "private_projection_accesses": acc})
        return "".join(J(l) + "\n" for l in r.out)
def place(d, o): return {"definition": d, "occurrence": o, "site": d + "." + o}
def operand(d, o, i, g): return {"position": i + 1, "reference": g.v.name, "site": place(d, o), **({"origin": g.origin} if g.origin else {"paid_event": g.pay})}
def contrib(i, g): return {"access": "argument-contribution", "phase": "OperandObtained", "position": i + 1, "reference": g.v.name, "contribution": g.v.h()}
def val(e): return e if isinstance(e, int) else 2 ** e["power"] + e["plus"] - e["minus"]
def evidence(S, C):
    def im(e):
        if isinstance(e, int): return max(0, e - C)
        return 0 if val(e) <= C else {**e, "minus": e["minus"] + C}
    if S["kind"] == "set": D = {"kind": "set", "members": sorted({im(x) for x in S["members"]})}; lo, hi = D["members"][0], D["members"][-1]; s1 = S["members"][0] if len(S["members"]) == 1 else None
    else:
        D = {**S, "lower": im(S["lower"]), "upper": im(S["upper"])}; hi = D["upper"]; lo = D["lower"]
        s1 = val(S["lower"]) if S["kind"] == "interval" and val(S["lower"]) == val(S["upper"]) else None
        if S["kind"] == "point-interval":
            D["point"] = im(S["point"]); lo = D["point"]
            if D["point"] == 0 and D["lower"] == 0: D = {"kind": "interval", "lower": 0, "upper": hi}
    d1 = lo if val(lo) == val(hi) else None
    cl = "sufficient" if val(hi) == 0 else "short" if val(lo) > 0 else "undetermined"
    return {"classification": cl, "deficit_image": D, "exact_deficit": d1, "exact_width": s1, "minimum": lo, "possible_widths": S}, s1, d1
if __name__ == "__main__":
    for line in open(sys.argv[1], encoding="utf-8"):
        for ob in ("ordinary", "linked-exact"): sys.stdout.write(Run(json.loads(line), ob).run())
