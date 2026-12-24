#!/usr/bin/env python3
"""Independent E3 sparse one-pass matching/cover rival. Only Python stdlib."""
import json
from pathlib import Path
P=Path(__file__).parent
defs={}
decl={"cover":3,"edge":3,"yes":1}
def L(x):return ("local",x)
def K(x):return ("literal",str(x))
def C(f,*xs):return ("call",f,xs)
def B(op,x,y):return ("prim",op,(x,y))
def get(x,y):return ("get",x,y)
def length(x):return ("length",x)
def let(x,e,b):return ("let",x,e,b)
def A(e,ch,branches):return ("analysis",e,ch,branches)
def cmp(x,y,less=None,equal=None,greater=None):
    return A(B("compare",x,y),"order",[(i,v) for i,v in enumerate((less,equal,greater)) if v is not None])
def N():return K(0)
def eq(x,y,yes):return cmp(x,y,equal=yes)
def checked(x,y,yes):return cmp(x,y,less=yes,equal=yes)
def add(x,y):return B("add",x,y)
def sub(x,y):return B("sub",x,y)
def U(x):return L(x)
def D(f,params,body=None,rules=None):
    sites={};n=0
    def site(e,scope):
        nonlocal n
        name=f"s{n}";n+=1
        t=e[0]
        if t=="local":v=[t,scope[e[1]]]
        elif t=="literal":v=list(e)
        elif t in ("call","prim"):v=[t,e[1],[site(x,scope) for x in e[2]]]
        elif t=="get":v=[t,site(e[1],scope),site(e[2],scope)]
        elif t=="length":v=[t,site(e[1],scope)]
        elif t=="let":
            x,init,b=e[1:];v=[t,site(init,scope),site(b,scope|{x:f+"."+name})]
        elif t=="analysis":
            v=["case_of",site(e[1],scope),e[2],[],None]
            bs=dict(e[3])
            # Always cover all alternatives, unspecified ones reject.
            cnt={"order":3,"cover":3,"edge":3}[e[2]]
            for i in range(cnt):
                branch=bs.get(i,N()); scope2=scope|{"payload":f+"."+name+".b"+str(i)}
                v[3].append([i,site(branch,scope2)])
        else:raise Exception(e)
        sites[name]=v
        return name
    d={"parameters":params,"sites":sites}
    if rules is None:d["root"]=site(body,{x:f+"."+x for x in params})
    else:
        d["rules"]=[]
        for i,(pat,variables,b) in enumerate(rules):
            d["rules"].append({"patterns":pat,"body":site(b,{x:f+".r"+str(i)+"."+x for x in variables})})
    defs[f]=d

# Sentinel-only loop termination: one exact arity check, no per-edge
# compare-to-zero. Sentinel payload is canonical option.0(empty).
D("verdict",["v"],rules=[([["con","yes",0,[]]],[],K(1)),([["var","v"]],["v"],N())])
D("end",["e","t","i"],rules=[
    ([["con","option",0,[]],["var","t"],["var","i"]],["t","i"],B("compare",length(U("t")),add(U("i"),K(1)))),
    ([["var","e"],["var","t"],["var","i"]],["e","t","i"],N())])
def atend(t,body):return A(C("end",U("payload"),U(t),U("i")),"order",[(1,body)])
D("main",["q"],C("verdict",eq(length(U("q")),K(2),
    let("ls",get(U("q"),K(0)),let("rs",get(U("q"),K(1)),
    let("nl",sub(length(U("ls")),K(1)),C("right",U("ls"),U("rs"),U("nl"),K(0),K(0))))))))
def right_branch(covered):
    return checked(U("payload"),U("nl"),C("right",U("ls"),U("rs"),U("nl"),add(U("i"),K(1)),add(U("c"),K(1)) if covered else U("c")))
D("right",["ls","rs","nl","i","c"],
    A(get(U("rs"),U("i")),"cover",[(0,right_branch(False)),(1,right_branch(True)),
       (2,atend("rs",C("left",U("ls"),U("rs"),K(0),U("c"),K(0))))]))
