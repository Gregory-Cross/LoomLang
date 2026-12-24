"""Every fault against every case. usage: matrix.py SET IMAGE OUT [faults...]"""
import concurrent.futures as cf, json, os, sys
sys.path.insert(0, sys.argv[1]); sys.dont_write_bytecode = True
import run
rows=run.load(); faults=[int(x) for x in sys.argv[4:]] or json.load(open(sys.argv[2]+"/faults.json"))
os.makedirs(sys.argv[3],exist_ok=True)
for k in faults:
    p=f"{sys.argv[3]}/w{k}.sh"; open(p,"w").write(f'#!/bin/sh\nLOOM_FAULT={k} exec {sys.argv[2]}/evaluator "$@"\n'); os.chmod(p,0o755)
def one(j):
    k,n,o=j; r,i,raw=rows[n]; w=r["answers"][o]
    return k,n,o,run.compare(w,run.capture([f"{sys.argv[3]}/w{k}.sh",i,o,"program-stdin",str(len(raw))],raw,60,max(1<<24,w["bytes"]*2)))
with cf.ThreadPoolExecutor(4) as ex: res=list(ex.map(one,[(k,n,o) for k in faults for n in rows for o in rows[n][0]["answers"]]))
json.dump(res,open(sys.argv[3]+"/res.json","w"))
for k in faults:
    hit=sorted({n for a,n,o,s in res if a==k and s!="MATCH"}); print(k,len(hit),hit[:6])
