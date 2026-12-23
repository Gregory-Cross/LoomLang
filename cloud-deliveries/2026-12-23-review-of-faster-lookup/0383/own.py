"""Own evaluator for edition 3 (a3b-pair), written from EDITION.md / PROGRAM-INPUT.md, not from model.py nor from the reference's source.
own.predict(document, observer) -> list of rows; own.observe(stdout bytes) -> the same rows read out of the reference's records.
Beyond the author's normal form a row has: activation, reference, interned, operands with their payer, binder with binding ordinal, holds, commit ordinals,
prefixes, slots, projection accesses. Only documents without a pre-entry ground; raises Refused for B14."""
import json
class Refused(Exception): pass
class End(Exception):
    def __init__(s, p): s.p = p
bl = lambda n: max(1, n.bit_length())
J = lambda r: tuple(r) if isinstance(r, list) else r
def predict(d, obs):
    defs = d["program"]["definitions"]; pool = d["pool"]; none_c = "option"
    decl = d["declarations"]; count = dict(option=2, order=3, truth=2, **dict(decl.items() if isinstance(decl, dict) else decl))
    store = {}; index = {}; bl_ref = {}
    def num(v): return sum(int(c) << i for i, c in enumerate(v[2])) if isinstance(v, list) and v[0] == "natural" else v if isinstance(v, int) else None
    def name(l): return ("canonical", "natural-zero") if num(pool[l]) == 0 else l
    def put(ref, content): store[ref] = content; index[content] = ref
    def root(l):
        v = pool[l]; n = num(v); r = name(l)
        if n is not None: c = ("n", n)
        elif v[0] == "tuple": c = ("t",) + tuple(root(x) for x in v[1])
        else: c = ("c", v[1], v[3], root(v[4]))
        put(r, c); return r
    for l, v in pool.items():
        if num(v) is not None: root(l)
    for h in d["offered"]: root(d["admissions"][h])
    for f in defs.values():
        for n in f["sites"].values():
            if n[0] == "literal": root(n[1])
    for l in d["builtin_pool"]: root(l)
    if ("t",) not in index: put(("builtin", "empty-tuple"), ("t",))
    empty = index[("t",)]
    if ("c", "option", 0, empty) not in index: put(("builtin", "none"), ("c", "option", 0, empty))
    none = index[("c", "option", 0, empty)]
    # B14 over reached definitions
    seen, todo = set(), [d["program"]["entry"]]
    while todo:
        f = todo.pop()
        if f in seen: continue
        seen.add(f); F = defs[f]; live = []
        def down(s):
            n = F["sites"][s]; live.append(n); k = n[0]
            kids = {"local": [], "literal": [], "call": n[2:] and n[2], "let": n[1:3], "tuple": n[1:] and n[1], "case": n[3:], "case_of": n[1:2], "prim": n[2:] and n[2], "length": n[1:], "get": n[1:]}[k]
            for x in kids: down(x)
            if k == "case_of":
                for _, b in n[3]: down(b)
                if n[4] is not None: down(n[4])
        if "root" in F: down(F["root"])
        else:
            for r in F["rules"]:
                down(r["body"])
                if all(p[0] == "var" for p in r["patterns"]): break
        for n in live:
            if n[0] == "call": todo.append(n[1])
            for x in n[2] if n[0] == "prim" else n[1:] if n[0] in ("length", "get") else ():
                while F["sites"][x][0] == "let": x = F["sites"][x][2]
                if F["sites"][x][0] == "case_of": raise Refused
    W, C = d["grant"]["W"], d["grant"]["C"]; bal = [W, C]; paid = [0, 0]; rows = []; vis = {}; avis = {}
    st = dict(commits=0, act=0, formed=0, sample=None); sch = d["context"]["schedule"]; sel = d["selection"]
    width = lambda r: bl(store[r][1]) if store[r][0] == "n" else 1
    def form(content):
        if content in index: return index[content], True
        st["formed"] += 1; r = ("formed", st["formed"]); put(r, content); return r, False
    def event(act, f, s, op, w, c, ops=(), sizes=None, make=None, binder=None):
        """sizes: the possible construction widths when the size is measured after the work hold"""
        v = vis[f, s] = vis.get((f, s), 0) + 1; before = tuple(bal); pre = st["commits"]
        at = sch["after"] if isinstance(sch, dict) and sch["selection"] == [f, s, v] else None
        reach, cons, rel = [], [], []; stop = None; req = (w, c); lack = (0, 0); ref = hit = None
        def row(debit, ordinal):
            rows.append(("event", f, s, v, act, op, req, lack, debit, before, tuple(bal), tuple(paid), pre, st["commits"], ordinal, ref, hit,
                         tuple(ops), binder, tuple(reach), tuple(cons), tuple(rel), stop))
        if at == "before-quote":
            ops = () if op == "call" else ops; req = lack = None; stop = ("HostStop", sch["cause"]); row((0, 0), None); raise End(dict(stop=dict(cause=sch["cause"])))
        dw, dc = max(0, w - bal[0]), max(0, c - bal[1])
        if dw or dc:
            if sizes and dw:
                D = {max(0, x - bal[1]) for x in sizes}
                req = (w, min(sizes) if len(sizes) == 1 else None); lack = (dw, min(D) if len(D) == 1 else None)
            else: lack = (dw, dc)
            if sizes and not dw: reach.append((w, 0)); rel.append((w, 0))
            phase = "ConstructionCheck" if sizes and not dw else "PairCheck" if op in ("tuple", "case", "length", "compare") and not (sizes is None and c == 0) else "WorkCheck"
            stop = (phase, "work" if dw else "construction"); row((0, 0), None); raise End(dict(stop=dict(axis=stop[1])))
        if sizes: reach.append((w, 0))
        reach.append((w, c))
        if at == "hold": rel.append((w, c)); stop = ("HostStop", sch["cause"]); row((0, 0), None); raise End(dict(stop=dict(cause=sch["cause"])))
        cons.append((w, c)); bal[0] -= w; bal[1] -= c; paid[0] += w; paid[1] += c; st["commits"] += 1; k = st["commits"]
        if make: ref, hit = make()
        if [f, s, v] == sel: st["sample"] = ((w, c), tuple(bal))
        if at == "commit": stop = ("HostStop", sch["cause"])
        row((w, c), k)
        if stop: raise End(dict(stop=dict(cause=sch["cause"])))
        return ref, k
    def line(kind, act, f, s, *more): rows.append((kind, f, s, act, st["commits"], tuple(bal)) + more)
    # a value in flight: (reference, payer ordinal or None, bare)   bare: site and visit of the analysis that gave the structural none
    def ev(act, f, s, env):
        n = defs[f]["sites"][s]; k = n[0]; go = lambda x: ev(act, f, x, env)
        op = lambda v: (v[0], ("origin",) + v[2] if v[2] else v[1])
        if k == "literal": r, o = event(act, f, s, k, 1, 0, make=lambda: (name(n[1]), None)); return r, o, None
        if k == "local": b = env[n[1]]; r, o = event(act, f, s, k, 1, 0, make=lambda: (b[0], None), binder=(n[1],) + b[1]); return r, o, None
        if k == "let":
            v = go(n[1]); line("let-extension", act, f, s, v[0], op(v)[1])
            return ev(act, f, n[2], {**env, f + "." + s: (v[0], ("prefix", st["commits"]))})
        if k == "tuple":
            vs = [go(x) for x in n[1]]
            r, o = event(act, f, s, k, sum(width(v[0]) for v in vs) + len(vs) + 1, len(vs) + 1, map(op, vs), make=lambda: form(("t",) + tuple(v[0] for v in vs))); return r, o, None
        if k == "case":
            v = go(n[3]); r, o = event(act, f, s, k, width(v[0]) + 2, 2, [op(v)], make=lambda: form(("c", n[1], n[2], v[0]))); return r, o, None
        if k == "length":
            v = go(n[1]); c = store[v[0]]
            if c[0] == "t": j = bl(len(c) - 1); r, o = event(act, f, s, k, 1 + j, j, [op(v)], make=lambda: form(("n", len(c) - 1)))
            else: r, o = event(act, f, s, k, width(v[0]) + 1, 0, [op(v)], make=lambda: (none, None))
            return r, o, None
        if k == "get":
            v = go(n[1]); i = go(n[2]); t, x = store[v[0]], store[i[0]]; inside = t[0] == "t" and x[0] == "n" and x[1] < len(t) - 1
            w = 2 + width(i[0]) if inside else width(v[0]) + width(i[0]) + 1
            r, o = event(act, f, s, k, w, 0, [op(v), op(i)], make=lambda: (t[1 + x[1]] if inside else none, None)); return r, o, None
        if k == "prim":
            v = go(n[2][0]); u = go(n[2][1]); x, y = store[v[0]], store[u[0]]; ops = [op(v), op(u)]
            if x[0] != "n" or y[0] != "n": r, o = event(act, f, s, n[1], width(v[0]) + width(u[0]) + 1, 0, ops, make=lambda: (none, None)); return r, o, None
            x, y = x[1], y[1]; a, b = bl(x), bl(y); m = max(a, b); p = bl(2 * (a + b + 2))
            if n[1] == "add": z = x + y; w = a + b + 3 * (m + 1) + 4 * p; S = {a + 1} if a == b >= 2 else {m, m + 1}
            elif n[1] == "sub":
                z = max(0, x - y); w = 2 * a + b + 4 * p + 2 * (m + 1)
                S = {1} if a < b else set(range(1, max(1, a - 1) + 1)) if a == b else set(range(1, a + 1)) if a == b + 1 else {a - 1, a}
            else:
                r, o = event(act, f, s, "compare", a + b + 4 + 4 * p + (2 * m if a == b else 0), 2, ops, make=lambda: form(("c", "order", 0 if x < y else 1 if x == y else 2, empty))); return r, o, None
            r, o = event(act, f, s, n[1], w, bl(z), ops, sizes=S, make=lambda: form(("n", z))); return r, o, None
        if k == "case_of":
            q = avis[f, s] = avis.get((f, s), 0) + 1; line("analysis-enter", act, f, s, q)
            try: v = go(n[1])
            except End as e:
                if "stop" in e.p: line("analysis-subject-cut", act, f, s, q)
                raise
            c = store[v[0]]
            if c[0] != "c" or c[1] != n[2]:
                line("analysis-select", act, f, s, q, v[0], op(v)[1], "Q-CaseNone", none); return none, v[1], (f + "." + s, q)
            for i, (j, b) in enumerate(n[3]):
                if j == c[2]:
                    line("analysis-select", act, f, s, q, v[0], op(v)[1], "branch", i, c[3])
                    return ev(act, f, b, {**env, "%s.%s.b%d" % (f, s, i): (c[3], ("prefix", st["commits"]))})
            line("analysis-select", act, f, s, q, v[0], op(v)[1], "else"); return go(n[4])
        assert k == "call"
        vs = [go(x) for x in n[2]]; g = n[1]; G = defs[g]
        args = tuple((v[0], v[1], ("origin",) + v[2] if v[2] else None) for v in vs)
        try: r, o = event(act, f, s, "call", 1, 0, args)
        except End as e:
            if "rules" in G and "axis" in e.p["stop"]: line("rule-selection", act, f, s, vis[f, s], g, "unreached")
            raise
        st["act"] += 1; new = st["act"]
        if "root" in G: v = ev(new, g, G["root"], {g + "." + p: (x[0], ("commit", o)) for p, x in zip(G["parameters"], vs)}); return v[0], o, None   # what a call returns is supplied by the call's own Commit, also a bare none (E3-c)
        rejected = []
        for i, rule in enumerate(G["rules"]):
            env2 = {}
            def fits(p, r):
                if p[0] == "var": env2["%s.r%d.%s" % (g, i, p[1])] = (r, ("prefix", st["commits"])); return True
                c = store[r]
                if c[0] != "c" or c[1:3] != (p[1], p[2]): return False
                return fits(p[3][0], c[3]) if p[3] else store[c[3]] == ("t",)
            if all(fits(p, x[0]) for p, x in zip(rule["patterns"], vs)):
                line("rule-selection", act, f, s, vis[f, s], g, "matched", new, o, tuple(rejected), i, tuple((a, b[0]) for a, b in sorted(env2.items())))
                v = ev(new, g, rule["body"], env2); return v[0], o, None
            rejected.append(i)
        line("rule-selection", act, f, s, vis[f, s], g, "unmatched", new, o, tuple(rejected)); raise End(dict(failure=(g, [x[0] for x in vs])))
    acc = []
    def text(r):
        c = store[r]
        if c[0] == "n": acc.append(("natural-payload", r)); return str(c[1])
        acc.append(("construction-header", r)); out = []
        for q in c[1:] if c[0] == "t" else c[3:]: acc.append(("construction-slot", r)); out.append(text(q))
        return "\u27e8" + ",".join(out) + "\u27e9" if c[0] == "t" else "%s.%d(%s)" % (c[1], c[2], out[0])
    top = lambda r: (store[r][1], text(r))[0] if store[r][0] == "n" else text(r)
    e = d["program"]["entry"]; E = defs[e]; inp = name(d["admissions"][d["offered"][0]])
    try:
        event(None, e, "entry", "entry", 1, 0); st["act"] = 1
        p = dict(result=top(ev(1, e, E["root"], {e + "." + E["parameters"][0]: (inp, ("commit", 1))})[0]))
    except End as x:
        p = x.p
        if "failure" in p: p = dict(failure=dict(held=[], payload=dict(definition=p["failure"][0], arguments=[top(r) for r in p["failure"][1]])))
    p.update(public_actions=[], later_readable_state={})
    if obs == "linked-exact": s = st["sample"] or ((0, 0), tuple(bal)); p.update(selected_debit=list(s[0]), available=list(s[1]))
    rows.append(("projection", json.dumps(p, sort_keys=True), tuple(acc))); return rows
