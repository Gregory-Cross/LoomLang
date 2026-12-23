"""Own small model of edition 3 (a3b-pair) with a store account, written for the review of result 0380.
One flat machine: a list K of open continuations, no recursion of the host. Last position is NOT read from the text here: a call is
in last position when everything K holds for its activation is the release of bindings. The static flag is computed apart and compared.
arm: none (only self calls replaced), scc, all.  hold: scope (bindings live to the end) or last (released once no longer readable).
names: fresh (every formation is a new thing) or shared (equal contents are one thing, paid in store only when not live).
fault: planted errors, see faults()."""
from collections import Counter
bits = lambda n: max(1, n.bit_length())
class Stop(Exception): pass
class V:
    __slots__ = ("kind", "data", "name", "cost", "key")
    def __init__(s, kind, data, name, cost, key): s.kind, s.data, s.name, s.cost, s.key = kind, data, name, cost, key
    def kids(s): return s.data if s.kind == "tuple" else (s.data[2],) if s.kind == "case" else ()
    def h(s): return bits(s.data) if s.kind == "nat" else 1
def show(v):
    if v.kind == "nat": return str(v.data)
    if v.kind == "tuple": return "⟨" + ",".join(map(show, v.data)) + "⟩"
    return "%s.%d(%s)" % (v.data[0], v.data[1], show(v.data[2]))
def kids(a):
    op = a[0]
    return a[2] if op in ("call", "prim") else a[1] if op == "tuple" else [a[3]] if op == "case" else a[1:] if op in ("length", "get") else []
def pvars(p): return 1 if p[0] == "var" else sum(map(pvars, p[3]))
def roots(d): return [d["root"]] if "root" in d else [r["body"] for r in d["rules"]]
def static(defs):
    """rooms, last-position call sites, last-call graph, components; one visit per written site."""
    rooms, last, G = {}, set(), {n: set() for n in defs}
    for n, d in defs.items():
        S, memo = d["sites"], {}
        def r(s):
            if s in memo: return memo[s]
            a = S[s]
            if a[0] in ("local", "literal"): x = 1
            elif a[0] == "let": x = max(r(a[1]), 1 + r(a[2]))
            elif a[0] == "case_of": x = max([r(a[1])] + [1 + r(b) for _, b in a[3]] + ([r(a[4])] if a[4] is not None else []))
            else: x = max([1] + [i + r(c) for i, c in enumerate(kids(a))])
            memo[s] = x; return x
        body = r(d["root"]) if "root" in d else max((sum(map(pvars, q["patterns"])) + r(q["body"]) for q in d["rules"]), default=0)
        rooms[n] = 1 + len(d["parameters"]) + body
        todo = list(roots(d))
        while todo:
            s = todo.pop(); a = S[s]
            if a[0] == "let": todo.append(a[2])
            elif a[0] == "case_of": todo += [b for _, b in a[3]] + ([a[4]] if a[4] is not None else [])
            elif a[0] == "call": last.add((n, s)); G[n].add(a[1])
    reach = {}
    for n in G:
        seen, st = {n}, [n]
        while st:
            for m in G[st.pop()]:
                if m not in seen: seen.add(m); st.append(m)
        reach[n] = seen
    return rooms, last, G, {n: frozenset(m for m in reach[n] if n in reach[m]) for n in G}
class Act:
    __slots__ = ("name", "aid", "size", "env", "ops", "params", "made", "inc", "chain")
