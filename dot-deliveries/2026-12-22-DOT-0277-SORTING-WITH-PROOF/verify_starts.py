"""Independent static desk check of written JSON; actual reader and installed descriptor NOT RUN."""
import json
from pathlib import Path
from collections import Counter
P=Path(__file__).resolve().parent
def unique(pairs):
    d={}
    for k,v in pairs:assert k not in d;d[k]=v
    return d
def shape(fname,expect):
    raw=(P/fname).read_bytes();assert raw.endswith(b"\n") and b"\n" not in raw[:-1] and len(raw)<=8000000
    d=json.loads(raw,object_pairs_hook=unique);assert set(d)=={"batch","start","context","pool","admissions","offered","grant","declarations","program","selection","builtin_pool"}
    assert d["grant"]=={"W":expect["W"],"C":expect["C"]}
    assert d["selection"]==["main","entry",1] and d["declarations"]==[["L",2]]
    assert d["context"]["descriptors"]["profile"]=="a3b-pair"
    counts={"option":2,"order":3,"truth":2,"L":2}
    pool=d["pool"];cache={};active=set()
    def cv(label):
        assert label in pool and label not in active
        if label in cache:return cache[label]
        active.add(label);v=pool[label]
        if type(v)==int:assert v>=0;out=("nat",v)
        elif v[0]=="tuple":assert len(v)==2;out=("tuple",tuple(cv(x) for x in v[1]))
        else:
            assert len(v)==5 and v[0]=="case" and v[2]==counts[v[1]] and 0<=v[3]<v[2]
            out=("case",v[1],v[3],cv(v[4]))
        active.remove(label);cache[label]=out;return out
    for l in pool:cv(l)
    assert len(set(cache.values()))==len(pool)
    for l in d["builtin_pool"]:cv(l)
    inp=cv(d["admissions"][d["offered"][0]])
    def item(v):
        if v[0]=="nat":return v[1]
        return [item(x) for x in v[1]]
    xs=[]
    while inp[2]==1:
        p,t=inp[3][1];xs.append(item(p));inp=t
    assert inp==("case","L",0,("tuple",())) and xs==expect["input"]
    defs=d["program"]["definitions"];assert d["program"]["entry"]=="main" and len(defs["main"]["parameters"])==1
    total=paid=0
    for f,defn in defs.items():
        seen=set();sites=defn["sites"];params=defn["parameters"]
        assert len(params)==len(set(params)) and not set(params)&set(sites) and all("." not in k and k!="entry" and k for k in [*params,*sites])
        def peel(id):
            while sites[id][0]=="let":id=sites[id][2]
            return sites[id][0]
        def visit(i,scope):
            nonlocal total,paid
            assert i in sites and i not in seen
            seen.add(i);total+=1
            op,*p=sites[i]
            if op not in ("case_of","let"):paid+=1
            if op=="local":assert p[0] in scope
            elif op=="literal":cv(p[0])
            elif op=="let":visit(p[0],scope);visit(p[1],scope|{f+"."+i})
            elif op=="get":
                for c in p:assert peel(c)!="case_of";visit(c,scope)
            elif op=="prim":
                assert p[0]=="compare" and len(p[1])==2
                for c in p[1]:assert peel(c)!="case_of";visit(c,scope)
            elif op=="tuple":
                for c in p[0]:visit(c,scope)
            elif op=="case":assert 0<=p[1]<counts[p[0]];visit(p[2],scope)
            elif op=="call":
                assert p[0] in defs and len(p[1])==len(defs[p[0]]["parameters"])>0
                for c in p[1]:visit(c,scope)
            elif op=="case_of":
                s,ch,arms,else_=p;assert counts[ch]==len(arms) and {j for j,b in arms}==set(range(counts[ch])) and else_ is None
                visit(s,scope)
                for t,(_,b) in enumerate(arms):visit(b,scope|{f+"."+i+".b"+str(t)})
            else:raise AssertionError(op)
        visit(defn["root"],{f+"."+p for p in params});assert seen==set(sites)
    return total,paid,len(pool),len(raw)
expected=json.loads((P/"START-EXPECTED.json").read_bytes())
for r in expected:print(r["start"],*shape(r["start"]+".json",r))
print("all 8 candidate catalogues, site trees, scopes, arities, complete cases and B14 operands checked; installed reader NOT RUN")
