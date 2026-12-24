"""What one run shows, said from its record alone. place(key) is a section of the page, fact(key, line, lines) the observed fact."""
import json
SECTION = {"O": "E4-b, What an operation gives", "K": "E4-b, What an operation gives", "P": "E4-b, Table E4-b, prices", "Q": "E4-b, What a quote may use", "H": "E4-b, The phases of an event, in order",
    "S": "E4-b, S and D", "D": "E4-b, S and D", "Z": "E4-b, The certified stop of `shl`", "R": "E4-b, Table E4-b, digits read", "N": "E4-c, Names", "I": "E4-e, Interruptions", "G": "E4-b, Table E4-b, prices",
    "E": "E4-b, Operands", "B": "E4-d, Pre-entry decision", "T": "E4-a, What the reader takes", "F": "E4-b, Table E4-b, prices"}
MORE = [("Z.shl0", "E4-b, What a quote may use"), ("O.order.", "E4-a, How E3 is read"), ("O.again", "E4-c, Which events form values"), ("K.none", "E4-c, Names"), ("N.div3", "E4-c, A division by a positive number forms three"), ("N.next", "E4-c, A division by a positive number forms three"),
    ("D.expression", "MEMBERS, `symbolic_deficit` in `width_evidence`"), ("E.pending", "MEMBERS, An item of `pending_primitives`"), ("E.kinds", "MEMBERS, `result_source`"), ("E.observer", "MEMBERS, Line `public-projection`"), ("E.result", "MEMBERS, Line `public-projection`"),
    ("E.unmatched", "E4-b, What an operation gives"), ("E.left-stops", "E4-b, What an operation gives"), ("E.right-stops", "E4-b, What an operation gives"), ("B.old-profile", "E4-a, The profile"), ("B.member", "E4-a, How E3 is read"), ("B.unknown", "E4-a, How E3 is read"),
    ("B.nopool", "E4-c, Names"), ("B.manifest", "MEMBERS, `start_context`"), ("N.wrong", "E4-c, Which events form values"), ("R.names", "E4-b, Operands")]
def place(key): return next((p for k, p in MORE if key.startswith(k)), None) or SECTION[key[0]]

def dump(o): return json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
def short(o):
    t = o if isinstance(o, str) else dump(o)
    return t if len(t) <= 130 else t[:60] + "... (%d characters)" % len(t)
def end(l):
    s = l["terminal"].get("stop")
    if not s: return "paid %s, left %s" % (short(l["event_debit"]), short(l["settled"]))
    if "cause" in s: return "stopped at %s%s" % (s["after"], ", paid %s" % short(l["event_debit"]) if l["debit_attempted"] else "")
    return "refused for %s at %s: asks %s, short of %s" % (s["axis"], s["phase"], short(l["requested"]), short(l["deficits"]))
