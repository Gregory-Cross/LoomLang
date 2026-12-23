"""Compare every settled value of the author's twelve worksheets with the evaluator's own records.

usage: python3 -B compare_facts.py EVALUATOR AUTHOR_FOLDER [--plant]
Each worksheet leaf ends in one class: equal, DIFF, open (the author wrote OPEN), nowire (the record has no such member).
The evaluator's record is rewritten into the worksheet's own shape (function view); nothing of the author's code is used.
--plant changes one evaluator value before the comparison: it must give a DIFF."""
import collections, json, pathlib, subprocess, sys
exe, home = sys.argv[1], pathlib.Path(sys.argv[2]); plant = "--plant" in sys.argv
none = "no such member"
def run(line, observer):
    d = json.loads(line)
    r = subprocess.run([exe, d["batch"] + "/" + d["start"], observer, "program-stdin", str(len(line))], input=line, capture_output=True, timeout=30)
    return r.returncode, r.stdout
def frag(e, name): return next((f for f in e["fragments"] if f["phase"] == name), {})
def origin(o):                          # of a completed operand, ready argument or binder
    if "origin" in o: q = o["origin"]; return dict(site=q["site"], structural=q["origin"], visit=q["visit"])
    return dict(paid_event=o["paid_event"]["commit_ordinal"])
def done(o, reads=None):
    x = dict(position=o["position"], reference=o["reference"], origin=origin(o))
    if "site" in o: x["site"] = o["site"]["site"]
    if "paid_event" in o: x["paid_event"] = o["paid_event"]["commit_ordinal"]
    if reads: x["contribution"] = reads[o["position"]]
    return x
def frames(e):                          # the worksheet joins the three stacks; sort both sides by site
    out = []
    for key, form in (("pending_arguments", "call"), ("pending_primitives", None), ("pending_construction", None)):
        for f in e.get(key, []):
            kind = form or {"add": "prim", "sub": "prim", "compare": "prim"}.get(f["event"], f["event"])
            reads = {r["position"]: r["contribution"] for r in f.get("contribution_reads", [])}
            out.append(dict(site=f["site"], activation=f["activation"], position=f["position"], form=kind,
                            current_child=f["definition"] + "." + f["child"], completed=[done(o, reads) for o in f["completed"]]))
    return out
def row(e):
    k, q = e["event"], frag(e, "Quote"); hs = q.get("operand_headers", []); kinds = [h["kind"] for h in hs]
    if k in ("entry", "local", "literal", "call", "tuple", "case"):
        return {"entry": "top.entry", "local": "local.read", "literal": "literal.read", "call": "call.ordinary", "tuple": "tuple.form", "case": "case.form"}[k]
    if k == "length": return "length.tuple" if kinds == ["tuple"] else "length.wrong-kind"
    if k == "get": return "get.wrong-kind" if kinds != ["tuple", "natural"] else "get.inside" if frag(e, "PositionCheck")["in_range"] else "get.outside"
    if kinds != ["natural"] * 2: return k + ".wrong-kind"
    return k + ".natural" if k != "compare" else "compare.same-width" if hs[0]["width"] == hs[1]["width"] else "compare.different-width"
