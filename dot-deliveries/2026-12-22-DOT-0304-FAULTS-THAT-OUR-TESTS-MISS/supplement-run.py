import argparse,json,pathlib
import runner as r
from pathlib import Path
def main():
 p=argparse.ArgumentParser()
 for x in ("prepared","base","prefix","delivery","work","lock"):p.add_argument("--"+x,type=Path,required=True)
 a=p.parse_args()
 for x in vars(a):setattr(a,x,getattr(a,x).resolve())
 import resource
 resource.setrlimit(resource.RLIMIT_AS,(r.MEM,r.MEM))
 resource.setrlimit(resource.RLIMIT_FSIZE,(r.CAP+1,r.CAP+1))
 entries=r.bank(a.prepared,a.delivery);baseline=r.baseline(a,entries)
 exp=r.unpack(a.delivery/"SUPPLEMENT-PREDICTION.json")
 path=a.delivery/"new-docs"/(exp["id"]+".json")
 raw=r.bind(path,exp["sha256"])
 new=dict(id=exp["id"],bank="new",path=path,raw=raw,key=r.start_key(raw),sha=r.sha(raw),bytes=len(raw),expected=exp)
 entries.append(new)
 with r.lock(a.lock):
  for obs in r.OBS:
   baseline[new["id"],obs]=r.stat_capture(a.base/"evaluator",raw,new["key"],obs)
 r.new_check([new],baseline,a.work/"supplement-validation.json")
 r.dump(a.work/"supplement-baseline.json",[{ "id":new["id"],"observer":o,"capture":baseline[new["id"],o]} for o in r.OBS])
 for row in r.unpack(a.delivery/"SUPPLEMENT-MUTATIONS.json"):
  with r.lock(a.lock):
   compile,exe=r.compile_one(a,row,(a.prepared/"staged/program.ml").read_text())
   matrix,examples=r.evaluate_entries(exe,entries,baseline) if compile["status"]=="built" else ([],[])
  # Detailed examples may be large; retain complete matrix and shortest per bank.
  sizes={x["id"]:x["bytes"] for x in entries};best={}
  for x in examples:
   bank=next(y["bank"] for y in entries if y["id"]==x["id"])
   key=(bank,x["category"])
   if key not in best or sizes[x["id"]]<sizes[best[key]["id"]]:best[key]=x
  r.dump(a.work/"matrix"/(row["id"]+".json"),dict(id=row["id"],compile=compile,matrix=matrix,witnesses=list(best.values())))
  print(row["id"],compile["status"],sum(any(y not in ("=","U") for y in x["codes"]) for x in matrix if x["id"].startswith("E3-")),flush=True)
if __name__=="__main__":main()
