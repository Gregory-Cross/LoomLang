"""A trial compiler whose programs write the whole record (observer ordinary, a4-pair, no planned stop). NOT for use.
rec.py START OUT_FOLDER [plant]. Each line is written here as an object, member by member as MEMBERS.md says it; what is known from the program becomes
fixed text, what is not is filled in. Not covered, and then the program says so and ends with 8: rules, a run that stops, a wrong kind of value,
divmod, a left shift of 0, a get outside of its tuple, numbers from 2^63 on."""
import json, pathlib, re, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent
OPT = ["-O1"]
class T:                                                        # a filled-in piece: one C statement that moves p
    def __init__(s, c): s.c = c
num = lambda e: T("p=num(p,%s);" % e); sh = lambda e: T("p=cs(p,&%s);" % e); pay = lambda e: T("p=co(p,%s->t,%s->n);" % (e, e)); buf = lambda e: T("p=co(p,%s,%s_n);" % (e, e))
def ser(x, out):
    if isinstance(x, T): out.append(x)
    elif isinstance(x, dict):
        out.append("{")
        for i, k in enumerate(sorted(x, key=lambda k: k.encode())): out.append((',' if i else '') + json.dumps(k, ensure_ascii=False) + ":"); ser(x[k], out)
        out.append("}")
    elif isinstance(x, list):
        out.append("[")
        for i, y in enumerate(x):
            if i: out.append(",")
            ser(y, out)
        out.append("]")
    else: out.append(json.dumps(x, ensure_ascii=False))
    return out
def code(x):
    """C that writes the object at p."""
    out, run = [], ""
    def lit():
        nonlocal run
        if run: out.append('memcpy(p,%s,%d); p+=%d;' % (cstr(run), len(run.encode()), len(run.encode())))
        run = ""
    for y in ser(x, []):
        if isinstance(y, T): lit(); out.append(y.c)
        else: run += y
    lit(); return "\n".join(out)