def digits(rows): return [[r["position"], r["index"], r["digit"]] for r in rows]
def view_event(e, before):
    k, q, s, p = e["event"], frag(e, "Quote"), frag(e, "Stage"), "commit" in e["terminal"]
    ops = e["source"].get("operands") or q.get("prepayment") or []; stop = e["terminal"].get("stop", {})
    m = {}; f = m["facts"] = dict(site=e["site"], activation=e["activation"], visit=e["visit"], row=row(e), before=e["balances_before"], after=e["settled"],
        committed_pair=e["committed_pair"], committed_prefix=e["committed_prefix_before"], event_debit=e["event_debit"], request=e["requested"],
        status="paid" if p else stop["axis"], operands=[o["reference"] for o in ops], interned=s.get("interned"),
        result=s.get("reference") if p and k != "entry" and k != "call" else e["source"]["reference"] if k == "entry" else None)
    phases = [x["phase"] for x in e["fragments"]]
    v = m["evidence_model"] = dict(deficits=e["deficits"], fragments=phases, holds=e["holds_reached"], released_holds=e["holds_released"],
        outstanding_at_end=e["outstanding"], operands_ordered=[{a: b for a, b in done(o).items() if a not in ("position", "site")} for o in ops],
        ready=[done(o) for o in ops], pending=frames(e), price_known=e["requested"], result_reference=f["result"], formation_interned=f["interned"],
        last_debit_before=before[0], last_paid_event_before=before[1], check=dict(work_affordable=stop.get("axis") != "work"))
    if "PairCheck" in phases: v["check"] = {a: b for a, b in frag(e, "PairCheck").items() if a != "phase"}
    elif frag(e, "ConstructionCheck"): v["check"]["construction_affordable"] = False
    elif k in ("add", "sub") and f["row"].endswith("natural") and p: v["check"]["construction_affordable"] = True
    src = e["source"]
    if k == "entry": v["source"] = dict(input=src["reference"])
    elif k == "literal": v["source"] = dict(literal=src["literal"])
    elif k == "local":
        pay = src.get("subject_origin") or src.get("initializer_paid_event") or src.get("argument_paid_event")
        v["source"] = dict(binder=src["binder"], bound_at_prefix=src.get("bound_at_prefix", src.get("bound_by_commit")), binding_origin=pay["commit_ordinal"] if pay else src["bound_by_commit"])
    if k == "call": v["target"] = src["target"]; v["assignments"] = [o["paid_event"]["commit_ordinal"] for o in ops]
    h = q.get("operand_headers")
    if h: v["quote_headers"] = [{a: x[a] for a in ("kind", "reference", "width", "arity") if a in x} for x in h]
    parts = v["price_parts"] = {}
    price = q.get("natural_add_price") or q.get("natural_sub_price")
    if price: parts.update(R=price["R"], T=price["T"], m=price["m"], p=price["p"], a=price["left_width"], b=price["right_width"], alpha=price["left_width"] + price["right_width"], gamma=2 * (price["m"] + 1), construction=e["requested"][1])
    if "b8_price" in q: parts.update({a: q["b8_price"][a] for a in ("R", "T", "a", "alpha", "b", "gamma", "m", "p", "contributions") if a in q["b8_price"]})
    for n in ("wrong_kind_add_price", "wrong_kind_sub_price"):
        if n in q: parts["contributions"] = q[n]["contributions"]
    if k in ("get", "length") and f["row"].endswith(("wrong-kind", "outside")): parts["contributions"] = [x["contribution"] for x in h]
    if f["row"] == "length.tuple": parts.update(arity=h[0]["arity"], bits_arity=e["requested"][1])
    if k in ("tuple", "case"):
        hs = [r["contribution"] for r in q["contribution_reads"]]; parts.update(h=hs if k == "tuple" else hs[0], j=q["arity"], s=sum(hs))
        v["ready"] = [done(o, {r["position"]: r["contribution"] for r in q["contribution_reads"]}) for o in ops]
    parts.setdefault("construction", e["requested"][1])
    if frag(e, "SizePass"): v["digits"] = dict(size_pass=dict(ordered_reads=digits(frag(e, "SizePass")["digit_reads"]), read_set=digits(frag(e, "SizePass")["digit_reads"])), emit_pass=None if p else "unreached")
    elif price: v["digits"] = dict(size_pass="unreached", emit_pass="unreached")
    if frag(e, "PositionCheck"): x = frag(e, "PositionCheck"); v["position_check"] = dict(arity=x["arity"], inside=x["in_range"]); v["slot_read"] = dict(position_zero_based=s["accesses"][0]["index"], reference=s["accesses"][0]["obtained_reference"]) if s["accesses"] else None
    if "order_witness" in s:
        v["comparison_digit_reads"] = digits(s["order_witness"]["digit_reads"])
    if "header" in s and s["header"]["kind"] == "case": v["comparison_ordinal"] = s["header"]["alternative"]
    if "header" in s: v["stage_header"] = dict(s["header"], reference=s["reference"]); v["stage_slots"] = s["slots"]; (v["stage_header"].update(ordinal=v["stage_header"].pop("alternative"), slots=1) if s["header"]["kind"] == "case" else None)
    if "binary_digits" in s: v["stage_header"] = dict(kind="natural", width=s["width"], reference=s["reference"]); v["stage_digits_low_first"] = s["binary_digits"][::-1]
    w = frag(e, "WorkCheck").get("width_evidence")
    if w: v.update(construction_width_set=w["possible_widths"]["members"], construction_deficit_image=w["deficit_image"]["members"], construction_deficit_status=w["classification"], minimum_construction_deficit=w["minimum"],
        symbolic_deficit=dict(effective_C=w["symbolic_deficit"]["C"], operands=w["symbolic_deficit"]["operands"], event=[w["symbolic_deficit"]["site"], w["symbolic_deficit"]["visit"]], expression=w["symbolic_deficit"]["expression"], row=w["symbolic_deficit"]["price_row"]))
    return m
