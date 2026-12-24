#!/usr/bin/env python3
"""Does the run of each document of the set reach the event that its claim names?
    python3 claims.py EVALUATOR TESTS_FOLDER [--twin]
Every document is run afresh. (1) The event that the column `fact` names (site and visit) is looked up in the fresh record, and its row, widths, phases, balances,
request, lack and payment are compared with the words of the fact. (2) The key is read by the rules below, written by the reviewer from the names of the keys and the
page, and the event must be what the key says: the operation, the side, the width, the refusal, the stop. --twin gives every document too little work first, so that
(2) has to fail."""
import collections, json, re, subprocess, sys
ev, tests = sys.argv[1], sys.argv[2]; sys.set_int_max_str_digits(0)
SEVEN = ("mul", "divmod", "shl", "shr", "and", "or", "xor"); ALL = SEVEN + ("add", "sub", "compare")
docs = {json.loads(l)["start"]: l + b"\n" for l in open(tests + "/starts.jsonl", "rb").read().split(b"\n")[:-1]}
rows = [l.split("\t") for l in open(tests + "/SET.tsv", encoding="utf-8").read().split("\n")[1:-1]]
def heads(e):
    return next((f["operand_headers"] for f in e["fragments"] if f["phase"] == "Quote" and "operand_headers" in f), [])
