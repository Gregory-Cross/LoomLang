"""lines.py EVALUATOR : the non-price lines of SHEET.md, one smallest start each; expectation written beside it."""
import json,subprocess,sys,copy
EV=sys.argv[1]
def doc(defs,pool={},v0=0,prof="a3b-pair",W=1000,C=1000,sel=("d","r",1),decl=(),bp=("e","none"),std=True,desc=("K0","H0"),sched="no-external-interruption",**kw):
    p={"e":["tuple",[]],"none":["case","option",2,0,"e"]} if std else {}; p["v0"]=v0; p.update(pool)
    d={"admissions":{"h0":"v0"},"batch":"E3","builtin_pool":list(bp),"context":{"admission":"A0","admission_map":"M","build":"B0",
     "descriptors":{"canonical":desc[0],"hash":desc[1],"profile":prof},"export":"b","program":"P","schedule":sched,"scope":"serial-root"},
     "declarations":list(decl),"grant":{"W":W,"C":C},"offered":["h0"],"pool":p,"program":{"definitions":defs,"entry":"d"},"selection":list(sel),"start":"x"}
    d.update(kw); return d
def D(sites,root="r",**more): 
    r={"d":{"parameters":["p"],"root":root,"sites":sites}}; r.update(more); return r
def run(d,ob="linked-exact"):
    r=subprocess.run([EV,"E3/x",ob,"program",json.dumps(d,separators=(",",":"),ensure_ascii=False).encode().hex()],capture_output=True,timeout=20)
    L=[json.loads(l) for l in r.stdout.splitlines()]
    if not L: return {"exit":r.returncode,"out":r.stderr.decode().strip()[:230]},L
    e=L[-1]
    if e["kind"]=="pre-entry": return {"exit":r.returncode,"out":"report "+e["report"]["cause"]},L
    p=e["projection"]; return {"exit":r.returncode,"out":{k:p[k] for k in("result","stop","failure","selected_debit","available") if k in p}},L
def names(L):
    out=[]
    def w(o):
        if isinstance(o,dict):
            if "interned" in o:
                out.append((o.get("reference",o.get("name")),o["interned"]))
            for v in o.values(): w(v)
        elif isinstance(o,list):
            for v in o: w(v)
    for l in L:
        for f in l.get("fragments",[]):
            if f.get("phase")=="Stage": w(f)
    return out
P=["local","d.p"]
def show(t,d,ob="linked-exact",nm=False):
    r,L=run(d,ob); print("%-62s exit %d  %s%s"%(t,r["exit"],json.dumps(r["out"],ensure_ascii=False),"  names "+json.dumps(names(L)) if nm else "")); return L
print("# value numbers (sheet 7-9)")
Z=D({"r":["tuple",["a","b"]],"a":["prim","sub",["x","y"]],"x":P,"y":P,"b":["prim","add",["u","v"]],"u":P,"v":P})
show("computed zero, none in the pool: 1; 10: 2; pair: 3",doc(Z,v0=5),nm=True)
show("computed zero, zero in the pool: hit; 10: 1; pair: 2",doc(Z,{"z":0},v0=5),nm=True)
show("both computed values in the pool: hits; pair: 1",doc(Z,{"z":0,"t":10},v0=5),nm=True)
L=show("empty tuple formed, no such constant in the pool",doc(D({"r":["tuple",["a"]],"a":["tuple",[]]}),std=False,bp=()),nm=True)
show("same tuple formed twice: 1, hit; outer: 2",doc(D({"r":["tuple",["a","b"]],"a":["tuple",["x"]],"x":P,"b":["tuple",["y"]],"y":P})),nm=True)
print("# labels (59)"); one=D({"r":P})
for ds in(("K0","H0"),("K1","H0"),("K0","H9"),("","")): show("descriptors canonical=%r hash=%r"%ds,doc(one,desc=ds))
print("# document (2-18, 55)")
show("pool number as a number, 12 bits",doc(one,v0=4095)); show("pool number as [natural,w,s] low bit first, 0011 = 12",doc(one,v0=["natural",4,"0011"]))
show("two labels with equal content",doc(one,{"z":0})); show("declarations []",doc(one)); show("declarations [[a,2]] unused",doc(one,decl=[["a",2]]))
show("built-in redeclared (2 grounds: also repeated?)",doc(one,decl=[["option",2]]))
show("site on no path",doc(D({"r":P,"q":P}))); 
show("pool value never used, declared a.1",doc(one,{"u":["case","a",2,1,"e"]},decl=[["a",2]]))
nul={"parameters":[],"root":"r","sites":{"r":["literal","e"]}}
show("definition without parameters, never called",doc(D({"r":P},g=nul))); show("the same called with []",doc(D({"r":["call","g",[]]},g=nul)))
show("prim names one child twice",doc(D({"r":["prim","add",["a","a"]],"a":P}),v0=3)); show("tuple names one child twice",doc(D({"r":["tuple",["a","a"]],"a":P})))
show("get names one child twice",doc(D({"r":["get","a","a"],"a":P})))
def G(d,**g): d=copy.deepcopy(d); d["grant"]=g; return d
show("no W",G(doc(one),C=1)); show("grant {}: one ground or two?",G(doc(one)))
show("two grounds (no grant, unadmitted handle)",dict(G(doc(one)),admissions={}))
show("start names no usual B0/A0",doc(one,sel=("d","q",1))); show("the same, ordinary",doc(one,sel=("d","q",1)),"ordinary"); show("visit 0",doc(one,sel=("d","r",0)))
show("selection of a let",doc(D({"r":["let","a","b"],"a":P,"b":["local","d.r"]})))
show("case_of in a3a",doc(D({"r":["case_of","a","option",[],"b"],"a":P,"b":P}),prof="a3a-pair"))
print("# analysis (41,42)")
def A(subj,br,els,**k):
    s={"r":["case_of","a","option",br,els],"a":subj,"b":["local","d.r.b0"],"z":["literal","n7"]}
    if els is None: del s["z"]
    return doc(D(s),{"n7":7,"n8":8,"some":["case","option",2,1,"n8"],"o":["case","order",3,0,"e"]},sel=("d","a",1),**k)
