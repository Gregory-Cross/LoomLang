"""check_author.py REF AUTHOR_FOLDER : all 220 documents and the 26 donors on the evaluator, field by field against the author's answers and tapes."""
import copy, hashlib, json, os, sys
from collections import Counter, defaultdict
from walk import replay, ref, plain, Fault
REF, F = sys.argv[1:3]
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
def lines(stem):
    return [l for n in sorted(os.listdir(F)) if n.startswith(stem) for l in open(os.path.join(F, n), "rb")]
docs = lines("DOCUMENTS"); answers = [json.loads(l) for l in lines("ANSWERS")]; tapes = defaultdict(list)
for l in lines("TAPES"): t = json.loads(l); tapes[t["donor"]].append(t["event"])
KEYS = ["site", "activation", "planned_row", "price", "context", "subjects", "jump_candidate", "phase", "requested", "event_debit", "outstanding_at_stop", "available_after_settlement"]
full = {}

def runs(raw):
    out = []
    for o in ("ordinary", "linked-exact"):
        c, b, e = ref.run(REF, raw, o); out.append((c, ref.records(b) if c == 0 else b, e))
    return out

def compare(d, a, both, count):
    """The differences for one document: list of (kind, detail)."""
    bad = []; 
    def same(what, x, y):
        count[what] += 1
        if x != y: bad.append((what, J(x)[:150], J(y)[:150]))
    (c0, r0, e0), (c1, r1, e1) = both
    same("exit", [a["exit"]] * 2, [c0, c1])
    if a["ending"] == "tool-error":
        same("no records", True, r0 == r1 == b"" and a["balances"] is a["ordinary_projection"] is a["linked_projection"] is None and bool(e0) and bool(e1)); return bad
    same("both observers, same records", plain(r0), plain(r1))
    try: g = replay(d, r1); replay(d, r0)
    except Fault as x: return bad + [("the record against the programme", str(x), "")]
    n = a["trace_rows"]; mine = g["events"]; healthy = full[a["donor"]]["events"]
    same("rows", n, len(mine))
    his = tapes[a["donor"]][:n - 1] + [a["last_event"]]
    same("the author's digest of the rows", a["trace_sha256"], hashlib.sha256((J(his) + "\n").encode()).hexdigest())
    for i, (x, y) in enumerate(zip(his, mine)):
        y = dict(y)
        if y["phase"] != "commit": y.update(planned_row=healthy[i]["planned_row"], price=healthy[i]["price"])  # what the healthy run pays there
        for k in KEYS: same("row." + k, x[k], y[k])
    same("ending", a["ending"], "interrupt" if g["stop"] else "failure" if g["unmatched"] else "return")
    same("paid events", a["committed_prefix"], g["prefix"]); same("pair", a["committed_pair"], g["paid"])
    same("balances", a["balances"], [d["grant"]["W"] - g["paid"][0], d["grant"]["C"] - g["paid"][1]])
    same("ordinary projection", a["ordinary_projection"], r0[-1]["projection"]); same("linked projection", a["linked_projection"], r1[-1]["projection"])
    s, z = a["stop"], g["stop"]; same("a stop or none", s is None, z is None)
    if s and z:
        same("stop.site", s["site"], [z["definition"], z["occurrence"], z["visit"]])
        for k in ("after", "cause", "committed_prefix", "committed_pair", "outstanding_at_stop"): same("stop." + k, s[k], z[k])
        same("stop.stage", s.get("scheduled_stage"), z.get("scheduled_stage"))
        last = [r for r in r1 if r["kind"] == "private-event"][-1]
        same("stop.release_once", [s["release_once"]] if s["release_once"] else [], last["holds_released"]); same("stop.outstanding_final", s["outstanding_final"], last["outstanding"])
        same("stop.cuts in order", s["subject_cuts"], g["cuts"]); same("stop.open context", s["logical_open_context"], g["frames"]); same("stop.activation", s["activation"], mine[-1]["activation"])
    return bad

parsed = [json.loads(l) for l in docs]; count = Counter(); ends = Counter(); bad = []; store = {}
for d, a in zip(parsed, answers):
    if a["donor"] in full: continue
    h = copy.deepcopy(d); h["context"]["schedule"] = "no-external-interruption"; h["selection"] = [h["program"]["entry"], "entry", 1]
    (c0, r0, _), (c1, r1, _) = runs(h); g = replay(h, r1); replay(h, r0); full[a["donor"]] = g
    assert c0 == c1 == 0 and plain(r0) == plain(r1)
    t = tapes[a["donor"]]; count["donor rows"] += len(t)
    if len(t) != len(g["events"]): bad.append(("donor length", a["donor"]))
    for x, y in zip(t, g["events"]):
        for k in KEYS:
            if x[k] != y[k]: bad.append(("donor", a["donor"], k, x[k], y[k]))
    ends["donor " + ("failure of %s" % g["unmatched"] if g["unmatched"] else "return")] += 1