def header(h, r=None):
    x = {a: b for a, b in h.items() if a not in ("alternative",)}
    if "alternative" in h: x.update(ordinal=h["alternative"], slots=1)
    if r is not None: x["reference"] = r
    return x
def view_line(e, open_):
    t = e["transition"]; f = dict(site=e["site"], structure=t); v = dict(available=e["available"], prefix=e["committed_prefix"]); d = v["detail"] = {}
    f["activation"] = e.get("callee_activation", e["activation"])
    if "visit" in e: f["visit"] = e["visit"]
    if t == "analysis-select":
        s = e["selection"]; b = s.get("binding", {}); f.update(subject=e["subject_reference"], choice=e["choice"][0], selection={"Q-CaseNone": "outside"}.get(s["kind"], s["kind"]), position=s.get("position"), binding=b.get("binder"), value=b.get("reference", s.get("reference")))
        d.update(subject_header=header(e["subject_header"], e["subject_reference"]), subject_paid_event=e["subject_origin"]["commit_ordinal"], subject_origin=dict(paid_event=e["subject_origin"]["commit_ordinal"]), payload_read=next((a["obtained_reference"] for a in e["accesses"] if a["access"] == "payload-reference"), None))
    if t == "rule-selection":
        arg = e["ready_arguments"]; heads = [(r, False) for r in e.get("rejected", [])] + ([(e["selected"], True)] if "selected" in e else [])
        f.update(target=e["target"], arguments=[a["reference"] for a in arg], attempts=[x for _, x in heads], selection=e["selected"]["rule"] if "selected" in e else e["selection"],
                 bindings={b["binder"]: b["reference"] for b in e["selected"]["substitution"]} if "selected" in e else {})
        if "call_commit_ordinal" in e:
            trace = []
            for r, ok in heads:
                rows = []
                for a in r["accesses"]:
                    if a["access"] == "pattern-header": rows.append(dict(rule=r["rule"], parameter_position=a["parameter_position"], payload_depth=a["payload_depth"], header=header(a["header"], a["reference"])))
                    if a["access"] == "pattern-payload-reference": rows.append(dict(parameter_position=a["parameter_position"], payload_depth=a["payload_depth"], slot=1, reference=a["obtained_reference"]))
                if not ok: rows.append(dict(parameter_position=r["failing_position"], payload_depth=r["failure"]["payload_depth"], mismatch_model={"non-case": "kind", "different-tag": "tag"}[r["failure"]["reason"]]))
                trace.append(rows)
            d.update(argument_producers=[a["paid_event"]["commit_ordinal"] for a in arg], incoming_call=e["call_commit_ordinal"], binding_prefix=e["committed_prefix"], read_trace=trace,
                     argument_origins=[dict(reference=a["reference"], paid_event=a["paid_event"]["commit_ordinal"], origin=origin(a)) for a in arg])
    if t == "analysis-subject-cut": d["originating_cut"] = dict(site=e["stop"]["site"], visit=e["stop"]["visit"], axis=e["stop"]["axis"])
    if t == "let-extension": o = e["initializer_paid_event"]["commit_ordinal"]; f.update(binding=e["binder"], value=e["reference"]); d.update(bound_at_prefix=e["bound_at_prefix"], initializer=dict(reference=e["reference"], paid_event=o, origin=dict(paid_event=o)))
    return dict(facts=f, evidence_model=v)
