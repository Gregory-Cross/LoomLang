"""Generate frozen 50 synthetic candidates. Standard library, no native Loom."""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent

def bits(x): return max(1,x.bit_length())
def broad_pair(k):
    b=bits(k)
    # independent algebraic decomposition from FREEZE and E3 row arithmetic
    # entry, A,B,C,D,E,F,G,H, wrong-kind Add/Sub/Compare/Get, Length, outside Get, initial call
    blocks=[(1,0),(298,65),(297,65),(302,2),(73+b,4),(4,2),(6,0),(b+3,2),(2,0),
            (15,0),(5,0),(3,0),(6,0),(b+26,2)]
    for n in range(k,0,-1):
        a=bits(n); c=bits(n-1)
        blocks.extend([(4*a+5+4*bits(2*(a+3)),c),
                       (298,65),
                       (c+23+(2 if c==1 else 0)+3,2)])
    blocks.append((1,0))
    return [sum(x[j] for x in blocks) for j in (0,1)]

class Graph:
    def __init__(self,params): self.params=params; self.sites={}
    def put(self,name,node):
        assert name not in self.sites
        self.sites[name]=node; return name
    def local(self,name,binder): return self.put(name,["local",binder])
    def lit(self,name,n): return self.put(name,["literal",f"n{n}"])
    def prim(self,name,op,a,b): return self.put(name,["prim",op,[a,b]])
    def plain(self,root): return {"parameters":self.params,"sites":self.sites,"root":root}
    def rules(self,rs): return {"parameters":self.params,"sites":self.sites,"rules":rs}
    def chain(self,pairs,root):
        for label,init in reversed(pairs): root=self.put(label,["let",init,root])
        return root

def broad(i,x,k):
    m=Graph(["x"]); p=[]
    def bind(name,init): p.append((name,init))
    def l(site,b): return m.local(site,"main."+b)
    def n(site,num): return m.lit(site,num)
    bind("a",m.prim("addA","add",l("ax","x"),n("aone",1)))
    bind("b",m.prim("subB","sub",l("ba","a"),n("bone",1)))
    bind("c",m.prim("cmpC","compare",l("cb","b"),l("cx","x")))
    bind("d",m.put("tupD",["tuple",[l("db","b"),l("dc","c"),n("dk",k)]]))
    bind("e",m.put("lenE",["length",l("ed","d")]))
    bind("f",m.put("getF",["get",l("fd","d"),n("fi",2)]))
    bind("g",m.put("caseG",["case","option",1,l("gf","f")]))
    bind("h",m.put("anaH",["case_of",l("hg","g"),"option",[[1,l("hp","anaH.b0")]],n("he",0)]))
    for op in ("add","sub","compare"):
        bind("wrong"+op,m.prim("wrong_"+op,op,l("wg_"+op,"g"),n("w1_"+op,1)))
    bind("wrongget",m.put("getWrong",["get",l("wgg","g"),n("wgi",1)]))
    bind("wronglength",m.put("lenWrong",["length",l("wlg","g")]))
    bind("outside",m.put("getOutside",["get",l("ogd","d"),n("ogi",3)]))
    m.prim("initialOrder","compare",l("ih","h"),n("iz",0))
    root=m.put("startLoop",["call","loop",["initialOrder",l("in","h"),l("ia","b")]])
    root=m.chain(p,root)

    g=Graph(["mode","n","acc"])
    # Rule 0 matches order.equal before overlapping fallback.
    end=g.local("done","loop.r0.a")
    g.prim("stepN","sub",g.local("oldN","loop.r1.n"),g.lit("oneN",1))
    g.prim("stepA","add",g.local("oldA","loop.r1.a"),g.lit("oneA",1))
    g.prim("nextMode","compare",g.local("cmpN","loop.newN"),g.lit("zeroN",0))
    nxt=g.put("jump",["call","loop",["nextMode",g.local("passN","loop.newN"),g.local("passA","loop.newA")]])
    fallback=g.chain([("newN","stepN"),("newA","stepA")],nxt)
    ruled=g.rules([{"patterns":[["con","order",1,[]],["var","n"],["var","a"]],"body":end},
                    {"patterns":[["var","m"],["var","n"],["var","a"]],"body":fallback}])
    return {"main":m.plain(root),"loop":ruled},["loop","done",1],broad_pair(k)

def add_graph():
    g=Graph(["x"]);root=g.prim("sum","add",g.local("xread","main.x"),g.lit("one",1))
    return {"main":g.plain(root)}

