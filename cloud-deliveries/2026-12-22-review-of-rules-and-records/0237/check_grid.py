"""65 documents x 33 work grants (0..32) x 9 construction grants (0..8) on the reference evaluator, both observers, and the outcome table.
usage: python3 -B check_grid.py [EVALUATOR] [--first N]    Bound: 65 x 297 x 2 = 38,610 runs, no search."""
import collections, json, sys, time
from concurrent.futures import ThreadPoolExecutor
from common import *; from panel_own import panel
exe = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else EXE
docs = panel()
if "--first" in sys.argv: docs = docs[:int(sys.argv[sys.argv.index("--first") + 1])]
STATED = json.load(open(AUTHOR / "SUMMARY.json"))
def job(x):
    d, W, C = x; d = {**d, "grant": {"W": W, "C": C}}; c = collections.Counter(runs=1)
    ends = []
    for obs in ("linked-exact", "ordinary"):
        code, rows, err, _ = run(exe, d, obs)
        if code or err: return collections.Counter({"tool error": 1}), (d["start"], W, C, err)
        c["projections"] += 1; p = rows[-1]["projection"]; ends.append({k: v for k, v in p.items() if k not in ("selected_debit", "available")})
        if obs == "ordinary": break
        ev = [r for r in rows if r["kind"] == "private-event"]; paid = [r for r in ev if "commit" in r["terminal"]]
        c["reached_events"] = len(ev); c["paid"] = len(paid); c["max"] = len(ev)
        c["result" if "result" in p else "failure" if "failure" in p else "stop-" + p["stop"]["axis"]] = 1
        for r in rows:
            if r["kind"] == "private-structure": c["S:" + r["transition"] + (":unreached" if r.get("selection") == "unreached" else "")] += 1
        c["S:paid call"] = sum(r["event"] == "call" for r in paid)
        spent = [sum(r["event_debit"][k] for r in paid) for k in (0, 1)]
        first = paid[0] if paid else None
        want = ([1, 0], [W - 1, C]) if first else ([0, 0], [W, C])
        c["ledger adds up"] = spent == (ev[-1]["committed_pair"]) and ev[-1]["settled"] == [W - spent[0], C - spent[1]]
        c["sample as the page says"] = (p["selected_debit"], p["available"]) == want
    c["observers agree"] = ends[0] == ends[1]
    return c, None
t = time.time(); total = collections.Counter(); biggest = 0; bad = []
with ThreadPoolExecutor(4) as ex:
    for c, b in ex.map(job, ((d, W, C) for d in docs for W in range(33) for C in range(9)), chunksize=1):
        biggest = max(biggest, c.pop("max", 0)); total += c
        if b: bad.append(b)
defs = [(d["program"]["definitions"]) for d in docs]
mine = {"validated_programs": len(docs), "written_sites": sum(len(f["sites"]) for p in defs for f in p.values()), "written_heads": sum(len(f.get("rules", [])) for p in defs for f in p.values()),
        "max_events": biggest, **{k: total[k] for k in ("runs", "projections", "reached_events", "paid", "stop-work", "result", "stop-construction", "failure")}}
S = {"enter": "analysis-enter", "subject-cut": "analysis-subject-cut", "select": "analysis-select", "let": "let-extension", "transfer": "paid call", "unreached-matcher": "rule-selection:unreached", "matcher": "rule-selection"}
wrong = 0
for k, v in STATED["counts"].items(): print(f"{k:20} stated {v:6} mine {mine[k]:6}", "" if v == mine[k] else "DIFFERS"); wrong += v != mine[k]
for k, v in STATED["structures"].items(): m = total["S:" + S[k]]; print(f"{k:20} stated {v:6} mine {m:6}", "" if v == m else "DIFFERS"); wrong += v != m
for k in ("ledger adds up", "sample as the page says", "observers agree"): print(f"{k:24} {total[k]} of {total['runs']}"); wrong += total[k] != total["runs"]
print("largest number of written sites of one start", max(sum(len(f["sites"]) for f in p.values()) for p in defs), "| tool errors", len(bad), bad[:3])
print("distinct programs with labels of the pool", len({json.dumps(p, sort_keys=True) for p in defs}))
print("seconds", round(time.time() - t)); sys.exit(bool(wrong or bad))
