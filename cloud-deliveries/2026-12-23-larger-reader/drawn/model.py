"""A model of edition 4 (profile a4-pair), written from the three pages of the edition and, for the inherited part, E3's page.
It covers entry, local, literal, let, tuple, case, case_of, call (definitions with a root, no rules), length, get, add, sub, compare
and the seven. run(doc) gives the whole record. FAULT plants one deliberate fault."""
import json, sys
sys.set_int_max_str_digits(0)
sys.setrecursionlimit(20000)
FAULT = None
SEVEN = ("mul", "divmod", "shl", "shr", "and", "or", "xor")
bits = lambda n: max(1, n.bit_length())
dumps = lambda o: json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


class TooBig(Exception): pass


class V:
    """kind n: v the number; t: v the list of slots; c: v = (choice, count, alternative, slot)"""
    __slots__ = ("k", "v", "ref")
    def __init__(s, k, v, ref): s.k, s.v, s.ref = k, v, ref
    @property
    def h(s): return bits(s.v) if s.k == "n" else 1
    def header(s):
        if s.k == "n": return {"kind": "natural"}
        if s.k == "t": return {"kind": "tuple", "arity": len(s.v)}
        return {"kind": "case", "choice": s.v[0], "count": s.v[1], "alternative": s.v[2]}
    def slots(s): return s.v if s.k == "t" else [s.v[3]]
    def text(s):
        if s.k == "n": return str(s.v)
        if s.k == "t": return "⟨" + ",".join(x.text() for x in s.v) + "⟩"
        return f"{s.v[0]}.{s.v[2]}({s.v[3].text()})"
    def shown(s): return s.v if s.k == "n" else s.text()


class Got:
    """an obtained value: the payment that goes with it, and the origin if it is a bare none"""
    __slots__ = ("val", "paid", "origin")
    def __init__(s, val, paid, origin=None): s.val, s.paid, s.origin = val, paid, origin
    def supplier(s): return s.origin or s.paid
    def member(s, prefix=""): return {prefix + "origin": s.origin} if s.origin else {prefix + "paid_event": s.paid}


class Stop(Exception):
    def __init__(s, stop): s.stop = stop


# ---- E4-b: the prices, the sets S and D, the ranges
def price(op, x, y, W):
    """row, class (sized/paired), member name of the price, its object, w (None if certified), S, and for paired rows c"""
    a, b = bits(x), bits(y); m = max(a, b); al = a + b
    p0 = bits(2 * (a + b + 2))
    if op in ("add", "sub"):
        R = m + 1 if op == "add" else a
        w = al + R + 4 * p0 + 2 * (m + 1)
        if op == "add": S = ("set", [a + 1] if a == b >= 2 else [m, m + 1])
        elif a < b: S = ("interval", 1, 1)
        elif a == b: S = ("interval", 1, max(1, a - 1))
        elif a == b + 1: S = ("interval", 1, a)
        else: S = ("set", [a - 1, a])
        return op + ".natural", "sized", {"R": R, "T": 4 * p0, "left_width": a, "right_width": b, "m": m, "p": p0, "work": w}, w, S
    if op == "compare":
        g = 1 + (2 * m if a == b else 0)
        q = {"R": 3, "T": 4 * p0, "a": a, "alpha": al, "b": b, "gamma": g, "m": m, "p": p0, "route": "natural-compare"}
        return "compare." + ("same" if a == b else "different") + "-width", "paired", q, al + 3 + 4 * p0 + g, 2
    q = {"a": a, "alpha": al, "b": b, "route": op + ".natural"}
    kind = "sized"
    if op == "mul":
        R, T, p = al, 8 * p0, p0
        g = 2 * (a * b + R)
        S = ("set", [1, m] if min(a, b) == 1 else [al - 1, al])
    elif op == "divmod":
        p = p0
        q["divisor_classification"] = {"classification": "zero" if y == 0 else "positive", "method": "validated-width" if b >= 2 else "zero-mark"}
        if y == 0: q["route"], kind, R, T, g, S = "divmod.zero", "paired", 3, 0, 1, 3
        else:
            q["K"], q["L"] = max(1, a - b + 1), min(a, b)
            R = a + 4
            if a < b: q["route"], kind, T, g, S = "divmod.short", "paired", 8 * p, 2 * R, a + 4
            else:
                B, K = b + 1, a - b + 1
                q["route"], T, g = "divmod.funded", b + 1 + 8 * p, 2 * B + 2 * K * (3 * B + 1) + 2 * b + 3
                if FAULT == "price": g += 1
                S = ("interval", a + 4, a + 4) if b == 1 else ("interval", 5, R)
    elif op == "shl":
        if b >= bits(W) + 2:
            lo, hi = {"minus": 0, "plus": a, "power": b - 1}, {"minus": 1, "plus": a, "power": b}
            return "shl.natural", "sized", q, None, ("point-interval", 1, lo, hi) if a == 1 else ("interval", lo, hi)
        L, U = 2 ** (b - 1), 2 ** b - 1
        R = a + U; p = bits(2 * (R + 2)); T = 4 * p; g = b + 1 + R
        if a >= 2: S = ("interval", a + (L if b >= 2 else 0), a + U)
        elif b == 1: S = ("interval", 1, 2)
        else: S = ("point-interval", 1, 1 + L, 1 + U)
    elif op == "shr":
        p = bits(2 * (a + 2)); T = 4 * p
        L, U = 0 if b == 1 else 2 ** (b - 1), 2 ** b - 1
        if b <= bits(a):
            R = max(1, a - L); g = b + R
            S = ("interval", max(1, a - U), max(1, a - L))
        else: R, g, S = 1, 1, ("interval", 1, 1)
    else:
        p, T = p0, 4 * p0
        R = min(a, b) if op == "and" else m
        g = R + 1
        if op == "and": S = ("set", [a]) if a == b else ("interval", 1, min(a, b))
        elif op == "or": S = ("set", [m])
        else: S = ("set", [m]) if a != b else ("interval", 1, m if FAULT == "bound" else max(1, a - 1))
    q.update(R=R, T=T, gamma=g, p=p)
    return q["route"], kind, q, al + R + T + g, S


