"""Which forms a start reaches, read from the evaluator's own records (never from the maker's labels). Importable.

rows(records) -> [(site, visit, row, W, C or None, status)]; features(document, records, exit) -> set of labels "group:value"."""
import collections
def row(e):
    """The payment row of E3-b that one private-event belongs to."""
    k = e["event"]
    if k == "entry": return "top.entry"
    if k in ("literal", "local"): return k + ".read"
    if k == "call": return "call.ordinary"
    if k in ("tuple", "case"): return k + ".form"
    if not e["fragments"]: return k + ".?"                             # stopped before the quote: nothing is read yet
    hs = e["fragments"][0]["operand_headers"]; kinds = [h["kind"] for h in hs]
    if k == "length": return "length." + ("tuple" if kinds == ["tuple"] else "wrong-kind")
    if k == "get":
        if kinds != ["tuple", "natural"]: return "get.wrong-kind"
        z = [f["in_range"] for f in e["fragments"] if f["phase"] == "PositionCheck"]
        return "get." + ("in-or-out" if not z else "inside" if z[0] else "outside")     # equal price, unknown before the check
    if kinds != ["natural"] * 2: return k + ".wrong-kind"
    return k + ".natural" if k != "compare" else "compare." + ("same" if hs[0]["width"] == hs[1]["width"] else "different") + "-width"
def status(e):
    t = e["terminal"]; s = t.get("stop")
    if not s: return "commit"
    if s["phase"] == "HostStop": return s["after"]
    d = e["deficits"]
    if e["event"] in ("add", "sub") and s["axis"] == "work": return "work" if row(e).endswith("natural") else s["axis"]                         # arithmetic: the construction is not known yet
    return "both" if d[0] and d[1] else s["axis"]
def rows(rec):
    return [([e["definition"], e["occurrence"]], e["visit"], row(e), *(e["requested"] or (None, None)), status(e)) for e in rec if e["kind"] == "private-event"]
def children(n):
    k = n[0]
    if k in ("local", "literal"): return []
    if k == "let": return [("init", n[1]), ("body", n[2])]
    if k == "call": return [("arg", x) for x in n[2]]
    if k == "tuple": return [("field", x) for x in n[1]]
    if k == "case": return [("payload", n[3])]
    if k == "case_of": return [("subject", n[1])] + [("arm", b) for _, b in n[3]] + ([("else", n[4])] if n[4] else [])
    if k == "prim": return [("left", n[2][0]), ("right", n[2][1])]
    return [("operand", n[1])] if k == "length" else [("tuple", n[1]), ("index", n[2])]
form = lambda n: n[1] if n[0] == "prim" else n[0]
def bucket(n, cuts): return next((str(c) if c == (cuts[i - 1] + 1 if i else c) else "<=%d" % c for i, c in enumerate(cuts) if n <= c), ">%d" % cuts[-1])
W = (1, 2, 3, 4, 8, 16, 30, 31, 32, 33, 62, 63, 64, 65, 66, 128, 1024)
def tails(d):
    """The sites of a definition in whole-result position."""
    out, todo = set(), [d["root"]] if "root" in d else [r["body"] for r in d["rules"]]
    while todo:
        s = todo.pop(); out.add(s); n = d["sites"][s]
        todo += [n[2]] if n[0] == "let" else [b for _, b in n[3]] + ([n[4]] if n[4] else []) if n[0] == "case_of" else []
    return out
def tree_depth(d, s): return 1 + max([tree_depth(d, c) for _, c in children(d["sites"][s])] or [0])
def value_depth(pool, r):
    v = pool[r]; return 0 if isinstance(v, int) or v[0] == "natural" else 1 + max([value_depth(pool, x) for x in (v[1] if v[0] == "tuple" else [v[4]])] or [0])
