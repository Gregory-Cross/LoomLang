"""The author's predicted traces (the answers of 0281 and 0282) against the reference's records, line by line: the comparison that 0308 marks NOT RUN.
python3 -B traces.py REF BANK_DIR [plant]      Compared, 0281: site, visit, request, outcome, balance before and after, deficit, order, number of events.
0282: E lines (site, visit, activation, request, debit, balance, prefix, arguments' payments), L, A-enter, A-select and M lines (activation, target,
status, new activation, every attempted head with position, depth, reason, names it bound, chosen rule, prefix). Depth, call or jump: not in a record.
plant: one predicted request and one predicted mismatch are changed; each must be reported."""
import glob, json, subprocess, sys
from collections import Counter
REF, BANK = sys.argv[1:3]; PLANT = len(sys.argv) > 3
def lines(p): return [json.loads(l) for f in sorted(glob.glob(BANK + p)) for l in open(f)]
REASON = {"other-alternative": "different-tag", "other-choice": "different-tag", "not-case": "non-case", "nonempty-payload": "non-empty-payload"}   # spelling only
SETTLE = False   # second pass: the two rules of the edition that the answers write otherwise are applied to the predictions
def records(d):
    b = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
    out = subprocess.run([REF, d["batch"] + "/" + d["start"], "linked-exact", "program-stdin", str(len(b))], input=b, capture_output=True, timeout=60).stdout
    return [r for r in map(json.loads, out.splitlines()) if r["kind"] != "public-projection"]
def site(r): return [r["definition"], r["occurrence"], r["visit"]]
def event81(r):
    stop = r["terminal"].get("stop")
    return dict(site=r["site"], quote_ordinal=r["visit"], before=r["balances_before"], outcome=stop["axis"] if stop else "paid", request=r["requested"], deficit=r["deficits"], after=r["settled"])
def norm81(e):
    e = {k: v for k, v in e.items() if k != "row"}
    if type(e["deficit"][1]) is list and len(e["deficit"][1]) == 1:
        e["deficit"] = [e["deficit"][0], e["deficit"][1][0]]
        if SETTLE: e["request"] = [e["request"][0], "one"]
    if type(e["deficit"][1]) is not int: e["deficit"] = [e["deficit"][0], None]     # the answer writes the set or interval; the record the member or null
    return e
def line82(r):
    if r["kind"] == "private-event":
        pre = r["fragments"][0].get("prepayment")
        return ["E"] + site(r) + [r["activation"] or 1, r["requested"], r["event_debit"], r["settled"], r["committed_prefix_before"], [p["paid_event"]["commit_ordinal"] for p in pre or []]]
    t = r["transition"]
    if t == "let-extension": return ["L", r["definition"], r["occurrence"], r["activation"], r["initializer_paid_event"]["commit_ordinal"], r["bound_at_prefix"]]
    if t == "analysis-enter": return ["A-enter"] + site(r) + [r["activation"], r["subject_prefix_before"]]
    if t == "analysis-select": return ["A-select"] + site(r) + [r["activation"], r["selection"].get("position", r["selection"]["kind"]), r["subject_origin"]["commit_ordinal"]]
    if t == "analysis-subject-cut": return ["cut"] + site(r)
    names = lambda l: [b["binder"].rsplit(".", 1)[1] for b in l]
    heads = [[x["rule"], [x["failing_position"], x["failure"]["payload_depth"], x["failure"]["reason"]], names(x["discarded_bindings"])] for x in r.get("rejected", [])]
    if r["selection"] == "matched": heads.append([r["selected"]["rule"], None, names(r["selected"]["substitution"])])
    return ["M"] + site(r) + [r["activation"], r["target"], r.get("callee_activation"), heads, r["selected"]["rule"] if r["selection"] == "matched" else None, r["committed_prefix"]]
unknown = Counter()
def norm82(l):
    k = l[0]
    if k == "E": return l[:5] + l[7:11] + [l[11] if l[6] == "call.ordinary" else []]
    if k == "L": return l[:3] + [l[4], l[7], l[8]]
    if k == "A-enter": return l[:5] + [l[6]]
    if k == "A-select": return l[:5] + [l[6], l[8]]
    heads = [[a[0], a[1] and [a[1][0], a[1][1] + (SETTLE and a[1][2] == "nonempty-payload"), REASON.get(a[1][2], a[1][2])], [x[0] for x in a[2]]] for a in l[9]]
    return ["M"] + l[1:5] + [l[6], None if l[7] == "unreached" else l[7][0], heads, l[10], l[11]]
def lift(w, g):   # "one": the answer always writes null; the edition writes a width if only one is possible; model.py checks which
    for x, y in zip(w, g):
        if type(x) is dict and x["request"][1] == "one": x["request"] = y["request"]
    return w
def report(title, docs, ans, want, got):
    A = {a["start"]: a for a in ans}; bad = []; n = 0; kinds = Counter()
    for d in docs:
        a = A[d["start"]]; g = got(records(d)); w = lift(want(a), g); n += len(w); kinds.update(x[0] if type(x) is list else x["outcome"] for x in w)
        if w != g: bad.append((d["start"], len(w), len(g), next(((x, y) for x, y in zip(w, g) if x != y), "length")))
    print(title, "starts", len(docs), "predicted lines", n, dict(kinds), "starts that differ", len(bad))
    for b in bad[:5]: print("  ", *b)
d81, a81 = lines("/*0281*/DOCUMENTS-*.jsonl"), lines("/*0281*/ANSWERS-*.jsonl"); d82, a82 = lines("/*0282*/STARTS.jsonl"), lines("/*0282*/ANSWERS-*.jsonl")
if PLANT:
    a81[7]["events"][0]["request"] = [2, 0]
    next(l for a in a82[6:] for l in a["trace"] if l[0] == "M" and l[9][0][1])[9][0][1][1] += 1
print("reasons in 0282", Counter(h[1][2] for a in a82 for l in a["trace"] if l[0] == "M" for h in l[9] if h[1]))
for SETTLE in (False, True):
    print("with the two sentences of the edition of feefe95 applied to the predictions" if SETTLE else "as the predictions stand (spelling of the reasons aside)")
    report("0281", d81, a81, lambda a: [norm81(e) for e in a["events"]], lambda R: [event81(r) for r in R if r["kind"] == "private-event"])
    report("0282", d82, a82, lambda a: [norm82(l) for l in a["trace"]], lambda R: [line82(r) for r in R])