def num(e): return 2 ** e["power"] + e["plus"] - e["minus"] if isinstance(e, dict) else e


def image(S, C):
    def f(e):
        if isinstance(e, dict): return 0 if num(e) <= C else {**e, "minus": e["minus"] + C}
        return max(0, e - C)
    if S[0] == "set": return ("set", sorted({f(s) for s in S[1]}))
    if S[0] == "interval": return ("interval", f(S[1]), f(S[2]))
    p, l, u = map(f, S[1:])
    return ("interval", 0, u) if p == 0 and l == 0 else ("point-interval", p, l, u)


def least(S): return S[1][0] if S[0] == "set" else S[1]
def greatest(S): return S[1][-1] if S[0] == "set" else S[-1]
def sole(S): return num(least(S)) if num(least(S)) == num(greatest(S)) else None


def shape(S):
    if S[0] == "set": return {"kind": "set", "members": sorted(set(S[1]))}
    if S[0] == "interval": return {"kind": "interval", "lower": S[1], "upper": S[2]}
    return {"kind": S[0], "point": S[1], "lower": S[2], "upper": S[3]}


def result(op, x, y):
    if op == "add": return x + y
    if op == "sub": return max(0, x - y)
    if op == "mul": return x * y
    if op == "shr": return x >> y
    if op == "and": return x & y
    if op == "or": return (x | y) ^ (1 if FAULT == "value" and x & y == 2 else 0)
    if op == "xor": return x ^ y
    if op == "shl":
        if x and y > 100000: raise TooBig
        return x << y if x else 0


def ranges(op, row, x, y, c, q):
    """(size pass, emission), each a list of (operand, first, last, sweep); None if there is no such pass"""
    a, b = bits(x), bits(y)
    if op in ("add", "sub"):
        r = [(1, 0, a - 1, "column"), (2, 0, b - 1, "column")]
        return r, r
    if op == "mul":
        return [(1, 0, a - 1, "column"), (2, 0, b - 1, "column")], [(1, 0, min(a, c) - 1, "column"), (2, 0, min(b, c) - 1, "column")]
    if row == "divmod.funded":
        r = [(1, a - 1, 0, "dividend"), (2, b - 1, 0, "compare")] + ([(2, 0, b - 1, "subtract")] if q else [])
        return r, r
    if row == "divmod.short": return None, [(1, a - 1, 0, "remainder-emission")]
    if op == "shl":
        return [(2, b - 1, 0, "amount")] + ([(1, 0, 0, "zero-test")] if a == 1 else []), [(1, 0, a - 1, "copy")] if x else []
    if op == "shr":
        if b > bits(a): return None, []
        return [(2, b - 1, 0, "amount")], [(1, y, a - 1, "copy")] if y < a else []
    t = min(a, b) if op == "and" else max(a, b)
    if FAULT == "range" and op == "and": t = max(a, b)
    return ([(k, min(t, v) - 1, c - 1, "column") for k, v in ((1, a), (2, b)) if min(t, v) >= c],
            [(k, 0, min(c, v) - 1, "column") for k, v in ((1, a), (2, b))])


