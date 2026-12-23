"""Recounts the ledger RUNS-*.jsonl and repeats its runs. python3 -B ledger.py REF RESULT_DIR BANK_DIR [plant]
BANK_DIR holds the two folders of 0281 and 0282 as they lie in dot-deliveries. Repeats all 2,630 runs and reports the 200 drawn ones apart.
plant: changes one byte of a document, one ledger hash, one work amount and one projection; each must be reported."""
import glob, hashlib, json, random, subprocess, sys
from collections import Counter
REF, RES, BANK = sys.argv[1:4]; PLANT = len(sys.argv) > 4
sha = lambda b: hashlib.sha256(b).hexdigest()
def lines(pattern): return [(f.rsplit("/", 1)[1], n, l) for f in sorted(glob.glob(pattern)) for n, l in enumerate(open(f, "rb").read().splitlines(True), 1)]
docs = [("0281",) + x for x in lines(BANK + "/*DOT-0281-*/DOCUMENTS-*.jsonl")] + [("0282",) + x for x in lines(BANK + "/*DOT-0282-*/STARTS.jsonl")]
answers = {}
for b, p in (("0281", "ANSWERS-*.jsonl"), ("0282", "ANSWERS-*.jsonl")):
    for f, n, l in lines(BANK + "/*DOT-" + b + "-*/" + p): answers[b, json.loads(l)["start"]] = (f, n, sha(l))
rows = [json.loads(l) for _, _, l in lines(RES + "/RUNS-*.jsonl")]
led = {(r["bank"], r["id"], r["observer"]): r for r in rows}
diag = {}
for l in open(RES + "/DIAGNOSTICS.jsonl"): d = json.loads(l); diag[d["bank"], d["id"], d["observer"]] = d["text"]
print("documents", len(docs), "answers", len(answers), "ledger rows", len(rows), "different keys", len(led), "diagnostics", len(diag))
plan = [(b, json.loads(l)["start"], o, f, n, l) for b, f, n, l in docs for o in ("ordinary", "linked-exact")]
assert {p[:3] for p in plan} == set(led)
drawn = set(random.Random(308).sample(range(2630), 200))
if PLANT:
    a, b, c, d = [plan[i] for i in sorted(drawn)[:4]]
    led[a[:3]]["actual"]["record_sha256"] = "0" * 64; led[b[:3]]["actual"]["paid"][0] += 1; led[c[:3]]["actual"]["projection"] = {}
    i = plan.index(d); plan[i] = d[:5] + (d[5].replace(b'"grant":{"W":', b'"grant":{"W":1'),)
def run(b, o):
    j = json.loads(b)
    p = subprocess.run([REF, j["batch"] + "/" + j["start"], o, "program-stdin", str(len(b))], input=b, capture_output=True, timeout=60)
    return p.returncode, p.stdout, p.stderr
def observe(code, out, err):
    paid, n, cum, proj, kinds = [0, 0], 0, [0, 0], None, Counter()
    for l in out.splitlines():
        r = json.loads(l); kinds[r["kind"]] += 1
        if r["kind"] == "private-event":
            paid = [x + y for x, y in zip(paid, r["event_debit"])]; cum = r["committed_pair"]
            n += r["terminal"].get("commit") is not None
        if r["kind"] == "public-projection": proj = r["projection"]
    out_ = "B14-candidate" if code == 2 else next(k for k in ("result", "failure", "stop") if k in proj)
    out_ = proj["stop"]["axis"] if out_ == "stop" else {"result": "return"}.get(out_, out_)
    return dict(outcome=out_, exit=code, projection=proj, paid=paid, commits=n, cumulative=cum, record_bytes=len(out), record_sha256=sha(out),
                diagnostic_bytes=len(err), diagnostic_sha256=sha(err), record_kinds=dict(kinds))
bad = {"drawn": [], "all": []}; tot = Counter(); money = Counter(); fields = Counter(); fams = Counter(); size = [0, 0]
for i, (b, s, o, f, n, l) in enumerate(plan):
    r = led[b, s, o]; got = observe(*run(l, o)); size = [size[0] + got["record_bytes"], max(size[1], got["record_bytes"])]
    diff = [k for k in got if got[k] != r["actual"][k]]
    e = r["expected"]; end = {"B14-candidate": "B14"}.get(got["outcome"], got["outcome"])
    diff += ["expected-" + k for k, v in (("outcome", end), ("projection", got["projection"]), ("paid", got["paid"]), ("commits", got["commits"])) if e[k] != v]
    af, an, ah = answers[b, s]
    diff += [k for k, v in dict(doc_file=f, doc_line=n, doc_bytes=len(l), doc_sha256=sha(l), answer_file=af, answer_line=an, answer_sha256=ah).items() if r[k] != v]
    if r["differences"] or r["actual"]["incomplete"] or r["actual"]["parse_error"]: diff.append("the row itself reports a difference")
    if ((b, s, o) in diag) != (got["diagnostic_bytes"] > 0): diff.append("diagnostic missing")
    tot[b, o, got["outcome"]] += 1
    for k, v in zip(("W", "C", "events"), got["paid"] + [got["commits"]]): money[b, o, k] += v
    if i in drawn: fams[b, o, got["outcome"]] += 1
    if diff:
        bad["all"].append((s, o, diff))
        if i in drawn: bad["drawn"].append((s, o, diff))
print("runs", len(plan), "drawn", len(drawn)); print("drawn by kind", sorted(fams.items()))
print("drawn that differ", len(bad["drawn"]), bad["drawn"][:8]); print("all that differ", len(bad["all"]), bad["all"][:8])
for k in sorted(tot): print(*k, tot[k])
print({" ".join(k): v for k, v in sorted(money.items())}); print("stdout bytes in all, largest", *size); print("diagnostics", Counter(diag.values()))