def observe(out):
    rows = []; T = lambda x: tuple(map(tuple, x)); tp = lambda x: None if x is None else tuple(x)
    def payer(x, both=False):
        o = x.get("origin") or x.get("subject_origin") or x.get("initializer_origin"); q = x.get("paid_event") or x.get("initializer_paid_event")
        if q is None and o and "commit_ordinal" in o: q, o = o, None
        org = None
        if o is not None:
            z = o.get("analysis_site") or o; z = z.get("site", z) if isinstance(z, dict) else z; org = ("origin", z["site"] if isinstance(z, dict) else z, o.get("analysis_visit", o.get("visit")))
        return (q and q["commit_ordinal"], org) if both else org or q["commit_ordinal"]
    for l in out.splitlines():
        r = json.loads(l); k = r["kind"]
        if k == "private-event":
            t = r["terminal"]; s = t.get("stop"); pub = [f for f in r["fragments"] if f["phase"] == "Commit"]; pub = pub[0]["publication"] if pub else {}
            src = r["source"]; call = r["event"] == "call"; ops = src.get("operands") or src.get("arguments") or src.get("ready_arguments") or []
            if call: ops = next((f["prepayment"] for f in r["fragments"] if "prepayment" in f), [])
            b = None
            if r["event"] == "local": b = (src["binder"],) + (("commit", src["bound_by_commit"]) if "bound_by_commit" in src else ("prefix", src["bound_at_prefix"]))
            ref = J(pub.get("reference")) if r["event"] not in ("entry", "call") else None
            rows.append(("event", r["definition"], r["occurrence"], r["visit"], r["activation"], r["event"], tp(r["requested"]), tp(r["deficits"]) if r["requested"] else None, tp(r["event_debit"]),
                tp(r["balances_before"]), tp(r["settled"]), tp(r["committed_pair"]), r["committed_prefix_before"], r["committed_prefix_after"], t["commit"]["commit_ordinal"] if "commit" in t else None,
                ref, pub.get("interned"), tuple((J(o["reference"]),) + (payer(o, True) if call else (payer(o),)) for o in ops), b,
                T(r["holds_reached"]), T(r["holds_consumed"]), T(r["holds_released"]), s and (s["phase"], s.get("axis") or s["cause"])))
        elif k == "private-structure":
            head = (r["transition"], r["definition"], r["occurrence"], r["activation"], r["committed_prefix"], tp(r["available"])); t = r["transition"]
            if t == "let-extension": more = (J(r["reference"]), payer(r))
            elif t == "analysis-select":
                z = r["selection"]; more = (r["visit"], J(r["subject_reference"]), payer(r), z["kind"])
                more += (z["position"], J(z["binding"]["reference"])) if z["kind"] == "branch" else (J(z["reference"]),) if z["kind"] == "Q-CaseNone" else ()
            elif t == "rule-selection":
                more = (r["visit"], r["target"], r["selection"])
                if r["selection"] != "unreached": more += (r["callee_activation"], r["call_commit_ordinal"], tuple(x["rule"] for x in r["rejected"]))
                if r["selection"] == "matched": more += (r["selected"]["rule"], tuple(sorted((x["binder"], J(x["reference"])) for x in r["selected"]["substitution"])))
            else: more = (r["visit"],)
            rows.append(head + more)
        elif k == "public-projection": rows.append(("projection", json.dumps(r["projection"], sort_keys=True), tuple((a["access"], J(a["reference"])) for a in r["private_projection_accesses"])))
        else: rows.append((k, r.get("report", {}).get("cause")))
    return rows
