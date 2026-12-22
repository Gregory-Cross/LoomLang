"""Independent, bounded checker for *only* the fourteen authored small offers.

Logical values and allowance pairs only. It writes no claimed E3 witness bytes.
"""
import json
from pathlib import Path

class Cycle(Exception):
    pass

def prediction(d):
    pool=d["pool"]
    if len({k for k,v in d["declarations"]}) != len(d["declarations"]):
        return {"end":"pre-entry","cause":"duplicate-choice-declaration"}
    def resolve(label, stack=()):
        if label in stack:
            raise Cycle()
        assert len(stack)<32
        x=pool[label]
        t=stack+(label,)
        if type(x) is int:
            return ("N",x)
        if x[0]=="tuple":
            return ("T",tuple(resolve(f,t) for f in x[1]))
        assert x[0]=="case"
        return ("C",x[1],x[2],x[3],resolve(x[4],t))
    try:
        for key in pool:
            resolve(key)
    except Cycle:
        return {"end":"tool-error","cause":"catalogue cycle"}
    W=d["grant"]["W"]; C=d["grant"]["C"]; paid=0; sample=None
    sched=d["context"]["schedule"]
    sel=tuple(d["selection"])
    def pay(name,w,c):
        nonlocal paid,W,C,sample
        assert W>=w and C>=c
        W-=w; C-=c; paid+=1
        if ("d",name,1)==sel:
            sample=[[w,c],[W,C]]
    pay("entry",1,0)
    sites=d["program"]["definitions"]["d"]["sites"]
    def weight(x):
        return max(1,x[1].bit_length()) if x[0]=="N" else 1
    def ev(name,depth=0):
        assert depth < 8
        x=sites[name]
        if x[0]=="literal":
            y=resolve(x[1]); w,c=1,0
        elif x[0]=="local":
            y=resolve(d["admissions"][d["offered"][0]]); w,c=1,0
        else:
            assert x[0]=="tuple"
            ys=tuple(ev(f,depth+1) for f in x[1])
            y=("T",ys)
            j=len(ys); w,c=sum(map(weight,ys))+j+1,j+1
        if isinstance(sched,dict) and sched["selection"]==["d",name,1]:
            phase=sched["after"]
            if phase=="commit":
                pay(name,w,c)
            raise InterruptedError(phase)
        pay(name,w,c)
        return y
    try:
        val=ev(d["program"]["definitions"]["d"]["root"])
        return {"end":"return","logical_value":val,"commits":paid,"linked":sample or [[0,0],[W,C]]}
    except InterruptedError as e:
        return {"end":"interrupted","phase":str(e),"commits":paid,"linked":sample or [[0,0],[W,C]]}

def main():
    out={}
    for p in sorted(Path(__file__).with_name("proposed-offers").glob("*.json")):
        assert p.stat().st_size<4000
        d=json.loads(p.read_bytes())
        row=prediction(d)
        out[d["start"]]=row
    expected=[
        ("S01-nat-65", [[1,0],[0,0]]), ("S02-nat-33",[[1,0],[0,0]]),
        ("S03-empty-formation",[[1,1],[0,0]]), ("S04-finite-repeat",[[5,3],[0,1]]),
        ("S05-offered-unused",[[1,0],[0,0]]), ("S06-offered-returned",[[1,0],[0,0]]),
        ("S07-before-quote",[[0,0],[1,1]]), ("S08-hold",[[0,0],[1,1]]),
        ("S09-commit",[[1,1],[0,0]]), ("S10-missed-visit",[[0,0],[0,0]]),
        ("S13-ordered-shape",[[8,3],[0,0]]), ("S14-distinct-written-names",[[5,3],[0,1]]),
    ]
    assert len(out)==14
    assert all(out[k]["linked"]==v for k,v in expected)
    assert out["S11-duplicate-choice"]["end"]=="pre-entry"
    assert out["S12-cycle-refusal"]["end"]=="tool-error"
    assert out["S09-commit"]["commits"]==2
    assert out["S08-hold"]["commits"]==out["S07-before-quote"]["commits"]==1
    assert out["S05-offered-unused"]["logical_value"]==("N",0)
    assert out["S06-offered-returned"]["logical_value"]==("T",(("N",0),("N",0)))
    print(json.dumps(out,ensure_ascii=False,indent=2,sort_keys=True))
if __name__=="__main__":
    main()
