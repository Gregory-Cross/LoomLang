"""Named offer syntax census (does not evaluate reachability or full admission)."""
from pathlib import Path
import collections
import json
import sys
from pair_table import catalogue

def form(n,ds):
    k=n[0]
    if k=="call":return "call-ruled" if "rules" in ds[n[1]] else "call-plain"
    if k=="prim":return n[1]
    if k=="case_of":return "analysis"
    return k

def edges(offer):
    ds=offer["program"]["definitions"]
    for d,f in ds.items():
        ns=f["sites"]
        for n,x in ns.items():
            typ=form(x,ds); child=[]
            if typ=="let":child=[("init",x[1]),("body",x[2])]
            elif typ in ("add","sub","compare"):child=list(zip(("left","right"),x[2]))
            elif typ=="get":child=[("tuple",x[1]),("index",x[2])]
            elif typ=="length":child=[("subject",x[1])]
            elif typ=="tuple":child=[("field-first" if i==0 else "field-later",s) for i,s in enumerate(x[1])]
            elif typ=="case":child=[("payload",x[3])]
            elif typ=="analysis":child=[("subject",x[1])]+[("arm",k[1]) for k in x[3]]+([("else",x[4])] if x[4] is not None else [])
            elif typ.startswith("call-"):
                child=[("arg-first" if i==0 else "arg-later",s) for i,s in enumerate(x[2])]
                dd=ds[x[1]]
                if "root" in dd:
                    yield (typ,"body",form(dd["sites"][dd["root"]],ds))
                else:
                    for rr in dd["rules"]:
                        yield ("rule","body",form(dd["sites"][rr["body"]],ds))
            for k,c in child:
                yield (typ,k,form(ns[c],ds))

def main():
    root=Path(sys.argv[1])/"compiler"/"m2"/"editions"/"E3"
    files=sorted((root/"gaps").glob("*.json"))+sorted((root/"mixed").glob("*.json"))
    assert len(files)==62
    bounds={(p,o,s,i):v for p,o,s,i,v,_ in catalogue()}
    all_edges=collections.Counter()
    rows=[]
    for f in files:
        assert f.stat().st_size<100_000
        x=json.loads(f.read_bytes())
        prof=x["context"]["descriptors"]["profile"]
        all_pairs=sorted(set((prof,*a) for a in edges(x)))
        all_edges.update(all_pairs)
        rows.append({"start": x["start"],"family":f.parent.name,"profile":prof,
                     "pairs":[list(y[1:]) for y in all_pairs],
                     "direct_forbidden_or_missing": [list(y[1:]) for y in all_pairs if not bounds[y].startswith("allowed")]})
    aggregate={}
    for p in ("a3a-pair","a3b-pair"):
        keys=[x for x in all_edges if x[0]==p and bounds[x].startswith("allowed")]
        aggregate[p]={"offers":sum(r["profile"]==p for r in rows),"distinct_allowed_written_classes":len(keys),
                      "distinct_forbidden_written_classes":sum(x[0]==p and not bounds[x].startswith("allowed") for x in all_edges)}
    print(json.dumps({"classification":"schema-only; reached pairs measured separately","summary":aggregate,"rows":rows},
                     sort_keys=True,indent=2))
if __name__=="__main__":
    main()
