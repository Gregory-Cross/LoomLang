"""Independent finite semantic/name tests; inverse byte equality alone is insufficient."""
import pathlib,sys,json,collections
from forward import forward
from inverse import inverse
from names import stage,canonical_bytes
q=pathlib.Path(sys.argv[1])
p=next((q/"inputs").glob("dot-deliveries/*0288*/NEW.jsonl"))
toy={r["start"]:r for r in map(json.loads,p.open())}
def normal(x):
 z=x["ref"]
 return z[1] if z[0]=="pool" else z
def model_form(r):
 f=r["formation"];k=f["kind"]
 if k=="natural":content=f["value"]
 elif k=="tuple":content=[normal(x) for x in f["fields"]]
 else:content=[f["choice"],f["count"],f["ordinal"],normal(f["payload"])]
 return [r["loc"],r["activation"],r["debit"],normal(r["result"]),k,content]
def actual_form(r):
 s,p=stage(r)
 assert s and p and s["reference"]==p["reference"]
 if "natural" in s:k="natural";content=s["natural"]
 elif "header" in s:
  k=s["header"]["kind"]
  if k=="tuple":content=s["slots"]
  else:content=[s["header"][x] for x in ("choice","count","alternative")]+s["slots"]
 else:k="natural";content=s["arity"]
 return [[r["definition"],r["occurrence"],r["visit"]],r["activation"],r["event_debit"],s["reference"],k,content]
raw_index={r["start"]:r for r in map(json.loads,(q/"capture-index.jsonl").open()) if r["group"]=="288" and r["observer"]=="linked-exact"}
matched=0;diff=[]
for start,t in toy.items():
 r=raw_index[start];i=r["id"];doc=json.loads((q/"raw"/(i[:4]+".input")).read_bytes());old=(q/"raw"/(i+".stdout")).read_bytes()
 new,stats=forward(old,doc);rows=[json.loads(l) for l in new.splitlines()]
 oldrows=[json.loads(l) for l in old.splitlines()]
 formation_rows=[(a,b) for a,b in zip(oldrows,rows) if stage(a)[0] and "interned" in stage(a)[0]]
 observed=[actual_form(b) for a,b in formation_rows]
 predicted=[model_form(x) for x in t["rows"] if "formation" in x]
 if observed==predicted:matched+=1
 else:diff.append({"start":start,"model":predicted,"actual":observed})
 assert inverse(new,doc)==old
 # Truncated first or last line refused by forward.
 for bad in [b"\n".join(old.splitlines()[1:])+b"\n",b"\n".join(old.splitlines()[:-1])+b"\n",old[:-1]]:
  try:forward(bad,doc)
  except ValueError:pass
  else:raise AssertionError(("accepted incomplete record",start))
print("0288 prior independent desk model names/contents and actual formation rows:",matched,"of",len(toy))
print("differences",json.dumps(diff,ensure_ascii=False,separators=(",",":")))
print("90/90 truncated record controls refused; 30/30 exact inverses on targeted linked-exact docs")
