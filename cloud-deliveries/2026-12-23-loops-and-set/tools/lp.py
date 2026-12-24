"""Nested expressions -> a start. An expression: ('i') param, ['add',a,b], ..."""
import json, subprocess, sys
S="SCRATCH"
def start(defs, lists, inp, W=50000000, C=5000000, name="t", prefix="s"):
    pool={}; lab={}
    def put(v):
        k=json.dumps(v)
        if k in lab: return lab[k]
        if isinstance(v,int): e=v; l="n%d"%v
        elif isinstance(v,list): e=["tuple",[put(x) for x in v]]; l="t%d"%len(pool)
        else: raise 1
        pool[l]=e; lab[k]=l; return l
    main=put(inp); ds={}
    for d,(ps,body) in defs.items():
        sites={}
        def go(e, lets):
            s=prefix+str(len(sites)+1); sites[s]=None
            if isinstance(e,str): r=["local",d+"."+(lets.get(e,e))]
            elif isinstance(e,int): r=["literal",put(e)]
            elif e[0]=="call": r=["call",e[1],[go(x,lets) for x in e[2:]]]
            elif e[0]=="tuple": r=["tuple",[go(x,lets) for x in e[1:]]]
            elif e[0]=="let": r=["let",go(e[2],lets),None]; r[2]=go(e[3],{**lets,e[1]:s})
            elif e[0] in("get",): r=["get",go(e[1],lets),go(e[2],lets)]
            elif e[0]=="length": r=["length",go(e[1],lets)]
            elif e[0] in("add","sub","compare"): r=["prim",e[0],[go(e[1],lets),go(e[2],lets)]]
            elif e[0]=="if": # ['if', cmp, {tag:branch}, else]
                r=["case_of",go(e[1],lets),"order",[[t,go(b,lets)] for t,b in e[2].items()],None]; r[4]=go(e[3],lets)
            sites[s]=r; return s
        root=go(body,{}); ds[d]=dict(parameters=ps,root=root,sites=sites)
    b=json.load(open(S+"/treea/docs/start/sum-4.json"))
    b.update(start=name,pool=pool,admissions={"input":main},grant=dict(W=W,C=C),program=dict(entry="main",definitions=ds),selection=["main",ds["main"]["root"],1])
    return b
def run(doc):
    json.dump(doc,open(S+"/t.json","w")); p=subprocess.run([sys.executable,"-B",S+"/treea/docs/start/stream-loop.py",S+"/loom-linux/evaluator",S+"/t.json"],capture_output=True,text=True)
    if not p.stdout.strip(): return p.stderr[-300:]
    r=json.loads(p.stdout); return r["result"],r["paid"],r["lines"],r["bytes"]