print("donors", len(full), dict(count), dict(ends), "differences", len(bad))
kinds = Counter(r["planned_row"] for g in full.values() for r in g["events"]); print("donor rows by class", dict(sorted(kinds.items())))
for l, d, a in zip(docs, parsed, answers):
    b = runs(l); store[d["start"]] = b
    ends[a["ending"]] += 1; e = b[0][2].strip()
    if a["ending"] != "interrupt": ends[a["description"] + ": " + (" ".join(w for w in e.split()[1:4]) or "runs to its end")] += 1
    for x in compare(d, a, b, count): bad.append((d["start"],) + x)
print("endings", dict(ends)); print("comparisons", sum(count.values()), dict(count)); print("DIFFERENCES", len(bad))
for x in bad[:40]: print("  ", x)

# Planted faults: one change in the author's answer or in the evaluator's record. Each must be seen, by the check named for it.
print("PLANTS"); at = {a["name"]: i for i, a in enumerate(answers)}; missed = 0
def plant(name, what, change, side="answer"):
    global missed
    i = at[name]; a = copy.deepcopy(answers[i]); b = copy.deepcopy(store[name]); keep = {k: copy.deepcopy(v) for k, v in tapes.items()} if side == "tape" else None
    change(a if side == "answer" else tapes[a["donor"]] if side == "tape" else b)
    seen = sorted({x[0] for x in compare(parsed[i], a, b, Counter())})
    if keep: tapes.update(keep)
    ok = what in seen; missed += not ok; print("  ", "seen" if ok else "MISSED", name, side, "|", what, "| all:", seen)
def put(*path):
    *p, k, v = path
    def f(x):
        for q in p: x = x[q]
        x[k] = v
    return f
def ev(b): return [r for r in b[1][1] if r["kind"] == "private-event"]
def cuts(b): return [r for r in b[1][1] if r.get("transition") == "analysis-subject-cut"]
def every(b, f):
    for c, r, e in b: f(r)
plant("M002", "stop.site", put("stop", "site", ["loop", "stepA", 1])); plant("M002", "stop.after", put("stop", "after", "hold")); plant("M002", "paid events", put("committed_prefix", 64))
plant("M002", "pair", put("committed_pair", [1430, 210])); plant("M002", "linked projection", put("linked_projection", "available", [8570, 790])); plant("M002", "rows", put("trace_rows", 63))
plant("M023", "stop.outstanding_at_stop", put("stop", "outstanding_at_stop", [0, 0])); plant("M023", "stop.release_once", put("stop", "release_once", None)); plant("M002", "stop.cause", put("stop", "cause", "x")); plant("M002", "ordinary projection", put("ordinary_projection", "stop", {}))
plant("M163", "stop.cuts in order", put("stop", "subject_cuts", [])); plant("M002", "ending", put("ending", "return")); plant("M002", "row.planned_row", lambda t: t[3].update(planned_row="sub.natural"), "tape")
plant("M002", "row.price", lambda t: t[30]["price"].__setitem__(0, 7), "tape"); plant("M002", "row.context", lambda t: t[10]["context"].pop(), "tape"); plant("M002", "row.activation", lambda t: t[60].update(activation=9), "tape")
plant("N01", "exit", put("exit", 0)); plant("N16", "ending", put("ending", "interrupt"))
W = "the record against the programme"
plant("M163", W, lambda b: every(b, lambda r: r.remove([x for x in r if x.get("transition") == "analysis-subject-cut"][0])), "record")
plant("M163", W, lambda b: every(b, lambda r: r.insert(-1, r[-2])), "record")
plant("M023", W, lambda b: every(b, lambda r: [x for x in r if x["kind"] == "private-event"][-1]["fragments"].append({"phase": "Release", "pair": [1, 0]})), "record")
plant("M026", W, lambda b: every(b, lambda r: r.insert(-1, [x for x in r if x.get("transition") == "rule-selection"][0])), "record")
plant("M002", W, lambda b: every(b, lambda r: [x for x in r if x["kind"] == "private-event"][30].update(visit=5)), "record")
plant("M002", W, lambda b: every(b, lambda r: r.pop([i for i, x in enumerate(r) if x.get("transition") == "let-extension"][3])), "record")
plant("M002", "both observers, same records", lambda b: b[0][1][5].update(activation=8), "record")
print("missed", missed)
