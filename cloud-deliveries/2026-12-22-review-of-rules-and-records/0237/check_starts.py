"""The 22 paper starts, unchanged, both observers, on the reference evaluator, against (1) my hand answers in EXPECTED.md,
(2) the author's predictions, (3) the event ledger and the structural records of RECORDS.json.
usage: python3 -B check_starts.py [--spoil hand|prediction|event|structure]   a spoiled expectation must make it exit 1"""
import collections, json, re, sys
from common import *
spoil = sys.argv[2] if len(sys.argv) > 2 else None
starts = json.load(open(AUTHOR / "PAPER-STARTS.json")); records = json.load(open(AUTHOR / "RECORDS.json"))
hand = {}
block = (HERE / "EXPECTED.md").read_text().split("```")[1]
pair = lambda s: [int(x) for x in s.split(",")]
for line in block.strip().splitlines():
    n, end, paid, linked, events = [x.strip() for x in line.split("|")]
    ev = []
    for t in events.split():
        cut = t.startswith("x:"); t = t[2:] if cut else t
        site, _, q = t.partition(":"); ev.append([site, pair(q) if q else [1, 0], not cut])
    hand[int(n)] = dict(end=end, paid=pair(paid), linked=[pair(x) for x in linked.split()], events=ev)
faults = []; tally = collections.Counter(); absent = collections.Counter(); found = collections.Counter()
def same(kind, where, mine, theirs):
    tally[kind] += 1
    if mine != theirs: faults.append((kind, where, mine, theirs))
def end_text(p):
    if "result" in p: return f"result {p['result']}"
    if "stop" in p: return f"stop {p['stop']['axis']}"
    return f"failure {p['failure']['definition']} [{', '.join(map(str, p['failure']['arguments']))}]" + ("" if p["failure"]["held"] == [] else " HELD")
if spoil == "hand": hand[19]["events"][-1][1] = [3, 1]
if spoil == "prediction": starts[14]["normalized_ordinary"]["failure"]["arguments"].reverse()
by = {(json.dumps(r["program"]["program"], sort_keys=True), json.dumps(r["program"]["pool"], sort_keys=True), tuple(r["grant"]), tuple(r["selection"])): r["record"] for r in records.values()}
if spoil == "event": by[next(iter(by))]["events"][2]["detail"]["binder"] = "main.p"
if spoil == "structure":
    next(s for r in by.values() for s in r["structures"] if s["kind"] == "matcher" and s["attempts"][0]["fail_position"] == 2)["attempts"][0]["discarded"] = []
