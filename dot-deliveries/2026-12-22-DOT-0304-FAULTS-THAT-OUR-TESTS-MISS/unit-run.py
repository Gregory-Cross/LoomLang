import argparse,resource
from pathlib import Path
import runner as r
p=argparse.ArgumentParser()
for n in ("prepared","base","prefix","delivery","work","lock"):p.add_argument("--"+n,type=Path,required=True)
a=p.parse_args()
for n in vars(a):setattr(a,n,getattr(a,n).resolve())
resource.setrlimit(resource.RLIMIT_AS,(r.MEM,r.MEM))
resource.setrlimit(resource.RLIMIT_FSIZE,(r.CAP+1,r.CAP+1))
entries=r.bank(a.prepared,a.delivery);base=r.baseline(a,entries);sizes={x["id"]:x["bytes"] for x in entries}
for row in r.unpack(a.delivery/"UNIT-MUTATIONS.json"):
 out=a.work/"matrix"/(row["id"]+".json")
 if out.exists():continue
 with r.lock(a.lock):
  comp,exe=r.compile_one(a,row,(a.prepared/"staged/program.ml").read_text())
  matrix,witnesses=r.evaluate_entries(exe,entries,base) if comp["status"]=="built" else ([],[])
 best={}
 for x in witnesses:
  group=(x["id"].startswith("E3-"),x["category"])
  if group not in best or sizes[x["id"]]<sizes[best[group]["id"]]:best[group]=x
 r.dump(out,dict(id=row["id"],compile=comp,matrix=matrix,witnesses=list(best.values())))
 print(row["id"],comp["status"],len([x for x in matrix if x["id"].startswith("E3-") and any(c not in ("=","U") for c in x["codes"])]),flush=True)