class Machine:
    def __init__(s, doc, arm="all", hold="scope", names="fresh", L=None, fault=None):
        s.doc, s.arm, s.hold, s.names, s.L, s.fault = doc, arm, hold, names, L, fault
        s.defs = doc["program"]["definitions"]; s.rooms, s.last, s.G, s.comp = static(s.defs)
        if fault == "group-reserve": s.rooms = {n: max(s.rooms[m] for m in s.comp[n]) for n in s.rooms}
        s.W, s.C = doc["grant"]["W"], doc["grant"]["C"]; s.gW, s.gC = s.W, s.C
        s.E = s.aid = 0; s.vis = Counter(); s.avis = Counter(); s.table = {}; s.n = 0; s.pool = {}; s.acts = []; s.K = []
        s.trace = []; s.occ = []; s.peak = s.need = 0; s.maxR = 0; s.turns = Counter(); s.end = None; s.maxV = 0; s.livechecks = 0
        for k in doc["pool"]: s.seed(k)
        # only naturals and what a root reaches keep their catalogue name (E3-c: "every catalogue natural and the rooted compound closure")
        st = [s.pool[k] for k in list(doc["builtin_pool"]) + [doc["admissions"].get(h) for h in doc["offered"]] + [x[1] for d in s.defs.values() for x in d["sites"].values() if x[0] == "literal"] if k is not None]
        st += [s.pool[s.label(["case", "option", 2, 0])]]; rooted = set()
        while st: v = st.pop(); rooted.add(v.key); st += v.kids()
        s.table = {k: v for k, v in s.table.items() if k[0] == "nat" or k in rooted}
        s.none = s.pool[s.label(["case", "option", 2, 0])]; s.empty = s.none.data[2]
        sc = doc["context"]["schedule"]; s.sched = (tuple(sc["selection"]), sc["after"]) if isinstance(sc, dict) else None
    def label(s, want):
        for k, x in s.doc["pool"].items():
            if isinstance(x, list) and x[:4] == want: return k
    def seed(s, k):
        if k in s.pool: return s.pool[k]
        x = s.doc["pool"][k]
        if isinstance(x, int): v = ("nat", x, ("nat", x))
        elif x[0] == "tuple": t = tuple(s.seed(j) for j in x[1]); v = ("tuple", t, ("tuple",) + tuple(q.name for q in t))
        else: q = s.seed(x[4]); v = ("case", (x[1], x[3], q), ("case", x[1], x[3], q.name))
        name = ("canonical",) if v[2] == ("nat", 0) else k
        s.pool[k] = o = V(v[0], v[1], name, 0, v[2]); s.table[v[2]] = o; return o
    # ---- account
    def roots_(s): return [v for a in s.acts for v, _ in list(a.env.values()) + a.params + a.ops]
    def liveset(s):
        seen, st = {}, s.roots_()
        while st:
            v = st.pop()
            if id(v) not in seen: seen[id(v)] = v; st += v.kids()
        return seen
    def account(s): return sum(v.cost for v in s.liveset().values()), sum(a.size for a in s.acts)
    def fit(s):
        for a in s.acts: assert 1 + len(a.env) + len(a.params) + len(a.ops) <= a.size, ("room too small", a.name)
    # ---- one paid event
    def event(s, act, d, site, w, c, room=0, made=None, prepaid=None):
        s.vis[d, site] += 1; v = s.vis[d, site]; Vq, Rq = s.account(); aid = act.aid if act else None
        pend = sorted((k[1].aid, k[1].name, k[2], len(k[4]) + 1) for k in s.K if k[0] == "kids")
        def out(phase, name=None):
            s.trace.append((d, site, v, aid, phase, (w, c) if phase in ("Commit", "CommitStop") else (0, 0), name, prepaid, pend))
        hit = lambda ph: s.sched == ((d, site, v), ph)
        if hit("before-quote"): out("HostStop"); s.end = ("stop", "host"); raise Stop
        if w > s.W: out("Refused"); s.end = ("stop", "work"); raise Stop
        if c > s.C: out("Refused"); s.end = ("stop", "construction"); raise Stop
        obj, g = None, room
        if made:
            key = made[2]; old = s.table.get(key)
            if s.names == "shared" and old is not None: obj = old; g = 0 if id(old) in s.liveset() else old.cost
            else: g = c
        s.need = max(s.need, Vq + Rq + g)
        if g and s.L is not None and Vq + Rq + g > s.L: s.end = ("stop", "live"); s.occ.append((Vq, Rq, g)); raise Stop
        s.livechecks += g > 0
        if hit("hold"): out("HostStop"); s.end = ("stop", "host"); raise Stop
        s.W -= w; s.C -= c; s.E += 1; s.occ.append((Vq, Rq, g)); s.peak = max(s.peak, Vq + Rq + g); s.maxR = max(s.maxR, Rq + room); s.maxV = max(s.maxV, Vq + g - room)
        name = None
        if made:
            old = s.table.get(made[2])
            if old is None: s.n += 1; nm = ("formed", s.n)
            else: nm = old.name
            if obj is None: obj = V(made[0], made[1], nm, c, made[2])
            s.table.setdefault(made[2], obj); name = nm
        s.obj = obj
        if hit("commit"): out("CommitStop", name); s.end = ("stop", "host"); raise Stop
        out("Commit", name); return obj
    # ---- which bindings can still be read by this activation: from K and the current expression, not from a precomputed table
    def readable(s, act, cur):
        S = s.defs[act.name]["sites"]; out, st = set(), [cur] if cur else []
        for k in reversed(s.K):
            if k[0] == "ret" and k[4] is act: break
            if k[0] == "let": st.append(k[3])
            elif k[0] == "subject": a = S[k[2]]; st += [b for _, b in a[3]] + ([a[4]] if a[4] is not None else [])
            elif k[0] == "kids": st += k[3][len(k[4]):]
        while st:
            a = S[st.pop()]
            if a[0] == "local": out.add(a[1])
            elif a[0] == "let": st += a[1:]
            elif a[0] == "case_of": st += [a[1]] + [b for _, b in a[3]] + ([a[4]] if a[4] is not None else [])
            else: st += kids(a)
        return out
    def trim(s, act, cur):
        if s.hold == "last":
            keep = s.readable(act, cur)
            for b in [b for b in act.env if b not in keep]: del act.env[b]
    def open(s, name, args, size, made, inc):
        a = Act(); s.aid += 1; a.name, a.aid, a.size, a.env, a.ops, a.params, a.made, a.inc, a.chain = name, s.aid, size, {}, [], list(args), made, inc, [name]
        return a
    def match(s, p, v, pay, env):
        if p[0] == "var": env[p[1]] = (v, pay); return True
        if v.kind != "case" or (v.data[0], v.data[1]) != (p[1], p[2]): return False
        q = v.data[2]
        return s.match(p[3][0], q, pay, env) if p[3] else q.kind == "tuple" and not q.data
    def body(s, a):
        d = s.defs[a.name]
        if "root" in d:
            a.env = {a.name + "." + p: x for p, x in zip(d["parameters"], a.params)}; a.params = []; s.trim(a, d["root"]); return d["root"]
        for j, r in enumerate(d["rules"]):
            env = {}
            if all([s.match(p, v, pay, env) for p, (v, pay) in zip(r["patterns"], a.params)]):
                s.trace.append(("rule", a.name, a.aid, "matched", j)); a.env = {"%s.r%d.%s" % (a.name, j, x): y for x, y in env.items()}; s.fit()
                if s.hold == "last": a.params = []
                s.trim(a, r["body"]); return r["body"]
        s.trace.append(("rule", a.name, a.aid, "unmatched", None)); s.end = ("failure", a.name, tuple(show(v) for v, _ in a.params)); raise Stop
    def is_last(s, act):
        for k in reversed(s.K):
            if k[0] == "ret" and k[4] is act: return True
            if k[0] == "pop": continue
            if s.fault == "initializer" and k[0] == "let": continue
            return False
        return True
    def run(s, cap=200000):
        try: s.go(cap)
        except Stop: pass
        return s
    def go(s, cap):
        e = s.doc["program"]["entry"]; x = s.pool[s.doc["admissions"][s.doc["offered"][0]]]
        s.event(None, e, "entry", 1, 0, s.rooms[e]); act = s.open(e, [(x, 1)], s.rooms[e], None, None); s.acts.append(act); cur = s.body(act)
        K = s.K; val = None
        for _ in range(cap):
            s.fit()
            if cur is not None:
                S = s.defs[act.name]["sites"]; a = S[cur]; op = a[0]
                if op in ("local", "literal"):
                    v, _p = act.env[a[1]] if op == "local" else (s.pool[a[1]], 0)
                    s.event(act, act.name, cur, 1, 0); val = (v, s.E); cur = None; continue
                if op == "let": K.append(("let", act, cur, a[2])); cur = a[1]; continue
                if op == "case_of":
                    s.avis[act.name, cur] += 1; s.trace.append(("enter", act.name, cur, s.avis[act.name, cur], act.aid)); K.append(("subject", act, cur, s.avis[act.name, cur])); cur = a[1]; continue
                K.append(("kids", act, cur, kids(a), [])); val = None
            else:  # deliver val to the top continuation
                if not K: act.env = {}; s.end = ("result", show(val[0])); return
                k = K.pop()
                if k[0] == "ret":
                    s.acts.pop(); act = k[1]; val = (val[0], k[3] if s.fault != "producer" else val[1]); continue
                act = k[1]
                if k[0] == "pop":
                    act.env.pop(k[2], None); continue
                if k[0] == "let":
                    b = act.name + "." + k[2]; s.trace.append(("bind", act.name, k[2], act.aid)); act.env[b] = val; val = None; K.append(("pop", act, b)); cur = k[3]; s.trim(act, cur); continue
                if k[0] == "subject":
                    a = s.defs[act.name]["sites"][k[2]]; v, pay = val; pick = None; val = None
                    if v.kind == "case" and v.data[0] == a[2]:
                        for j, (m, b) in enumerate(a[3]):
                            if m == v.data[1]: pick = ("branch", j); nm = "%s.%s.b%d" % (act.name, k[2], j); act.env[nm] = (v.data[2], pay); K.append(("pop", act, nm)); cur = b
                        if pick is None: pick = ("else", None); cur = a[4]
                    else: pick = ("Q-CaseNone", None); val = (s.none, pay)
                    s.trace.append(("select", act.name, k[2], k[3], act.aid, pick)); s.trim(act, cur); continue
                k[4].append(val); act.ops.append(val); K.append(k); val = None; s.fit()
            k = K[-1]; act = k[1]; a = s.defs[act.name]["sites"][k[2]]; s.trim(act, None)
            if len(k[4]) < len(k[3]): cur = k[3][len(k[4])]; continue
            K.pop(); got = k[4]; site = k[2]; vs = [v for v, _ in got]; m = len(got); op = a[0]; h = [v.h() for v in vs]
            if op == "call":
                t = a[1]; pos = s.is_last(act); st = (act.name, site) in s.last
                if s.fault != "initializer": assert pos == st, "static flag differs from the continuation"
                jump = pos and (t == act.name or s.arm == "all" or s.arm == "scc" and t in s.comp[act.name])
                g = max(0, s.rooms[t] - act.size) if jump else s.rooms[t]; s.turns["jump" if jump else "open"] += 1; s.turns["cross"] += jump and t != act.name
                caller = act.name, site, act.aid; s.event(act, act.name, site, 1, 0, g, prepaid=tuple(p for _, p in got))
                if jump:
                    while K and not (K[-1][0] == "ret" and K[-1][4] is act): K.pop()
                    act.env = {}; act.params = []; new = got
                    if s.fault == "sequential" and m > 1: new = [got[0]] + [got[0]] + got[2:]
                    s.aid += 1; act.aid = s.aid; act.name = t; act.size = s.rooms[t]; act.params = list(new); act.ops = []; act.inc = caller; act.chain.append(t)
                else:
                    del act.ops[len(act.ops) - m:]; b = s.open(t, got, s.rooms[t], None, caller); K.append(("ret", act, site, s.E, b)); s.acts.append(b); act = b
                cur = s.body(act); continue
            w, c, made, res = s.price(op, a, vs, h); o = s.event(act, act.name, site, w, c, made=made)
            del act.ops[len(act.ops) - m:]; val = (o if made else res, s.E); cur = None
        s.end = ("capped",)
    def price(s, op, a, v, h):
        if op == "tuple": n = len(v); return sum(h) + n + 1, n + 1, ("tuple", tuple(v), ("tuple",) + tuple(x.name for x in v)), None
        if op == "case": return h[0] + 2, 2, ("case", (a[1], a[2], v[0]), ("case", a[1], a[2], v[0].name)), None
        if op == "length":
            if v[0].kind != "tuple": return h[0] + 1, 0, None, s.none
            n = len(v[0].data); return 1 + bits(n), bits(n), ("nat", n, ("nat", n)), None
        if op == "get":
            t, i = v
            if t.kind != "tuple" or i.kind != "nat" or i.data >= len(t.data): return h[0] + h[1] + 1, 0, None, s.none
            return 2 + h[1], 0, None, t.data[i.data]
        x, y = v
        if x.kind != "nat" or y.kind != "nat": return h[0] + h[1] + 1, 0, None, s.none
        p, q = h; big = max(p, q); lg = bits(2 * (p + q + 2))
        if a[1] == "compare":
            j = (x.data > y.data) * 2 + (x.data == y.data)
            return p + q + 4 + 4 * lg + (2 * big if p == q else 0), 2, ("case", ("order", j, s.empty), ("case", "order", j, s.empty.name)), None
        n = x.data + y.data if a[1] == "add" else max(0, x.data - y.data); r = big + 1 if a[1] == "add" else p
        return p + q + r + 4 * lg + 2 * (big + 1), bits(n), ("nat", n, ("nat", n)), None
