"""Part 2, first freeze: the run itself (values, names, prices, visits, activations, checks, endings), page only.
Gives facts, not record shapes. Shapes come in desk.py after the first freeze."""
import sys, json
from front import *

sys.setrecursionlimit(100000)


class Node:
    __slots__ = ("name", "kind", "nat", "kids", "choice", "count", "j")

    def __init__(s, name, kind, nat=None, kids=(), choice=None, count=None, j=None):
        s.name, s.kind, s.nat, s.kids, s.choice, s.count, s.j = name, kind, nat, kids, choice, count, j


def h(v):
    return bits(v.nat) if v.kind == "natural" else 1


class Got:
    """an obtained reference: value, origin (paid Commit or structural), and the Commit that supplies a call argument"""
    __slots__ = ("v", "paid", "none", "supply")

    def __init__(s, v, paid=None, none=None, supply=None):
        s.v, s.paid, s.none = v, paid, none
        s.supply = paid if supply is None else supply


class End(Exception):
    def __init__(s, kind, info):
        s.kind, s.info = kind, info


def store(x):
    """starting names: every catalogue natural, the rooted compounds, the two constants"""
    val, nodes = x.val, {}

    def node(l):
        if l in nodes:
            return nodes[l]
        v = val[l]
        if v[0] == "n":
            r = Node(["canonical", "natural-zero"] if v[1] == 0 else l, "natural", nat=v[1])
        elif v[0] == "t":
            r = Node(l, "tuple", kids=tuple(node(z) for z in v[1]))
        else:
            r = Node(l, "case", kids=(node(v[4]),), choice=v[1], count=v[2], j=v[3])
        nodes[l] = r
        return r
    rooted, stack = set(), list(x.d["builtin_pool"])
    stack.append(x.d["admissions"][x.d["offered"][0]])
    for df in x.defs.values():
        stack += [n[1] for n in df["sites"].values() if n[0] == "literal"]
    while stack:
        l = stack.pop()
        if l in rooted:
            continue
        rooted.add(l)
        v = val[l]
        stack += [] if v[0] == "n" else (list(v[1]) if v[0] == "t" else [v[4]])
    empty = none = None
    for l in rooted:
        if val[l] == ("t", ()):
            empty = node(l)
    if empty is None:
        empty = Node(["builtin", "empty-tuple"], "tuple")
    for l in rooted:
        v = val[l]
        if v[0] == "c" and v[1:4] == ("option", 2, 0) and val[v[4]] == ("t", ()):
            none = node(l)
    if none is None:
        none = Node(["builtin", "none"], "case", kids=(empty,), choice="option", count=2, j=0)
    zero = any(v == ("n", 0) for v in val.values())
    return node, empty, none, zero


def possible(op, a, b):
    """E3-b: possible widths of the result, as a set"""
    m = max(a, b)
    if op == "add":
        return [a + 1] if a == b >= 2 else [m, m + 1]
    if a < b:
        return [1]
    if a == b:
        return list(range(1, max(1, a - 1) + 1))
    if a == b + 1:
        return list(range(1, a + 1))
    return [a - 1, a]


