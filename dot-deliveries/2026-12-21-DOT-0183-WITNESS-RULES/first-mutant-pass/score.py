"""Fresh two-observer comparison of frozen, bounded single-change rival models."""
import argparse
from collections import Counter
from copy import deepcopy
import csv
from hashlib import sha256
import json
from pathlib import Path
import time

import model
from mutations import M

OBS=("ordinary","linked-exact")
LEVEL=("ordinary-or-pre-entry","linked-exact-only","private-only","never-separated")
MAX_PURCHASES=450_000
GRID_W=tuple(range(11))
GRID_C=(0,1,2,3)
MODELED={"entered","pre-entry","document-error","multiple-grounds"}

def verify_freeze(p):
    for line in p.read_text().splitlines():
        digest, name=line.split(maxsplit=1)
        assert sha256(Path(name).read_bytes()).hexdigest()==digest,name

def obs(run,s,observer):
    try:
        return run(s,observer)
    except (AssertionError,KeyError,ValueError,IndexError,TypeError,RecursionError,AttributeError) as exc:
        return {"disposition":"NOT RUN","reason":"mutant model exception "+type(exc).__name__}

def purchased(o,observer):
    if o["disposition"]=="entered":
        p=dict(o["projection"])
        if observer=="ordinary":
            p.pop("selected_debit",None);p.pop("available",None)
        return [o["disposition"],p]
    return [o["disposition"],{k:v for k,v in o.items() if k!="disposition"}]

def first_difference(a,b,path=""):
    if type(a)!=type(b):
        return {"path":path,"reference":a,"rival":b}
    if isinstance(a,dict):
        for k in sorted(set(a)|set(b)):
            if k not in a or k not in b:
                return {"path":path+"/"+k,"reference":a.get(k,"[absent]"),"rival":b.get(k,"[absent]")}
            d=first_difference(a[k],b[k],path+"/"+k)
            if d:
                return d
        return None
    if isinstance(a,list):
        for i,(x,y) in enumerate(zip(a,b)):
            d=first_difference(x,y,path+"/"+str(i))
            if d:
                return d
        if len(a)!=len(b):
            i=min(len(a),len(b))
            return {"path":path+"/"+str(i),"reference":a[i] if i<len(a) else "[absent]","rival":b[i] if i<len(b) else "[absent]"}
        return None
    if a!=b:
        return {"path":path,"reference":a,"rival":b}
    return None

def compare(a,b):
    ok=[x["disposition"] in MODELED and y["disposition"] in MODELED for x,y in zip(a,b)]
    for i,level in enumerate(LEVEL[:2]):
        if ok[i]:
            d=first_difference(purchased(a[i],OBS[i]),purchased(b[i],OBS[i]),"/public")
            if d:
                return level,OBS[i],d
    for i in range(2):
        if not ok[i]:
            continue
        d=first_difference({k:a[i].get(k) for k in ("private","manifest","possible_effects","recovered_pending")},
                           {k:b[i].get(k) for k in ("private","manifest","possible_effects","recovered_pending")},"/private")
        if d:
            return LEVEL[2],OBS[i],d
    return None

def code_mutation(base,m):
    assert base.count(m.before)==1,m.key
    variant=base.replace(m.before,m.after,1)
    ns={"__name__":"__bounded_alternative__"}
    exec(compile(variant,"<"+m.key+">","exec"),ns)
    return ns["observe"]

def pattern_nodes(p):
    return 1+(sum(pattern_nodes(q) for q in p[3]) if p[0]=="con" else 0)
def order(s):
    ds=s["program"]["definitions"]
    sites=sum(len(d["sites"]) for d in ds.values())
    pat=sum(pattern_nodes(p) for d in ds.values() for r in d.get("rules",[]) for p in r["patterns"])
    g=s["grant"]; W=g.get("W",-1);C=g.get("C",-1)
    return (sites,pat,len(ds),len(s["pool"]),max(W,0)+max(C,0),C,W,s["start"])
