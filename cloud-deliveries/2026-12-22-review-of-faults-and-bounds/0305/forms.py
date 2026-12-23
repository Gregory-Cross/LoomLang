"""Which forms of edition 3 one run reached, read from its records (the document serves only to name what stands at a site). `ALL` is the closed list; a form is
reached when a record shows it: a price row when its event is written, also refused; `paid` rows apart from stopped ones; an analysis at its select line."""
ROWS = ["entry", "literal", "local", "call", "tuple", "case", "add", "sub", "compare", "length", "get"]
ALL = [r + " paid" for r in ROWS] + """tuple of no fields|tuple of 4 or more fields|tuple with one reference in two fields|tuple: a field is the bare none|tuple: a compound field|formation is a hit (interned)|case is a hit (interned)
case of option formed|case of order formed|case of truth formed|case of a declared choice formed|case with a natural payload|case with a tuple payload|case with a case payload|case with the bare none as payload|case payload wider than 64 bits
add natural, equal widths|add natural, unequal widths|add wrong, left|add wrong, right|add wrong, both|add result wider than both|add result is a hit
sub natural, x > y|sub natural, x = y|sub natural, x < y|sub wrong, left|sub wrong, right|sub wrong, both
compare, unequal widths|compare, equal widths, less|compare, equal widths, equal|compare, equal widths, greater|compare wrong, left|compare wrong, right|compare wrong, both
get inside|get inside, last field|get outside, index = arity|get outside, arity 0|get outside, index wider than the arity|get wrong, subject natural|get wrong, subject case|get wrong, index not natural|length of the empty tuple|length of a tuple|length wrong, natural|length wrong, case
one child at both places of a primitive, both read|let extension|let in a let's initializer|let in a let's body|let as operand|let as field|let as payload|let as call argument|let as analysis subject|let as branch body|let in a called definition|let of the bare none|let binder never read|let binder read twice
analysis: mapped branch|analysis: a branch at position 1 or later|analysis: else, unmapped number|analysis: outside, not a case|analysis: outside, a case of another choice|analysis: outside, with an else written|analysis: branch binder read|analysis: branch binder not read
analysis of option|analysis of order|analysis of truth|analysis of a declared choice|analysis: subject is a formation|analysis: subject is a call|analysis: subject is an analysis|analysis: subject is a primitive|analysis: subject is a let|analysis in a called definition|analysis: visit 2 or later|analysis: visit 65 or later
none (structural) as call argument|none (structural) as analysis subject|none (structural) as result
call with 2 or more arguments|call: argument is a call|call in a called definition|call as operand|call as field|call as payload|call as analysis subject|call as let initializer|self tail call at the root|self tail call in a branch or else|self tail call in a let body|self tail call under a branch and a let|recursion that is no tail call|recursion through two definitions|call depth 3 or more|one definition called from two sites|call with an analysis as argument
local reads a parameter|local reads a let binder|local reads a branch binder|a site visited twice or more|a site visited 65 times or more
offered natural other than 1|offered compound value|offered zero|operand wider than 32 bits|operand wider than 64 bits|operand wider than 128 bits|computed natural wider than 64 bits|computed natural wider than 128 bits|result natural|result tuple|result case
builtin_pool is not [empty, none]|a pool label that nothing roots|profile a3a-pair|declared choice with count 0 or 1|two or more declared choices|label, choice or cause outside ASCII|pool natural written in binary
refusal: work short alone|refusal: construction short alone|refusal: both short|refusal: arithmetic work short, one possible width|refusal: arithmetic work short, deficit set, undetermined|refusal: arithmetic work short, deficit set, short|refusal after the size is measured
stop inside 1 open subject|stop inside 2 or more open subjects|stop in a called definition|stop with earlier fields pending|stop with an operand pending|stop with arguments pending|stop at visit 2 or later|stop asked for, never reached|stop at a cause other than one word
linked: selected event paid|linked: selected event not entry|linked: selected event never paid|linked: visit 2 or later selected|linked: selected differs from the stopped event
rules: a head matched|rules: no head matched|result failure|pre-entry report""".replace("\n", "|").split("|")
ALL += ["cut for work at " + r for r in ROWS] + ["cut for construction at " + r for r in ("tuple", "case", "add", "sub", "compare", "length")]
ALL += ["%s at %s" % (q, r) for q in ("before-quote", "hold", "commit") for r in ROWS]
def key(ref): return ref if isinstance(ref, str) else tuple(ref)
def op(node): return node[1] if node[0] == "prim" else {"case_of": "analysis"}.get(node[0], node[0])
def kids(x):
    k = x[0]
    if k == "case_of": return [x[1], *(b for _, b in x[3]), *([x[4]] if x[4] is not None else [])]
    return {"local": [], "literal": []}[k] if k in ("local", "literal") else x[1] if k == "tuple" else x[2] if k in ("prim", "call") else x[3:] if k == "case" else x[1:]
