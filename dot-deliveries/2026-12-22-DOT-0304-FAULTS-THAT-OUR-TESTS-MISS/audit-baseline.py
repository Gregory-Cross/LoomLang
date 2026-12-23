"""Recheck unchanged E3 baseline against the supplied mathematical predictions."""
import json,sys
from pathlib import Path
def render(v):
 if type(v) is not list:return v
 def inside(x):return str(x) if type(x)is int else render(x)
 if len(v)==3 and type(v[0]) is str and type(v[1])is int:
  return v[0]+"."+str(v[1])+"("+inside(v[2])+")"
 return "⟨"+",".join(inside(x) for x in v)+"⟩"
base,checks,out=map(Path,sys.argv[1:]); c=json.loads(checks.read_bytes())
rows=[]
for line in base.read_bytes().splitlines():
 x=json.loads(line)
 if not x["id"].startswith("E3-"):continue
 name=x["id"][3:]; derived=name in c["derived_predictions"]; exp=c["derived_predictions" if derived else "examples"][name]
 end=exp["status"] if derived else exp["outcome"];end={"W":"work","C":"construction"}.get(end,end)
 actual=x["capture"]["obs"];expected={"outcome":end,"paid":exp["paid"]}
 if not derived or end=="return":expected["result"]=render(exp["result"])
 if x["observer"]=="linked-exact":expected["linked"]=exp["linked"]
 if derived:expected["paid_events"]=exp["count"]-(end in ("work","construction"))
 differences={k:{"expected":v,"observed":actual.get(k) if actual else None} for k,v in expected.items() if (actual or {}).get(k)!=v}
 if x["capture"]["problem"]:differences["cap"]=x["capture"]["problem"]
 if x["capture"]["exit"]!=(2 if end=="tool-error" else 0):differences["exit"]=x["capture"]["exit"]
 rows.append(dict(id=x["id"],observer=x["observer"],differences=differences,actual=actual,expected=expected,raw_sha=x["capture"]["sha"]))
out.write_text(json.dumps(dict(runs=len(rows),mismatch_runs=sum(bool(x["differences"]) for x in rows),rows=rows),indent=2,ensure_ascii=False)+"\n")
print(len(rows),sum(bool(x["differences"]) for x in rows))