def features(doc, rec, code):
    f = set(); add = f.add; defs = doc["program"]["definitions"]; g = doc["grant"]; ctx = doc["context"]
    add("profile:" + ctx["descriptors"]["profile"])
    if code or not rec: add("ending:exit%d" % code); return f
    last = rec[-1]
    if last["kind"] == "pre-entry": add("ending:pre-entry"); add("cause:" + last["report"]["cause"]); return f
    ev = [e for e in rec if e["kind"] == "private-event"]; st = [e for e in rec if e["kind"] == "private-structure"]
    p = last["projection"]; e = ev[-1]
    end = "return" if "result" in p else "unmatched" if "failure" in p else ("cut-" if "axis" in p["stop"] else "stop-") + status(e)
    add("ending:" + end)
    if end[:3] in ("cut", "sto"): add("%s@%s" % (end, row(e))); add("stopped-visit:" + bucket(e["visit"], (1, 2, 3, 8)))
    add("events:" + bucket(len(ev), (1, 2, 3, 8, 16, 32, 64, 256)))
    # activations: depth of the call that opened each
    depth = {1: 1}; how = {}; tail = {d: tails(v) for d, v in defs.items()}; reached = collections.defaultdict(set); jumps = collections.Counter()
    for x in ev:
        d, s = x["definition"], x["occurrence"]; a = x["activation"]; r = row(x); paid = status(x) == "commit" or "commit" in x["terminal"]
        if s != "entry": reached[d].add(s)
        add("row:" + r); paid and add("paid:" + r); add("visit:" + bucket(x["visit"], (1, 2, 3, 4, 8, 32)))
        if s == "entry": continue
        add("frame-depth:" + bucket(depth.get(a, 0), (1, 2, 3, 4, 8, 32)))
        n = defs[d]["sites"][s]
        if n[0] == "call" and paid:
            b = [z for z in x["fragments"] if z["phase"] == "Stage"][0]["activation"]
            jump = d == n[1] and s in tail[d]; depth[b] = depth[a] + (0 if jump else 1); how[b] = jump
            kind = "jump" if jump else "self" if d == n[1] else "other"; add("call:%s-%s" % (kind, "root" if "root" in defs[n[1]] else "ruled"))
            if jump: jumps[(d, a)] += 1; add("chained-jumps:" + ("yes" if how.get(a) else "no"))
            if n[1] != d and s in tail[d]: add("call:tail-other")
            add("arity:" + bucket(len(n[2]), (1, 2, 3, 4, 8, 32)))
        pr = x.get("primitive", {}); q = (x["fragments"] or [{}])[0]
        if pr: add("route:%s/%s" % (r, pr["route"])); add("result-source:%s/%s" % (r, pr["result_source"].get("kind") if isinstance(pr.get("result_source"), dict) else "none"))
        hs = q.get("operand_headers", [])
        for h in hs: add("operand-kind:%s-%d-%s" % (x["event"], h["position"], h["kind"])); "width" in h and add("width-in:%s:%s" % (x["event"], bucket(h["width"], W)))
        if len(hs) == 2 and all("width" in h for h in hs):
            u, v = hs[0]["width"], hs[1]["width"]; add("widths:%s:%s" % (x["event"], "left-wider" if u > v else "right-wider" if v > u else "equal"))
            add("shared:%s" % x["event"]) if n[0] == "prim" and n[2][0] == n[2][1] else None
        for z in x["fragments"]:
            if "width_evidence" in z: add("evidence:%s:%s" % (x["event"], z["width_evidence"]["classification"]))
            if z["phase"] != "Stage": continue
            if "width" in z: add("width-out:%s:%s" % (x["event"], bucket(z["width"], W)))
            if "interned" in z: add("interned:%s:%s" % (x["event"], "hit" if z["interned"] else "miss"))
            if z.get("natural") == 0: add("zero:" + ("seeded" if z["reference"] == ["canonical", "natural-zero"] else "fresh" if not z["interned"] else "formed-hit"))
            w = z.get("order_witness")
            if w: add("order:%s:%d" % (w["method"], z["header"]["alternative"])); "first_difference" in w and add("order-first-difference:" + ("none" if w["first_difference"] is None else "bit0" if w["first_difference"] == 0 else "higher-bit"))
        for c in q.get("contribution_reads", []): add("contribution:" + bucket(c["contribution"], W))
        if x["event"] == "tuple" and "arity" in q: add("fields:" + bucket(q["arity"], (0, 1, 2, 3, 4, 8, 32)))
        if x["event"] == "case" and paid: add("tag:" + bucket(n[2], (0, 1, 2, 3, 8, 32)))
        add("pending:%d-form,%d-prim,%d-arg" % tuple(min(3, len(x.get(k) or [])) for k in ("pending_construction", "pending_primitives", "pending_arguments")))
        o = x["source"].get("operands") if isinstance(x["source"], dict) else None
        for y in o or []: "origin" in y and "paid_event" not in y and add("bare-none-operand:" + x["event"])
        y = x["source"].get("reference") if isinstance(x["source"], dict) else None
    opened = 0; seen = collections.defaultdict(list)
    for x in st:
        t = x["transition"]; d, s = x["definition"], x["occurrence"]; reached[d].add(s); add("structure:" + t)
        if t == "analysis-enter": opened += 1; add("open-subjects:" + bucket(opened, (1, 2, 3, 8)))
        if t in ("analysis-select", "analysis-cut", "subject-cut"): opened -= 1
        if t == "analysis-select":
            z = x["selection"]; k = z["kind"]; add("analysis:" + (k if k != "branch" else "arm%s" % bucket(z["position"], (0, 1, 2, 3, 8))))
            if k == "Q-CaseNone": add("analysis-outside:" + (x["subject_header"]["kind"] if x["subject_header"]["kind"] != "case" else "case-same-count" if x["subject_header"]["count"] == x["choice"][1] else "case"))
            if "selection" in z or "paid_event" not in str(x.get("subject_origin")) and "commit_ordinal" not in str(x.get("subject_origin")): add("subject-origin:structural")
        if t == "rule-selection" and "callee_activation" not in x: add("rule-selected:unreached")     # the call itself was not paid
        elif t == "rule-selection":
            sel = x["selected"]["rule"] if x.get("selected") else None; add("rule-selected:" + ("none" if sel is None else bucket(sel, (0, 1, 2, 3, 8))))
            b, a = x["callee_activation"], x["activation"]; seen[b] = [x["target"], sel, a]
            up = seen.get(a)
            if how.get(b) and up and None not in (sel, up[1]): add("jump-rule:" + ("same" if sel == up[1] else "earlier" if sel < up[1] else "later"))
            if sel is None: add("unmatched-depth:" + bucket(depth[b], (1, 2, 3, 4, 8))); add("unmatched-args:%d" % len(x["failure"]["argument_references"])); add("unmatched-open-subjects:%d" % opened)
            for z in x["rejected"]:
                add("reject:%s@payload%s" % (z["failure"]["reason"], bucket(z["failure"]["payload_depth"], (0, 1, 2)))); add("reject-position:%s" % bucket(z["failing_position"], (1, 2, 3))); z["discarded_bindings"] and add("reject:discards-bindings")
            for z in (x["selected"]["substitution"] if x.get("selected") else []): add("pattern-depth:" + bucket(z["payload_depth"], (0, 1, 2, 3)))
    # written places that were reached
    for d, ss in reached.items():
        sites = defs[d]["sites"]; roots = [defs[d]["root"]] if "root" in defs[d] else [r["body"] for r in defs[d]["rules"]]
        for r in roots: r in ss and add("place:%s>%s" % ("root" if "root" in defs[d] else "rule-body", form(sites[r])))
        for s in ss:
            for i, (role, c) in enumerate(children(sites[s])): c in ss and add("place:%s.%s>%s" % (form(sites[s]), role, form(sites[c])))
        for r in roots: add("written-depth:" + bucket(tree_depth(defs[d], r), (1, 2, 3, 4, 5, 8, 16)))
    add("definitions-reached:" + bucket(len(reached), (1, 2, 3, 8)))
    # catalogue, grant, marker, schedule
    for v in doc["pool"].values():
        w = v.bit_length() or 1 if isinstance(v, int) else v[1] if v[0] == "natural" else None
        add("catalogue:" + ("natural-" + bucket(w, W) if w else v[0]))
    add("catalogue-depth:" + bucket(max(value_depth(doc["pool"], r) for r in doc["pool"]), (0, 1, 2, 3, 8)))
    i = doc["pool"][doc["admissions"][doc["offered"][0]]]; add("input:" + ("natural" if isinstance(i, int) or i[0] == "natural" else i[0]))
    for b in "WC": add("grant-%s:%s" % (b, "zero" if g[b] == 0 else "above-64-bit" if g[b] >= 1 << 64 else "above-32-bit" if g[b] >= 1 << 32 else "small"))
    m = doc["selection"]; hit = [x for x in ev if [x["definition"], x["occurrence"], x["visit"]] == m]
    add("marker:" + ("entry" if m[1] == "entry" else "other-paid" if hit and "commit" in hit[0]["terminal"] else "other-reached-unpaid" if hit else "never-reached")); m[2] > 1 and add("marker:late-visit")
    s = ctx["schedule"]
    if isinstance(s, dict): add("schedule:" + ("reached" if end.startswith("stop") else "never-reached")); s["selection"][2] > 1 and add("schedule:late-visit" + ("" if end.startswith("stop") else "-never-reached"))
    r = p.get("result"); r is not None and add("result:" + ("natural" if isinstance(r, int) else "tuple" if r[0] == "⟨" else "case"))
    if isinstance(r, int): add("result-width:" + bucket(max(1, r.bit_length()), W))
    return f
