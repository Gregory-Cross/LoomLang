"""Run the programs of the maker on the evaluator and compare every record with the maker's own prediction.

usage: python3 -B judge.py TOOLS EVALUATOR PROGRAMS.jsonl OUT.json [COUNT]
TOOLS holds run_start.py. Both observers. Compared: exit, disposition, ending, result or failure, total pair, and every event's
site, visit, row, request pair and status. The unrelated predictions are rendered here, not by the maker. OUT.json gets for each
seed the digests of both streams (used by plants.py) and the counts of forms."""
import collections, hashlib, json, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, sys.argv[1]); from run_start import run
import forms
def show(v): return str(v) if isinstance(v, int) else "⟨" + ",".join(map(show, v[1])) + "⟩" if v[0] == "tuple" else "%s.%d(%s)" % (v[1], v[2], show(v[3]))
top = lambda v: v if isinstance(v, int) else show(v)
def expected(p):
    s = p["status"]
    if s.startswith("pre-entry:"): return {"cause": s[10:]}
    ev = [[a, v, r, w, None if x == "work" and r in ("add.natural", "sub.natural") else c, {"attempt": "?"}.get(x, x)] for a, v, r, w, c, x in p["events"]]
    if s == "stop:before-quote": ev[-1][2:5] = [ev[-1][2].split(".")[0] if ev[-1][2].split(".")[0] in ("add", "sub", "compare", "length", "get") else ev[-1][2], None, None]
    if ev and ev[-1][2] in ("get.inside", "get.outside") and ev[-1][5] != "commit" and s != "stop:commit": ev[-1][2] = "get.in-or-out"
    if s == "stop:commit": ev[-1][5] = "commit"
    end = {"return": lambda: ["return", top(p["result"])], "unmatched": lambda: ["unmatched", p["detail"][0], [top(x) for x in p["detail"][1]]]}.get(s, lambda: [s])()
    return {"end": end, "paid": p["paid"], "events": ev}
def shortage(e):
    """The interval rule of E3-b for an arithmetic work refusal, recomputed from the two header widths. True when the record agrees."""
    a, b = [h["width"] for h in e["fragments"][0]["operand_headers"]]; m, C = max(a, b), e["balances_before"][1]
    S = ({a + 1} if a == b >= 2 else {m, m + 1}) if e["event"] == "add" else {1} if a < b else set(range(1, max(1, a - 1) + 1)) if a == b else set(range(1, a + 1)) if a == b + 1 else {a - 1, a}
    D = {max(0, s - C) for s in S}; w = e["fragments"][1]["width_evidence"]; one = min(S) if len(S) == 1 else None
    span = lambda x: set(x["members"]) if x["kind"] == "set" else set(range(x["lower"], x["upper"] + 1))
    want = (S, D, min(D), "sufficient" if not max(D) else "short" if min(D) else "undetermined", one, min(D) if len(D) == 1 else None, one)
    return want == (span(w["possible_widths"]), span(w["deficit_image"]), w["minimum"], w["classification"], w["exact_width"], w["exact_deficit"], e["requested"][1])
def seen(rec):
    if rec[-1]["kind"] == "pre-entry": return {"cause": rec[-1]["report"]["cause"]}
    ev = [list(x) for x in forms.rows(rec)]; e = [x for x in rec if x["kind"] == "private-event"][-1]; p = rec[-1]["projection"]
    for x in ev: x[2] = x[2].replace(".?", "")
    if "size_pass" in str(e["fragments"][1:]) and e["fragments"][-1]["phase"] == "WorkCheck": ev[-1][4] = None if shortage(e) else "the interval rule of E3-b is broken"
    st = e["terminal"].get("stop")
    end = ["return", p["result"]] if "result" in p else ["unmatched", p["failure"]["payload"]["definition"], p["failure"]["payload"]["arguments"]] if "failure" in p else ["cut:" + ev[-1][5]] if "axis" in p["stop"] else ["stop:" + st["after"]]
    if end[0] == "stop:commit": ev[-1][5] = "commit"
    return {"end": end, "paid": e["committed_pair"], "events": ev}
def one(job):
    exe, l = job; p = json.loads(l); d = json.loads(p["text"]); out, f = [], set()
    for o in ("ordinary", "linked-exact"):
        code, rec, err, raw = run(exe, p["text"].encode(), o); got = seen(rec) if code == 0 and rec else {"exit": code, "err": err[:200]}
        out.append((o, got, hashlib.sha256(b"%d " % code + raw).hexdigest()[:16])); f |= forms.features(d, rec, code) if o == "linked-exact" else set()
        t = [x for x in rec if x["kind"] == "private-event"]
        if o == "linked-exact" and t and rec[-1]["projection"].get("selected_debit") != [1, 0]: f.add("sample:not-the-entry")
    return p["seed"], expected(p), out, f, p["status"]
if __name__ == "__main__":
    exe = sys.argv[2]; n = int(sys.argv[5]) if len(sys.argv) > 5 else 10 ** 9
    lines = [l for i, l in enumerate(open(sys.argv[3], encoding="utf-8")) if i < n]; diff, ends, count, streams, kinds = [], collections.Counter(), collections.Counter(), [], collections.Counter()
    with ProcessPoolExecutor(2) as pool:
        for seed, want, out, f, s in pool.map(one, [(exe, l) for l in lines], chunksize=20):
            count.update(f); ends[s] += 1; streams.append([x[2] for x in out])
            for o, got, _ in out:
                if got != want: k = [x for x in set(got) | set(want) if got.get(x) != want.get(x)]; diff.append([seed, o, sorted(k), want, got]); kinds[s + " " + ",".join(sorted(k))] += 1
    json.dump({"programs": len(lines), "differences": diff[:200], "forms": dict(sorted(count.items())), "streams": streams}, open(sys.argv[4], "w"), ensure_ascii=False)
    print(len(lines), "programs, two observers each; endings", dict(ends)); print("runs that differ from the prediction:", len(diff), dict(kinds)); [print(json.dumps(x, ensure_ascii=False)[:700]) for x in diff[:4]]