def cstr(s): return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("?", "\\?") + '"'
class Rec:
    def __init__(u, doc):
        u.doc, u.defs, u.o, u.n, u.pool = doc, doc["program"]["definitions"], [], 0, doc["pool"]; u.site_no = {}
        assert all("root" in d for d in u.defs.values()), "rules"; assert doc["context"]["descriptors"]["profile"] == "a4-pair"
        u.count = {"option": 2, "order": 3, "truth": 2}; u.count.update(dict(doc["declarations"])); u.choice = {c: i for i, c in enumerate(sorted(u.count))}
        used, todo = set(), [doc["admissions"][doc["offered"][0]], *doc["builtin_pool"], *(e[1] for d in u.defs.values() for e in d["sites"].values() if e[0] == "literal")]
        while todo:
            l = todo.pop()
            if l in used: continue
            used.add(l); v = u.pool[l]
            if isinstance(v, list) and v[0] != "natural": todo += v[1] if v[0] == "tuple" else [v[4]]
        u.empty = next((l for l in used if u.pool[l] == ["tuple", []]), None); u.empty = json.dumps(u.empty if u.empty is not None else ["builtin", "empty-tuple"], separators=(",", ":"), ensure_ascii=False); u.lits = {}
    def nat(u, l): v = u.pool[l]; return v if isinstance(v, int) else int(v[2][::-1], 2) if v[0] == "natural" else None
    def name(u, l): return '["canonical","natural-zero"]' if u.nat(l) == 0 else json.dumps(l, ensure_ascii=False)
    def w(u, s): u.o.append(s)
    def new(u, p): u.n += 1; return "%s%d" % (p, u.n)
    def place(u, d, k): return {"definition": d, "occurrence": k, "site": d + "." + k}
    def paid(u, name, d, k, a="A"):
        """The text of this payment, kept: this line needs it twice, and the line that takes the value needs it again."""
        u.top.append("O %s_;" % name)
        u.w("{ char *q=p; p=%s_.t; %s %s_.n=p-%s_.t; p=q; } const O *%s=&%s_;" % (name, code({"activation": num(a), "commit_ordinal": num("ord"), **u.place(d, k), "visit": num("visit")}), name, name, name, name))
    def common(u): return {"batch": T("p=co(p,batch_,batch_n);"), "observer": "ordinary", "start": T("p=co(p,context_,context_n);")}   # with start_context behind it
    def event(u, d, k, ev, w, c, source, quote, kind, stage, more=None, sized=False, a="A", size=None):
        """One committed event. w, c: C names of its price, or None for [1,0]. Leaves the payment under the name that it gives back."""
        me = u.new("o"); s = u.site_no.setdefault((d, k), len(u.site_no)); one = w is None; w, c = ("1", "0") if one else (w, c)
        u.w('if (%s>W || %s>C) uncovered("a stop"); N visit=++cnt[%d]; S was=bal,sum; W-=%s; C-=%s; ++ord; pair(&bal,W,C); pair(&sum,GW-W,GC-C);' % (w, c, s, w, c))
        if one: rq = [1, 0]
        else: u.w("S ask; pair(&ask,%s,%s);" % (w, c)); rq = sh("ask")
        if sized: u.w("S half,left; pair(&half,%s,0); pair(&left,W,C+%s);" % (w, c))
        u.paid(me, d, k, a); body = {x: y for x, y in stage.items()}; frag = [{"phase": "Quote", "requested": [num(w), None] if sized else rq, **quote}]
        frag += [{"construction_affordable": True, "phase": "PairCheck", "work_affordable": True}] if kind == "pair" else [{"affordable": True, "phase": "WorkCheck"}]
        if sized: frag += [{"pair": sh("half"), "phase": "WorkHold", "unreserved": sh("left")}] + ([size] if size else [])
        frag += [{"pair": rq, "phase": "FullHold", "unreserved": sh("bal"), **({"replaces": sh("half")} if sized else {})}]
        if ev == "get": frag += [body.pop("check")]; 
        frag += [{**body, "phase": "Stage"}, {"debit": rq, "paid_event": pay(me), "phase": "Commit", "publication": body}]
        x = {**u.common(), "activation": None if ev == "entry" else num("A"), "attempted_debit": rq, "balances_before": sh("was"), "committed_pair": sh("sum"), "committed_prefix_after": num("ord"), "committed_prefix_before": num("(ord-1)"),
             "debit_attempted": True, "deficits": [0, 0], "event": ev, "event_debit": rq, "fragments": frag, "held_account": [], "holds_consumed": [rq], "holds_reached": [sh("half"), rq] if sized else [rq], "holds_released": [],
             "initial": sh("initial_"), "kind": "private-event", "latest_debit": rq, "outstanding": [0, 0], "pending_arguments": T("p=pend(p);"), "phase": "Commit", "request_prefix": [], "requested": rq, "settled": sh("bal"),
             "source": source, "terminal": {"commit": pay(me)}, "trail_prefix": [], "visit": num("visit"), **u.place(d, k), **(more or {})}
        u.w("line(); " + code(x) + " *p++='\\n'; ++lines;"); return me
    def structure(u, d, k, x): u.w("line(); " + code({**u.common(), "activation": num("A"), "available": sh("bal"), "committed_prefix": num("ord"), "kind": "private-structure", **u.place(d, k), **x}) + " *p++='\\n'; ++lines;")
    # --- children: what waits is written once when a child begins, and taken away when it is there
    def kids(u, d, k, ks, stack, ev, target=None):
        got = []; t = u.new("c"); u.top.append("char %s[%d]; N %s_n=0;" % (t, 760 * max(1, len(ks)) + 40, t)); u.w("%s_n=0;" % t); con = stack == "PC"; h = u.new("h")
        if con: u.top.append("char %s[%d]; N %s_n=0;" % (h, 200 * max(1, len(ks)) + 40, h)); u.w("%s_n=0;" % h)
        for i, c in enumerate(ks):
            item = {"activation": num("A"), "child": c, "completed": T("*p++='['; p=co(p,%s,%s_n); *p++=']';" % (t, t)), "position": i + 1, **u.place(d, k), **({"target": target} if target else {"event": ev})}
            if con: item["contribution_reads"] = T("*p++='['; p=co(p,%s,%s_n); *p++=']';" % (h, h))
            m = u.new("m"); u.w("N %s=%s.n; { char *q=p; p=want(&%s,%s_n+%s+1400); %s *p++=','; %s.n=p-%s.t; p=q; }" % (m, stack, stack, t, h + "_n" if con else "0", code(item), stack, stack))
            v = u.site(d, c); u.w("%s.n=%s;" % (stack, m)); got.append(v)
            x = {"paid_event": pay(v[1]), "position": i + 1, "reference": sh(v[0] + ".s")}
            if not target: x["site"] = u.place(d, c)
            u.w("{ char *q=p; p=%s+%s_n; %s %s %s_n=p-%s; p=q; }" % (t, t, "*p++=',';" if i else "", code(x), t, t))
            if con: u.w("{ char *q=p; p=%s+%s_n; %s %s %s_n=p-%s; p=q; }" % (h, h, "*p++=',';" if i else "", code({"access": "argument-contribution", "contribution": num("H(&%s)" % v[0]), "phase": "OperandObtained", "position": i + 1, "reference": sh(v[0] + ".s")}), h, h))
        return got, T("*p++='['; p=co(p,%s,%s_n); *p++=']';" % (t, t)), T("*p++='['; p=co(p,%s,%s_n); *p++=']';" % (h, h))
    def header(u, i, r, kind, width=None, arity=None):
        return {"access": "operand-header", "contribution": num(width) if width else 1, "kind": kind, "phase": "Quote", "position": i, "reference": sh(r + ".s"), **({"width": num(width)} if width else {}), **({"arity": num(arity)} if arity else {})}
    def site(u, d, k, tail=False):
        """Code for a site; gives the C names of its value and of the payment that supplied it. In last place it ends the C function."""
        e = u.defs[d]["sites"][k]; op = e[0]; r = u.new("r")
        def done(o): 
            if tail: u.w("return %s;" % r)
            return r, o
        if op == "let":
            v, o = u.site(d, e[1]); b = u.new("b"); u.w("N %s=ord;" % b); at = {"binder": d + "." + k, "bound_at_prefix": num(b), "initializer_paid_event": pay(o), "let_site": u.place(d, k), "reference": sh(v + ".s")}
            u.structure(d, k, {**at, "transition": "let-extension"}); u.env[d + "." + k] = v, {**at, "activation": num("A")}; return u.site(d, e[2], tail)
        if op == "case_of":
            s = u.site_no.setdefault((d, k), len(u.site_no)); vis, before = u.new("v"), u.new("b"); u.w("N %s=++cnt[%d],%s=ord;" % (vis, s, before)); ch = [e[2], u.count[e[2]]]
            both = {"choice": ch, "subject_prefix_before": num(before), "subject_site": u.place(d, e[1]), "visit": num(vis)}; u.structure(d, k, {**both, "transition": "analysis-enter"})
            v, o = u.site(d, e[1]); po = u.new("o"); u.w('if (%s.v&1 || B(%s)->kind!=CASE || B(%s)->choice!=%d) uncovered("analysis of another kind");' % (v, v, v, u.choice[e[2]]))
            if not tail: u.w("R %s; const O *%s;" % (r, po))
            u.w("switch (B(%s)->alt) {" % v); first = {"access": "subject-header", "phase": "AnalysisSelection", "reference": sh(v + ".s")}
            for i, (n, b) in enumerate([*e[3], [None, e[4]]]):
                if b is None: u.w('default: uncovered("no arm");'); continue
                u.w("default: {" if n is None else "case %d: {" % n); at = u.new("b"); u.w("N %s=ord;" % at)
                sel = {**both, "accesses": [first], "selection": {"body": u.place(d, b), "kind": "else"}, "subject_header": {"alternative": num("B(%s)->alt" % v) if n is None else n, "choice": ch[0], "count": ch[1], "kind": "case"}, "subject_origin": pay(o), "subject_reference": sh(v + ".s"), "transition": "analysis-select"}
                if n is not None:
                    pl = u.new("r"); u.w("R %s=B(%s)->f[0];" % (pl, v)); bind = {"activation": num("A"), "analysis_site": u.place(d, k), "analysis_visit": num(vis), "binder": "%s.%s.b%d" % (d, k, i), "bound_at_prefix": num(at), "branch_position": i, "reference": sh(pl + ".s"), "subject_origin": pay(o), "subject_reference": sh(v + ".s")}
                    u.env["%s.%s.b%d" % (d, k, i)] = pl, bind; sel["selection"] = {"binding": bind, "body": u.place(d, b), "kind": "branch", "position": i}
                    sel["accesses"] = [first, {"access": "payload-reference", "obtained_reference": sh(pl + ".s"), "phase": "AnalysisSelection", "reference": sh(v + ".s")}]
                u.structure(d, k, sel); x = u.site(d, b, tail)
                if not tail: u.w("%s=%s; %s=%s; break;" % (r, x[0], po, x[1]))
                u.w("}")
            u.w("}"); 
            if tail: u.w("__builtin_unreachable();")
            return r, po
        if op == "local":
            v, src = u.env[e[1]]; u.w("R %s=%s;" % (r, v)); me = u.block(lambda: u.event(d, k, "local", None, None, src, {}, "work", {"reference": sh(r + ".s")})); return done(me)
        if op == "literal":
            c = u.lits.setdefault(e[1], "K%d" % len(u.lits)); u.w("R %s=%s;" % (r, c)); nm = json.loads(u.name(e[1])); me = u.block(lambda: u.event(d, k, "literal", None, None, {"literal": e[1], "reference": nm}, {}, "work", {"reference": nm})); return done(me)
        if op == "call":
            t = e[1]; ps = u.defs[t]["parameters"]; got, items, _ = u.kids(d, k, e[2], "PA", "call", t)
            stage = {"activation": num("(act+1)"), "bindings": [{"binder": t + "." + q, "bound_by_commit": num("ord"), "reference": sh(g[0] + ".s")} for q, g in zip(ps, got)], "definition": t}
            me = u.block(lambda: u.event(d, k, "call", None, None, {"child_sites": e[2], "formals": [t + "." + q for q in ps], "target": t}, {"prepayment": items}, "work", stage)); u.w("++act;")
            if tail and t == d: u.w("{ " + " ".join("R z%d=%s;" % (i, g[0]) for i, g in enumerate(got)) + " ".join("p%d=z%d;" % (i, i) for i in range(len(got))) + " } goto top;"); return None, None
            u.w(("return d_%s(%s);" if tail else "R " + r + "=d_%s(%s);") % (t, ",".join(g[0] for g in got))); return r, me
        if op in ("tuple", "case"):
            ks = e[1] if op == "tuple" else [e[3]]; got, items, reads = u.kids(d, k, ks, "PC", op); head = {"arity": len(ks), "kind": "tuple"} if op == "tuple" else {"alternative": e[2], "choice": e[1], "count": u.count[e[1]], "kind": "case"}
            u.w("blk *b_%s=block(%s,%d); %s R %s; %s.v=(N)b_%s; name(&%s.s); N w_%s=%s,c_%s=%d;" % (r, op.upper(), len(ks), " ".join("b_%s->f[%d]=%s;" % (r, i, g[0]) for i, g in enumerate(got)) + ("" if op == "tuple" else "b_%s->choice=%d; b_%s->alt=%d;" % (r, u.choice[e[1]], r, e[2])), r, r, r, r, r, "+".join(["H(&%s)" % g[0] for g in got] + [str(len(ks) + 1)]), r, len(ks) + 1))
            src = {"operands": items} if op == "tuple" else {"alternative": e[2], "choice": e[1], "count": u.count[e[1]], "operands": items}
            return done(u.block(lambda: u.event(d, k, op, "w_" + r, "c_" + r, src, {"arity": len(ks), "contribution_reads": reads}, "pair", {"header": head, "reference": sh(r + ".s"), "slots": [sh(g[0] + ".s") for g in got]})))
        ks = [e[1]] if op == "length" else e[1:3] if op == "get" else e[2]; ev = op if op != "prim" else e[1]; got, items, _ = u.kids(d, k, ks, "PP", ev); x = got[0][0]; y = got[1][0] if len(got) > 1 else None; src = {"operands": items}
        if op == "length":
            u.w('if (%s.v&1 || B(%s)->kind!=TUPLE) uncovered("length of no tuple"); N j_%s=B(%s)->size,w_%s=1+bits(j_%s),c_%s=bits(j_%s); R %s; %s.v=2*j_%s+1; name(&%s.s);' % (x, x, r, x, r, r, r, r, r, r, r, r))
            stage = {"accesses": [], "arity": num("j_" + r), "reference": sh(r + ".s"), "result_source": {"kind": "arity", "reference": sh(r + ".s")}, "route": "tuple", "width": num("c_" + r)}
            return done(u.block(lambda: u.event(d, k, ev, "w_" + r, "c_" + r, src, {"operand_headers": [u.header(1, x, "tuple", None, "j_" + r)]}, "pair", stage)))
        if op == "get":
            u.w('if (%s.v&1 || B(%s)->kind!=TUPLE || !(%s.v&1) || %s.v>>1>=B(%s)->size) uncovered("get outside"); N i_%s=%s.v>>1,b_%s=bits(i_%s),w_%s=2+b_%s,c_%s=0; R %s=B(%s)->f[i_%s];' % (x, x, y, y, x, r, y, r, r, r, r, r, r, x, r))
            check = {"accesses": [{"access": "index-value", "phase": "PositionCheck", "position": 2, "reference": sh(y + ".s"), "value": num("i_" + r)}], "arity": num("B(%s)->size" % x), "in_range": True, "index": sh(y + ".s"), "phase": "PositionCheck", "tuple": sh(x + ".s")}
            stage = {"check": check, "accesses": [{"access": "field-slot", "index": num("i_" + r), "obtained_reference": sh(r + ".s"), "phase": "Stage", "position": 1, "reference": sh(x + ".s")}], "reference": sh(r + ".s"), "result_source": {"kind": "field-slot", "reference": sh(r + ".s")}, "route": "in-range"}
            return done(u.block(lambda: u.event(d, k, ev, "w_" + r, "c_" + r, src, {"operand_headers": [u.header(1, x, "tuple"), u.header(2, y, "natural", "b_" + r)]}, "work", stage)))
        X, Y, a, b = "x_" + r, "y_" + r, "a_" + r, "b_" + r; u.w('if (!(%s.v&%s.v&1)) uncovered("no number"); N %s=%s.v>>1,%s=%s.v>>1,%s=bits(%s),%s=bits(%s);' % (x, y, X, x, Y, y, a, X, b, Y)); heads = [u.header(1, x, "natural", a), u.header(2, y, "natural", b)]
        v = lambda s: s + "_" + r
        if ev == "compare":
            u.w("N %s=maxi(%s,%s),%s=bits(2*(%s+%s+2)),%s=%s==%s?1+2*%s:1,%s=%s+%s+3+4*%s+%s,%s=2; int i_%s=%s<%s?0:%s==%s?1:2; R %s=ORDER[i_%s]; name(&%s.s);" % (v("m"), a, b, v("p"), a, b, v("g"), a, b, v("m"), v("w"), a, b, v("p"), v("g"), v("c"), r, X, Y, X, Y, r, r, r))
            u.top.append("char %s[400]; N %s_n=0; char *q_%s;" % (v("t"), v("t"), r)); t = v("t")
            u.w('if (%s!=%s) { char *q=p; p=%s; %s %s_n=p-%s; p=q; } else { N z=%s^%s,l=z?bits(z)-1:0; q_%s=%s; memcpy(q_%s,"{\\"digit_ranges\\":[",17); q_%s+=17; RANGE(q_%s,%s-1,l,1,&%s.s,"compare"); RANGE(q_%s,%s-1,l,2,&%s.s,"compare"); memcpy(q_%s,"],\\"first_difference\\":",21); q_%s+=21; if (z) q_%s=num(q_%s,l); else { memcpy(q_%s,"null",4); q_%s+=4; } memcpy(q_%s,",\\"method\\":\\"digits\\"}",19); q_%s+=19; %s_n=q_%s-%s; }'
                % (a, b, t, code({"digit_ranges": [], "method": "width", "widths": [num(a), num(b)]}), t, t, X, Y, r, t, r, r, r, a, x, r, a, y, r, r, r, r, r, r, r, r, t, r, t))
            price = {"R": 3, "T": num("4*" + v("p")), "a": num(a), "alpha": num("(%s+%s)" % (a, b)), "b": num(b), "gamma": num(v("g")), "m": num(v("m")), "p": num(v("p")), "route": "natural-compare"}; empty = T('memcpy(p,%s,%d); p+=%d;' % (cstr(u.empty), len(u.empty.encode()), len(u.empty.encode())))
            stage = {"construction": 2, "header": {"alternative": num("i_" + r), "choice": "order", "count": 3, "kind": "case"}, "order_witness": buf(t), "payload_source": {"kind": "admitted-empty-tuple", "reference": empty}, "reference": sh(r + ".s"), "slots": [empty]}
            return done(u.block(lambda: u.event(d, k, ev, v("w"), v("c"), src, {"b8_price": price, "operand_headers": heads}, "pair", stage, {"primitive": {"result_source": {"kind": "order-case", "reference": sh(r + ".s")}, "route": "natural-compare"}})))
        assert ev != "divmod", "divmod"
        m, R_, q_, g, W_, c, z = map(v, ("m", "R", "p", "g", "w", "c", "z")); T_ = v("T"); far = None
        u.w("N %s=maxi(%s,%s),%s,%s,%s,%s,%s,%s,%s;" % (m, a, b, R_, q_, g, W_, c, z, T_)); four = "%s=4*%s;" % (T_, q_); usual = "%s=bits(2*(%s+%s+2));" % (q_, a, b)
        if ev == "add": u.w("%s=%s+1; %s %s %s=2*(%s+1); %s=%s+%s;" % (R_, m, usual, four, g, m, z, X, Y))
        if ev == "sub": u.w("%s=%s; %s %s %s=2*(%s+1); %s=%s>%s?%s-%s:0;" % (R_, a, usual, four, g, m, z, X, Y, X, Y))
        if ev == "mul": u.w('if (%s+%s>63) uncovered("a large number"); %s=%s+%s; %s %s=%s+8*%s; %s=%s*%s+2*%s; %s=%s*%s;' % (a, b, R_, a, b, usual, T_, R_, q_, g, a, b, R_, z, X, Y))
        if ev in ("and", "or", "xor"): u.w("%s=%s; %s %s %s=%s+1; %s=%s%s%s;" % (R_, "mini(%s,%s)" % (a, b) if ev == "and" else m, usual, four, g, R_, z, X, {"and": "&", "or": "|", "xor": "^"}[ev], Y))
        if ev == "shl": u.w('if (!%s) uncovered("0 shifted left"); if (%s>62 || %s+%s>63) uncovered("a large number"); %s=%s+(1ull<<%s)-1; %s=bits(2*(%s+2)); %s %s=%s+%s; %s=%s<<%s;' % (X, Y, a, Y, R_, a, b, q_, R_, four, g, b, R_, z, X, Y))
        if ev == "shr": far = v("far"); u.w("int %s=%s>bits(%s); { N l=%s==1?0:1ull<<((%s-1)&63); %s=%s?1:%s>l+1?%s-l:1; } %s=bits(2*(%s+2)); %s %s=%s?1:%s+%s; %s=%s<64?%s>>%s:0;" % (far, b, a, b, b, R_, far, a, a, q_, a, four, g, far, b, R_, z, Y, X, Y))
        u.w("%s=%s+%s+%s+%s+%s; %s=bits(%s); if (%s>>63) uncovered(\"a large number\"); R %s; %s.v=2*%s+1; name(&%s.s);" % (W_, a, b, R_, T_, g, c, z, z, r, r, z, r))
        if ev in ("shl",): u.w("%s=%s+%s;" % (c, a, Y))
        if ev in ("add", "sub"): price = {"natural_%s_price" % ev: {"R": num(R_), "T": num(T_), "left_width": num(a), "m": num(m), "p": num(q_), "right_width": num(b), "work": num(W_)}}
        else: price = {"e4_price": {"R": num(R_), "T": num(T_), "a": num(a), "alpha": num("(%s+%s)" % (a, b)), "b": num(b), "gamma": num(g), "p": num(q_), "route": ev + ".natural"}}
        s1, s2 = v("s"), v("e"); u.top.append("char %s[400],%s[400],*q_%s; N %s_n,%s_n;" % (s1, s2, r, s1, s2)); q = "q_" + r
        rng = lambda *xs: " ".join("RANGE(%s,%s);" % (q, x) for x in xs); col = ['0,%s-1,1,&%s.s,"column"' % (a, x), '0,%s-1,2,&%s.s,"column"' % (b, y)]; amount = '%s-1,0,2,&%s.s,"amount"' % (b, y)
        def fill(t, body): u.w("%s=%s; *%s++='['; %s *%s++=']'; %s_n=%s-%s;" % (q, t, q, body, q, t, q, t))
        if ev in ("add", "sub"): fill(s1, rng(*col)); s2 = s1
        elif ev == "mul": fill(s1, rng(*col)); fill(s2, "")
        elif ev == "shl": fill(s1, rng(amount)); fill(s2, rng('0,%s-1,1,&%s.s,"copy"' % (a, x)))
        elif ev == "shr": fill(s1, rng(amount)); fill(s2, "if (%s<%s) RANGE(%s,%s,%s-1,1,&%s.s,\"copy\");" % (Y, a, q, Y, a, x))
        else:
            tt = R_; fill(s1, " ".join('if (mini(%s,%s)>=%s) RANGE(%s,mini(%s,%s)-1,%s-1,%d,&%s.s,"column");' % (tt, l, c, q, tt, l, c, i, nm) for i, l, nm in ((1, a, x), (2, b, y)))); fill(s2, rng(*('0,mini(%s,%s)-1,%d,&%s.s,"column"' % (c, l, i, nm) for i, l, nm in ((1, a, x), (2, b, y)))))
        kind = {"add": "constructed-sum", "sub": "constructed-difference", "mul": "constructed-product", "shl": "constructed-shift", "shr": "constructed-shift"}.get(ev, "constructed-bits")
        stage = {"binary_digits": T("*p++='\"'; p=digits(p,%s); *p++='\"';" % z), "digit_ranges": buf(s2), "natural": num(z), "reference": sh(r + ".s"), "width": num(c)}
        more = {"primitive": {"position_check": "unreached", "result_source": {"kind": kind, "reference": sh(r + ".s")}, "route": "natural-" + ev if ev in ("add", "sub") else ev + ".natural"}}; size = {"construction": num(c), "digit_ranges": buf(s1), "phase": "SizePass"}; quote = {**price, "operand_headers": heads}
        if not far: return done(u.block(lambda: u.event(d, k, ev, W_, c, src, quote, "work", stage, more, True, size=size)))
        me = u.new("o"); u.w("const O *%s; if (%s) {" % (me, far)); o1 = u.event(d, k, ev, W_, c, src, {**quote, "header_size": {"basis": "headers", "construction": 1, "size_pass": "unreached"}}, "work", {**stage, "digit_ranges": []}, more, True)
        u.w("%s=%s; } else {" % (me, o1)); o2 = u.event(d, k, ev, W_, c, src, quote, "work", stage, more, True, size=size); u.w("%s=%s; }" % (me, o2)); return done(me)
    def block(u, f):
        out = u.new("o"); u.w("const O *%s; {" % out); me = f(); u.w("%s=%s; }" % (out, me)); return out
    def definition(u, d):
        x = u.defs[d]; hold, u.o, u.top = u.o, [], []; u.env = {d + "." + q: ("p%d" % i, {"binder": d + "." + q, "bound_by_commit": num("bound"), "reference": sh("p%d.s" % i)}) for i, q in enumerate(x["parameters"])}
        u.site(d, x["root"], True); body, u.o = u.o, hold
        u.w("static __attribute__((noinline)) R d_%s(%s) {" % (d, ",".join("R p%d" % i for i in range(len(x["parameters"]))))); u.o += u.top; u.w("top:; { const N A=act,bound=ord;"); u.o += body; u.w("} }")
