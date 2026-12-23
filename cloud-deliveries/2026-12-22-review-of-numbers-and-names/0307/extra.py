"""python3 -B extra.py REF NEWREF SHARED OUTDIR
Writes the starts that the 40 lack, with their records under the new naming (NEWREF, linked-exact whole, ordinary by digest).
`hand` is what I worked out by hand before the run: [names of the formed values in order; other names to be found]. lean_and_bytes.py then checks the same starts against Lean."""
import sys,json,hashlib,os
REF,NEW,SH,OUT=sys.argv[1:5]; sys.path.insert(0,SH); import ref
sha=lambda b:hashlib.sha256(b).hexdigest()
def defs(D):
    out={}
    for name,(ps,body) in D.items():
        sites={}
        def put(e,at=None):
            k=at or "s%d"%(len(sites)+1); sites[k]=None; o=e[0]
            if o in("local","literal"): v=list(e)
            elif o=="let": v=["let",put(e[2],e[1]+"i"),put(e[3])]        # let NAME init body: binder is site NAME
            elif o=="call": v=["call",e[1],[put(x) for x in e[2]]]
            elif o=="tuple": v=["tuple",[put(x) for x in e[1]]]
            elif o=="case": v=["case",e[1],e[2],put(e[3])]
            elif o=="case_of": v=["case_of",put(e[1]),e[2],[[j,put(b)] for j,b in e[3]],put(e[4]) if e[4] else None]
            elif o=="prim": v=["prim",e[1],[put(e[2]),put(e[3])]]
            elif o=="length": v=["length",put(e[1])]
            elif o=="get": v=["get",put(e[1]),put(e[2])]
            sites[k]=v; return k
        old=put
        def put(e,at=None): return old(e,at or (e[1] if e[0]=="let" else None))
        if isinstance(body,tuple): d=dict(parameters=ps,rules=[dict(patterns=p,body=put(b)) for p,b in body])
        else: d=dict(parameters=ps,root=put(body))
        d["sites"]=sites; out[name]=d
    return out
L=lambda x:["literal",x]; V=lambda x:["local",x]
var=lambda x:["var",x]; con=lambda c,j,*p:["con",c,j,list(p)]
two=lambda: ["prim","add",L("one"),L("one")]
def start(name,D,grant=(10**6,10**6),stop=None,sel=("d","entry",1),pool=None,inp="five"):
    d=dict(batch="X0307",start=name,context=dict(admission="A0",admission_map="M",build="B0",descriptors=dict(canonical="K0",hash="H0",profile="a3b-pair"),export="b",program="P-"+name,
      schedule=dict(selection=list(stop[0]),after=stop[1],cause="test stop") if stop else "no-external-interruption",scope="serial-root"),
      pool=pool or {"one":1,"nought":0,"five":5},admissions=dict(h=inp),offered=["h"],grant=dict(W=grant[0],C=grant[1]),declarations=[["a",2]],program=dict(entry="d",definitions=defs(D)),selection=list(sel),builtin_pool=[])
    return json.dumps(d,ensure_ascii=False,separators=(",",":")).encode()
T=lambda *x:["tuple",list(x)]
pair={"d":(["p"],T(two(),two()))}      # sites: s1 tuple, s2 and s5 the sums
second=("d","s5",1)
c=lambda j,x:["case","a",j,x]
X=[
 ("X01-two-equal-sums",start("X01-two-equal-sums",pair,sel=second),[3,["slots",[1,2]]]),
 ("X02-stop-before-second",start("X02-stop-before-second",pair,stop=(second,"before-quote"),sel=second),[1,[]]),
 ("X03-stop-holding-second",start("X03-stop-holding-second",pair,stop=(second,"hold"),sel=second),[1,[]]),
 ("X04-stop-after-second",start("X04-stop-after-second",pair,stop=(second,"commit"),sel=second),[2,[]]),
 ("X05-second-refused-work",None,[1,[]]),("X06-second-refused-construction",None,[1,[]]),
 ("X07-let-turned-round",start("X07-let-turned-round",{"d":(["p"],["let","x",two(),["let","y",two(),T(V("d.y"),V("d.x"))]])}),[3,["slots",[2,1]]]),
 ("X08-equal-to-the-input",start("X08-equal-to-the-input",{"d":(["p"],["prim","add",V("d.p"),L("nought")])}),[1,["projection",[1]]]),
 ("X09-rule-binds-second",start("X09-rule-binds-second",{"d":(["p"],["call","f",[two(),c(1,two())]]),
    "f":(["q","r"],(([con("a",0,var("u")),var("v")],V("f.r0.u")),([var("u"),con("a",0,var("v"))],V("f.r1.v")),([var("u"),con("a",1,var("v"))],T(V("f.r2.v"),V("f.r2.u")))))}),[4,["substitution",[1,2]],["slots",[2,1]]]),
 ("X10-failure-two-equal",start("X10-failure-two-equal",{"d":(["p"],["call","f",[two(),two()]]),"f":(["q","r"],(([var("u"),con("a",0,var("v"))],V("f.r0.v")),))}),[2,["failure",[1,2]]]),
 ("X11-rules-unreached",None,[2,["ready",[1,2]]]),
 ("X12-one-name-and-two",start("X12-one-name-and-two",{"d":(["p"],["let","x",two(),["let","y",two(),T(["prim","compare",V("d.x"),V("d.x")],["prim","compare",V("d.x"),V("d.y")])]])}),[5,["slots",[3,4]]]),
 ("X13-analysis-binds-second",start("X13-analysis-binds-second",{"d":(["p"],["let","x",c(1,two()),["let","y",c(1,two()),["case_of",V("d.y"),"a",[[1,T(V("d.s9.b0") ,V("d.x"))]],L("one")]]])}),None),
 ("X14-outside-subject",start("X14-outside-subject",{"d":(["p"],T(two(),["case_of",two(),"a",[[1,L("one")]],L("one")]))}),[3,["subject",[2]]]),
 ("X15-formed-empty-in-a-rule",start("X15-formed-empty-in-a-rule",{"d":(["p"],["call","f",[c(0,T())]]),"f":(["q"],(([con("a",0)],L("one")),([var("u")],V("f.r1.u"))))}),[2,["slots",[1]]]),
 ("X16-zero-empty-none",start("X16-zero-empty-none",{"d":(["p"],T(["prim","sub",L("one"),L("one")],["length",T()],["case","option",0,T()],T()))}),[7,["slots",[1,3,5,6]]]),
]
def fixed(name):
    if name.startswith("X13"):   # binder of the arm is <definition>.<site of the analysis>.b0
        D={"d":(["p"],["let","x",c(1,two()),["let","y",c(1,two()),["case_of",V("d.y"),"a",[[1,T(V("BIND"),V("d.x"))]],L("one")]]])}
        f=defs(D); s=next(k for k,v in f["d"]["sites"].items() if v[0]=="case_of")
        for v in f["d"]["sites"].values():
            if v==["local","BIND"]: v[1]="d.%s.b0"%s
        j=json.loads(start(name,{"d":(["p"],L("one"))})); j["program"]["definitions"]=f; return json.dumps(j,ensure_ascii=False,separators=(",",":")).encode(),[5,["slots",[3,2]]]
