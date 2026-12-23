"""Compare independent predicted per-row totals with actual event-class counters."""
import json,pathlib,collections,sys
p=pathlib.Path(sys.argv[1]);d=pathlib.Path(__file__).resolve().parent
model=json.load(open(d/"PRICE-BREAKDOWN-MODEL.json"))
actual={}
name={"top.entry":"entry","local.read":"local","literal.read":"literal","call.ordinary":"call","tuple.form":"tuple","case.form":"case"}
for start,types in model.items():
 pred=collections.defaultdict(lambda:[0,0,0]);obs=collections.defaultdict(lambda:[0,0,0])
 for t,nums in types.items():
  k=name.get(t,t.split(".")[0]);v=pred[k]
  for i,n in enumerate(nums):v[i]+=n
 rows=[r for r in map(json.loads,(p/(start+"-linked-exact.jsonl")).open()) if r.get("kind")=="private-event"]
 for r in rows:
  k=r["event"];v=obs[k];v[0]+=r["committed_prefix_after"]-r["committed_prefix_before"];v[1]+=r["event_debit"][0];v[2]+=r["event_debit"][1]
 assert pred==obs,(start,dict(pred),dict(obs))
 actual[start]=dict(obs)
(d/"PRICE-BREAKDOWN-ACTUAL.json").write_text(json.dumps(actual,indent=2)+"\n")
print("Four principal captures' paid event-class totals match independent model breakdown.")