def nodes(u, label, at, out):
    stack = [label]
    while stack:
        l = stack[-1]; v = u.pool[l]
        if l in at: stack.pop(); continue
        kids = [] if u.nat(l) is not None else v[1] if v[0] == "tuple" else [v[4]]; todo = [x for x in kids if x not in at]
        if todo: stack += todo; continue
        n = u.nat(l); assert n is None or n < 1 << 62, "a large number"; assert " " not in l
        out.append("%s %s" % (u.name(l), "N %d" % n if n is not None else "T %d %s" % (len(kids), " ".join(str(at[x]) for x in kids)) if v[0] == "tuple" else "C %d %d %d" % (u.choice[v[1]], v[3], at[kids[0]]))); at[l] = len(out) - 1; stack.pop()
def compile_(doc, folder, plant=""):
    folder.mkdir(parents=True, exist_ok=True); u = Rec(doc); ctx = doc["context"]; entry = doc["program"]["entry"]; J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":")); off = doc["admissions"][doc["offered"][0]]
    for d in u.defs: u.definition(d)
    text, u.o, u.top = u.o, [], []; q = u.defs[entry]["parameters"][0]; bind = {"activation": 1, "bindings": [{"binder": entry + "." + q, "bound_by_commit": 1, "reference": sh("x.s")}], "definition": entry}
    u.event(entry, "entry", "entry", None, None, {"binder": entry + "." + q, "handle": T("p=cs(p,&handle_);"), "reference": sh("x.s")}, {}, "work", bind, a="1"); first = u.top + u.o
    order = "".join("{ blk *b=block(CASE,1); b->choice=%d; b->alt=%d; b->f[0]=EMPTY; ORDER[%d].v=(N)b; }" % (u.choice["order"], i, i) for i in range(3)); init = 'EMPTY.v=(N)block(TUPLE,0); set(&EMPTY.s,%s); %s' % (cstr(u.empty), order); decl = []
    at = {}
    def make(l):
        if l in at: return at[l]
        c = u.lits.get(l) or "K%d" % (len(u.lits) + len(at) + 1000); n = u.nat(l); decl.append("static R %s;" % c); v = u.pool[l]; nonlocal init
        if n is not None: assert n < 1 << 62; init += "%s.v=%d;" % (c, 2 * n + 1)
        else:
            ks = [make(y) for y in (v[1] if v[0] == "tuple" else [v[4]])]; init += "{ blk *b=block(%s,%d); %s %s.v=(N)b; }" % ("TUPLE" if v[0] == "tuple" else "CASE", len(ks), "".join("b->f[%d]=%s;" % z for z in enumerate(ks)) + ("" if v[0] == "tuple" else "b->choice=%d; b->alt=%d;" % (u.choice[v[1]], v[3])), c)
        init += "set(&%s.s,%s);" % (c, cstr(u.name(l))); at[l] = c; return c
    for l in list(u.lits): make(l)
    src = "\n".join(['#include "rec.h"', "static N cnt[%d]; static const char *const CHOICE[]={%s}; static S handle_;" % (len(u.site_no), ",".join(map(cstr, sorted(u.count))))] + decl + ["static R d_%s(%s);" % (d, ",".join("R" for _ in x["parameters"])) for d, x in u.defs.items()] + text +
        ["int main(int k,char **v) { struct rlimit l; getrlimit(RLIMIT_STACK,&l); if (l.rlim_cur!=l.rlim_max && !getenv(\"DEEP\")) { l.rlim_cur=l.rlim_max; setrlimit(RLIMIT_STACK,&l); setenv(\"DEEP\",\"1\",1); execv(\"/proc/self/exe\",v); }",
         init + ' R x=read_input(v[1]); set(&handle_,%s); GW=W=strtoull(v[2],0,10); GC=C=strtoull(v[3],0,10); if (GW>9999999999999 || GC>9999999999999) uncovered("allowance"); pair(&bal,W,C); initial_=bal; const N A=1; act=1; {' % cstr(J(doc["offered"][0]))] + first +
        ["} R r=d_%s(x); project(&r); fprintf(stderr,\"paid %%lu %%lu %%lu lines %%lu bytes %%lu\\n\",GW-W,GC-C,ord,lines,bytes); return 0; }" % entry]) + "\n"
    lib = (HERE/"rec.h").read_text()
    if plant: a, b = plant.split("=>"); assert a in src or a in lib, "no place"; src, lib = src.replace(a, b), lib.replace(a, b)
    (folder/"p.c").write_text(src); (folder/"rec.h").write_text(lib); g = doc["grant"]
    zero = any(u.nat(l) == 0 for l in u.pool); some = {**{k: v for k, v in ctx.items()}, "admitted_input": json.loads(u.name(off)), "choices": u.count, "entry": entry, "grant": g, "meaning_manifest": {"head_coverage": {}, "possible_effects": []}, "offered": doc["offered"], "selection": doc["selection"], **({"canonical_zero": ["canonical", "natural-zero"]} if zero else {})}
    out = []; nodes(u, off, {}, out); (folder/"input").write_text("%s\n%s,\"start_context\":%s\n%d\n%s\n" % (J(doc["batch"]), J(doc["start"]), "".join(ser(some, [])).replace(', ', ',') if False else "".join(ser(some, [])), len(out), "\n".join(out)))
    q = subprocess.run(["gcc", "-std=gnu11", *OPT, "-w", "-o", str(folder/"p"), str(folder/"p.c")], capture_output=True, text=True)
    if q.returncode: raise SystemExit(q.stderr[:1500])
if __name__ == "__main__":
    doc = json.loads(open(sys.argv[1], "rb").read()); f = pathlib.Path(sys.argv[2]); compile_(doc, f, sys.argv[3] if len(sys.argv) > 3 else ""); print(f/"p", f/"input", doc["grant"]["W"], doc["grant"]["C"])
