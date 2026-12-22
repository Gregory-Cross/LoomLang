"""Replay declared recipes; minimality is relative to each recipe family."""
import argparse
from functools import lru_cache
from fractions import Fraction
from itertools import product
import json
from hashlib import sha256
from pathlib import Path

from store_model import Machine, FullContentOracle, BadStore, Capped, semantic
from recipes import recipe
from faults import FAULTS, Mutant

HERE = Path(__file__).resolve().parent
SIZES = (1,8,16,64)
LOADS = ("1/2","3/4","1")
ROUTES = ("crowd","rear","spread","split")
N_MAX = 125

@lru_cache(maxsize=16)
def data(f,n):
    return recipe(f,n)

def seedlimit(cap,thr):
    q=Fraction(thr)
    limit=lambda z:max(1,z*q.numerator//q.denominator)
    while 4>limit(cap):
        cap*=2
    return cap,limit(cap),limit(cap)-4+1,cap-4+1

def min_range(fault,cap,ratio,route):
    n0,n1=1,1
    seed_cap,lim,first_grow,first_full=seedlimit(cap,ratio)
    if fault.id in ("F25","F26"):
        n0,n1=first_grow,N_MAX
        if fault.id=="F26" and route=="crowd":
            # Rank order remains the same after copying a contiguous cluster
            # starting at abstract 0, with no deletes in this family.
            n1=n0
    if fault.id=="F28":
        n1=N_MAX
    if fault.id=="F27":
        n0,n1=first_full,first_full
    return n0,n1,seed_cap,lim

def diff(a,b):
    if isinstance(b,str):
        return {"model_abort":b}
    aa,bb=a["records"],b["records"]
    for i,(x,y) in enumerate(zip(aa,bb), 1):
        if x!=y:
            return {"record":i, "changes":{k:[x.get(k),y.get(k)] for k in sorted(x.keys()|y.keys()) if x.get(k)!=y.get(k)}}
    if len(aa)!=len(bb):
        return {"record_count":[len(aa),len(bb)]}
    return {k:[a.get(k),b.get(k)] for k in sorted(a.keys()|b.keys()) if k not in ("records","metrics") and a.get(k)!=b.get(k)}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    for r in (HERE/"STORE-FREEZE.sha256").read_text().splitlines():
        hh,fn=r.split("  ",1)
        assert sha256((HERE/fn).read_bytes()).hexdigest()==hh,fn
    rows=[]
    total_runs=0
    for fault,(cap,ratio,route) in product(FAULTS,product(SIZES,LOADS,ROUTES)):
        lo,hi,seed_cap,lim=min_range(fault,cap,ratio,route)
        attempts=0
        closest=None
        result="no-distinction"
        for n in range(lo,hi+1):
            d=data(fault.family,n)
            settings=(cap,ratio,route)
            lifetime=d["lifetime"]
            attempts+=1
            baseline=Machine(settings,lifetime=lifetime).execute(d)
            oracle=Machine(settings,lifetime=lifetime,index=FullContentOracle).execute(d)
            assert semantic(baseline)==semantic(oracle),(fault,settings,n)
            try:
                broken=Mutant(settings,lifetime=lifetime,fault=fault.id).execute(d)
                change=diff(baseline,broken)
            except BadStore as e:
                change={"model_abort":str(e)}
            except Capped as e:
                change={}
                result="CAPPED"
                closest={"cap":str(e),"at_n":n}
                break
            if change:
                result="modeled-difference"
                closest={"n":n,"change":change,"paid_steps":baseline["paid_steps"],"paid":baseline["paid"],
                         "peak_live":baseline["peak_live"],"peak_holders_one":baseline["peak_holders_one"],
                         "record_count":len(baseline["records"]),"max_open_definition_frames":1,
                         "initial_seed_capacity":baseline["metrics"]["initial_seed_capacity"],
                         "post_seed_growths":baseline["metrics"]["post_seed_growths"],
                         "probed_cells":baseline["metrics"]["probe_cells"]}
                break
        total_runs+=attempts*3
        rows.append({"fault":fault.id,"family":fault.family,"operation":fault.op,"title":fault.title,
                     "witness_standing":fault.strength,"initial_cells":cap,"threshold":ratio,
                     "route":route,"admission_capacity":seed_cap,"admission_limit":lim,
                     "search_from":lo,"search_to":hi,"attempts":attempts,
                     "status":result,"minimum":closest})
    count=lambda status:sum(x["status"]==status for x in rows)
    totals={"policy_fault_cells":len(rows),"max_family_n":N_MAX,"three_models_runs":total_runs,
            "differences":count("modeled-difference"),"no_difference":count("no-distinction"),
            "capped":count("CAPPED"),"faults_with_any_witness":len({r["fault"] for r in rows if r["minimum"] and "n" in r["minimum"]}),
            "requirements":"relative to selected family/routing/policy, 1 GiB bounded author evidence"}
    def wire(d):
        return (json.dumps(d,separators=(",",":"),sort_keys=True)+"\n").encode()
    def add(file,b):
        f = HERE/file
        if args.check:
            assert f.read_bytes()==b,file
        else:
            f.write_bytes(b)
        return {"file":file,"bytes":len(b),"sha256":sha256(b).hexdigest()}
    index=[]
    for route in ROUTES:
        data_rows=[r for r in rows if r["route"]==route]
        shard=add("TOY-ROUTE-"+route+".json", wire({"route":route,"rows":data_rows}))
        assert shard["bytes"]<400000
        index.append(shard|{"rows":len(data_rows)})
    matrix=["# Per-fault minimum n; routing cases in order crowd/rear/spread/split",
            "# A dash denotes no difference in the stated bound/invariance proof, not global impossibility."]
    matrix.append("\t".join(("fault","operation","family","route/premise",*(f"{c}@{h}" for c,h in product(SIZES,LOADS)))))
    lookup={(r["fault"],r["initial_cells"],r["threshold"],r["route"]):r for r in rows}
    for fault in FAULTS:
        fields=[fault.id,fault.op,fault.family,fault.strength]
        for c,h in product(SIZES,LOADS):
            cell=[lookup[fault.id,c,h,r] for r in ROUTES]
            fields.append("/".join(str(x["minimum"]["n"]) if x["status"]=="modeled-difference" else "CAPPED" if x["status"]=="CAPPED" else "-" for x in cell))
        matrix.append("\t".join(fields))
    mat=add("MINIMUM-SIZES.tsv",("\n".join(matrix)+"\n").encode())
    summary=add("TOY-TABLE-RESULTS.json",wire({"totals":totals,"shards":index,"matrix":mat}))
    print(json.dumps(totals,sort_keys=True))
    print("TOY-TABLE-RESULTS.json",summary["sha256"])

if __name__=="__main__":
    main()
