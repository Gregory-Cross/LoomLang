import json
L=lambda r:["literal",r]; V=lambda b:["local",b]
def doc(name,pool,inp,defs,W=99,C=99,decl=(),sel=None,sched="no-external-interruption"):
    return {"batch":"freeze","start":name,"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a3b-pair"},"export":"b","program":"P","schedule":sched,"scope":"serial-root"},
      "pool":pool,"admissions":{"h":inp},"offered":["h"],"grant":{"W":W,"C":C},"declarations":[list(x) for x in decl],
      "program":{"entry":"d","definitions":defs},"selection":sel or ["d","entry",1],"builtin_pool":[]}
D=lambda root,**s:{"parameters":["p"],"sites":s,"root":root}
Q=lambda root,**s:{"parameters":["q"],"sites":s,"root":root}
A={}
A["F02"]=doc("a-cut-after-an-inner-analysis-has-chosen-closes-the-outer-one",{"n":1,"s":["case","option",2,1,"n"]},"s",
  {"d":D("x",x=["case_of","y","option",[],"z"],y=["case_of","v","option",[],"w"],v=V("d.p"),w=L("n"),z=L("n"))},W=2)
A["F05"]=doc("operand-in-the-else-of-an-analysis-in-a-rule-is-an-analysis",{"n":1},"n",
  {"d":D("x",x=["call","f",["y"]],y=V("d.p")),"f":{"parameters":["q"],"sites":{"o":["case_of","r","truth",[],"j"],"r":V("f.r0.v"),"j":["length","k"],"k":["case_of","l","truth",[],"m"],"l":L("n"),"m":L("n")},"rules":[{"patterns":[["var","v"]],"body":"o"}]}})
A["F09"]=doc("two-grounds-a-choice-declared-twice-and-a-stored-number-out-of-range",{"n":1,"c":["case","a",1,1,"n"]},"c",{"d":D("x",x=V("d.p"))},decl=[("a",1),("a",1)])
A["F15"]=doc("case-numbers-above-2-to-the-63-stay-apart",{"n":1,"c":["case","a",2**63+2,2**63+1,"n"]},"c",
  {"d":D("x",x=["case","a",2**63,"y"],y=V("d.p"))},decl=[("a",2**63+2)])
A["F18"]=doc("a-grant-of-2-to-the-128-pays-one",{"n":1},"n",{"d":D("x",x=V("d.p"))},W=2**128)
A["C01"]=doc("a-visit-is-not-cut-to-32-or-64-bits",{"n":1},"n",{"d":D("x",x=V("d.p"))},sel=["d","x",2**32+1],sched={"selection":["d","x",2**64+1],"after":"hold","cause":"power"})
A["C03"]=doc("the-origin-of-a-subject-that-is-a-bare-none",{"n":1},"n",
  {"d":D("x",x=["case_of","y","option",[[0,"k"]],"z"],y=["case_of","v","truth",[],"w"],v=V("d.p"),w=L("n"),k=V("d.x.b0"),z=L("n"))})
A["C04"]=doc("an-analysis-in-one-site-at-both-places-of-a-prim",{"n":1},"n",
  {"d":D("x",x=["prim","add",["y","y"]],y=["let","u","w"],u=["case_of","v","option",[],"z"],v=V("d.p"),z=L("n"),w=L("n"))})
A["C08"]=doc("a-cut-in-a-called-body-names-the-callers-analysis",{"n":1},"n",
  {"d":D("x",x=["case_of","y","option",[],"z"],y=["call","f",["v"]],v=V("d.p"),z=L("n")),"f":Q("s",s=V("f.q"))},W=3)
A["C10"]=doc("a-branch-variable-keeps-the-visit-of-its-own-analysis",{"n":1,"i":["case","a",2,0,"n"],"o":["case","a",2,1,"i"]},"o",
  {"d":D("x",x=["case_of","y","a",[[1,"l"]],"z"],y=V("d.p"),l=["let","c","k"],c=["call","d",["g"]],g=V("d.x.b0"),k=V("d.x.b0"),z=V("d.p"))},decl=[("a",2)])
if __name__=="__main__":
    m={}
    for k,x in A.items():
        n=x["start"]; m[k]=n; open('new/%s.json'%n,'wb').write(json.dumps(x,ensure_ascii=False,separators=(",",":")).encode()+b"\n")
    json.dump(m,open('newmap.json','w'),indent=1)
