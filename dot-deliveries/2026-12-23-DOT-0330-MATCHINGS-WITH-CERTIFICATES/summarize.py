"""Prepare exact per-offer price ledger and separate capture counts, no inference beyond rows."""
import json,collections,pathlib,hashlib
P=pathlib.Path
r=[json.loads(x) for f in sorted(P(".").glob("MODEL-PREDICTIONS-*.jsonl")) for x in f.open()]
a=[json.loads(x) for f in (list(sorted(P(".").glob("native-main-*.jsonl")))+[P("native-scale.jsonl")]) if f.exists() for x in f.open()]
d=collections.defaultdict(list)
for q in a:d[q["name"]].append(q)
print("model rows",len(r),"capture rows",len(a),collections.Counter(x["status"] for x in a))
print("active",sum(x.get("active_seconds",0) for x in a),"child",sum(x.get("child_seconds",0) for x in a),"lock wait",sum(x.get("lock_wait_seconds",0) for x in a),"stdout bytes",sum(x.get("stdout_bytes",0) for x in a))
print("mutants",collections.Counter((x["kind"],x["expected"]) for x in r))
print("native by kind/status",collections.Counter((x["kind"],y["status"]) for x in r for y in d[x["name"]]))
for x in r:
 if x["kind"]=="scale":print(x["name"],x.get("W",x.get("W_lower")),x["model_status"],[(y["status"],y.get("stdout_bytes"),y.get("child_seconds")) for y in d[x["name"]]])
lines=["# Price ledger: every frozen model and actual offer","",
       "**SOURCE (run data) / INFERENCE (price model).** Exact W,C,E below are fully funded predictions; actual columns are independent Linux regular captures, not inferred. MATCH means actual result,W,C,E and selected debit satisfy frozen comparison. CAP/DIFF/NOT RUN are not passes. Scale frontiers show lower bounds, not completed prices.",
       "", "| ID | Expected | Model W | C | Paid events | Linux ordinary | Linked-exact |",
       "|---|---|---:|---:|---:|---|---|"]
for x in r:
 statuses={y.get("observer"):y["status"]+ (f" {y.get('child_seconds',0):.3f}s" if y["status"]=="MATCH" else "") for y in d[x["name"]]}
 lines.append(f"| {x['name']} | {x['expected']} | {x.get('W','>'+str(x.get('W_lower',0)-1) if x.get('W_lower') else 'NOT RUN')} | {x.get('C','—')} | {x.get('E','—')} | {statuses.get('ordinary','NOT RUN')} | {statuses.get('linked-exact','NOT RUN')} |")
P("PRICES.md").write_text("\n".join(lines)+"\n")
