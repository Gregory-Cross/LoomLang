"""Group documents that are the same program up to names of sites, parameters, labels. usage: shapes.py SET"""
import json, sys, collections, hashlib
sys.path.insert(0, sys.argv[1]); sys.dont_write_bytecode = True
import run
def canon(d):
    pool=d["pool"]
    def val(l):
        e=pool[l]
        if isinstance(e,list) and e[0]=="tuple": return ["tuple",[val(x) for x in e[1]]]
        if isinstance(e,list) and e[0]=="case": return e[:4]+[val(e[4])]
        return e
    defs=d["program"]["definitions"]; sel=d["selection"]; order=[]
    def body(D,s,env):
        e=defs[D]["sites"][s]; k=e[0]; me=[D,s]==sel[:2]
        if k=="local": r=["local",env.get(e[1],e[1])]
        elif k=="literal": r=["literal",val(e[1])]
        elif k=="let": r=["let",body(D,e[1],env),body(D,e[2],{**env,D+"."+s:"let%d"%len(env)})]
        elif k=="call":
            if e[1] not in order: order.append(e[1])
            r=["call",order.index(e[1]),[body(D,x,env) for x in e[2]]]
        elif k=="tuple": r=["tuple",[body(D,x,env) for x in e[1]]]
        elif k=="case": r=e[:3]+[body(D,e[3],env)]
        elif k=="prim": r=["prim",e[1],[body(D,x,env) for x in e[2]]]
        elif k in("get","length"): r=[k]+[body(D,x,env) for x in e[1:]]
        elif k=="case_of": r=["case_of",body(D,e[1],env),e[2],[[j,body(D,b,{**env,D+"."+s+".b%d"%i:"arm%d"%len(env)})] for i,(j,b) in enumerate(e[3])],e[4] and body(D,e[4],env)]
        return [r,"SELECTED"] if me else r
    order.append(d["program"]["entry"]); out=[]
    for D in order: out.append([len(defs[D]["parameters"]),body(D,defs[D]["root"],{D+"."+p:"p%d"%i for i,p in enumerate(defs[D]["parameters"])})])
    return json.dumps([out,val(d["admissions"][d["offered"][0]]),d["grant"],d["context"]["schedule"],sel[2]])
g=collections.defaultdict(list)
for n,(r,i,raw) in run.load().items(): g[hashlib.sha256(canon(json.loads(raw)).encode()).hexdigest()].append(n)
for v in g.values():
    if len(v)>1: print(v)
print(len(g),"different programs of",sum(map(len,g.values())))