def view(e, state):
    base = {k: e[k] for k in ("batch", "start", "observer", "kind")}
    if "start_context" in e: base["start_context"] = e["start_context"]
    if e["kind"] == "private-event":
        base.update(view_event(e, state["before"])); 
        if "commit" in e["terminal"]: state["before"] = [e["event_debit"], e["terminal"]["commit"]["commit_ordinal"]]
        base["evidence_model"]["pending_subjects"] = list(state["open"]); state["pair"] = e["committed_pair"]
    elif e["kind"] == "private-structure":
        base.update(view_line(e, state["open"])); me = dict(site=e["site"], activation=e["activation"], visit=e.get("visit")); t = e["transition"]
        if t == "analysis-enter": state["open"].append(me)
        if t == "analysis-select": state["open"].pop()
        base["evidence_model"].update(pair=state["pair"], pending_subjects=list(state["open"]))
        if t == "analysis-subject-cut": state["open"].pop()
    elif e["kind"] == "public-projection":
        base["projection"] = e["projection"]; t = []
        for a in e["private_projection_accesses"]:
            x = dict(reference=a["reference"], role={"natural-payload": "natural-content", "construction-header": "header", "construction-slot": "slot"}[a["access"]])
            if "failure_argument" in a: x["failure_argument"] = a["failure_argument"]
            if x["role"] == "slot": x.update(position=a["position"], child_reference=a["obtained_reference"])
            t.append(x)
        base["traversal"] = t
    else: base["report"] = e["report"]
    return base
count, seen = collections.Counter(), collections.defaultdict(list)
def walk(a, e, path, where):
    if a == "OPEN": count["open"] += 1; return
    if e is none: 
        n = len(json.dumps(a)) and leaves(a); count["nowire"] += n; seen["nowire " + path].append(where); return
    if isinstance(a, dict) and isinstance(e, dict):
        for k in a: walk(a[k], e.get(k, none), path + "." + k, where)
        return
    if isinstance(a, list) and isinstance(e, list) and len(a) == len(e) and not all(isinstance(x, (int, str)) for x in a + e):
        for x, y in zip(a, e): walk(x, y, path + "[]", where)
        return
    if a == e and type(a) == type(e): count["equal"] += max(1, leaves(a)); return
    if isinstance(a, list) and isinstance(e, list) and len(a) == len(e) and "OPEN" in a:
        for x, y in zip(a, e): walk(x, y, path + "[]", where)
        return
    if path.endswith("read_set") and sorted(a) == sorted(e): count["equal"] += leaves(a); return
    count["DIFF"] += 1; seen["DIFF " + path].append((where, a, e))
def leaves(x): return sum(map(leaves, x.values())) if isinstance(x, dict) else sum(map(leaves, x)) if isinstance(x, list) else 1
for line in (home / "DOCUMENTS.jsonl").read_bytes().splitlines():
    name = json.loads(line)["start"]; mine = (home / f"RECORD-{name}.jsonl").read_bytes(); got = {}
    for observer in ("ordinary", "linked-exact"):
        code, raw = run(line, observer); got[observer] = raw
        assert code == 0, (name, code)
        if mine == raw: print(name, observer, "whole stream equal byte for byte", len(raw), "bytes"); count["byte-equal streams"] += 1
    a = [json.loads(x) for x in mine.splitlines()]; e = [json.loads(x) for x in got["ordinary"].splitlines()]
    l = [json.loads(x) for x in got["linked-exact"].splitlines()]
    count["lines"] += len(e); assert len(a) == len(e) == len(l), name
    def same_but(o, x):                 # the observers differ only in the label and two projection members
        x = dict(x, observer=o["observer"])
        if o["kind"] == "public-projection": x["projection"] = {k: v for k, v in x["projection"].items() if k not in ("available", "selected_debit")}; x["private_projection_accesses"] = [dict(y, observer=o["observer"]) for y in x["private_projection_accesses"]]
        return o == x
    count["linked lines equal to ordinary except label and sample"] += sum(map(same_but, e, l))
    if plant and name == "A09": e[-2]["deficits"] = [5, 3]
    state = dict(before=[[0, 0], None], open=[], pair=[0, 0])
    for n, (x, y) in enumerate(zip(a, e), 1):
        w = view(y, state); where = f"{name}:{n}"
        if x["kind"] == "public-projection": 
            t = x.pop("private_projection_accesses")["logical_traversal"]
            t = [r for r in t if not (r["role"] == "header" and r["kind"] == "natural")]    # the record has no line for a natural's header
            x["traversal"] = [{k: v for k, v in r.items() if k in ("reference", "role", "position", "child_reference", "failure_argument")} for r in t]
        for p in (x.get("evidence_model", {}).get("pending"), w.get("evidence_model", {}).get("pending")):
            if p: p.sort(key=lambda f: (f["site"], f["activation"]))
        x.pop("wire_members", 0), x.pop("terminal_wire", 0)
        walk(x, w, x["kind"], where)
print(dict(count))
for k, v in sorted(seen.items()): print(k, len(v), v[:3] if k.startswith("D") else sorted({x.split(":")[0] for x in v}))