def add_pair(x):
    a=bits(x); return [3+a+1+3*(a+1)+4*bits(2*(a+3)),bits(x+1)]

def failure_graph():
    g=Graph(["x"]);root=g.put("outer",["call","f",[g.local("x1","main.x"),g.local("x2","main.x")]])
    f=Graph(["p","q"]); f.local("body","f.r0.z")
    return {"main":g.plain(root),"f":f.rules([{"patterns":[["con","order",1,[]],["var","z"]],"body":"body"}])}

def host_graph():
    g=Graph(["x"]);g.put("some",["case","option",1,g.lit("one",1)])
    return {"main":g.plain(g.put("pair",["tuple",[g.local("xread","main.x"),"some"]]))}

def basic_graph():
    g=Graph(["x"]); return {"main":g.plain(g.lit("root",0))}
def candidate(i):
    x=i+1; k=None
    sched="no-external-interruption"; sel=["main","entry",1]; full=None
    if i<=10:
        x=(1<<64)+i;k=2+(i-1)%3
        defs,sel,full=broad(i,x,k); grant=dict(zip(("W","C"),full))
    elif i<=20:
        x=i-(9 if i<=15 else 14); defs=add_graph();sel=["main","sum",1]
        full=add_pair(x); grant=dict(zip(("W","C"),full)); grant["W" if i<=15 else "C"]-=1
    elif i<=25:
        x=i-19;defs=failure_graph();sel=["main","outer",1];full=[4,0];grant={"W":4,"C":0}
    elif i<=40:
        group=26+5*((i-26)//5);x=i-group+2;defs=host_graph();sel=["main","some",1]
        phase=["before-quote","hold","commit"][(i-26)//5]
        sched={"selection":sel,"after":phase,"cause":"host-stop(memory)"}
        full=[3,0] if phase=="before-quote" else [6,2]
        grant=dict(zip(("W","C"),full))
    else:
        defs=basic_graph();grant={"W":100,"C":100}
    if i in (41,49): del grant["W"]
    if i in (42,49): sel=["main","entry",0]
    if i==43: sel=["main","missing",1]
    if i==44:
        g=Graph(["x"]);g.put("bind",["let",g.lit("init",1),g.local("body","main.bind")])
        defs={"main":g.plain("bind")};sel=["main","bind",1]
    if i==45:
        g=Graph(["x"]);defs={"main":g.plain(g.put("bad",["case","unknown",0,g.lit("payload",0)]))}
    if i==46:
        defs["helper"]={"parameters":["x","x"],"sites":{"root":["literal","n0"]},"root":"root"}
    if i==47: defs["main"]["sites"]["disconnected"]=["literal","n1"]
    if i==48:
        defs["main"]["sites"]={"root":["call","f",[]]};defs["f"]=basic_graph()["main"]
    if i==50:
        g=Graph(["x"]);g.put("analysis",["case_of",g.local("subject","main.x"),"option",[],g.lit("otherwise",0)])
        defs={"main":g.plain(g.prim("sum","add","analysis",g.lit("one",1)))}
    values={x}
    for d in defs.values():
        for node in d["sites"].values():
            if node[0]=="literal": values.add(int(node[1][1:]))
    pool={"empty":["tuple",[]],"none":["case","option",2,0,"empty"]}
    for n in sorted(values):
        pool[f"n{n}"]=n if bits(n)<=64 else ["natural",bits(n),format(n,"b")[::-1]]
    sid=f"S{i:02}"
    doc={"batch":"DOT0269","start":sid,
         "context":{"admission":"A0","admission_map":"MAP0","build":"paper-only","descriptors":{"canonical":"K0","hash":"H0","profile":"a3b-pair"},"export":"b","program":sid,"schedule":sched,"scope":"serial-root"},
         "pool":pool,"admissions":{"input":f"n{x}"},"offered":["input"],"grant":grant,
         "declarations":[],"program":{"entry":"main","definitions":defs},"selection":sel,"builtin_pool":["empty","none"]}
    return doc,full

def generate():
    docs=[]; bounds={}
    for i in range(1,51):
        d,F=candidate(i);docs.append(d);bounds[d["start"]]=F
    with (HERE/"STARTS.jsonl").open("w",encoding="utf-8",newline="\n") as f:
        for d in docs: f.write(json.dumps(d,ensure_ascii=False,separators=(",",":"))+"\n")
    (HERE/"GRANT-BOUNDS.json").write_text(json.dumps(bounds,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__": generate()