for n, s in enumerate(starts, 1):
    doc = s["document"]
    private = {}
    for obs in ("ordinary", "linked-exact"):
        code, rows, err, _ = run(EXE, doc, obs)
        same("exit", n, (code, err), (0, ""))
        p = rows[-1]["projection"]; h = hand[n]
        # E3 EDITION.md:116: failure = {held, payload: {definition, arguments}}. The author writes the three members side by side.
        if "failure" in p: found["failure projections whose shape differs from the author's flat one (members equal after flattening)"] += 1; p = {**p, "failure": {"held": p["failure"]["held"], **p["failure"]["payload"]}}
        same("hand end", (n, obs), end_text(p).replace(", ", ",").replace(",", ", "), h["end"])
        if obs == "linked-exact": same("hand linked", n, [p["selected_debit"], p["available"]], h["linked"])
        else: same("ordinary has no sample", n, sorted(set(p) & {"selected_debit", "available"}), [])
        same("hand ledger", (n, obs), ledger(rows), h["events"])
        last = [r for r in rows if r["kind"] == "private-event"][-1]
        same("hand paid", (n, obs), last["committed_pair"], h["paid"])
        t = dict(s["normalized_ordinary" if obs == "ordinary" else "normalized_linked"])
        if "result" in t: t["result"] = printed(t["result"])
        if "failure" in t: t["failure"] = {**t["failure"], "arguments": [printed(a) for a in t["failure"]["arguments"]]}
        p2 = dict(p)
        same("author projection", (n, obs), p2, t)
        private[obs] = [{k: v for k, v in r.items() if k not in ("observer", "start_context")} for r in rows[:-1]]
    same("private records equal under both observers", n, private["ordinary"], private["linked-exact"])
    rec = by[(json.dumps(doc["program"], sort_keys=True), json.dumps(doc["pool"], sort_keys=True), (doc["grant"]["W"], doc["grant"]["C"]), tuple(doc["selection"]))]
    val = values(doc, rows); V = lambda ref: val[json.dumps(ref)]
    ev = [r for r in rows if r["kind"] == "private-event"]; st = [r for r in rows if r["kind"] == "private-structure"]
    same("number of events", n, len(ev), len(rec["events"]))
    for k, (r, a) in enumerate(zip(ev, rec["events"]), 1):
        w = (n, k); frag = {f["phase"]: f for f in r["fragments"]}
        paid = r["terminal"].get("commit")
        for field, x, y in (("site", [r["definition"], r["occurrence"]], [a["def"], a["site"]]), ("visit", r["visit"], a["visit"]),
              ("activation + 1", r["activation"], None if a["op"] == "entry" else a["act"] + 1), ("kind", r["event"], a["op"]),
              ("quote", r["requested"], a["quote"]), ("before", r["balances_before"], a["before"]), ("after", r["settled"], a["after"]),
              ("deficit", r["deficits"], a["deficit"]), ("debit", r["event_debit"], a["debit"]), ("ordinal", paid and paid["commit_ordinal"], a["ordinal"]),
              ("status", bool(paid), a["status"] == "paid")): same("event." + field, w, x, y)
        d = a["detail"]
        if a["op"] == "local": same("event.binder", w, r["source"]["binder"], d["binder"])
        if a["op"] == "literal": same("event.label", w, r["source"]["literal"], d["label"])
        if a["op"] in ("tuple", "case"):
            ops = r["source"]["operands"]
            same("event.fields", w, [V(o["reference"]) for o in ops], d["fields"] if a["op"] == "tuple" else [d["payload"]])
            same("event.field origins", w, [["commit", o["paid_event"]["commit_ordinal"]] for o in ops], d["origins"] if a["op"] == "tuple" else [d["origin"]])
            if a["op"] == "case": same("event.tag", w, [r["source"]["choice"], r["source"]["alternative"]], [d["choice"], d["alternative"]])
        if a["op"] == "call":
            pre = frag["Quote"]["prepayment"]
            same("event.target", w, r["source"]["target"], d["target"]); same("event.arguments", w, [V(q["reference"]) for q in pre], d["arguments"])
            same("event.witnesses", w, [q["paid_event"]["commit_ordinal"] for q in pre], d["witnesses"])
            mine = [["outside", q["origin"]["definition"], q["origin"]["occurrence"], q["origin"]["visit"], ["commit", q["paid_event"]["commit_ordinal"]]] if "origin" in q else ["commit", q["paid_event"]["commit_ordinal"]] for q in pre]
            same("event.argument origins", w, mine, d["origins"])
        if paid and "reference" in frag["Stage"]:
            same("event.value", w, V(frag["Stage"]["reference"]), a["result"])
            nm = a["name"]; same("event.name", w, frag["Stage"]["reference"], nm[1] if nm[0] == "pool" else nm)
            if "interned" in frag["Stage"]: same("event.interned", w, frag["Stage"]["interned"], a["interned"])
        elif paid: found["paid entry or call: the author's 'result' and 'name' of the event have no field of their own; the binding carries the reference"] += 1
    # Structural lines. The author's transfer has no line of its own: what corresponds is the staged binding of the call event.
    A = [x for x in rec["structures"] if x["kind"] != "transfer"]
    name = {"enter": "analysis-enter", "select": "analysis-select", "subject-cut": "analysis-subject-cut", "let": "let-extension", "matcher": "rule-selection", "unreached-matcher": "rule-selection"}
    same("order of structural lines", n, [r["transition"] for r in st], [name[a["kind"]] for a in A])
    for k, (r, a) in enumerate(zip(st, A), 1):
        w = (n, "structure", k); same("structure.prefix", w, r["committed_prefix"], a["prefix"]) if a["kind"] != "unreached-matcher" else same("structure.prefix", w, r["committed_prefix"], a["prefix"])
        if a["kind"] in ("enter", "select", "subject-cut", "let"):
            same("structure.site", w, [r["definition"], r["occurrence"], r["activation"]], [a["defn"], a["site"], a["act"] + 1])
        if a["kind"] in ("enter", "select", "subject-cut"): same("structure.visit", w, r["visit"], a["visit"])
        if a["kind"] == "let": same("structure.let value", w, V(r["reference"]), a["value"])
        if a["kind"] == "select":
            z = r["selection"]; b = z.get("binding")
            same("select.route", w, z["kind"], {"arm": "branch", "else": "else", "outside": "Q-CaseNone"}[a["route"]])
            same("select.position", w, z.get("position"), a["position"]); same("select.subject", w, V(r["subject_reference"]), a["subject"])
            same("select.payload reads", w, sum(x["access"] == "payload-reference" for x in r["accesses"]), a["payload_reads"])
            same("select.ordinal", w, r["subject_header"].get("alternative") if z["kind"] != "Q-CaseNone" else None, a["ordinal"])
            if b: same("select.binder and payload", w, [b["binder"], V(b["reference"])], [a["binder"], a["payload"]])
        if a["kind"] == "unreached-matcher": same("matcher.unreached", w, [r["selection"], r["target"], r["definition"], r["occurrence"]], ["unreached", a["defn"], a["caller"], a["site"]])
        if a["kind"] == "matcher":
            same("matcher.where", w, [r["target"], r["callee_activation"], r["call_commit_ordinal"]], [a["defn"], a["act"] + 1, a["incoming"]])
            sel = r.get("selected"); same("matcher.selected", w, sel and sel["rule"], a["selected"])
            tries = r["rejected"] + ([sel] if sel else [])
            same("matcher.rules and failing positions", w, [[t["rule"], t.get("failing_position")] for t in tries], [[t["rule"], t["fail_position"]] for t in a["attempts"]])
            same("matcher.discarded", w, [[b["binder"].split(".")[-1] for b in t.get("discarded_bindings", [])] for t in tries], [t["discarded"] for t in a["attempts"]])
            heads = [[[x["parameter_position"], x["payload_depth"]] for x in t["accesses"] if x["access"] in ("pattern-header", "empty-payload-header")] for t in tries]
            same("matcher.header reads", w, heads, [[[p["path"][0], len(p["path"]) - 1] for p in t["probes"] if p["kind"] != "variable"] for t in a["attempts"]])
            absent["matcher: probe of kind 'variable' (the page: a variable reads nothing, no line)"] += sum(p["kind"] == "variable" for t in a["attempts"] for p in t["probes"])
            same("matcher.substitution", w, {b["binder"]: V(b["reference"]) for b in sel["substitution"]} if sel else {}, a["substitution"])
    calls = [r for r in ev if r["event"] == "call" and "commit" in r["terminal"]]; tr = [x for x in rec["structures"] if x["kind"] == "transfer"]
    same("number of transfers", n, len(calls), len(tr))
    for r, a in zip(calls, tr):
        g = next(f for f in r["fragments"] if f["phase"] == "Stage")
        same("transfer.target, new activation, incoming, arguments", n, [g["definition"], g["activation"], sorted({b["bound_by_commit"] for b in g["bindings"]}), [V(b["reference"]) for b in g["bindings"]]], [a["target"], a["act"] + 1, [a["incoming"]], a["arguments"]])
        for f in ("depth", "mode", "creator"): absent["transfer." + f] += 1
    absent["lexical scope-enter and scope-exit rows"] += len(rec["lexical"])
for k, v in tally.items(): print(f"{v:5} {k}")
print("compared", sum(tally.values()), "faults", len(faults))
for f in faults[:20]: print("FAULT", json.dumps(f, ensure_ascii=False)[:600])
print("in the author's records without a counterpart in the evaluator's lines:"); [print(f"{v:5} {k}") for k, v in absent.items()]; [print(f"{v:5} {k}") for k, v in found.items()]
sys.exit(bool(faults))