def left_branch(covered):
    return let("row",U("payload"),C("edge"+str(covered)+"0",U("ls"),U("rs"),U("i"),U("row"),K(0),add(U("c"),K(1)) if covered else U("c"),U("m")))
D("left",["ls","rs","i","c","m"],
    A(get(U("ls"),U("i")),"cover",[(0,left_branch(0)),(1,left_branch(1)),(2,atend("ls",eq(U("c"),U("m"),K("Y"))))]))
for covered in (0,1):
 for matched in (0,1):
    f="edge"+str(covered)+str(matched)
    def go(selected):
        if selected and matched:return N()
        target="edge"+str(covered)+str(int(matched or selected))
        def next_edge():
            return C(target,U("ls"),U("rs"),U("li"),U("row"),add(U("i"),K(1)),U("c"),add(U("m"),K(1)) if selected else U("m"))
        def right_branch(rc):
            if not covered and not rc:return N()
            return eq(U("payload"),U("li"),next_edge()) if selected else next_edge()
        return A(get(U("rs"),U("payload")),"cover",[(0,right_branch(0)),(1,right_branch(1))])
    D(f,["ls","rs","li","row","i","c","m"],
      A(get(U("row"),U("i")),"edge",[(0,go(False)),(1,go(True)),(2,atend("row",C("left",U("ls"),U("rs"),add(U("li"),K(1)),U("c"),U("m"))))]))
program={"entry":"main","definitions":defs}
(P/"program.json").write_text(json.dumps(program,indent=2)+"\n")
# Canonical start builder. Matching is certified by marking an actual edge;
# all right owners are auxiliary, even unused entries must be in range.
def start(rows,right_count,matching,cover_l,cover_r,grant=10**15):
    if not isinstance(right_count,int) or right_count<0:raise ValueError("right_count")
    # matching maps left index -> one selected neighbour. Encoder should not
    # silently remove malformed absent edges; reject encoder input in that case.
    for i,j in matching.items():
        if not (0<=i<len(rows) and j in rows[i]):raise ValueError("selected absent edge")
    nodes={};pool={}
    def intern(v):
        key=json.dumps(v,separators=(",",":"))
        if key in nodes:return nodes[key]
        label=f"v{len(nodes)}";nodes[key]=label;pool[label]=v;return label
    def constant(label,v):
        key=json.dumps(v,separators=(",",":"));nodes[key]=label;pool[label]=v
    for x in (0,1,2):constant(str(x),x)
    empty=intern(["tuple",[]])
    end=intern(["case","option",2,0,empty])
    constant("Y",["case","yes",1,0,empty])
    def tup(xs):return intern(["tuple",list(xs)])
    def c(ch,j,p):return intern(["case",ch,decl[ch],j,p])
    def num(x):return intern(x)
    # Choose the first occurrence if graph list names an edge twice.
    left=[]
    for i,row in enumerate(rows):
        chosen=False;edges=[]
        for j in row:
            mark=not chosen and matching.get(i,-1)==j
            if mark:chosen=True
            edges.append(c("edge",int(mark),num(j)))
        left.append(c("cover",int(i in cover_l),tup(edges+[c("edge",2,end)])))
    own={j:i for i,j in matching.items()}
    right=[c("cover",int(j in cover_r),num(own.get(j,len(rows)))) for j in range(right_count)]
    inputref=tup([tup(left+[c("cover",2,end)]),tup(right+[c("cover",2,end)])])
    return {"batch":"q0605-reader","start":"own","context":{"admission":"outside","admission_map":"own","build":"linux","descriptors":{"canonical":"K0","hash":"H0","profile":"a3b-pair"},"export":"b","program":"reader-rival","schedule":"no-external-interruption","scope":"serial-root"},"pool":pool,"admissions":{"input":inputref},"offered":["input"],"grant":{"W":grant,"C":grant},"declarations":decl,"program":program,"selection":["main","entry",1],"builtin_pool":[]}

if __name__=="__main__":
    d=start([[0,1],[1,2],[2]],3,{0:0,1:1,2:2},{0,1,2},set())
    (P/"own-start.json").write_text(json.dumps(d,separators=(",",":"))+"\n")
