"""Bring the reference evaluator's private records to the normal form of deval.py. Reads only the evaluator's output."""
def T(x): return tuple(T(i) for i in x) if isinstance(x, list) else x
def loc(r): return (r["definition"], r["occurrence"], r["visit"], r["activation"])
def prod(o):
    """producer of an operand: its Commit ordinal, or ('bare', site, visit, activation of the analysis)"""
    if o is None: return None
    if "commit_ordinal" in o: return o["commit_ordinal"]
    return ("bare", o["definition"], o["occurrence"], o["visit"], o["activation"])
def show(c):
    """value text as the projection prints it (page REF 5221-46; DEFINITION.md leaves the spelling out)"""
    if isinstance(c, int): return str(c)
    if c[0] == "t": return "⟨" + ",".join(show(x) for x in c[1:]) + "⟩"
    return "%s.%d(%s)" % (c[1], c[2], show(c[3]))
def content(c): return c if isinstance(c, int) else show(c)
def lst(p): return tuple(p) if p is not None else None
def rng(w):
    if w is None: return None
    if w["kind"] == "set":
        m = w["members"]; assert m == list(range(m[0], m[-1] + 1)); return (m[0], m[-1])
    return (w["lower"], w["upper"])
def operand(o):                                      # (name, own Commit or None, analysis of a bare none or None)
    og = o.get("origin")
    return (T(o["reference"]), o["paid_event"]["commit_ordinal"] if o.get("paid_event") else None,
            (og["definition"], og["occurrence"], og["visit"], og["activation"]) if og else None)
def acc(a):
    return [({"pattern-header": "header", "pattern-payload-reference": "payload"}[x["access"]], x["parameter_position"], x["payload_depth"], T(x["reference"]))
            for x in a if x["access"] != "empty-payload-header"]