show("mapped ordinal",A(["literal","some"],[[1,"b"]],"z")); show("unmapped ordinal: else",A(["literal","none"],[[1,"b"]],"z"))
show("other choice: none, else skipped",A(["literal","o"],[[1,"b"]],"z")); show("natural: none, else skipped",A(["literal","n7"],[[1,"b"]],"z"))
show("one of two branches, else null",A(["literal","some"],[[1,"b"]],None))
print("# rules (43-47,54)")
def R(rules,sites,arg="v0",**k):
    return doc({"d":{"parameters":["p"],"root":"r","sites":{"r":["call","f",["a"]],"a":["literal",arg]}},"f":{"parameters":["n"],"rules":rules,"sites":sites}},{"n7":7,"some":["case","option",2,1,"n7"]},**k)
V={"b":["local","f.r0.x"]}
show("bare variable name",R([{"patterns":[["var","x"]],"body":"b"}],V)); show("con without child, payload empty",R([{"patterns":[["con","option",0,[]]],"body":"b"}],{"b":["literal","n7"]},"none"))
show("con without child, payload 7: unmatched",R([{"patterns":[["con","option",1,[]]],"body":"b"}],{"b":["literal","n7"]},"some"))
show("no rule matches: failure",R([{"patterns":[["con","option",1,[["var","x"]]]],"body":"b"}],V,"none"))
show("parameter read in a ruled body",R([{"patterns":[["var","x"]],"body":"b"}],{"b":["local","f.n"]}))
print("# B14 (56)")
ana={"a":["case_of","q","option",[],"z"],"q":["literal","none"],"z":["literal","v0"]}
show("analysis directly under length",doc(D(dict(ana,r=["length","a"])))); show("behind a let",doc(D(dict(ana,r=["length","l"],l=["let","i","a"],i=P))))
show("behind a call",doc(D({"r":["length","c"],"c":["call","g",["i"]],"i":P},g={"parameters":["w"],"root":"a","sites":ana})))
show("analysis under a tuple",doc(D(dict(ana,r=["tuple",["a"]]))))
print("# get/length order, schedule (33,51-53), rendering (57)")
sc=lambda a:{"selection":["d","r",1],"after":a,"cause":"stop"}
for a in("before-quote","hold","commit"): show("schedule after="+a,doc(one,sched=sc(a)))
show("schedule target visit 0",doc(one,sched=dict(sc("hold"),selection=["d","r",0])))
show("nested text",doc(D({"r":["tuple",["a","b"]],"a":P,"b":["literal","none"]}),v0=6))
print("# work-short sets and wanted sizes (49,50)")
for x,y,op in((3,2,"add"),(1,1,"add"),(4,3,"sub"),(3,4,"sub"),(3,3,"sub")):
    d=doc(D({"r":["prim",op,["a","b"]],"a":["literal","n%d"%x],"b":["literal","n%d"%y]}),{"n%d"%x:x,"n%d"%y:y},W=4,C=0)
    r,L=run(d); e=[l for l in L if l.get("site")=="d.r"][0]; print("  %s %d %d at W=1 left, C=0: requested %s deficits %s"%(op,x,y,e["requested"],e.get("deficits")))
