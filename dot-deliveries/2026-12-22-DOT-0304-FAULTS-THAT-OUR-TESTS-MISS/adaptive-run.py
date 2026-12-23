import argparse,json,resource
from pathlib import Path
import runner as r
p=argparse.ArgumentParser()
for x in ("base","delivery","work","lock"):p.add_argument("--"+x,type=Path,required=True)
a=p.parse_args()
for x in vars(a):setattr(a,x,getattr(a,x).resolve())
resource.setrlimit(resource.RLIMIT_AS,(r.MEM,r.MEM));resource.setrlimit(resource.RLIMIT_FSIZE,(r.CAP+1,r.CAP+1))
output=[]
with r.lock(a.lock):
 for e in r.unpack(a.delivery/"ADAPTIVE-1-PREDICTIONS.json"):
  b=r.bind(a.delivery/"new-docs"/(e["id"]+".json"),e["sha256"])
  for obs in r.OBS:
   normal=r.stat_capture(a.base/"evaluator",b,r.start_key(b),obs)
   mutated=r.stat_capture(a.work/"variants"/(e["target_mutant"]+".exe"),b,r.start_key(b),obs)
   check={k:dict(expected=e[k],actual=normal["obs"].get(k)) for k in ("outcome","result","paid","paid_events") if normal["obs"].get(k)!=e[k]}
   if normal["exit"]!=2:check["exit"]=normal["exit"]
   if e["expected_diagnostic"] and r.sha(e["expected_diagnostic"].encode())!=normal["stderr_sha"]:
    check["diagnostic"]=dict(expected=e["expected_diagnostic"],actual_sha=normal["stderr_sha"])
   output.append(dict(id=e["id"],mutant=e["target_mutant"],observer=obs,baseline=normal,actual=mutated,prediction_difference=check,code=r.compare(normal,mutated)))
r.dump(a.work/"adaptive1-results.json",output)
print([(x["id"],x["observer"],x["code"],x["prediction_difference"]) for x in output])