class Run:
    def __init__(s, x, observer):
        s.x, s.observer = x, observer
        s.W, s.C = x.d["grant"]["W"], x.d["grant"]["C"]
        s.paid = [0, 0]
        s.commits = 0
        s.formed = 0
        s.acts = 0
        s.visits = {}
        s.node, s.empty, s.none, s.zero = store(x)
        s.sel = tuple(x.d["selection"]) if observer == "linked-exact" else None
        s.sample = None
        s.log = []

    def visit(s, dn, o):
        s.visits[dn, o] = s.visits.get((dn, o), 0) + 1
        return s.visits[dn, o]

    def lack(s, req):
        return [max(0, req[0] - s.W), max(0, req[1] - s.C)]

    def host(s, dn, o, v, act, phase, out):
        hk = s.x.hook
        if hk and hk[0] == (dn, o, v) and hk[1] == phase:
            e = dict(what="HostStop", site=dn + "." + o, visit=v, activation=act, after=phase, cause=hk[2], outstanding=out,
                     prefix=s.commits, pair=list(s.paid))
            s.log.append(e)
            raise End("stop", {"cause": hk[2]})

    def event(s, dn, o, act, row, w, c, effect, sizing=None):
        """one priced site whose operands have returned. c is a number, or None with sizing=(op,a,b,exact)"""
        v = s.visit(dn, o)
        s.host(dn, o, v, act, "before-quote", [0, 0])
        e = dict(what="event", site=dn + "." + o, visit=v, activation=act, row=row, prefix=s.commits, avail=[s.W, s.C])
        s.log.append(e)
        if sizing:
            op, a, b, exact = sizing
            if w > s.W:
                S = possible(op, a, b)
                D = sorted({max(0, z - s.C) for z in S})
                e.update(refused="work", quote=[w, None], requested=[w, S[0] if len(S) == 1 else None],
                         deficits=[w - s.W, D[0] if len(D) == 1 else None], widths=S)
                raise End("cut", {"axis": "W"})
            if exact > s.C:
                e.update(refused="construction", quote=[w, None], requested=[w, exact], deficits=[0, exact - s.C])
                raise End("cut", {"axis": "C"})
            c = exact
            e["quote"] = [w, None]
        else:
            e["quote"] = [w, c]
        e["requested"] = [w, c]
        if w > s.W or c > s.C:
            ax = "W" if w > s.W else "C"
            e.update(refused="work" if ax == "W" else "construction", deficits=s.lack([w, c]))
            raise End("cut", {"axis": ax})
        if s.x.hook and s.x.hook[0] == (dn, o, v) and s.x.hook[1] == "hold":
            s.log.pop()
            s.host(dn, o, v, act, "hold", [w, c])
        s.W -= w
        s.C -= c
        s.paid[0] += w
        s.paid[1] += c
        s.commits += 1
        r = effect()
        e.update(debit=[w, c], commit=s.commits, after=[s.W, s.C], reference=r.name if r is not None else None)
        if s.sel == (dn, o, v):
            s.sample = ([w, c], [s.W, s.C])
        s.host(dn, o, v, act, "commit", [0, 0])
        return Got(r, s.commits)

    def form(s, **k):
        s.formed += 1
        return Node(["formed", s.formed], **k)

    # ---- evaluation; env: binder -> Got-like value
    def ev(s, dn, o, env, act):
        node = s.x.defs[dn]["sites"][o]
        k = node[0]
        if k == "local":
            v = env[s.x.resolved[dn, o]]
            return s.event(dn, o, act, "local.read", 1, 0, lambda: v)
        if k == "literal":
            return s.event(dn, o, act, "literal.read", 1, 0, lambda: s.node(node[1]))
        if k == "let":
            g = s.ev(dn, node[1], env, act)
            s.log.append(dict(what="let-extension", site=dn + "." + o, activation=act, prefix=s.commits, reference=g.v.name,
                              origin=g.paid, none=g.none))
            return s.ev(dn, node[2], {**env, ("let", dn, o): g.v}, act)
        if k == "case_of":
            v = s.visit(dn, o)
            who = dict(site=dn + "." + o, visit=v, activation=act)
            s.log.append(dict(what="analysis-enter", prefix=s.commits, **who))
            try:
                g = s.ev(dn, node[1], env, act)
            except End as z:
                if z.kind != "failure":
                    s.log.append(dict(what="analysis-subject-cut", **who))
                raise
            q = g.v
            rec = dict(what="analysis-select", prefix=s.commits, reference=q.name, origin=g.paid, none=g.none, **who)
            s.log.append(rec)
            if q.kind == "case" and q.choice == node[2]:
                for i, (j, body) in enumerate(node[3]):
                    if j == q.j:
                        rec["selection"] = ["branch", i]
                        return s.ev(dn, body, {**env, ("branch", dn, o, i): q.kids[0]}, act)
                rec["selection"] = ["else"]
                return s.ev(dn, node[4], env, act)
            rec["selection"] = ["Q-CaseNone"]
            return Got(s.none, None, [dn + "." + o, v, act], g.supply)
        if k == "call":
            return s.call(dn, o, node, env, act)
        gs = [s.ev(dn, q, env, act) for q in children(node)]
        vs = [g.v for g in gs]
        if k == "tuple":
            return s.event(dn, o, act, "tuple.form", sum(map(h, vs)) + len(vs) + 1, len(vs) + 1,
                           lambda: s.form(kind="tuple", kids=tuple(vs)))
        if k == "case":
            r, n = s.x.resolve(node[1])
            return s.event(dn, o, act, "case.form", h(vs[0]) + 2, 2,
                           lambda: s.form(kind="case", kids=(vs[0],), choice=node[1], count=n, j=node[2]))
        if k == "length":
            if vs[0].kind == "tuple":
                j = len(vs[0].kids)
                return s.event(dn, o, act, "length.tuple", 1 + bits(j), bits(j), lambda: s.form(kind="natural", nat=j))
            return s.event(dn, o, act, "length.wrong-kind", h(vs[0]) + 1, 0, lambda: s.none)
        if k == "get":
            t, i = vs
            if t.kind == "tuple" and i.kind == "natural":
                if i.nat < len(t.kids):
                    return s.event(dn, o, act, "get.inside", 2 + bits(i.nat), 0, lambda: t.kids[i.nat])
                return s.event(dn, o, act, "get.outside", 2 + bits(i.nat), 0, lambda: s.none)
            return s.event(dn, o, act, "get.wrong-kind", h(t) + h(i) + 1, 0, lambda: s.none)
        op = node[1]
        a, b = vs
        if a.kind != "natural" or b.kind != "natural":
            return s.event(dn, o, act, op + ".wrong-kind", h(a) + h(b) + 1, 0, lambda: s.none)
        A, B = bits(a.nat), bits(b.nat)
        m, p = max(A, B), bits(2 * (A + B + 2))
        if op == "compare":
            row = "compare.same-width" if A == B else "compare.different-width"
            j = 0 if a.nat < b.nat else (1 if a.nat == b.nat else 2)
            return s.event(dn, o, act, row, A + B + 3 + 4 * p + (1 + 2 * m if A == B else 1), 2,
                           lambda: s.form(kind="case", kids=(s.empty,), choice="order", count=3, j=j))
        z = a.nat + b.nat if op == "add" else max(a.nat - b.nat, 0)
        w = A + B + (m + 1 if op == "add" else A) + 4 * p + 2 * (m + 1)
        return s.event(dn, o, act, op + ".natural", w, None, lambda: s.form(kind="natural", nat=z), sizing=(op, A, B, bits(z)))

    def call(s, dn, o, node, env, act):
        gs = [s.ev(dn, q, env, act) for q in node[2]]
        sup = [g.supply for g in gs]
        assert len(set(sup)) == len(sup) and None not in sup
        f = node[1]
        df = s.x.defs[f]
        ruled = "rules" in df
        fresh = s.acts + 1

        def bind():
            s.acts += 1
        s.supplies = sup
        try:
            g = s.event(dn, o, act, "call.ordinary", 1, 0, bind)
        except End as z:
            if ruled and z.kind == "cut":
                s.log.append(dict(what="rule-selection", selection="unreached", site=dn + "." + o))
            raise
        me = g.paid
        vs = [q.v for q in gs]
        if not ruled:
            r = s.ev(f, df["root"], {("param", f, p): v for p, v in zip(df["parameters"], vs)}, fresh)
            return Got(r.v, r.paid, r.none, me)
        rejected = []
        for i, rule in enumerate(df["rules"]):
            sub, bad = {}, None
            for pi, (p, v) in enumerate(zip(rule["patterns"], vs), 1):
                depth = 0
                while bad is None:
                    if p[0] == "var":
                        sub["rule", f, i, p[1]] = v
                        break
                    if v.kind != "case":
                        bad = [i, pi, depth, "non-case"]
                    elif (v.choice, v.j) != (p[1], p[2]):
                        bad = [i, pi, depth, "different-tag"]
                    elif not p[3]:
                        q = v.kids[0]
                        if q.kind != "tuple" or q.kids:
                            bad = [i, pi, depth + 1, "non-empty-payload"]
                        break
                    else:
                        p, v, depth = p[3][0], v.kids[0], depth + 1
                if bad:
                    break
            if bad:
                rejected.append(bad)
                continue
            s.log.append(dict(what="rule-selection", selection="matched", site=dn + "." + o, rule=i, rejected=rejected))
            r = s.ev(f, rule["body"], sub, fresh)
            return Got(r.v, r.paid, r.none, me)
        s.log.append(dict(what="rule-selection", selection="unmatched", site=dn + "." + o, rejected=rejected))
        raise End("failure", (f, vs))

    def run(s):
        dn = s.x.prog["entry"]
        v = s.node(s.x.d["admissions"][s.x.d["offered"][0]])

        def enter():
            s.acts += 1
            return v
        try:
            s.event(dn, "entry", None, "top.entry", 1, 0, enter)
            df = s.x.defs[dn]
            r = s.ev(dn, df["root"], {("param", dn, df["parameters"][0]): v}, 1)
            return "return", r.v
        except End as z:
            return z.kind, z.info