def ref_trace(recs):
    """The same shape read off the evaluator's lines."""
    out, end = [], None; nm = lambda x: ("canonical",) if x == ["canonical", "natural-zero"] else tuple(x) if isinstance(x, list) else x
    for r in recs:
        if r["kind"] == "private-event":
            pend = sorted((p["activation"], p["definition"], p["occurrence"], p["position"]) for q in ("pending_arguments", "pending_construction", "pending_primitives") for p in r.get(q, []))
            t = r["terminal"]; phase = ("CommitStop" if "stop" in t else "Commit") if "commit" in t else "HostStop" if r["phase"] == "HostStop" else "Refused"
            name = prepaid = None
            for f in r["fragments"]:
                if f["phase"] == "Commit" and r["event_debit"][1]: name = nm(f["publication"]["reference"])
                if "prepayment" in f: prepaid = tuple(p["paid_event"]["commit_ordinal"] for p in f["prepayment"])
            if phase == "HostStop" and r["event"] == "call": prepaid = "any"
            out.append((r["definition"], r["occurrence"], r["visit"], r["activation"], phase, tuple(r["event_debit"]), name, prepaid, pend))
        elif r["kind"] == "private-structure":
            t = r["transition"]; d, o = r["definition"], r["occurrence"]
            if t == "let-extension": out.append(("bind", d, o, r["activation"]))
            elif t == "analysis-enter": out.append(("enter", d, o, r["visit"], r["activation"]))
            elif t == "analysis-select": q = r["selection"]; out.append(("select", d, o, r["visit"], r["activation"], (q["kind"], q.get("position"))))
            elif t == "rule-selection" and r["selection"] != "unreached": out.append(("rule", r["target"], r["callee_activation"], r["selection"], r["selected"]["rule"] if r["selection"] == "matched" else None))
        else:
            p = r["projection"]
            if "result" in p: end = ("result", str(p["result"]))
            elif "failure" in p: f = p["failure"]["payload"]; end = ("failure", f["definition"], tuple(str(x) for x in f["arguments"]))
            else: end = ("stop", p["stop"].get("axis", "host"))
    return out, end
def differ(m, want, end):
    if m.end != end: return "end", m.end, end
    for i, (x, y) in enumerate(zip(m.trace, want)):
        if len(y) == 9 and y[7] == "any": x, y = x[:7] + x[8:], y[:7] + y[8:]
        if x != y: return i, x, y
    if len(m.trace) != len(want): return "length", len(m.trace), len(want)
