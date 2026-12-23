"""Evaluator written from the text of DEFINITION.md (0234), rules 1-24. Independent of direct.py, machine.py and program.ml.
run(start, observer) takes a RESOLVED start (see admit.py) and gives one normal record: rows, end, projection.
Remarks 'R<n>' name the rule used. Remarks 'GAP' name a place where the text did not decide; the answer then comes from the pages.
FAULTS is a set of planted faults, for controls only."""
class Stop(Exception):
    def __init__(s, end): s.end = end
class Fail(Exception):
    def __init__(s, end): s.end = end
class TooBig(Exception): pass
def bits(n): return max(1, n.bit_length())                                   # R12
EMPTY = ("t",); OPT = "option"
def drive(gen):
    st, val, exc = [gen], None, None
    while st:
        try:
            x = st[-1].throw(exc) if exc else st[-1].send(val)
            exc = None; st.append(x); val = None
        except StopIteration as e: st.pop(); val, exc = e.value, None
        except (Stop, Fail) as e: st.pop(); exc = e; val = None
    if exc: raise exc
    return val
class Ev:
    def __init__(s, start, faults=()):
        s.p = start; s.F = set(faults); s.rows = []; s.K = tuple(start["grant"]); s.K0 = s.K
        s.vis = {}; s.k = 1; s.act = 1; s.commits = 0; s.used = set(); s.sample = None; s.paid = (0, 0)
        s.N = {}; s.V = {}; s.rv = {}; s.gv = {}
        s.seed()
    # ---- R4: table
    def key(s, lab):
        e = s.p["pool"][lab]
        if isinstance(e, int): return ("n", e)
        if e[0] == "tuple": return ("t",) + tuple(s.label(x) for x in e[1])
        return ("c", e[1], e[2], s.label(e[3]))
    def label(s, lab):
        e = s.p["pool"][lab]
        return ("canonical", "natural-zero") if e == 0 and isinstance(e, int) and "guards" not in s.p else lab   # the b4 route of the guard starts keeps the label
    def put(s, k, name): s.N[k] = name; s.V[name] = k
    def seed(s):
        pool = s.p["pool"]
        for l, e in pool.items():
            if isinstance(e, int): s.put(("n", e), s.label(l))
        seen, todo = set(), [s.p["input"]] + list(s.p["literals"]) + list(s.p["builtin"])
        while todo:
            l = todo.pop()
            if l in seen or isinstance(pool[l], int): continue
            seen.add(l); e = pool[l]; s.put(s.key(l), l); todo += list(e[1]) if e[0] == "tuple" else [e[3]]
        if "seed-every-compound" in s.F:
            for l, e in pool.items():
                if not isinstance(e, int) and s.key(l) not in s.N: s.put(s.key(l), l)
        if EMPTY not in s.N: s.put(EMPTY, ("builtin", "empty-tuple"))
        s.none_key = ("c", OPT, 0, s.N[EMPTY])
        if s.none_key not in s.N: s.put(s.none_key, ("builtin", "none"))
        if "zero-preseeded" in s.F and ("n", 0) not in s.N: s.put(("n", 0), ("canonical", "natural-zero"))
        s.none = s.N[s.none_key]
    def h(s, name):                                                          # R12
        k = s.V[name]; return bits(k[1]) if k[0] == "n" else 1
    def nat(s, name): k = s.V[name]; return k[1] if k[0] == "n" else None
    def size(s, name):
        m = {}; st = [name]
        while st:
            n = st[-1]; k = s.V[n]; kids = k[1:] if k[0] == "t" else k[3:] if k[0] == "c" else (); miss = [c for c in kids if c not in m]
            if miss: st += miss; continue
            st.pop(); m[n] = 1 + sum(m[c] for c in kids)
        return m[name]
    def content(s, name):
        if s.size(name) > 200000: raise TooBig                               # bound of this script: a shared value may print in exponential size
        memo = {}; st = [name]
        while st:
            n = st[-1]; k = s.V[n]
            kids = k[1:] if k[0] == "t" else k[3:] if k[0] == "c" else ()
            miss = [c for c in kids if c not in memo]
            if miss: st += miss; continue
            st.pop(); memo[n] = k[1] if k[0] == "n" else ("t",) + tuple(memo[c] for c in kids) if k[0] == "t" else ("c", k[1], k[2], memo[kids[0]])
        return memo[name]
    # ---- R6-R9: one priced event
    def event(s, d, site, act, op, operands, q, effect, sizer=None, assign=None, extra=None, gtag=None):
        """q=(w,c) known, or (w,None) with sizer=(S, measured). effect(ordinal) publishes and gives (reference name, more)."""
        vk = (d, site); v = s.vis[vk] = s.vis.get(vk, 0) + 1
        row = dict(kind="event", loc=(d, site, v, act), op=op, operands=[list(o) for o in operands], pre=s.K, prefix=s.commits, request=None,
                   deficits=None, phases=[], debit=(0, 0), post=s.K, ordinal=None, result=None, interned=None, assign=None, S=None, measured=None)
        row.update(extra or {}); s.rows.append(row)
        sch = s.p["schedule"]; hook = sch["after"] if sch and tuple(sch["selection"]) == (d, site, v) else None
        def host(out):
            row["host"] = hook
            raise Stop(dict(end="host", cause=sch["cause"], after=hook, loc=row["loc"], prefix=s.commits, paid=s.paid, outstanding=out))
        if hook == "before-quote": host((0, 0))                              # R6
        if assign is not None:
            ords = [s.supply(o[1]) for o in assign]
            if len(set(ords)) != len(ords) or set(ords) & s.used or any(o > s.commits for o in ords): raise AssertionError("R6 assignment broken")
            s.used |= set(ords); row["assign"] = ords
        W, C = s.K; w, c = q; row["phases"].append("Quote")
        def cut(axis):
            raise Stop(dict(end="cut", axis=axis, loc=row["loc"], prefix=s.commits, paid=s.paid))
        if c is None:                                                        # R8
            S, c = sizer; row["request"] = (w, None); row["phases"].append("WorkCheck")
            if w > W:
                D = (max(0, S[0] - C), max(0, S[1] - C)); row["S"] = S; row["Sdef"] = D
                row["request"] = (w, S[0] if S[0] == S[1] else None); row["deficits"] = (w - W, D[0] if D[0] == D[1] else None)
                cut("work")
            row["phases"] += ["WorkHold", "SizePass"]; row["measured"] = c; row["request"] = (w, c)
            if c > C:
                row["deficits"] = (0, c - C); row["phases"] += ["ConstructionCheck", "Release"]; row["released"] = [(w, 0)]; cut("construction")
        else:                                                                # R7
            row["request"] = (w, c); row["phases"].append("WorkCheck" if c == 0 else "PairCheck")
            df = (max(0, w - W), max(0, c - C)); row["deficits"] = df
            if df[0]: cut("work")
            if df[1]: cut("construction")
        row["deficits"] = (0, 0); row["phases"].append("FullHold")
        if hook == "hold": row["released"] = [(w, c)]; row["phases"] += ["HostStop", "Release"]; host((w, c))   # R9
        s.commits += 1; s.K = (W - w, C - c); s.paid = (s.paid[0] + w, s.paid[1] + c)
        row["phases"] += (["PositionCheck"] if "position" in row else []) + ["Stage", "Commit"]; row["debit"] = (w, c); row["post"] = s.K; row["ordinal"] = s.commits
        ref = effect(row)
        row["result"] = ref
        if tuple(s.p["selection"]) == (d, site, v): s.sample = ((w, c), s.K)
        if hook == "commit": host((0, 0))
        return ref, s.commits
    @staticmethod
    def supply(prod): return prod if isinstance(prod, int) else prod[2]       # bare: [bare, locus, supplying ordinal]
    def form(s, k):
        def eff(row):
            if k in s.N: row["interned"] = True; return s.N[k]
            nm = ("formed", s.k); s.k += 1; s.put(k, nm); row["interned"] = False; return nm
        return eff
    def pick(s, name): return lambda row: name
    # ---- R10-R16
    def ev(s, d, site, env, act, tail):
        nd = s.p["defs"][d]["sites"][site]; op = nd[0]
        if op == "local":
            nm = env[nd[1]]; return s.event(d, site, act, "local", [], (1, 0), s.pick(nm), extra=dict(binder=nd[1]))
        if op == "literal":
            return s.event(d, site, act, "literal", [], (1, 0), s.pick(s.label(nd[1])))
        if op == "let":
            r = yield s.ev(d, nd[1], env, act, False)
            b = ("l", d, site); s.rows.append(dict(kind="let", loc=(d, site, act), binder=b, ref=r[0], producer=r[1], prefix=s.commits))
            return (yield s.ev(d, nd[2], {**env, b: r[0]}, act, tail))
        if op == "case_of":
            v = s.gv[(d, site)] = s.gv.get((d, site), 0) + 1; loc = (d, site, v, act)
            s.rows.append(dict(kind="enter", loc=loc, prefix=s.commits))
            try: w, pr = yield s.ev(d, nd[1], env, act, False)
            except Stop: s.rows.append(dict(kind="subject-cut", loc=loc, prefix=s.commits)); raise
            k = s.V[w]; row = dict(kind="select", loc=loc, subject=w, producer=pr, prefix=s.commits); s.rows.append(row)
            if k[0] == "c" and (k[1] == nd[2] or "analysis-ignores-choice" in s.F):
                for i, (j, body) in enumerate(nd[3]):
                    if j == k[2]:
                        row.update(sel="branch", pos=i, bound=k[3])
                        return (yield s.ev(d, body, {**env, ("b", d, site, i): k[3]}, act, tail))
                if nd[4] is not None:
                    row.update(sel="else"); return (yield s.ev(d, nd[4], env, act, tail))
            row.update(sel="none"); return (s.none, ("bare", loc, s.supply(pr)))
        if op == "call": return (yield s.call(d, site, nd, env, act, tail))
        kids = nd[2] if op == "prim" else nd[1] if op == "tuple" else [nd[3]] if op == "case" else nd[1:]
        got = []
        for j, x in enumerate(kids):
            if op == "prim" and "reuse-repeated-operand" in s.F and j and kids[0] == x: got.append(got[0]); continue
            got.append((yield s.ev(d, x, env, act, False)))
        refs = [g[0] for g in got]; hs = [s.h(r) for r in refs]
        E = lambda name, q, eff, **kw: s.event(d, site, act, name, got, q, eff, **kw)
        if op == "tuple": return E("tuple", (sum(hs) + len(hs) + 1, len(hs) + 1), s.form(("t",) + tuple(refs)))
        if op == "case": return E("case", (hs[0] + 2, 2), s.form(("c", nd[1], nd[2], refs[0])))
        if op == "length":
            k = s.V[refs[0]]
            if k[0] == "t": j = len(k) - 1; return E("length", (1 + bits(j), bits(j)), s.form(("n", j)))
            return E("length", (hs[0] + 1, 0), s.pick(s.none))
        if op == "get":
            k = s.V[refs[0]]; i = s.nat(refs[1]); q = (hs[0] + hs[1] + 1, 0)
            if k[0] == "t" and i is not None:
                j = len(k) - 1; how = "header" if j == 0 or bits(i) > bits(j) else "index"
                def eff(row): return k[1 + i] if i < j else s.none
                return E("get", q, eff, extra=dict(position=(how, i < j)))              # GAP G1: the text has the decision under hold but no name for its phase
            return E("get", q, s.pick(s.none))
        x, y = s.nat(refs[0]), s.nat(refs[1]); o = nd[1]                     # R14, R15
        if x is None or y is None: return E(o, (hs[0] + hs[1] + 1, 0), s.pick(s.none))
        a, b = hs; m = max(a, b); p = bits(2 * (a + b + 2))
        if o == "compare":
            j = 0 if x < y else 1 if x == y else 2
            fd = (x ^ y).bit_length() - 1 if x != y else None                 # highest digit that differs
            wit = ("width",) if a != b else ("digits", fd, m if fd is None else m - fd)
            return E(o, (a + b + 4 + 4 * p + (2 * m if a == b else 0), 2), s.form(("c", "order", j, s.N[EMPTY])), extra=dict(witness=wit))
        if o == "add":
            r = x + y; S = (a + 1, a + 1) if a == b >= 2 else (m, m + 1); w = a + b + 3 * (m + 1) + 4 * p
        else:
            r = max(0, x - y); w = a + b + a + 4 * p + 2 * (m + 1)
            S = (1, 1) if a < b else (1, max(1, a - 1)) if a == b else (1, a) if a == b + 1 else (a - 1, a)
        return E(o, (w, None), s.form(("n", r)), sizer=(S, bits(r)))
    # ---- R17-R20
    def call(s, d, site, nd, env, act, tail):
        f, got = nd[1], []
        for x in nd[2]: got.append((yield s.ev(d, x, env, act, False)))
        if "guards" in s.p: yield s.guards(d, site, act, f, got)
        def eff(row): s.act += 1; row["opens"] = s.act; return None
        T = s.p["defs"][f]
        try: _, o = s.event(d, site, act, "call", got, (1, 0), eff, assign=got, extra=dict(target=f))
        except Stop as e:
            if "rules" in T and e.end["end"] == "cut": s.rows.append(dict(kind="unreached", loc=(d, site, s.vis[(d, site)], act), target=f, prefix=s.commits))
            raise
        j = dict(f=f, args=got, act=s.act, loc=(d, site, s.vis[(d, site)], act), ordinal=o)
        if tail and f == d: return ("JUMP", j)                                # R19
        while True:
            r = yield s.body(j)
            if r[0] != "JUMP": return (r[0], o)                               # R17: the caller-site Commit of the creator
            j = r[1]
    def body(s, j):
        f, D, act = j["f"], s.p["defs"][j["f"]], j["act"]
        refs = [g[0] for g in j["args"]]
        if "root" in D: return (yield s.ev(f, D["root"], {("p", f, x): r for x, r in zip(D["params"], refs)}, act, True))
        row = dict(kind="matcher", loc=j["loc"], target=f, act=act, ordinal=j["ordinal"], prefix=s.commits, args=[list(g) for g in j["args"]], rejected=[], selected=None); s.rows.append(row)
        for i, (pats, b) in enumerate(D["rules"]):                            # R18
            sub, acc, bad = [], [], None
            for n, (pt, r) in enumerate(zip(pats, refs), 1):
                depth = 0
                while True:
                    if pt[0] == "var": sub.append((pt[1], n, depth, r)); break
                    k = s.V[r]; acc.append(("header", n, depth, r))
                    if k[0] != "c" or (k[1] != pt[1] and "match-ignores-choice" not in s.F) or k[2] != pt[2]: bad = n; break
                    acc.append(("payload", n, depth, r)); r = k[3]; depth += 1
                    if not pt[3]:
                        if s.V[r] != EMPTY: bad = n
                        break
                    pt = pt[3][0]
                if bad: break
            if bad: row["rejected"].append(dict(rule=i, failed=bad, accesses=acc, tentative=sub)); continue
            row["selected"] = dict(rule=i, accesses=acc, sub=sub)
            return (yield s.ev(f, b, {("r", f, i, x): r for x, _, _, r in sub}, act, True))
        raise Fail(dict(end="failure", target=f, args=[s.content(r) for r in refs], refs=refs, prefix=s.commits, paid=s.paid, loc=j["loc"]))
    def guards(s, d, site, act, f, got):                                      # R20, trial only
        rk = (d, site); v = s.rv[rk] = s.rv.get(rk, 0) + 1; trig = (d, site, v, act); refs = [g[0] for g in got]   # ready counter apart from priced visits
        checks = [("membership(%d)" % i, g, (i - 1,)) for (dd, oo, i), g in sorted(s.p["guards"].items()) if (dd, oo) == (d, site)]
        checks += [("condition(%d)" % h, c[0], tuple(c[1])) for h, c in enumerate(s.p["defs"][f].get("conditions", []), 1)]
        s.rows.append(dict(kind="ready", trig=trig, target=f, args=[list(g) for g in got], prefix=s.commits))
        for tag, g, pos in checks:
            args = [got[i] for i in pos]; gs = site + "." + tag
            st = lambda x: s.rows.append(dict(kind="guard", trig=trig, tag=tag, test=g, state=x, prefix=s.commits))
            def eff(row): s.act += 1; row["opens"] = s.act; return None
            st("reached"); paid = False
            try:
                _, o = s.event(d, gs, act, "test-call", args, (1, 0), eff, extra=dict(target=g)); paid = True
                j = dict(f=g, args=args, act=s.act, loc=(d, gs, s.vis[(d, gs)], act), ordinal=o)
                while True:
                    r = yield s.body(j)
                    if r[0] != "JUMP": break
                    j = r[1]
            except Stop:
                if not paid and "rules" in s.p["defs"][g]: s.rows.append(dict(kind="unreached", loc=(d, gs, s.vis[(d, gs)], act), target=g, prefix=s.commits))   # GAP G2: said for a call, not for a test
                st("cut-in-test" if paid else "unpaid"); raise
            except Fail: st("test-failed"); raise
            k = s.V[r[0]]
            if k[:2] != ("c", "truth") or s.V[k[3]] != EMPTY: raise AssertionError("outside: nontruth")
            st("accept" if k[2] == 1 else "reject")
            if k[2] == 0: raise Fail(dict(end="guard-failure", target=f, check=tag, args=[s.content(x) for x in refs], refs=refs, prefix=s.commits, paid=s.paid, loc=trig))
    # ---- R10, R22, R23
    def go(s):
        e = s.p["entry"]; x = s.label(s.p["input"]); b = s.p["defs"][e]["params"][0]
        def eff(row): row["opens"] = 1; return x
        def top():
            _, o = s.event(e, "entry", None, "entry", [], (1, 0), eff)
            j = dict(f=e, args=[(x, o)], act=1, loc=None, ordinal=o)
            while True:
                r = yield s.body(j)
                if r[0] != "JUMP": return r
                j = r[1]
        try: r = drive(top()); s.end = dict(end="return", result=s.content(r[0]), ref=r[0], prefix=s.commits, paid=s.paid)
        except (Stop, Fail) as e2: s.end = e2.end
        s.end["available"] = s.K
        sd, av = s.sample or ((0, 0), s.K); s.end["selected_debit"], s.end["selected_available"] = sd, av
        assert (s.K[0] + s.paid[0], s.K[1] + s.paid[1]) == s.K0
        return dict(rows=s.rows, end=s.end)
def run(start, faults=()): return Ev(start, faults).go()