EXPR = {"add": "bits(left+right)", "sub": "bits(max(left-right,0))", "mul": "bits(left*right)", "divmod": "3+bits(quotient)+bits(remainder)",
        "shl": "bits(left<<right)", "shr": "bits(left>>right)", "and": "bits(left&right)", "or": "bits(left|right)", "xor": "bits(left^right)"}
SOURCE = {"add": "constructed-sum", "sub": "constructed-difference", "compare": "order-case", "mul": "constructed-product", "divmod": "formed-tuple",
          "shl": "constructed-shift", "shr": "constructed-shift", "and": "constructed-bits", "or": "constructed-bits", "xor": "constructed-bits"}


class Machine:
    def __init__(s, doc):
        s.d, s.defs, pool = doc, doc["program"]["definitions"], doc["pool"]
        made = {}
        def build(l):
            if l not in made:
                e = pool[l]
                if isinstance(e, int): v = V("n", e, l)
                elif e[0] == "natural":
                    assert len(e[2]) == e[1]; v = V("n", int(e[2][::-1], 2), l)
                elif e[0] == "tuple": v = V("t", [build(x) for x in e[1]], l)
                else: v = V("c", (e[1], e[2], e[3], build(e[4])), l)
                if v.k == "n" and v.v == 0: v.ref = ["canonical", "natural-zero"]
                made[l] = v
            return made[l]
        for l in pool: build(l)
        s.pool = made
        s.offered = made[doc["admissions"][doc["offered"][0]]]
        roots = [s.offered] + [made[l] for l in doc["builtin_pool"]] + [made[n[1]] for f in s.defs.values() for n in f["sites"].values() if n[0] == "literal"]
        s.empty = s.none = None
        def look(v):
            if v.k == "t" and not v.v: s.empty = v
            if v.k == "c" and v.v[:3] == ("option", 2, 0) and v.v[3].k == "t" and not v.v[3].v: s.none = v
            if v.k != "n":
                for x in v.slots(): look(x)
        for r in roots: look(r)
        s.empty = s.empty or V("t", [], ["builtin", "empty-tuple"])
        s.none = s.none or V("c", ("option", 2, 0, s.empty), ["builtin", "none"])
        s.choices = {"option": 2, "order": 3, "truth": 2, **(doc["declarations"] or {})}
        s.ctx = {**doc["context"], "admitted_input": s.offered.ref, "choices": s.choices, "entry": doc["program"]["entry"], "grant": doc["grant"],
                 "meaning_manifest": {"head_coverage": {}, "possible_effects": []}, "offered": doc["offered"], "selection": doc["selection"]}
        if any(v.k == "n" and v.v == 0 for v in made.values()): s.ctx["canonical_zero"] = ["canonical", "natural-zero"]
        s.W, s.C = doc["grant"]["W"], doc["grant"]["C"]
        s.paid, s.commits, s.latest, s.formed, s.acts = [0, 0], 0, [0, 0], 0, 1
        s.visits, s.lines, s.args, s.prims, s.cons, s.open = {}, [], [], [], [], []
        s.sched = doc["context"]["schedule"]
        s.sample = None
        s.short = []                                      # what the Lean program shows of the events
        s.end = None

    def new(s, k, v):
        s.formed += 1
        return V(k, v, ["formed", s.formed])

    def head(s, kind): return {"batch": s.d["batch"], "start": s.d["start"], "observer": "ordinary", "kind": kind}

    def event(s, act, d, o, name, source, row, kind, w, c, S, quote, stage, ops=(), size=None, check=None, prim=False, newact=None):
        """One reached event: quote, checks, holds, stage, commit. c is None if S is to be used; it is found by stage's preparation.
        stage(commit ordinal) -> (value, Stage members, act shown by Lean) is called only when the pair is held and not stopped."""
        site = f"{d}.{o}"
        vis = s.visits[d, o] = s.visits.get((d, o), 0) + 1
        place = {"definition": d, "occurrence": o, "site": site}
        W, C = s.W, s.C
        e = {**s.head("private-event"), **place, "activation": act, "balances_before": [W, C], "committed_prefix_before": s.commits, "event": name,
             "held_account": [], "initial": [s.d["grant"]["W"], s.d["grant"]["C"]], "outstanding": [0, 0], "request_prefix": [], "trail_prefix": [],
             "source": source, "start_context": s.ctx, "visit": vis, "pending_arguments": [dict(f) for f in s.args]}
        if s.cons: e["pending_construction"] = [dict(f) for f in s.cons]
        if s.prims: e["pending_primitives"] = [dict(f) for f in s.prims]
        after = s.sched["after"] if isinstance(s.sched, dict) and s.sched["selection"] == [d, o, vis] else None
        opsrefs = [x.ref for x in ops]
        def finish(phase, frags, requested, deficits, reached, released, stop, commit=None, pair=None):
            if commit:
                s.W, s.C, s.commits, s.latest = W - pair[0], C - pair[1], s.commits + 1, pair
                s.paid = [s.paid[0] + pair[0], s.paid[1] + pair[1]]
                if s.sample is None and s.d["selection"] == [d, o, vis]: s.sample = [pair, [s.W, s.C]]
            e.update(phase=phase, fragments=frags, requested=requested, deficits=deficits, holds_reached=reached, holds_released=released,
                     holds_consumed=[pair] if commit else [], attempted_debit=pair, debit_attempted=bool(commit), event_debit=pair or [0, 0], latest_debit=s.latest,
                     committed_pair=s.paid, committed_prefix_after=s.commits, settled=[s.W, s.C], terminal={})
            if commit: e["terminal"]["commit"] = commit
            if stop: e["terminal"]["stop"] = stop
            s.lines.append(e)
            if stop: raise Stop(stop)
        def host(outst, extra=0):
            t = {**place, "after": after, "cause": s.sched["cause"], "phase": "HostStop", "visit": vis, "outstanding_at_stop": outst,
                 "committed_pair": s.paid if not extra else [s.paid[0] + extra[0], s.paid[1] + extra[1]], "committed_prefix": s.commits + bool(extra)}
            if after != "before-quote": t["scheduled_stage"] = {"hold": "after_full_hold", "commit": "after_commit"}[after]
            s.end = {"kind": "interruption", "after": after, "cause": t["cause"], "place": [d, o, vis], "outstanding": outst, "committed": t["committed_pair"]}
            return t
        if after == "before-quote":
            e.setdefault("pending_primitives", []); e["pending_loops"] = []
            finish("HostStop", [], None, None, [], [], host([0, 0]))
        if prim: e["primitive"] = {"position_check": "unreached", "result_source": "unreached", "route": "unreached"}
        frags = [{"phase": "Quote", "requested": [w, c if kind != "sized" else None], **quote}]
        def refuse(axis, phase, requested, deficits, reached=(), released=(), widths=None):
            rows = row if isinstance(row, list) else [row]
            s.end = {"kind": "cut", "axis": axis, "phase": phase, "place": [d, o, vis], "rows": rows, "operands": opsrefs, "requested": requested, "deficits": deficits,
                     "before": [W, C], "widths": widths}
            finish(phase, frags, requested, deficits, list(reached), list(released),
                   {**place, "axis": axis, "limiting_scope": "serial-root", "phase": phase, "visit": vis})
        reached = []
        if kind == "sized":
            if w is None or w > W:
                if w is None: frags[0]["requested"] = [None, None]
                D = image(S, C)
                sym = {**place, "operands": opsrefs, "profile": "a4-pair", "visit": vis, "price_row": name if name in ("add", "sub") else row}
                ev = {"classification": "sufficient" if num(greatest(D)) == 0 else "short" if num(least(D)) > 0 else "undetermined",
                      "deficit_image": shape(D), "exact_deficit": sole(D), "exact_width": sole(S), "minimum": least(D), "possible_widths": shape(S),
                      "symbolic_deficit": {**sym, "C": C, "expression": f"max(0,{EXPR[name]}-C)"}}
                f = {"phase": "WorkCheck", "affordable": False, "size_pass": "unreached", "width_evidence": ev}
                if w is None:
                    b = ops[1].h
                    f["work_certificate"] = {"available": W, "power": b - 1, "row": "shl.natural", "width": b,
                                             "symbolic_deficit": {**sym, "W": W, "expression": "a+b+R+T+gamma-W"}}
                frags.append(f)
                refuse("work", "WorkCheck", [w, sole(S) if w is not None else None], [None if w is None else w - W, sole(D)],
                       widths=[[num(least(S)), num(greatest(S))], [num(least(D)), num(greatest(D))], ev["classification"]])
            frags += [{"phase": "WorkCheck", "affordable": True}, {"phase": "WorkHold", "pair": [w, 0], "unreserved": [W - w, C]}]
            reached = [[w, 0]]
            c, sz = size()
            if sz is not None: frags.append({"phase": "SizePass", "construction": c, **sz})
            if c > C:
                frags += [{"phase": "ConstructionCheck", "affordable": False, "deficit": c - C}, {"phase": "Release", "pair": [w, 0]}]
                refuse("construction", "ConstructionCheck", [w, c], [0, c - C], reached, [[w, 0]])
        elif kind == "paired":
            frags.append({"phase": "PairCheck", "work_affordable": w <= W, "construction_affordable": c <= C})
            if w > W or c > C: refuse("work" if w > W else "construction", "PairCheck", [w, c], [max(0, w - W), max(0, c - C)])
        else:
            frags.append({"phase": "WorkCheck", "affordable": w <= W})
            if w > W: refuse("work", "WorkCheck", [w, 0], [w - W, 0])
        frags.append({"phase": "FullHold", "pair": [w, c], "unreserved": [W - w, C - c], **({"replaces": [w, 0]} if kind == "sized" else {})})
        reached = reached + [[w, c]]
        if check: frags.append({"phase": "PositionCheck", **check})
        if after == "hold":
            if check: frags.pop()
            if name in ("add", "sub") and kind == "sized": e["primitive"]["route"] = "natural-" + name
            frags += [{"phase": "HostStop", "after": "hold", "cause": s.sched["cause"], "outstanding": [w, c]}, {"phase": "Release", "pair": [w, c]}]
            finish("HostStop", frags, [w, c], [0, 0], reached, [[w, c]], host([w, c]))
        val, st, shown = stage(s.commits + 1)
        pe = {**place, "activation": newact or act, "commit_ordinal": s.commits + 1, "visit": vis}
        frags += [{"phase": "Stage", **st}, {"phase": "Commit", "debit": [w, c], "paid_event": pe, "publication": st}]
        if prim:
            wrong = kind == "work"
            e["primitive"] = {"route": ("natural-" + name if not wrong else "wrong-kind") if name in ("add", "sub", "compare") else row,
                              "result_source": {"kind": "admitted-none" if wrong else SOURCE[name], "reference": val.ref}}
            if not (name == "compare" and not wrong): e["primitive"]["position_check"] = "unreached"
        s.short.append({"place": [d, o, vis], "event": name, "row": row if isinstance(row, str) else check and row[0 if check["in_range"] else 1], "price": [w, c],
                        "after": [W - w, C - c], "operands": opsrefs, **shown})
        finish("Commit", frags, [w, c], [0, 0], reached, [], host([0, 0], [w, c]) if after == "commit" else None, pe, [w, c])
        return Got(val, pe)

    def structure(s, tr, act, place, **more):
        s.lines.append({**s.head("private-structure"), **place, "transition": tr, "activation": act, "available": [s.W, s.C], "committed_prefix": s.commits,
                        "start_context": s.ctx, **more})

    def children(s, stack, base, d, act, kids, env, target=None):
        got = []
        frame = {**base, "activation": act, "completed": []}
        if stack is s.cons: frame["contribution_reads"] = []
        for i, k in enumerate(kids):
            stack.append({**frame, "position": i + 1, "child": k, "completed": [s.item(d, kids, j, g, stack is not s.args) for j, g in enumerate(got)],
                          **({"contribution_reads": s.contrib(got)} if stack is s.cons else {})})
            got.append(s.expr(d, k, env, act))
            stack.pop()
        return got

    def item(s, d, kids, j, g, site):
        r = {"position": j + 1, "reference": g.val.ref, **g.member()}
        if site: r["site"] = {"definition": d, "occurrence": kids[j], "site": f"{d}.{kids[j]}"}
        return r

    def contrib(s, got):
        return [{"access": "argument-contribution", "contribution": g.val.h, "phase": "OperandObtained", "position": i + 1, "reference": g.val.ref} for i, g in enumerate(got)]

    def expr(s, d, o, env, act):
        node, place = s.defs[d]["sites"][o], {"definition": d, "occurrence": o, "site": f"{d}.{o}"}
        at = lambda k: {"definition": d, "occurrence": k, "site": f"{d}.{k}"}
        t = node[0]
        if t in ("local", "literal"):
            if t == "local": g, src = env[node[1]]
            else:
                g = s.pool[node[1]]; src = {"literal": node[1], "reference": g.ref}
            return s.event(act, d, o, t, src, t + ".read", "work", 1, 0, None, {}, lambda n: (g, {"reference": g.ref}, {"chose": g.ref}))
        if t == "let":
            g = s.expr(d, node[1], env, act)
            m = {"binder": place["site"], "bound_at_prefix": s.commits, "let_site": place, "reference": g.val.ref, **g.member("initializer_")}
            s.structure("let-extension", act, place, **m)
            return s.expr(d, node[2], {**env, place["site"]: (g.val, {**m, "activation": act})}, act)
        if t == "case_of":
            _, sub, ch, arms, els = node
            vis = s.visits[d, o] = s.visits.get((d, o), 0) + 1
            four = {"visit": vis, "choice": [ch, s.choices[ch]], "subject_site": at(sub), "subject_prefix_before": s.commits}
            s.structure("analysis-enter", act, place, **four)
            s.open.append((act, place, four))
            g = s.expr(d, sub, env, act)
            s.open.pop()
            v = g.val
            acc = [{"access": "subject-header", "phase": "AnalysisSelection", "reference": v.ref}]
            pos = body = None
            inside = v.k == "c" and v.v[:2] == (ch, s.choices[ch])
            if inside:
                pos = next((i for i, (j, _) in enumerate(arms) if j == v.v[2]), None)
                if pos is None: body, sel = els, {"kind": "else", "body": at(els)}
                else:
                    body, pay = arms[pos][1], v.v[3]
                    acc.append({"access": "payload-reference", "obtained_reference": pay.ref, "phase": "AnalysisSelection", "reference": v.ref})
                    b = {"activation": act, "analysis_site": place, "analysis_visit": vis, "binder": f"{d}.{o}.b{pos}", "bound_at_prefix": s.commits,
                         "branch_position": pos, "reference": pay.ref, "subject_origin": g.supplier(), "subject_reference": v.ref}
                    env = {**env, b["binder"]: (pay, b)}
                    sel = {"kind": "branch", "position": pos, "binding": b, "body": at(body)}
            else: sel = {"kind": "Q-CaseNone", "reference": s.none.ref}
            s.structure("analysis-select", act, place, **four, accesses=acc, selection=sel, subject_header=v.header(), subject_origin=g.supplier(), subject_reference=v.ref)
            if not inside: return Got(s.none, g.paid, {**place, "activation": act, "origin": "Q-CaseNone", "visit": vis})
            return s.expr(d, body, env, act)
        if t == "call":
            f, kids = node[1], node[2]
            got = s.children(s.args, {**place, "target": f}, d, act, kids, env)
            ps = s.defs[f]["parameters"]
            pre = [{"position": i + 1, "reference": g.val.ref, "paid_event": g.paid, **({"origin": g.origin} if g.origin else {})} for i, g in enumerate(got)]
            fenv = {}
            def stage(n):
                s.acts += 1
                binds = [{"binder": f"{f}.{p}", "bound_by_commit": n, "reference": g.val.ref} for p, g in zip(ps, got)]
                fenv.update({b["binder"]: (g.val, b) for b, g in zip(binds, got)})
                return V("n", 0, None), {"activation": s.acts, "bindings": binds, "definition": f}, {}
            r = s.event(act, d, o, "call", {"child_sites": kids, "formals": [f"{f}.{p}" for p in ps], "target": f}, "call.ordinary", "work", 1, 0, None,
                        {"prepayment": pre}, stage, ops=[g.val for g in got])
            out = s.expr(f, s.defs[f]["root"], fenv, s.acts)
            return Got(out.val, r.paid)
        if t in ("tuple", "case"):
            kids = node[1] if t == "tuple" else [node[3]]
            got = s.children(s.cons, {**place, "event": t}, d, act, kids, env)
            src = {"operands": [s.item(d, kids, j, g, True) for j, g in enumerate(got)]}
            n = len(kids); vs = [g.val for g in got]; refs = [v.ref for v in vs]
            if t == "case": src.update(alternative=node[2], choice=node[1], count=s.choices[node[1]])
            def stage(_):
                v = s.new("t", vs) if t == "tuple" else s.new("c", (node[1], s.choices[node[1]], node[2], vs[0]))
                key = ["tuple", refs] if t == "tuple" else ["case", *v.v[:3], refs[0]]
                return v, {"header": v.header(), "reference": v.ref, "slots": refs}, {"formed": v.ref, "key": key}
            return s.event(act, d, o, t, src, t + ".form", "paired", sum(v.h for v in vs) + n + 1, n + 1, None, {"arity": n, "contribution_reads": s.contrib(got)}, stage, ops=vs)
        name = node[1] if t == "prim" else t
        kids = node[2] if t == "prim" else node[1:]
        got = s.children(s.prims, {**place, "event": name}, d, act, kids, env)
        vs = [g.val for g in got]; refs = [v.ref for v in vs]
        src = {"operands": [s.item(d, kids, j, g, True) for j, g in enumerate(got)]}
        KIND = {"n": "natural", "t": "tuple", "c": "case"}
        heads = [{"access": "operand-header", "contribution": v.h, "kind": KIND[v.k], "phase": "Quote", "position": i + 1, "reference": v.ref,
                  **({"width": v.h} if v.k == "n" else {}), **({"arity": len(v.v)} if v.k == "t" and t == "length" else {})} for i, v in enumerate(vs)]
        quote = {"operand_headers": heads}
        chose = {"chose": s.none.ref}
        go = lambda row, kind, w, c, stage, **k: s.event(act, d, o, name, src, row, kind, w, c, k.pop("S", None), quote, stage, ops=vs, **k)
        if t == "length":
            v = vs[0]
            if v.k != "t":
                return go("length.wrong-kind", "work", v.h + 1, 0, lambda n: (s.none, {"accesses": [], "reference": s.none.ref, "route": "wrong-kind",
                                                                                      "result_source": {"kind": "admitted-none", "reference": s.none.ref}}, chose))
            j = len(v.v)
            def stage(_):
                r = s.new("n", j)
                return r, {"accesses": [], "arity": j, "reference": r.ref, "result_source": {"kind": "arity", "reference": r.ref}, "route": "tuple", "width": bits(j)}, \
                    {"formed": r.ref, "key": ["natural", str(j)]}
            return go("length.tuple", "paired", 1 + bits(j), bits(j), stage)
        if t == "get":
            v, i = vs
            if v.k != "t" or i.k != "n":
                return go("get.wrong-kind", "work", v.h + i.h + 1, 0, lambda n: (s.none, {"accesses": [], "reference": s.none.ref, "route": "wrong-kind",
                                                                                "result_source": {"kind": "admitted-none", "reference": s.none.ref}}, chose))
            j = len(v.v); inr = i.v < j
            check = {"accesses": [{"access": "index-value", "phase": "PositionCheck", "position": 2, "reference": i.ref, "value": i.v}] if j >= 1 and i.h <= bits(j) else [],
                     "arity": j, "in_range": inr, "index": i.ref, "tuple": v.ref}
            def stage(_):
                r = v.v[i.v] if inr else s.none
                return r, {"accesses": [{"access": "field-slot", "index": i.v, "obtained_reference": r.ref, "phase": "Stage", "position": 1, "reference": v.ref}] if inr else [],
                           "reference": r.ref, "result_source": {"kind": "field-slot" if inr else "admitted-none", "reference": r.ref},
                           "route": "in-range" if inr else "out-of-range"}, {"chose": r.ref}
            return go(["get.inside", "get.outside"], "work", 2 + i.h, 0, stage, check=check)
        l, r = vs
        member = {"add": "natural_add_price", "sub": "natural_sub_price", "compare": "b8_price"}.get(name, "e4_price")
        if l.k != "n" or r.k != "n":
            if name in ("add", "sub"): member = f"wrong_kind_{name}_price"
            row = name + ".wrong-kind"
            quote[member] = {"R": 0, "T": 0, "alpha": l.h + r.h, "contributions": [l.h, r.h], "gamma": 1, "route": row if name in SEVEN else "wrong-kind"}
            return go(row, "work", l.h + r.h + 1, 0, lambda n: (s.none, {"construction": 0, "reference": s.none.ref}, chose), prim=True)
        x, y = l.v, r.v; a, b = bits(x), bits(y)
        row, kind, q, w, S = price(name, x, y, s.W)
        if name == "divmod": q["divisor_classification"]["reference"] = r.ref
        quote[member] = q
        if name == "shr" and b > bits(a): quote["header_size"] = {"basis": "headers", "construction": 1, "size_pass": "unreached"}
        def rng(rs): return [{"position": k, "first": f, "last": z, "sweep": sw, "reference": refs[k - 1]} for k, f, z, sw in rs]
        if name == "compare":
            def stage(_):
                v = s.new("c", ("order", 3, 0 if x < y else 1 if x == y else 2, s.empty))
                if a != b: wit = {"digit_ranges": [], "method": "width", "widths": [a, b]}
                else:
                    f = bits(x ^ y) - 1 if x != y else None
                    wit = {"digit_ranges": rng([(k, a - 1, f or 0, "compare") for k in (1, 2)]), "first_difference": f, "method": "digits"}
                return v, {"construction": 2, "header": v.header(), "order_witness": wit, "payload_source": {"kind": "admitted-empty-tuple", "reference": s.empty.ref},
                           "reference": v.ref, "slots": [s.empty.ref]}, {"formed": v.ref, "key": ["case", *v.v[:3], s.empty.ref]}
            return go(row, "paired", w, S, stage, prim=True)
        if row == "divmod.zero":
            def stage(_):
                z = V("n", 0, ["canonical", "natural-zero"])
                v = s.new("t", [z, l])
                return v, {"construction": 3, "header": v.header(), "reference": v.ref, "slots": [z.ref, l.ref],
                           "slot_origins": [{"reference": z.ref, "source": "descriptor-canonical-zero"}, {"reference": l.ref, "source": "obtained-dividend"}]}, \
                    {"formed": v.ref, "key": ["tuple", [z.ref, l.ref]]}
            return go(row, kind, w, 3, stage, prim=True)
        box = {}
        def size():
            if name == "divmod":
                qr = divmod(x, y); wd = {"quotient": bits(qr[0]), "remainder": bits(qr[1])}
                box.update(res=qr, c=3 + bits(qr[0]) + bits(qr[1]), widths=wd)
            else: box.update(res=result(name, x, y)); box["c"] = bits(box["res"])
            sp, em = ranges(name, row, x, y, box["c"], box["res"][0] if name == "divmod" else None)
            box["em"] = rng(em)
            return box["c"], None if sp is None else {"digit_ranges": rng(sp), **({"widths": box["widths"]} if name == "divmod" else {})}
        def stage(_):
            dig = lambda n: bin(n)[2:]
            if name != "divmod":
                v = s.new("n", box["res"])
                return v, {"binary_digits": dig(v.v), "digit_ranges": box["em"], "natural": v.v, "reference": v.ref, "width": bits(v.v)}, {"formed": v.ref, "key": ["natural", str(v.v)]}
            if FAULT == "names": rr, qq = s.new("n", box["res"][1]), s.new("n", box["res"][0])
            else: qq, rr = s.new("n", box["res"][0]), s.new("n", box["res"][1])
            v = s.new("t", [qq, rr])
            return v, {"construction": box["c"], "digit_ranges": box["em"], "header": v.header(), "reference": v.ref, "slots": [qq.ref, rr.ref], "widths": box["widths"],
                       "natural_stages": [{"binary_digits": dig(z.v), "natural": z.v, "reference": z.ref, "role": ro, "width": bits(z.v)} for z, ro in ((qq, "quotient"), (rr, "remainder"))]}, \
                {"parts": [[qq.v, qq.ref], [rr.v, rr.ref]], "formed": v.ref, "key": ["tuple", [qq.ref, rr.ref]]}
        if kind == "paired": size()
        return go(row, kind, w, None if kind == "sized" else S, stage, S=S, size=size, prim=True)

    def run(s):
        entry, e = s.d["program"]["entry"], {}
        p = s.defs[entry]["parameters"][0]
        res = stop = None
        def stage(n):
            b = {"binder": f"{entry}.{p}", "bound_by_commit": n, "reference": s.offered.ref}
            e[b["binder"]] = (s.offered, b)
            return s.offered, {"activation": 1, "bindings": [b], "definition": entry}, {}
        try:
            s.event(None, entry, "entry", "entry", {"binder": f"{entry}.{p}", "handle": s.d["offered"][0], "reference": s.offered.ref}, "top.entry", "work", 1, 0, None, {},
                    stage, ops=[s.offered], newact=1)
            res = s.expr(entry, s.defs[entry]["root"], e, 1).val
        except Stop as x:
            stop = x.stop
            for act, place, four in reversed(s.open): s.structure("analysis-subject-cut", act, place, **four, stop=stop)
        proj = {"later_readable_state": {}, "public_actions": []}
        acc = []
        if res is not None:
            def walk(v):
                acc.append({"access": "natural-payload" if v.k == "n" else "construction-header", "phase": "Projection", "reference": v.ref})
                if v.k != "n":
                    for i, z in enumerate(v.slots()):
                        acc.append({"access": "construction-slot", "obtained_reference": z.ref, "phase": "Projection", "position": i + 1, "reference": v.ref})
                        walk(z)
            walk(res)
            proj["result"] = res.shown()
            s.end = {"kind": "return", "result": proj["result"], "reads": [[r["access"], r["reference"], r.get("obtained_reference"), None] for r in acc]}
        else: proj["stop"] = {"axis": stop["axis"]} if "axis" in stop else {"cause": stop["cause"]}
        s.sample = s.sample or [[0, 0], [s.W, s.C]]
        private = "".join(dumps(l) + "\n" for l in s.lines)
        def last(o):
            pr = dict(proj)
            if o != "ordinary": pr.update(selected_debit=s.sample[0], available=s.sample[1])
            return dumps({**s.head("public-projection"), "observer": o, "private_projection_accesses": [{**r, "observer": o} for r in acc], "projection": pr}) + "\n"
        s.record = {"ordinary": (private + last("ordinary")).encode(),
                    "linked-exact": (private.replace('"observer":"ordinary"', '"observer":"linked-exact"') + last("linked-exact")).encode()}
        run = {"names_in_order": True, "events": s.short, "end": s.end, "balances": [s.W, s.C]}
        s.lean = {"start": s.d["start"], "ordinary": {"run": run}, "linked-exact": {"sample": s.sample}}
        return s