def forms(d, records, observer="ordinary"):
    got = set(); add = got.add
    if records and records[0]["kind"] == "pre-entry": return {"pre-entry report"}
    defs, pool = d["program"]["definitions"], d["pool"]; sites = {(f, s): x for f, g in defs.items() for s, x in g["sites"].items()}
    role = {}  # (definition, site) -> list of (parent site, place)
    for (f, s), x in sites.items():
        for i, c in enumerate(kids(x)): role.setdefault((f, c), []).append((s, i))
    def tail(f, s):
        """The path from the root to this site if nothing is left to do after it, else None."""
        path = []
        while s != defs[f].get("root"):
            up = role.get((f, s)); 
            if not up or len(up) > 1: return None
            s, i = up[0]; k = sites[f, s][0]
            if not (k == "let" and i == 1 or k == "case_of" and i > 0): return None
            path.append(k)
        return path
    val = {}
    def width(v): return v[1] if isinstance(v, list) else max(1, v.bit_length())
    def value(v):
        if isinstance(v, int) or v[0] == "natural": return ("natural", width(v))
        return ("tuple", tuple(v[1])) if v[0] == "tuple" else ("case", v[1], v[3], v[4])
    for l, v in pool.items(): val[l] = value(v)
    val["canonical", "natural-zero"] = ("natural", 1); val["builtin", "none"] = ("case", "option", 0, None); val["builtin", "empty-tuple"] = ("tuple", ())
    reads, taken, callers, depth, visits, open_, called = {}, set(), {}, {None: 0, 1: 1}, {}, [], {}
    result = lambda e: next((x["reference"] for x in e["fragments"] if x["phase"] == "Stage" and "reference" in x), None)
    for r in records:
        if r["kind"] == "private-structure":
            t, f, s = r["transition"], r["definition"], r["occurrence"]
            if t == "rule-selection": add("rules: a head matched" if r["selection"] == "matched" else "rules: no head matched"); continue
            node = sites[f, s]
            if t == "let-extension":
                add("let extension"); reads.setdefault((r["activation"], f + "." + s), 0)
                if "initializer_origin" in r: add("let of the bare none")
                if f != d["program"]["entry"]: add("let in a called definition")
                for p, i in role.get((f, s), []):
                    k = sites[f, p][0]
                    if k == "let": add("let in a let's " + ("initializer" if i == 0 else "body"))
                    elif k == "case_of": add("let as analysis subject" if i == 0 else "let as branch body")
                    else: add({"prim": "let as operand", "length": "let as operand", "get": "let as operand", "tuple": "let as field", "case": "let as payload", "call": "let as call argument"}[k])
            if t == "analysis-enter":
                open_.append(s)
                if r["visit"] > 1: add("analysis: visit 2 or later")
                if r["visit"] > 64: add("analysis: visit 65 or later")
                k = sites[f, node[1]][0]
                n = {"tuple": "a formation", "case": "a formation", "call": "a call", "case_of": "an analysis", "prim": "a primitive", "length": "a primitive", "get": "a primitive", "let": "a let"}.get(k)
                if n: add("analysis: subject is " + n)
            if t == "analysis-subject-cut": open_.append(0)
            if t == "analysis-select":
                sel, h, c = r["selection"], r["subject_header"], node[2]
                add("analysis of " + (c if c in ("option", "order", "truth") else "a declared choice"))
                if f != d["program"]["entry"]: add("analysis in a called definition")
                if sel["kind"] == "branch":
                    add("analysis: mapped branch"); b = sel["binding"]; reads[r["activation"], b["binder"]] = 0
                    if sel["position"]: add("analysis: a branch at position 1 or later")
                elif sel["kind"] == "else": add("analysis: else, unmapped number")
                else:
                    add("analysis: outside, a case of another choice" if h["kind"] == "case" else "analysis: outside, not a case")
                    if node[4] is not None: add("analysis: outside, with an else written")
                if isinstance(r.get("subject_origin"), dict) and "origin" in r["subject_origin"]: add("none (structural) as analysis subject")
            continue
        if r["kind"] != "private-event": continue
        e, f, s, a = r["event"], r["definition"], r["occurrence"], r["activation"]; paid = "commit" in r["terminal"]; stop = r["terminal"].get("stop")
        frag = {x["phase"]: x for x in r["fragments"]}; quote = frag.get("Quote", {}); heads = quote.get("operand_headers", []); node = sites.get((f, s))
        visits[f, s] = r["visit"]
        if r["visit"] > 1: add("a site visited twice or more")
        if r["visit"] > 64: add("a site visited 65 times or more")
        if paid: add(e + " paid")
        ref = result(r); stage = frag.get("Stage", {})
        if e in ("tuple", "case") and paid and ref is not None:
            slots = stage["slots"]; kinds = [val.get(key(x), ("?",)) for x in slots]
            origins = [o for o in quote.get("contribution_reads", [])]
            val[key(ref)] = ("tuple", tuple(map(key, slots))) if e == "tuple" else ("case", node[1], node[2], key(slots[0]))
            if stage["interned"]: add("formation is a hit (interned)"); e == "case" and add("case is a hit (interned)")
            if e == "tuple":
                if not slots: add("tuple of no fields")
                if len(slots) > 3: add("tuple of 4 or more fields")
                if len(set(map(key, slots))) < len(slots): add("tuple with one reference in two fields")
                if any(k[0] in ("tuple", "case") for k in kinds): add("tuple: a compound field")
            else:
                add("case of %s formed" % (node[1] if node[1] in ("option", "order", "truth") else "a declared choice")); add("case with a %s payload" % kinds[0][0])
                if kinds[0][0] == "natural" and kinds[0][1] > 64: add("case payload wider than 64 bits")
        if e in ("tuple", "case") and paid and "Q-CaseNone" in str(r["source"]) + str(quote): add("tuple: a field is the bare none" if e == "tuple" else "case with the bare none as payload")
        if heads:
            ks = [h["kind"] for h in heads]; ws = [h.get("width", 0) for h in heads]
            for lim in (32, 64, 128):
                if max(ws) > lim: add("operand wider than %d bits" % lim)
            if e in ("add", "sub", "compare"):
                wrong = [k != "natural" for k in ks]
                if any(wrong): add("%s wrong, %s" % (e, "both" if all(wrong) else "left" if wrong[0] else "right"))
                elif e == "add": add("add natural, %s widths" % ("equal" if ws[0] == ws[1] else "unequal"))
                elif e == "compare" and ws[0] != ws[1]: add("compare, unequal widths")
                if len(set(node[2])) == 1 and paid: add("one child at both places of a primitive, both read")
            if e == "length" and ks[0] != "tuple": add("length wrong, " + ks[0])
            if e == "get":
                if ks[0] != "tuple": add("get wrong, subject " + ks[0])
                elif ks[1] != "natural": add("get wrong, index not natural")
        if e in ("add", "sub") and paid and heads and not any(wrong):
            size = next(x["construction"] for x in r["fragments"] if x["phase"] == "SizePass"); val.setdefault(key(ref), ("natural", size))
            if e == "add":
                if size > max(ws): add("add result wider than both")
                if stage.get("interned") or (isinstance(ref, str)): add("add result is a hit")
            for lim in (64, 128):
                if size > lim: add("computed natural wider than %d bits" % lim)
        if e == "get" and paid:
            pc = frag.get("PositionCheck")
            if pc:
                i = pc["accesses"][0]["value"] if pc["accesses"] else None
                if pc["in_range"]: add("get inside"); i == pc["arity"] - 1 and add("get inside, last field")
                else:
                    if pc["arity"] == 0: add("get outside, arity 0")
                    elif i is None: add("get outside, index wider than the arity")
                    elif i == pc["arity"]: add("get outside, index = arity")
        if e == "length" and paid and heads and ks[0] == "tuple":
            j = len(val.get(key(r["source"]["operands"][0]["reference"]), ("t", (1,)))[1]); add("length of a tuple" if j else "length of the empty tuple"); val.setdefault(key(ref), ("natural", max(1, j.bit_length())))
        if e == "compare" and paid and ref is not None and not any(wrong): val.setdefault(key(ref), ("case", "order", None, None))
        if paid and e in ("sub", "compare") and heads and not any(wrong): val["last", r["committed_prefix_after"]] = (ref,)
        if e == "local":
            b = r["source"]["binder"]; add("local reads a " + ("parameter" if "bound_by_commit" in r["source"] else "branch binder" if b.count(".") == 2 else "let binder"))
            if (a, b) in reads: reads[a, b] += 1
            if "Q-CaseNone" in str(r["source"]): pass
        if e == "call":
            args = node[2]
            if len(args) > 1: add("call with 2 or more arguments")
            for x in args:
                if sites[f, x][0] == "call": add("call: argument is a call")
                if sites[f, x][0] == "case_of": add("call with an analysis as argument")
            if "Q-CaseNone" in str(quote.get("prepayment", "")): add("none (structural) as call argument")
            for p, i in role.get((f, s), []):
                k = sites[f, p][0]; n = {"prim": "operand", "length": "operand", "get": "operand", "tuple": "field", "case": "payload"}.get(k) or ("analysis subject" if k == "case_of" and i == 0 else "let initializer" if k == "let" and i == 0 else None)
                if n: add("call as " + n)
            if paid:
                g, new = node[1], stage["activation"]; path = tail(f, s)
                if f != d["program"]["entry"]: add("call in a called definition")
                called.setdefault(g, set()).add((f, s)); len(called[g]) > 1 and add("one definition called from two sites")
                chain = callers.get(a, (f,)) if a != 1 else (f,)
                if g == f and path is not None:
                    add("self tail call at the root" if not path else "self tail call in a branch or else" if set(path) == {"case_of"} else "self tail call in a let body" if set(path) == {"let"} else "self tail call under a branch and a let")
                    depth[new] = depth[a]; callers[new] = chain
                else:
                    if g == f: add("recursion that is no tail call")
                    elif g in chain: add("recursion through two definitions")
                    depth[new] = depth.get(a, 1) + 1; callers[new] = chain + (g,)
                    if depth[new] > 3: add("call depth 3 or more")
        if stop:
            deep = f != d["program"]["entry"]
            if "axis" in stop:
                add("cut for %s at %s" % (stop["axis"], e)); dw, dc = r["deficits"]; w = frag.get("WorkCheck", {}).get("width_evidence")
                if stop["phase"] == "ConstructionCheck": add("refusal after the size is measured")
                if w:
                    add("refusal: arithmetic work short, " + ("one possible width" if w.get("exact_deficit") is not None and dc is not None else "deficit set, " + w["classification"]))
                if dc is not None: add("refusal: " + ("both short" if dw and dc else "work short alone" if dw else "construction short alone"))
            else:
                add("%s at %s" % (stop["after"], e))
                if not stop["cause"].isalpha(): add("stop at a cause other than one word")
            if deep: add("stop in a called definition")
            if r["visit"] > 1: add("stop at visit 2 or later")
            if r.get("pending_arguments"): add("stop with arguments pending")
            if r.get("pending_primitives"): add("stop with an operand pending") if any(x.get("obtained") or x.get("operands") or len(str(x)) > 0 for x in r["pending_primitives"]) else None
            if r.get("pending_construction"): add("stop with earlier fields pending") if "contribution_reads" in str(r["pending_construction"]) or "paid_event" in str(r["pending_construction"]) else None
    ordered = {("sub", True): 0}
    for n in reads.items():
        (_, b), k = n; arm = b.count(".") == 2
        if arm: add("analysis: branch binder " + ("read" if k else "not read"))
        elif k == 0: add("let binder never read")
        elif k > 1: add("let binder read twice")
    # Exact outcomes of sub and compare on equal widths come from the digits, by their evaluated operands.
    num = {}
    def number(v): return v if isinstance(v, int) else int(v[2][::-1], 2) if isinstance(v, list) and v[0] == "natural" else None
    for l, v in pool.items():
        if number(v) is not None: num[l] = number(v)
    num["canonical", "natural-zero"] = 0
    for r in records:
        if r.get("event") in ("add", "sub", "compare", "length") and "commit" in r.get("terminal", {}):
            ops = [key(o["reference"]) for o in r["source"]["operands"]]; ref = result(r)
            if r["event"] == "length":
                v = val.get(ops[0]); 
                if v and v[0] == "tuple": num.setdefault(key(ref), len(v[1]))
                continue
            if all(o in num for o in ops):
                x, y = (num[o] for o in ops)
                if r["event"] == "add": num.setdefault(key(ref), x + y)
                if r["event"] == "sub": num.setdefault(key(ref), max(0, x - y)); add("sub natural, x %s y" % (">" if x > y else "=" if x == y else "<"))
                if r["event"] == "compare" and x.bit_length() == y.bit_length() or r["event"] == "compare" and max(x, y) < 2: add("compare, equal widths, " + ("less" if x < y else "equal" if x == y else "greater"))
    last = records[-1]; p = last["projection"]; cuts = sum(r.get("transition") == "analysis-subject-cut" for r in records)
    if cuts: add("stop inside 1 open subject" if cuts == 1 else "stop inside 2 or more open subjects")
    if "result" in p:
        x = p["result"]; add("result natural" if isinstance(x, int) else "result tuple" if x.startswith("⟨") else "result case")
        ev = [r for r in records if r["kind"] == "private-structure"]; root = defs[d["program"]["entry"]].get("root")
        for r in ev:
            if r.get("transition") == "analysis-select" and r["selection"]["kind"] == "Q-CaseNone" and r["definition"] == d["program"]["entry"] and r["occurrence"] == root: add("none (structural) as result")
    if "failure" in p: add("result failure")
    o = pool[d["admissions"][d["offered"][0]]]
    if number(o) is None: add("offered compound value")
    elif number(o) == 0: add("offered zero")
    if number(o) not in (None, 1): add("offered natural other than 1")
    if [pool[x] for x in d["builtin_pool"]] != [["tuple", []], ["case", "option", 2, 0, d["builtin_pool"][0]]] if d["builtin_pool"] else True: add("builtin_pool is not [empty, none]")
    seen, wait = set(), [d["admissions"][d["offered"][0]], *d["builtin_pool"], *(x[1] for x in sites.values() if x[0] == "literal")]
    while wait:
        l = wait.pop()
        if l in seen: continue
        seen.add(l); v = value(pool[l]); wait += v[1] if v[0] == "tuple" else [v[3]] if v[0] == "case" else []
    if set(pool) - seen: add("a pool label that nothing roots")
    if any(isinstance(v, list) and v[0] == "natural" for v in pool.values()): add("pool natural written in binary")
    if d["context"]["descriptors"]["profile"] == "a3a-pair": add("profile a3a-pair")
    dec = [list(x) for x in (d["declarations"].items() if isinstance(d["declarations"], dict) else d["declarations"])]
    if any(c < 2 for _, c in dec): add("declared choice with count 0 or 1")
    if len(dec) > 1: add("two or more declared choices")
    if not str([dec, list(pool), d["context"]["schedule"], d["batch"], d["start"]]).isascii(): add("label, choice or cause outside ASCII")
    sch = d["context"]["schedule"]
    if isinstance(sch, dict) and "cause" not in p.get("stop", {}): add("stop asked for, never reached")
    if observer == "linked-exact":
        s = d["selection"]; hit = [r for r in records if r.get("event") and [r["definition"], r["occurrence"], r["visit"]] == s]
        if s[1] != "entry": add("linked: selected event not entry")
        if s[2] > 1: add("linked: visit 2 or later selected")
        add("linked: selected event paid" if any("commit" in r["terminal"] for r in hit) else "linked: selected event never paid")
        st = [r for r in records if r.get("event") and "stop" in r["terminal"]]
        if st and st[0] not in hit: add("linked: selected differs from the stopped event")
    unknown = got - set(ALL)
    assert not unknown, unknown
    return got
