"""Exact small PROPOSED offers for the independently worked logical records.
Not a Loom document parser or a production image.
"""
from pathlib import Path
import copy
import json

def definition(sites, p="p", root="n0"):
    return {"parameters":[p],"root":root,"sites":sites}

def offer(start, sites, W, C, *, profile="a3a-pair", p="p", selection=None,
          pool=None, offered_ref="v", definitions=None, declare_a=False, root="n0"):
    return {
        "batch":"I194", "start":start,
        "context":{
            "admission":"A0", "admission_map":"M0", "build":"B0",
            "descriptors":{"canonical":"K0","hash":"H0","profile":profile},
            "export":"b","program":"P0","schedule":"no-external-interruption","scope":"serial-root"},
        "pool":{"v":1} if pool is None else pool,
        "admissions":{"h":offered_ref}, "offered":["h"],
        "grant":{"W":W,"C":C},"declarations":[["a",1]] if declare_a else [],
        "program":{"entry":"d","definitions":{"d":definition(sites,p,root),**(definitions or {})}},
        "selection":selection or ["d","n0",1],"builtin_pool":[],
    }

def all_offers():
    out=[]
    def add(x):
        out.append(x)
        return x
    t=add(offer("H1-paid-tuple",{"n0":["tuple",["n1"]],"n1":["local","d.p"]},5,2))
    assert t["program"]["definitions"]["d"]["root"]=="n0"
    add(offer("H1-repeat-tuple",{
        "n0":["let","t1","t2"],"t1":["tuple",["c1"]],"c1":["local","d.p"],
        "t2":["tuple",["c2"]],"c2":["local","d.p"]
        },9,4,selection=["d","t2",1]))
    cmp={"n0":["prim","compare",["n1","n1"]],"n1":["local","d.p"]}
    for name,w,c in (("H2-work-refused",26,2),("H2-both-short",26,1),("H2-paid",27,2)):
        add(offer(name,cmp,w,c))
    call={"n0":["call","f",["n1"]],"n1":["local","d.p"]}
    ruled={"f":{"parameters":["p"],"rules":[
        {"patterns":[["con","a",0,[]]],"body":"f0"}],"sites":{"f0":["literal","v"]}}}
    add(offer("H3-unmatched",call,3,0,profile="a3b-pair",declare_a=True,definitions=ruled))
    add(offer("H3-call-unfunded",call,2,0,profile="a3b-pair",declare_a=True,definitions=ruled))
    # H4 uses the unchanged, bound Stop11 document rather than an additional copy.
    nested={"n0":["case_of","n1","a",[[0,"b0"]],None],"b0":["local","d.n0.b0"],
            "n1":["case_of","n2","a",[[0,"b1"]],None],"b1":["local","d.n1.b0"],
            "n2":["case_of","n3","a",[[0,"b2"]],None],"b2":["local","d.n2.b0"],
            "n3":["local","d.p"]}
    add(offer("H5-three-open",nested,1,0,profile="a3b-pair",declare_a=True,
              selection=["d","n3",1]))
    add(offer("H5-closed-decoy",{
        **nested,"l":["let","c","n0"],"c":["case_of","c1","a",[[0,"c2"]],None],
        "c1":["local","d.p"],"c2":["local","d.c.b0"]
        },2,0,profile="a3b-pair",declare_a=True,selection=["d","n3",1],root="l"))
    f={"f":definition({"t":["tuple",["s"]],"s":["case_of","u","a",[[0,"b"]],None],
         "u":["local","f.p"],"b":["call","f",["r"]],"r":["local","f.s.b0"]},root="t")}
    for n,select in (("H6-reach-counter",["d","entry",1]),("H6-sample-inner",["f","t",1])):
        add(offer(n,call,13,4,profile="a3b-pair",declare_a=True,
            pool={"e":["tuple",[]],"a0":["case","a",1,0,"e"]},
            offered_ref="a0",definitions=f,selection=select))
    # Mutation control changes only grant/logical after phase on a call (never matches).
    x=copy.deepcopy(out[5])
    x["start"]="H3-scheduled-hold"
    x["context"]["schedule"]={"selection":["d","n0",1],"after":"hold","cause":"timer"}
    add(x)
    return out

if __name__=="__main__":
    dest=Path(__file__).resolve().with_name("proposed")
    dest.mkdir(exist_ok=True)
    offers=all_offers()
    assert len({x["start"] for x in offers})==len(offers)==12
    for doc in offers:
        payload=json.dumps(doc,ensure_ascii=False,separators=(",",":"))+"\n"
        p=dest/(doc["start"]+".json")
        p.write_bytes(payload.encode("utf-8"))
    print(f"{len(offers)} proposed hand controls written; no native execution")