def reference(rows, observer):
    out = []; end = None
    for r in rows:
        if r["kind"] == "private-event":
            fr = {f["phase"]: f for f in r["fragments"]}; q = fr.get("Quote", {}); st = fr.get("Stage", {}); we = fr.get("WorkCheck", {}).get("width_evidence") or {}
            isg = "check" in str(r.get("event")) or r.get("event") in ("guard", "test")
            ops = r["source"].get("operands") if r["event"] != "call" else q.get("prepayment")
            t = r["terminal"]; stop = t.get("stop"); host = stop and stop["phase"] == "HostStop"
            e = dict(kind="event", loc=loc(r), op=r["event"], operands=[operand(o) for o in ops or []], pre=lst(r["balances_before"]), prefix=r["committed_prefix_before"],
                     request=lst(r["requested"]), deficits=lst(r["deficits"]), phases=[f["phase"] for f in r["fragments"]], released=[tuple(x) for x in r["holds_released"]],
                     reached=[tuple(x) for x in r["holds_reached"]], debit=tuple(r["event_debit"]), post=tuple(r["settled"]), total=tuple(r["committed_pair"]),
                     ordinal=t["commit"]["commit_ordinal"] if "commit" in t else None, result=T(st.get("reference")), interned=st.get("interned"), opens=st.get("activation"),
                     S=rng(we.get("possible_widths")), Sdef=rng(we.get("deficit_image")), measured=fr.get("SizePass", {}).get("construction"),
                     host=(stop["after"], stop["cause"], stop["committed_prefix"], tuple(stop["committed_pair"]), tuple(stop["outstanding_at_stop"])) if host else None)
            if r["event"] == "entry" and st: e["result"] = T(st["bindings"][0]["reference"])
            e["binder"] = r["source"].get("binder") if r["event"] == "local" else None
            pc = fr.get("PositionCheck"); e["position"] = ("index" if pc["accesses"] else "header", pc["in_range"]) if pc else None
            w = st.get("order_witness"); e["witness"] = None if not w else ("width",) if w["method"] == "width" else ("digits", w["first_difference"], len(w["digit_reads"]) // 2)
            out.append(e)
            if stop and not end: end = dict(end="host" if host else "cut", axis=stop.get("axis"), cause=stop.get("cause"), loc=(stop["definition"], stop["occurrence"], stop["visit"]))
        elif r["kind"] == "private-structure":
            t = r["transition"]
            if t == "analysis-enter": out.append(dict(kind="enter", loc=loc(r), prefix=r["committed_prefix"]))
            elif t == "analysis-subject-cut": out.append(dict(kind="subject-cut", loc=loc(r), prefix=r["committed_prefix"]))
            elif t == "let-extension":
                o = r.get("initializer_origin") or r["initializer_paid_event"]; out.append(dict(kind="let", loc=(r["definition"], r["occurrence"], r["activation"]), binder=r["binder"], ref=T(r["reference"]), producer=prod(o), prefix=r["committed_prefix"]))
            elif t == "analysis-select":
                x = r["selection"]; b = x.get("binding") or {}
                out.append(dict(kind="select", loc=loc(r), prefix=r["committed_prefix"], subject=T(r["subject_reference"]), producer=prod(r["subject_origin"]),
                                sel={"Q-CaseNone": "none"}.get(x["kind"], x["kind"]), pos=x.get("position"), bound=T(b.get("reference"))))
            elif t == "rule-selection":
                if r["selection"] == "unreached": out.append(dict(kind="unreached", loc=loc(r), target=r["target"], prefix=r["committed_prefix"])); continue
                s = r.get("selected"); sb = lambda l: [(x["binder"].split(".")[-1], x["parameter_position"], x["payload_depth"], T(x["reference"])) for x in l]
                out.append(dict(kind="matcher", loc=loc(r), target=r["target"], act=r["callee_activation"], ordinal=r["call_commit_ordinal"], prefix=r["committed_prefix"],
                                args=[operand(o) for o in r["ready_arguments"]], rejected=[(x["rule"], x["failing_position"], acc(x["accesses"]), sb(x["discarded_bindings"])) for x in r["rejected"]],
                                selected=(s["rule"], acc(s["accesses"]), sb(s["substitution"])) if s else None))
                if r["selection"] == "unmatched": end = dict(end="failure", axis=None, cause=None, loc=loc(r)[:3])
            else: raise ValueError("unknown structure row " + t)
        elif r["kind"] == "public-projection":
            p = r["projection"]; end = end or dict(end="return", axis=None, cause=None, loc=None)
            f = p.get("failure"); end.update(result=p.get("result"), failure=(f["payload"]["definition"], tuple(f["payload"]["arguments"])) if f else None, pstop=p.get("stop"),
                                             selected=(tuple(p["selected_debit"]), tuple(p["available"])) if observer == "linked-exact" else None)
        elif r["kind"] == "pre-entry": end = dict(end="pre-entry", report=r["report"])
    return out, end
def mine(res, observer):
    out = []
    op1 = lambda o, call: (o[0], o[1] if isinstance(o[1], int) else (o[1][2] if call else None), None if isinstance(o[1], int) else o[1][1])
    pr = lambda p: p if isinstance(p, int) else ("bare",) + p[1]
    wr = {"p": lambda b: "%s.%s" % b[1:], "l": lambda b: "%s.%s" % b[1:], "b": lambda b: "%s.%s.b%d" % b[1:], "r": lambda b: "%s.r%d.%s" % b[1:]}
    total = (0, 0)
    for r in res["rows"]:
        k = r["kind"]
        if k == "event":
            total = (total[0] + r["debit"][0], total[1] + r["debit"][1]); ph = r["phases"]; rq = r["request"]; h = None
            if r.get("host"):
                e = res["end"]; h = (e["after"], e["cause"], e["prefix"], tuple(e["paid"]), tuple(e["outstanding"]))
            reached = ([(rq[0], 0)] if "WorkHold" in ph else []) + ([tuple(rq)] if "FullHold" in ph else [])
            call = r["op"] == "call"
            out.append(dict(kind="event", loc=r["loc"], op=r["op"], operands=[op1(o, call) for o in r["operands"]] if not (call and h and h[0] == "before-quote") else [], pre=r["pre"], prefix=r["prefix"], request=rq, deficits=r["deficits"], phases=ph,
                            released=r.get("released", []), reached=reached, debit=r["debit"], post=r["post"], total=total, ordinal=r["ordinal"], result=None if call else r["result"], interned=r["interned"],
                            opens=r.get("opens"), S=r["S"], Sdef=r.get("Sdef"), measured=r["measured"], host=h, binder=wr[r["binder"][0]](r["binder"]) if "binder" in r else None,
                            position=r.get("position") if r["ordinal"] else None, witness=r.get("witness") if r["ordinal"] else None))
        elif k == "let": out.append(dict(kind=k, loc=r["loc"], binder=wr["l"](r["binder"]), ref=r["ref"], producer=pr(r["producer"]), prefix=r["prefix"]))
        elif k == "select": out.append(dict(kind=k, loc=r["loc"], prefix=r["prefix"], subject=r["subject"], producer=pr(r["producer"]), sel=r["sel"], pos=r.get("pos"), bound=r.get("bound")))
        elif k == "matcher":
            s = r["selected"]
            out.append(dict(kind=k, loc=r["loc"], target=r["target"], act=r["act"], ordinal=r["ordinal"], prefix=r["prefix"], args=[op1(o, True) for o in r["args"]],
                            rejected=[(x["rule"], x["failed"], x["accesses"], x["tentative"]) for x in r["rejected"]], selected=(s["rule"], s["accesses"], s["sub"]) if s else None))
        else: out.append(dict(r))
    e = res["end"]; l = e.get("loc")
    end = dict(end=e["end"], axis=e.get("axis"), cause=e.get("cause"), loc=tuple(l[:3]) if l else None, result=content(e["result"]) if e["end"] == "return" else None,
               failure=(e["target"], tuple(content(a) for a in e["args"])) if e["end"] == "failure" else None,
               pstop={"axis": e["axis"]} if e["end"] == "cut" else {"cause": e["cause"]} if e["end"] == "host" else None,
               selected=(e["selected_debit"], e["selected_available"]) if observer == "linked-exact" else None)
    return out, end
def difference(a, b):
    """first difference between two normal records (mine, reference), or None"""
    (ra, ea), (rb, eb) = a, b
    for i, (x, y) in enumerate(zip(ra, rb)):
        if x != y:
            ks = [k for k in sorted(set(x) | set(y)) if x.get(k) != y.get(k)]
            return "row %d %s %s: %s" % (i, x.get("kind"), x.get("loc"), "; ".join("%s mine=%r ref=%r" % (k, x.get(k), y.get(k)) for k in ks[:4]))
    if len(ra) != len(rb): return "row count mine=%d ref=%d" % (len(ra), len(rb))
    if ea != eb: return "end: " + "; ".join("%s mine=%r ref=%r" % (k, ea.get(k), eb.get(k)) for k in sorted(set(ea) | set(eb)) if ea.get(k) != eb.get(k))
    return None