def reference_ns(v):
    return str(v["disposition"])
def wire(a):
    return json.dumps(a,ensure_ascii=False,sort_keys=True,separators=(",",":"))
def candidate_docs():
    index=json.loads(Path("PROPOSED-INDEX.json").read_text())
    selected={}
    exact={}
    for i in index:
        k=i["id"]
        s=json.loads(Path("proposed",k+".json").read_text())
        exact[k]=s
        variants=[s]
        if i["category"]=="stable" and set(s["grant"])=={"W","C"}:
            variants += [{**s,"grant":{"W":W,"C":C}} for W in GRID_W for C in GRID_C]
        for x in variants:
            selected[wire(x)] = x
    return exact, sorted(selected.values(),key=order)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("starts",type=Path)
    ap.add_argument("output",type=Path)
    args=ap.parse_args()
    verify_freeze(Path("FREEZE-V1.sha256"))
    verify_freeze(Path("MUTATION-FREEZE.sha256"))
    basefile=Path("model.py")
    base=basefile.read_text()
    fixed=json.loads(args.starts.read_text())
    assert len(fixed)==43
    exact,grid=candidate_docs()
    purchases=2*(len(grid)+len(fixed))*(len(M)+1)
    if purchases>MAX_PURCHASES:
        print(json.dumps({"disposition":"CAPPED","purchases_requested":purchases,"limit":MAX_PURCHASES}))
        return
    out=args.output;out.mkdir(parents=True,exist_ok=True)
    def run(b,s):
        return [obs(b,deepcopy(s),o) for o in OBS]
    before=time.monotonic_ns()
    baseline=[run(model.observe,s) for s in fixed]
    assert all(all(o["disposition"] in MODELED for o in v) for v in baseline)
    base_proposed=[run(model.observe,s) for s in grid]
    pool_predictions={}
    for s,a in zip(grid,base_proposed):
        if s==exact[s["start"]]:
            pool_predictions[s["start"]]=dict(zip(OBS,a))
    seen=[]
    counts=Counter()
    fixed_observed=Counter()
    fcover={k:set() for k in exact}
    public_cover={k:set() for k in exact}
    not_run_changes=[]
    for m in M:
        run_mutant=code_mutation(base,m)
        ffirst={}
        gfirst={}
        hits=Counter()
        frozen_hits=Counter()
        for s,a in zip(fixed,baseline):
            b=run(run_mutant,s)
            for i,off in enumerate(b):
                if off["disposition"] not in MODELED and a[i]["disposition"] in MODELED:
                    not_run_changes.append([m.key,"fixed",s["start"],OBS[i],off])
            d=compare(a,b)
            if d:
                level,observer,change=d
                frozen_hits[level]+=1
                ffirst.setdefault(level,{"id":s["start"],"observer":observer,"difference":change})
        strongest=next((l for l in LEVEL[:3] if l in ffirst),LEVEL[3])
        counts[strongest]+=1
        if ffirst:
            fixed_observed[m.key]=sum(frozen_hits.values())
        misses=0
        first_any=None
        for s,a in zip(grid,base_proposed):
            b=run(run_mutant,s)
            for i,off in enumerate(b):
                if off["disposition"] not in MODELED and a[i]["disposition"] in MODELED:
                    misses+=1
            d=compare(a,b)
            if d:
                level,observer,change=d
                hits[level]+=1
                what={"id":s["start"],"grant":s["grant"],"observer":observer,"difference":change,"order":list(order(s))}
                if first_any is None:
                    first_any=what
                gfirst.setdefault(level,what)
                if s==exact[s["start"]] and strongest not in LEVEL[:2]:
                    fcover[s["start"]].add(m.key)
                    if level in LEVEL[:2]:
                        public_cover[s["start"]].add(m.key)
        seen.append({"id":m.key,"group":m.hook,"source":m.rule,"description":m.text,
                     "first_fixed":ffirst,"fixed_notices":dict(frozen_hits),"fixed_strongest":strongest,
                     "first_proposed":gfirst,"least_proposed_any_observer":first_any,"proposed_notices":dict(hits),
                     "proposed_model_exclusions":misses})
        print(m.key,strongest,dict(hits),flush=True)
    packets={"NOTICE.json":seen,"PROPOSED-PREDICTIONS.json":pool_predictions,"MODEL-EXCLUSIONS.json":not_run_changes}
    def greedy(cov):
        picked=[]
        universe=set().union(*cov.values())
        found=set()
        while found!=universe:
            cand=min(cov,key=lambda k:(-len(cov[k]-found),order(exact[k])))
            got=sorted(cov[cand]-found)
            found.update(got)
            picked.append({"id":cand,"first_cover":got,"all_coverage":sorted(cov[cand])})
        return picked
    packets["RANKED-PROPOSALS.json"]={"public":greedy(public_cover),"typed_or_public":greedy(fcover)}
    pockets={"fixed_starts":len(fixed),"fixed_observations":len(fixed)*2,
             "candidate_documents":len(exact),"distinct_grant_candidates":len(grid),
             "mutants":len(M),"purchases":purchases,"budget":MAX_PURCHASES,"elapsed_milliseconds":(time.monotonic_ns()-before)//1_000_000,
             "fixed_strongest":dict(counts),
             "fixed_obligation_class":dict(Counter(reference_ns(x) for a in baseline for x in a)),
             "grid_baseline_classes":dict(Counter(reference_ns(x) for a in base_proposed for x in a)),
             "fixed_mutant_model_exclusions":len(not_run_changes),
             "proposals_public_reachable_faults":sorted(set().union(*public_cover.values())),
             "proposals_typed_reachable_faults":sorted(set().union(*fcover.values()))}
    packets["COUNTS.json"]=pockets
    for name,val in packets.items():
        (out/name).write_text(json.dumps(val,sort_keys=True,indent=2,ensure_ascii=False)+"\n")
    with (out/"NOTICE.tsv").open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f,delimiter="\t",lineterminator="\n")
        w.writerow(["id","group","fixed_strongest","first_ordinary","first_linked","first_private",
                    "least_candidate_ordinary","least_candidate_linked","least_candidate_private","source"])
        for row in seen:
            A=row["first_fixed"];B=row["first_proposed"]
            w.writerow([row["id"],row["group"],row["fixed_strongest"]]+[A.get(l,{}).get("id","") for l in LEVEL[:3]]+
                       [wire([B[l]["id"],B[l]["grant"],B[l]["observer"]]) if l in B else "" for l in LEVEL[:3]]+[row["source"]])
    minout=out/"minima";minout.mkdir(exist_ok=True)
    for row in seen:
        if row["fixed_strongest"] in LEVEL[:2]:
            continue
        hits=row["first_proposed"]
        # Prefer the smallest document among public channels. For a private-only
        # gap retain the smallest private candidate if there is no public one.
        choices=[hits[l] for l in LEVEL[:2] if l in hits] or [hits[l] for l in LEVEL[2:3] if l in hits]
        if not choices:
            continue
        h=min(choices,key=lambda z:z["order"])
        s={**exact[h["id"]],"grant":h["grant"]}
        doc={"ordered_start":s,"prediction":dict(zip(OBS,run(model.observe,s))),"notice":h,
             "scope":"smallest in frozen bounded templates and defined grants, not all syntax"}
        (minout/(row["id"]+".json")).write_text(json.dumps(doc,sort_keys=True,indent=2,ensure_ascii=False)+"\n")
    print(wire(pockets),flush=True)
    verify_freeze(Path("MUTATION-FREEZE.sha256"))
    verify_freeze(Path("FREEZE-V1.sha256"))

if __name__=="__main__":
    main()
