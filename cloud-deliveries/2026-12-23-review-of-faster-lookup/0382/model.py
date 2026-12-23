"""Own small evaluator, written from PROGRAM-INPUT.md, EDITION.md (E3), MATCH.md, UNMATCHED.md; not from program.ml, not from the author's model.
predict(document) -> list of reduced records; reduce(records) -> the same fields taken from the reference evaluator's lines."""
FAULT = None  # planted faults for controls: "order" (last matching rule), "free" (unmatched call unpaid), "else" (else takes any subject)
E = ("t",)
NONE = ("c", "option", 2, 0, E)
bits = lambda n: max(1, n.bit_length())
h = lambda v: bits(v) if isinstance(v, int) else 1
def text(v):
    if isinstance(v, int): return str(v)
    if v[0] == "t": return "\u27e8" + ",".join(map(text, v[1:])) + "\u27e9"
    return "%s.%d(%s)" % (v[1], v[3], text(v[4]))
top = lambda v: v if isinstance(v, int) else text(v)
class End(Exception): pass
class Run:
    def __init__(s, d):
        s.d = d; s.defs = d["program"]["definitions"]; s.W, s.C = d["grant"]["W"], d["grant"]["C"]
        s.count = dict(d["declarations"], option=2, order=3, truth=2); s.out = []; s.visits = {}; s.act = 0; s.n = 0; s.spent = [0, 0]; s.sample = None; s.open = []
    def val(s, r):
        v = s.d["pool"][r]
        if isinstance(v, int): return v
        if v[0] == "tuple": return ("t",) + tuple(map(s.val, v[1]))
        return ("c", v[1], v[2], v[3], s.val(v[4]))
    def pay(s, kind, D, o, a, w, c):
        k = s.visits[D, o] = s.visits.get((D, o), 0) + 1
        ok = w <= s.W and c <= s.C
        if ok: s.W -= w; s.C -= c; s.n += 1; s.spent[0] += w; s.spent[1] += c
        s.out.append(["event", kind, D + "." + o, k, a, [w, c], ok, [s.W, s.C], s.n, list(s.spent)])
        if ok and [D, o, k] == s.d["selection"]: s.sample = [[w, c], [s.W, s.C]]
        if not ok:
            axis = "work" if w > s.W else "construction"
            if kind == "call" and "rules" in s.defs[s.defs[D]["sites"][o][1]]: s.out.append(["rule-selection", D + "." + o, k, a, "unreached", None, None])
            for x in reversed(s.open): s.out.append(["analysis-subject-cut", *x])
            raise End(dict(stop=dict(axis=axis)))
    def match(s, p, v, depth, b):
        if p[0] == "var": b[p[1]] = v; return None
        if isinstance(v, int) or v[0] == "t": return [depth, "non-case"]
        if (v[1], v[2], v[3]) != (p[1], s.count[p[1]], p[2]): return [depth, "different-tag"]
        if not p[3]: return None if v[4] == E else [depth + 1, "non-empty-payload"]
        return s.match(p[3][0], v[4], depth + 1, b)
    def body(s, D, a, env, o):
        n = s.defs[D]["sites"][o]; k = n[0]; ev = lambda x, e=env: s.body(D, a, e, x)
        if k == "local": s.pay("local", D, o, a, 1, 0); return env[n[1]]
        if k == "literal": s.pay("literal", D, o, a, 1, 0); return s.val(n[1])
        if k == "let":
            v = ev(n[1]); s.out.append(["let-extension", D + "." + o, a, s.n]); return ev(n[2], {**env, D + "." + o: v})
        if k == "tuple":
            v = tuple(map(ev, n[1])); s.pay("tuple", D, o, a, sum(map(h, v)) + len(v) + 1, len(v) + 1); return ("t",) + v
        if k == "case":
            v = ev(n[3]); s.pay("case", D, o, a, h(v) + 2, 2); return ("c", n[1], s.count[n[1]], n[2], v)
        if k == "case_of":
            q = s.visits[D, o] = s.visits.get((D, o), 0) + 1; me = [D + "." + o, q, a]; s.out.append(["analysis-enter", *me])
            s.open.append(me); w = ev(n[1]); s.open.pop(); c = n[2]
            hit = not isinstance(w, int) and w[0] == "c" and (w[1], w[2]) == (c, s.count[c])
            if hit:
                for i, (j, b) in enumerate(n[3]):
                    if j == w[3]: s.out.append(["analysis-select", *me, "branch", i]); return ev(b, {**env, "%s.%s.b%d" % (D, o, i): w[4]})
            if hit or FAULT == "else" and n[4]: s.out.append(["analysis-select", *me, "else", None]); return ev(n[4])
            s.out.append(["analysis-select", *me, "Q-CaseNone", None]); return NONE
        if k in ("get", "length", "prim"): return s.op(D, a, env, o, n, ev)
        T = n[1]; args = [ev(x) for x in n[2]]; f = s.defs[T]
        ps = f["parameters"]
        if "rules" not in f:
            s.pay("call", D, o, a, 1, 0); s.act += 1; return s.body(T, s.act, {T + "." + p: v for p, v in zip(ps, args)}, f["root"])
        rej, chosen = [], None
        for i, r in enumerate(f["rules"]):
            b, bad = {}, None
            for pos, (p, v) in enumerate(zip(r["patterns"], args), 1):
                bad = s.match(p, v, 0, b)
                if bad: rej.append([i, pos, *bad, sorted(b)]); break
            if not bad:
                chosen = i, b, r["body"], list(rej)
                if FAULT != "order": break
        if FAULT == "free" and chosen is None: raise End(dict(failure=dict(held=[], payload=dict(definition=T, arguments=[top(v) for v in args]))))
        s.pay("call", D, o, a, 1, 0); s.act += 1; mine = s.act
        s.out.append(["rule-selection", D + "." + o, s.visits[D, o], a, "matched" if chosen else "unmatched", chosen and chosen[0], chosen[3] if chosen else rej])
        if not chosen: raise End(dict(failure=dict(held=[], payload=dict(definition=T, arguments=[top(v) for v in args]))))
        return s.body(T, mine, {"%s.r%d.%s" % (T, chosen[0], x): v for x, v in chosen[1].items()}, chosen[2])
    def op(s, D, a, env, o, n, ev):
        if n[0] == "length":
            t = ev(n[1])
            if isinstance(t, int) or t[0] != "t": s.pay("length", D, o, a, h(t) + 1, 0); return NONE
            j = len(t) - 1; s.pay("length", D, o, a, 1 + bits(j), bits(j)); return j
        if n[0] == "get":
            t = ev(n[1]); i = ev(n[2])
            if not isinstance(t, int) and t[0] == "t" and isinstance(i, int) and i < len(t) - 1: s.pay("get", D, o, a, 2 + bits(i), 0); return t[i + 1]
            s.pay("get", D, o, a, h(t) + h(i) + 1, 0); return NONE
        x, y = [ev(q) for q in n[2]]
        if not (isinstance(x, int) and isinstance(y, int)): s.pay(n[1], D, o, a, h(x) + h(y) + 1, 0); return NONE
        A, B = bits(x), bits(y); m = max(A, B); p = bits(2 * (A + B + 2))
        if n[1] == "add": s.pay("add", D, o, a, A + B + 3 * (m + 1) + 4 * p, bits(x + y)); return x + y
        if n[1] == "sub": v = max(0, x - y); s.pay("sub", D, o, a, 2 * A + B + 4 * p + 2 * (m + 1), bits(v)); return v
        s.pay("compare", D, o, a, A + B + 4 + 4 * p + (2 * m if A == B else 0), 2); return ("c", "order", 3, 0 if x < y else 1 if x == y else 2, E)
    def go(s):
        d = s.d; D = d["program"]["entry"]
        try:
            s.pay("entry", D, "entry", None, 1, 0); s.act = 1
            res = dict(result=top(s.body(D, 1, {D + "." + s.defs[D]["parameters"][0]: s.val(d["admissions"][d["offered"][0]])}, s.defs[D]["root"])))
        except End as e: res = e.args[0]
        s.out.append(["projection", res, s.sample or [[0, 0], [s.W, s.C]]]); return s.out
