"""Authored source-based offer examples; no evaluator, adapter, or native run."""
import json
from pathlib import Path

def offer(id, sites, root, profile="a3a-pair", grant=(40,4), selection=None, hook=None):
    return {"batch":"0194-proposed","start":id,"context":{
        "admission":"A0","admission_map":"A0","build":"paper",
        "descriptors":{"canonical":"K0","hash":"H0","profile":profile},
        "export":"b","program":"D19","scope":"serial-root","schedule":hook or "no-external-interruption"},
        "pool":{"z":0,"x":2},"admissions":{"h":"z"},"offered":["h"],
        "grant":{"W":grant[0],"C":grant[1]},"declarations":[["a",2]],
        "program":{"entry":"d","definitions":{"d":{"parameters":["p"],"sites":sites,"root":root}}},
        "selection":selection or ["d",root,1],"builtin_pool":[]}
def d(id, at, after):
    return {"selection":["d",at,id],"after":after,"cause":"frontier"}
def main():
    r={"r":["prim","compare",["x","x"]],"x":["literal","x"]}
    a={
        "r":["let","closed","a0"],
        "closed":["case_of","cl","a",[], "bad0"],
        "cl":["local","d.p"], "bad0":["literal","x"],
        "a0":["case_of","a1","a",[], "bad1"],
        "a1":["case_of","a2","a",[], "bad2"],
        "a2":["case_of","leaf","a",[], "bad3"],
        "leaf":["local","d.p"],"bad1":["literal","x"],"bad2":["literal","x"],"bad3":["literal","x"],
    }
    h={"r":["tuple",["x","y"]],"x":["literal","x"],"y":["literal","x"]}
    rows=[
       offer("V01-second-word-refuses",r,"r",grant=(2,4),selection=["d","x",2]),
       offer("V02-second-word-hook",r,"r",selection=["d","entry",1],hook=d(2,"x","before-quote")),
       offer("V03-unreached-third-hook",r,"r",selection=["d","x",2],hook=d(3,"x","before-quote")),
       offer("V04-three-open-one-closed",a,"r","a3b-pair",selection=["d","entry",1],hook=d(1,"leaf","before-quote")),
       offer("V05-repeated-field-ordered",h,"r",grant=(10,3)),
    ]
    out=Path(__file__).resolve().parent/"proposed-frontiers"
    out.mkdir(exist_ok=True)
    for o in rows:
       (out/(o["start"]+".json")).write_bytes((json.dumps(o,ensure_ascii=False,separators=(",",":"))+"\n").encode())
    print(f"{len(rows)} source-based candidate offers; native and complete private wire NOT RUN")
if __name__=="__main__":
    main()