def price(e): return next((f["e4_price"] for f in e["fragments"] if "e4_price" in f), {})
def phases(e): return [f["phase"] for f in e["fragments"]]
def evidence(e): return next((f["width_evidence"] for f in e["fragments"] if "width_evidence" in f), None)
def certified(e): return any("work_certificate" in f for f in e["fragments"])
def check(name, key, fact, events, last, d):
    k = key.split("."); bad = []
    def need(c, w):
        if not c: bad.append(w)
    if fact.startswith("reported"):
        need(last.get("kind") == "pre-entry" and last["report"]["cause"] == key.split(".", 2)[2] and k[1] == "report", "no such report"); return bad
    if fact.startswith("admitted"):
        need(last["kind"] == "public-projection", "not admitted"); n = int(re.search(r"run of (\d+) events", fact)[1]); need(len(events) == n, "%d events" % len(events)); return bad
    m = re.match(r"(\S+)\.(\S+?), visit (\d+): ([^;]+)", fact)
    if not m: return ["fact not read: " + fact[:60]]
    e = next((e for e in events if e["site"] == m[1] + "." + m[2] and e["visit"] == int(m[3])), None)
    if not e: return ["the event of the fact isn't reached"]
    said = m[4]; route = (e.get("primitive") or {}).get("route"); need(said in (e["event"], route, price(e).get("route")) or said in ("natural-" + e["event"],), "row %s, not %s" % (route, said))
    h = heads(e)
    q = re.search(r"; widths (\d+)(?: and (\d+))?", fact)
    if q and h: need([x["contribution"] for x in h] == [int(x) for x in q.groups() if x], "widths")
    for pat, got in ((r"asks (\[[^\]]*\])", e["requested"]), (r"short of (\[[^\]]*\])", e["deficits"]), (r"had (\[[^\]]*\])", e["balances_before"]), (r"paid (\[[^\]]*\])", e["attempted_debit"]), (r"left (\[[^\]]*\])", e["settled"])):
        q = re.search(pat, fact); q and need(json.loads(q[1]) == got, "%s: %s" % (pat[:6], got))
    q = re.search(r"phases ([A-Za-z, ]+)", fact); q and need(q[1] == (", ".join(phases(e)) or "none"), "phases")
    q = re.search(r"refused for (\w+) at (\w+)", fact); q and need(e["phase"] == q[2] and e["terminal"]["stop"]["axis"] == q[1], "refusal")
    if "stopped at" in fact: w = re.search(r"stopped at ([\w-]+)", fact)[1]; need(dict(commit="stop" in e["terminal"] and "commit" in e["terminal"], hold=e["phase"] == "HostStop" and "FullHold" in phases(e)).get(w, w == "before-quote" and e["phase"] == "HostStop" and not e["fragments"]), "stop")
    # the key
    ops = [x for x in k[1:] if x in ALL]; of = {x["event"] for x in events}; ref = e["phase"] in ("WorkCheck", "PairCheck", "ConstructionCheck")
    if ops: need(ops[-1] == e["event"] or (k[0] in "EI" and ops[-1] in of) or key.startswith("I.unreached"), "operation %s, the event is %s" % (ops[-1], e["event"]))
    f = k[0]
    if f == "S" or f == "D": need(evidence(e) or "far" in key, "no width evidence")
    if f == "Z": need(certified(e) or "x" in k[1], "no certificate")
    if f == "K": need(route and "wrong-kind" in route or ref, "no wrong kind"); 
    if f == "K" and k[-1] in ("left", "right"): need(h[0 if k[-1] == "left" else 1]["kind"] != "natural", "the wrong side")
    if f == "G" and k[1] == "word": need(h[dict(left=0, right=1)[k[3]]]["width"] == int(k[4]), "width of the side")
    if f == "G" and k[1] == "01": need(h[dict(left=0, right=1)[k[3]]]["width"] == 1, "width of the side")
    if f == "G" and k[1] == "amount" and k[2] in ("shl", "shr"):
        lab = h[1]["reference"]; v = d["pool"].get(lab) if isinstance(lab, str) else None
        if isinstance(v, list): v = int(v[2][::-1], 2)
        if v is not None: need(v == int(k[3]), "the amount is %s" % v)
    if f == "P": need({"at": e["debit_attempted"] and 0 in e["settled"], "under": ref and 1 in e["deficits"], "far": True}[k[-1]], "neither exact nor one short")
    if f == "H" and k[-1] == "constr": need(e["terminal"]["stop"]["axis"] == "construction", "axis")
    if f == "H" and k[-1] == "work": need(e["terminal"]["stop"]["axis"] == "work", "axis")
    if f == "H" and k[1] == "both": need(all(x for x in e["deficits"]), "not both")
    if f == "H" and k[1] == "C0": need(e["balances_before"][1] == 0 and e["phase"] == "ConstructionCheck", "C isn't 0")
    if f == "I":
        s = d["context"]["schedule"]; hit = [x for x in events if x["site"] == ".".join(s["selection"][:2]) and x["visit"] == s["selection"][2]]
        if k[1] == "unreached": need(not hit, "the chosen visit comes")
        elif k[1] == "refused-first": need(hit and hit[0]["phase"] != "HostStop" and "axis" in hit[0]["terminal"]["stop"], "not refused first")
        else: need(hit and "cause" in hit[0]["terminal"].get("stop", {}), "the stop never comes")
        if k[1] in ("commit", "hold", "before"): need(s["after"] == dict(before="before-quote").get(k[1], k[1]), "another place of the stop")
    if f == "R": need(any("digit_ranges" in x for x in e["fragments"]) or "order_witness" in json.dumps(e), "no ranges")
    if f == "O" or f == "N": need(e["debit_attempted"], "not paid")
    return bad
count = collections.Counter(); wrong = []
for r in rows:
    name, key, fact = r[0], r[3], r[5]; raw = docs[name]; d = json.loads(raw)
    if fact.startswith("refused: exit 2"):
        q = subprocess.run([ev, d["batch"] + "/" + name, "ordinary", "program-stdin", str(len(raw))], input=raw, capture_output=True); count["refused, exit 2, no byte" if q.returncode == 2 and not q.stdout else "WRONG"] += 1; continue
    if "--twin" in sys.argv: d["grant"]["W"] = 1; raw = (json.dumps(d) + "\n").encode()
    who = "ordinary"
    if fact.startswith("linked-exact: "): who, fact = "linked-exact", fact[14:]
    q = subprocess.run([ev, d["batch"] + "/" + name, who, "program-stdin", str(len(raw))], input=raw, capture_output=True); lines = [json.loads(l) for l in q.stdout.split(b"\n")[:-1]]
    bad = check(name, key, fact, [l for l in lines if l["kind"] == "private-event"], lines[-1], d)
    count["reaches it" if not bad else "NOT"] += 1
    if bad: wrong.append((name, key, bad, fact[:150]))
print(dict(count)); [print(*w, sep=" | ") for w in wrong[:60]]
