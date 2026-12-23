"""Check candidate shape against explicit E3-a and PI tree/scope conditions; not native admission."""
from library import *
import itertools
from panel import set_,modify,walk,decode
doc=document()
assert doc==json.loads((OUT/"START-64.json").read_text())
assert doc["program"]["entry"]=="main"
decl=dict(doc["declarations"]);decl.update(option=2,order=3,truth=2)
defs=doc["program"]["definitions"]
assert set(doc["context"]["descriptors"])=={"canonical","hash","profile"}
assert len(defs["main"]["parameters"])==1
total=0;maxdepth=0
for d,defn in defs.items():
    sites=defn["sites"];seen=set();p=defn["parameters"]
    assert p and len(set(p))==len(p) and "entry" not in p
    def check(s,env,depth):
        global total,maxdepth
        assert s not in seen and s in sites and s!="entry";seen.add(s);total+=1;maxdepth=max(maxdepth,depth)
        x=sites[s];op=x[0]
        sub=lambda a:check(a,env,depth+1)
        if op=="local":assert x[1] in env
        elif op=="literal":assert x[1] in doc["pool"]
        elif op=="let":sub(x[1]);check(x[2],env|{d+"."+s},depth+1)
        elif op=="call":
            assert x[1] in defs and len(x[2])==len(defs[x[1]]["parameters"])
            for a in x[2]:sub(a)
        elif op=="tuple":
            for a in x[1]:sub(a)
        elif op=="case":
            assert x[1] in decl and 0<=x[2]<decl[x[1]];sub(x[3])
        elif op=="case_of":
            sub(x[1]);assert x[2] in decl
            js=[j for j,_ in x[3]];assert len(js)==len(set(js)) and all(0<=j<decl[x[2]] for j in js)
            for i,(j,a) in enumerate(x[3]):check(a,env|{f"{d}.{s}.b{i}"},depth+1)
            if x[4] is not None:sub(x[4])
            else:assert set(js)==set(range(decl[x[2]]))
        elif op=="prim":
            assert x[1] in ("add","sub","compare") and len(x[2])==2
            for a in x[2]:sub(a)
        elif op=="get":sub(x[1]);sub(x[2])
        else:raise ValueError(op)
    check(defn["root"],{d+"."+i for i in p},1)
    assert seen==set(sites)
e=Eval(doc)
z=e.invoke("main",[levels(6)])
oracle={k:k for k in range(64)}
for k in range(0,64,8):oracle[k]=100
for k in (3,13):del oracle[k]
assert len(oracle)==62 and z==sum(oracle.values())==2576
print("shape pass",len(defs),"definitions",total,"occurrences",maxdepth,"maximum syntactic depth","pool",len(e.pool),"unique contents")
print("start64",z,e.w,e.c,"independent dict",len(oracle),sum(oracle.values()))
np=0
for mask in range(16):
    keys=[k for k in range(4) if mask>>k&1];r=None
    for order in itertools.permutations(keys):
        t=EMPTY
        for k in order:t=modify(t,2,k,3*k,"insert")[0]
        if r is None:r=t
        assert t==r
        for k in keys:
            u=modify(t,2,k,0,"remove")[0];u=modify(u,2,k,3*k,"insert")[0];assert t==u
        assert decode(walk(t,2)[0])==[(k,3*k) for k in keys]
        np+=1
print("canonical width2 all subsets/all insertion orders/remove+reinsert pass",np)