def predict(d): return Run(d).go()
def reduce(rs, linked=True):
    out = []
    for r in rs:
        k = r["kind"]
        if k == "private-event":
            q, d = r["requested"], r["event_debit"]; ok = "commit" in r["terminal"]
            assert d == (q if ok else [0, 0])
            out.append(["event", r["event"], r["site"], r["visit"], r["activation"], q, ok, r["settled"], r["committed_prefix_after"], r["committed_pair"]])
        elif k == "private-structure":
            t = r["transition"]
            if t == "let-extension": out.append([t, r["site"], r["activation"], r["committed_prefix"]])
            elif t == "rule-selection":
                rej = r.get("rejected")
                if rej is not None: rej = [[x["rule"], x["failing_position"], x["failure"]["payload_depth"], x["failure"]["reason"], sorted((b["binder"] if isinstance(b, dict) else b).split(".")[-1] for b in x["discarded_bindings"])] for x in rej]
                out.append([t, r["site"], r["visit"], r["activation"], r["selection"], r["selected"]["rule"] if "selected" in r else None, rej])
            else:
                x = [t, r["site"], r["visit"], r["activation"]]
                if t == "analysis-select": x += [r["selection"]["kind"], r["selection"].get("position")]
                out.append(x)
        elif k == "public-projection":
            p = r["projection"]; res = {x: p[x] for x in ("result", "stop", "failure") if x in p}
            out.append(["projection", res, [p["selected_debit"], p["available"]] if linked else None])
        else: out.append([k, r])
    return out