def text(v):
    if v.kind == "natural":
        return str(v.nat)
    if v.kind == "tuple":
        return "⟨" + ",".join(map(text, v.kids)) + "⟩"
    return "%s.%d(%s)" % (v.choice, v.j, text(v.kids[0]))


def shown(v):
    return v.nat if v.kind == "natural" else text(v)


def answer(raw, observer):
    """facts of one purchase"""
    try:
        x = check(raw)
    except DocError as z:
        return dict(ending="document-error", exit=2, why=str(z))
    gs = grounds(x, observer)
    if len(gs) > 1:
        return dict(ending="several-grounds", exit=2, count=len(gs), causes=[g["cause"] for g in gs])
    lab = {"batch": x.d["batch"], "start": x.d["start"], "observer": observer}
    if gs:
        g = dict(gs[0])
        g.update(detail=g["cause"], phase="pre-entry", subject={"kind": "program", "program": x.d["context"]["program"]})
        return dict(ending="report", exit=0, cause=g["cause"], record=canon(dict(lab, kind="pre-entry", report=g)) + "\n")
    q = screen(x)
    if q:
        return dict(ending="screen", exit=2, at=list(q))
    r = Run(x, observer)
    kind, info = r.run()
    out = dict(ending=kind, exit=0, paid=r.paid, commits=r.commits, final=[r.W, r.C], log=r.log)
    if kind == "return":
        out["result"] = shown(info)
    elif kind == "failure":
        out["failure"] = {"definition": info[0], "arguments": [shown(v) for v in info[1]]}
    else:
        out["stop"] = info
    if observer == "linked-exact":
        out["linked"] = r.sample or ([0, 0], [r.W, r.C])
    return out