def line_fact(key, l):
    fr = {f["phase"]: f for f in l["fragments"]}; q = fr.get("Quote", {}); ph = l["phase"]
    pr = next((v for k, v in q.items() if k.endswith("price")), {}) if q else {}
    row = pr.get("route") or l.get("primitive", {}).get("route") or l["event"]
    w = [h["contribution"] for h in q.get("operand_headers", [])] or [a["contribution"] for a in q.get("header_reads", [])]
    out = ["%s, visit %d: %s" % (l["site"], l["visit"], row if row != "unreached" else l["event"])]
    if w: out.append("widths " + " and ".join(map(str, w)))
    st = fr.get("Stage", {}); sz = fr.get("SizePass", {}); ev = fr.get("WorkCheck", {}).get("width_evidence", {}); f = key[0]
    if f in "OKNG" and st: out.append("gives " + short(st.get("natural", [n["natural"] for n in st["natural_stages"]] if "natural_stages" in st else st.get("slots", st.get("result", st["reference"])))) + " as " + short(st["reference"]))
    if f in "KQ" and q: out.append("kinds " + " and ".join(h["kind"] for h in q["operand_headers"]))
    if f == "Q" and "divisor_classification" in pr: out.append("divisor %(classification)s by %(method)s" % pr["divisor_classification"])
    if "shl0" in key or key.startswith("Q.shl"):          # a left shift of 0: which zero, by what, and what the certificate would have asked
        out.append("left operand %s, amount %s" % tuple(short(o["reference"]) for o in l["source"]["operands"]))
        if key.startswith(("Z.", "G.")): out.append("amount of width %d against bits(W)+2 = %d" % (w[1], max(1, l["balances_before"][0].bit_length()) + 2))
        if key[0] in "RI" and "Stage" in fr: out.append("size pass " + ("reached" if sz else "none"))
    if f in "PGF" and "gamma" in pr: out.append("R %s, T %s, gamma %s" % (pr.get("R"), short(pr.get("T")), short(pr["gamma"])))
    if f in "PGFHQZ": out.append("had " + short(l["balances_before"]))
    if f in "HI": out.append("phases " + (", ".join(x["phase"] for x in l["fragments"]) or "none"))
    if f in "SDZ" and ev:
        out.append("S " + short(ev["possible_widths"]))
        if f != "S": out.append("D %s, %s" % (short(ev["deficit_image"]), ev["classification"]))
        if key.startswith("D.expression"): out.append("operands %s, C %s, visit %s" % (short(ev["symbolic_deficit"]["operands"]), short(ev["symbolic_deficit"]["C"]), ev["symbolic_deficit"]["visit"]))
    if f == "R":
        g = lambda r: "[" + "; ".join("%d: %d to %d %s" % (x["position"], x["first"], x["last"], x["sweep"]) for x in r) + "]"
        if "digit_ranges" in sz: out.append("size pass reads " + g(sz["digit_ranges"]))
        e = st.get("digit_ranges", st.get("order_witness", {}).get("digit_ranges")); out.append("emission reads " + (g(e) if e is not None else "nothing shown")) if st else None
    if f == "E" and l.get("pending_primitives"): out.append("waiting: " + ", ".join("%s for operand %d" % (p["site"], p["position"]) for p in l["pending_primitives"]))
    if key.startswith("E.kinds"): out.append("result source " + l["primitive"]["result_source"]["kind"])
    out.append(end(l)); return "; ".join(out)
def fact(key, line, lines, code):
    """line: which line of the record shows the key, or None if it is the ending"""
    if code == 2: return "refused: exit 2 and no line"
    if lines[0]["kind"] == "pre-entry": return "reported before entry: %s at %s" % (lines[0]["report"]["cause"], short(lines[0]["report"]["locus"]))
    if line is not None and lines[line]["kind"] == "private-event": return line_fact(key, lines[line])
    p = lines[-1]["projection"]; e = [l for l in lines if l["kind"] == "private-event"]
    how = "gives " + short(p["result"]) if "result" in p else "no rule fits" if "failure" in p else "stops for " + p["stop"].get("axis", "") if "axis" in p["stop"] else "is stopped from outside"
    tail = ""
    if key.startswith("E.observer") and "selected_debit" in p: tail = "; the selected event paid %s" % short(p["selected_debit"])
    if key.startswith("I.cuts"): tail = "; %d analyses were cut" % sum(l.get("transition") == "analysis-subject-cut" for l in lines)
    if key == "B.manifest" or key.startswith("B.nopool"): c = lines[0]["start_context"]; tail = "; the context %s canonical_zero, coverage %s" % ("has" if "canonical_zero" in c else "has no", dump(c["meaning_manifest"]["head_coverage"]))
    if key[0] == "E" and e[-1].get("pending_primitives"): tail += "; waiting at the end: " + ", ".join("%s for operand %d" % (q["site"], q["position"]) for q in e[-1]["pending_primitives"])
    return "admitted; the run of %d events %s; last event %s%s" % (len(e), how, line_fact("E", e[-1]) if e[-1]["fragments"] else "%s, stopped before its quote" % e[-1]["site"], tail)