def balance(doc,site):
    R=ref.records(ref.run(REF,doc,"linked-exact")[1]); e=next(e for e in R if e["kind"]=="private-event" and e["occurrence"]==site); g=e["initial"]
    return [g[0]-e["balances_before"][0],g[1]-e["balances_before"][1]],e["event_debit"]
starts=b""; expected=b""; index=[]
for name,doc,hand in X:
    if name.startswith("X13"): doc,hand=fixed(name)
    if name.startswith("X05"): u,q=balance(start("t",pair),"s5"); doc=start(name,pair,(u[0]+q[0]-1,9),sel=second)
    if name.startswith("X06"): u,q=balance(start("t",pair),"s5"); doc=start(name,pair,(999,u[1]+q[1]-1),sel=second)
    if name.startswith("X11"):
        D={"d":(["p"],["call","f",[two(),two()]]),"f":(["q","r"],(([var("u"),var("v")],V("f.r0.v")),))}; u,q=balance(start("t",D),"s1"); doc=start(name,D,(u[0],9))
    n={o:ref.run(NEW,doc,o) for o in("ordinary","linked-exact")}; assert all(x[0]==0 for x in n.values()),(name,n["ordinary"][2]); R=ref.records(n["linked-exact"][1]); assert R[0]["kind"]!="pre-entry",R
    E=[e for e in R if e["kind"]=="private-event"]; st=[f for e in E for f in e["fragments"] if f["phase"]=="Stage" and "commit" in e["terminal"]]
    made=[]; [made.append(f["reference"]) for f in st if ("slots" in f or "natural" in f or "arity" in f)]
    seen=[len(made)]; assert made==[["formed",k+1] for k in range(len(made))],(name,made)
    F=lambda l:[x[1] for x in l]
    for h in hand[1:]:
        if not h: continue
        k=h[0]
        got=F([f for f in st if "slots" in f][-1]["slots"]) if k=="slots" else F([x["reference"] for x in R[-1]["private_projection_accesses"]]) if k=="projection" else \
          F([x for x in R if x.get("transition")=="rule-selection"][0]["failure"]["argument_references"]) if k=="failure" else F([x["reference"] for x in next(x for x in R if x.get("transition")=="rule-selection")["selected"]["substitution"]]) if k=="substitution" else \
          F([x["reference"] for x in next(x for x in R if x.get("transition")=="rule-selection")["ready_arguments"]]) if k=="ready" else F([next(x for x in R if x.get("transition")=="analysis-select")["subject_reference"]])
        seen.append([k,got])
    ok=seen==[h for h in hand if h!=[]]; end=R[-1]["projection"]
    print("%-32s %2d lines, by hand %s, seen %s: %s; %s"%(name,len(R),hand,seen,"as expected" if ok else "NOT AS EXPECTED",json.dumps({k:v for k,v in end.items() if k in("result","stop","failure","selected_debit","available")},ensure_ascii=False)))
    index.append(dict(start=name,document=[len(starts),len(doc),sha(doc)],linked_exact=[len(expected),len(n["linked-exact"][1]),sha(n["linked-exact"][1])],ordinary_sha256=sha(n["ordinary"][1])))
    starts+=doc+b"\n"; expected+=n["linked-exact"][1]
    assert ok
for f,b in(("EXTRA-STARTS.jsonl",starts),("EXTRA-EXPECTED-LINKED.jsonl",expected),("EXTRA-INDEX.json",("[\n"+",\n".join(json.dumps(x) for x in index)+"\n]\n").encode())): open(os.path.join(OUT,f),"wb").write(b)
print("bytes",len(starts),len(expected))
