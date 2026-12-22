"""Original finite 0194 paper writer starts, before any mutation is enabled."""
from copy import deepcopy
import json
from pathlib import Path

def plain(root, sites, params=("p",)):
    return {"parameters":list(params),"root":root,"sites":sites}

def doc(name, sites, *, root="r", W=50, C=8, pool=None, inp="z", defs=None, profile="a3a-pair",
        selection=None, schedule="no-external-interruption", choices=(("a",2),), reserve=()):
    all_defs={"d":plain(root,sites)}
    if defs:
        all_defs.update(defs)
    return {"batch":"0194-author","start":name,"context":{
                "admission":"A0","admission_map":"M0","build":"paper",
                "descriptors":{"canonical":"K0","hash":"H0","profile":profile},
                "export":"b","program":name,"scope":"serial-root","schedule":schedule},
            "pool":{"z":0,"x":2,"y":5} if pool is None else pool,
            "builtin_pool":list(reserve),"admissions":{"h0":inp},"offered":["h0"],
            "grant":{"W":W,"C":C},"declarations":[list(x) for x in choices],
            "program":{"entry":"d","definitions":all_defs},
            "selection":["d",root,1] if selection is None else list(selection)}

def hook(site, phase, visit=1, fn="d"):
    return {"selection":[fn,site,visit],"after":phase,"cause":"test-boundary"}

def lit(r="x"):
    return ["literal",r]

def reads():
    return {"r":["tuple",["p0","p1"]],"p0":["local","d.p"],"p1":lit("x")}

def binary(op, a="x", b="y"):
    return {"r":["prim",op,["l","q"]],"l":lit(a),"q":lit(b)}

def ruled(patterns, body, sites, params=("p",)):
    return {"parameters":list(params),"rules":[{"patterns":p,"body":b} for p,b in zip(patterns,body)],"sites":sites}

def build_own():
    out=[]
    def add(*args, **kwargs):
        out.append(doc(*args,**kwargs))
    add("T01-empty",{"r":["tuple",[]]},W=2,C=1)
    add("T02-read-formation",reads(),inp="y",W=11,C=3)
    add("T03-twice-hit",{"r":["let","t","u"],"t":["tuple",["l","s"]],"u":["tuple",["m","n"]],
                            "l":lit("x"),"s":lit("y"),"m":lit("x"),"n":lit("y")},W=25,C=6,selection=["d","u",1])
    add("T04-miss-hit-miss",{"r":["let","t","s"],"t":["tuple",["l"]],"l":lit("x"),"s":["let","v","u"],
             "v":["tuple",["m"]],"m":lit("x"),"u":["tuple",["q"]],"q":lit("y")},W=17,C=6,selection=["d","u",1])
    add("T05-let-local-origin",{"r":["let","i","m"],"i":lit(),"m":["local","d.r"]},selection=["d","m",1])
    add("T06-entry-refused",{"r":lit()},W=0,C=0)
    add("T07-local-refused",{"r":["local","d.p"]},W=1,C=1)
    add("T08-literal-refused",{"r":lit()},W=1,C=1)
    # The numbers from 0190 HAND-DERIVATIONS:54, not their inverted paraphrase.
    ht={"r":["tuple",["p0","p1"]],"p0":["local","d.p"],"p1":lit("y")}
    add("T09-H08-pair-work-only-gap",ht,inp="y",W=11,C=4)
    add("T10-H08-both-axes",deepcopy(ht),inp="y",W=11,C=2)
    add("T11-tuple-construction-refused",deepcopy(ht),inp="y",W=12,C=2)
    add("T12-tuple-first-field-held",reads(),W=2,C=4,selection=["d","p1",1])
    add("T13-tuple-before-quote-child",reads(),W=50,C=4,selection=["d","p1",1],schedule=hook("p1","before-quote"))
    add("T14-case-empty-slot",{"r":["case","a",0,"l"],"l":lit("e")},
        pool={"e":["tuple",[]],"z":0},W=5,C=2)
    add("T15-case-contribution-identity",{"r":["tuple",["p0","p1"]],"p0":lit("empty_none"),"p1":lit("nonempty_none")},
         pool={"z":0,"e":["tuple",[]],"x":7,"empty_none":["case","option",2,0,"e"],
               "nonempty_none":["case","option",2,0,"x"]}, W=8,C=3)
    add("T16-case-pending-parent",{"r":["case","a",0,"t"],"t":["tuple",["x0","x1"]],"x0":lit(),"x1":lit("y")},
         W=2,C=5,selection=["d","x1",1])
    # Same-width 1 vs 1 costs [24,2] at a=b=1, p=4. Two visits held distinct.
    repeated={"r":["prim","compare",["l","l"]],"l":lit("x")}
    add("T17-compare-both-short",deepcopy(repeated),pool={"z":0,"x":1},W=26,C=1)
    add("T18-compare-work-short",deepcopy(repeated),pool={"z":0,"x":1},W=26,C=2)
    add("T19-compare-equal-visit-two",deepcopy(repeated),pool={"z":0,"x":1},W=27,C=2)
    add("T20-compare-first-difference",binary("compare"),pool={"z":0,"x":6,"y":4},W=39,C=2)
    add("T21-compare-width-only",binary("compare"),pool={"z":0,"x":1,"y":2},W=26,C=2)
    add("T22-compare-pre-quote",binary("compare"),pool={"z":0,"x":1,"y":2},schedule=hook("r","before-quote"))
    add("T23-add-work-refused-range",binary("add"),pool={"z":0,"x":1,"y":2},W=30,C=2)
    add("T24-add-sized-but-C-refused",binary("add"),pool={"z":0,"x":1,"y":2},W=31,C=1)
    add("T25-add-commit",binary("add"),pool={"z":0,"x":1,"y":2},W=31,C=2)
    add("T26-sub-commit",binary("sub"),pool={"x":1,"y":2},inp="x",W=29,C=1)
    tp={"z":0,"x":2,"e":["tuple",[]],"a0":["case","a",3,0,"x"],"a2":["case","a",3,2,"x"]}
    tw={"r":["case_of","s","a",[[1,"u"],[0,"v"]],"w"],"s":["local","d.p"],"u":lit("z"),
        "v":["local","d.r.b1"],"w":lit("x")}
    add("T27-analysis-second-written-arm",deepcopy(tw),pool=tp,inp="a0",choices=[("a",3)],profile="a3b-pair",
        selection=["d","v",1])
    add("T28-analysis-unmapped-else",deepcopy(tw),pool=tp,inp="a2",choices=[("a",3)],profile="a3b-pair",
        selection=["d","w",1])
    add("T29-analysis-foreign-skips-else",deepcopy(tw),pool=tp,inp="x",choices=[("a",3)],profile="a3b-pair",
        selection=["d","w",1])
    plain_fn=plain("out",{"out":["local","f.p"]})
    add("T30-call-two-aliased-tickets",{"r":["call","f",["l","q"]],"l":["local","d.p"],"q":["local","d.p"]},
        defs={"f":plain("out",{"out":["local","f.p"]},("p","q"))},W=5,C=0)
    add("T31-call-forwarder-returns",{"r":["call","g",["inner"]],"inner":["call","f",["arg"]],"arg":lit()},
        defs={"f":plain_fn,"g":plain("m",{"m":["local","g.p"]})},W=6,C=0)
    add("T32-call-let-body-supplier",{"r":["call","f",["l"]],"l":["let","i","b"],"i":lit(),
        "b":["local","d.l"]},defs={"f":plain_fn},W=5,C=0)
    add("T33-call-bare-none-origin",{"r":["call","f",["l"]],"l":["case_of","s","a",[],"bad"],
        "s":["local","d.p"],"bad":lit()},defs={"f":plain_fn},W=4,C=0,profile="a3b-pair")
    ff=ruled([[["con","a",0,[]],["var","p1"]]],["out"],{"out":["local","f.r0.p1"]},("p","q"))
    call={"r":["call","f",["l","q"]],"l":["local","d.p"],"q":["local","d.p"]}
    add("T34-rule-failure-duplicate-args",deepcopy(call),defs={"f":ff},W=4,C=0,profile="a3b-pair")
    add("T35-rule-refused-after-ready",deepcopy(call),defs={"f":ff},W=3,C=0,profile="a3b-pair")
    fa={"r":["case_of","call","a",[],"bad"],"call":["call","f",["l","q"]],"l":lit(),"q":lit(),"bad":lit()}
    add("T36-failure-is-not-a-subject-cut",fa,defs={"f":ff},W=4,C=0,profile="a3b-pair",
        selection=["d","call",1])
    settings={"z":0,"x":2,"e":["tuple",[]],"a0":["case","a",2,0,"x"],"a1":["case","a",2,1,"e"]}
    first_patterns=[["var","keep"],["con","a",0,[]]]
    second_patterns=[["var","get"],["var","more"]]
    third_patterns=[["var","late"],["var","extra"]]
    fn=ruled([first_patterns,second_patterns,third_patterns],["r0","r1","r2"],
          {"r0":["local","f.r0.keep"],"r1":["local","f.r1.more"],"r2":["local","f.r2.late"]},("p","q"))
    for v,tag in (("a0","same-tag-nonempty"),("a1","wrong-tag")):
        add("T37-rule-first-rejected-"+tag,{"r":["call","f",["l","q"]],"l":lit(),"q":lit(v)},
            defs={"f":fn,"other":ff,"plain":plain("p0",{"p0":lit()})},
            pool=settings,W=5,C=0,profile="a3b-pair")
    add("T38-manifest-all-covered",{"r":["call","f",["l","q"]],"l":lit(),"q":lit("a0")},
        defs={"f":fn,"plain":plain("p0",{"p0":lit()})},pool=settings,W=5,C=0,profile="a3b-pair")
    nestpool={"z":0,"x":2,"e":["tuple",[]],"a1":["case","a",2,1,"e"],
              "a0":["case","a",2,0,"a1"],"aa":["case","a",2,0,"a0"]}
    simple_call={"r":["call","f",["l"]],"l":["local","d.p"]}
    rec={"r":["case_of","y","a",[[0,"t"],[1,"out"]],None],"y":["local","f.p"],
         "t":["tuple",["re"]],"re":["call","f",["arg"]],"arg":["local","f.r.b0"],"out":lit()}
    add("T39-reached-not-arrival",simple_call,defs={"f":plain("r",rec)},pool=nestpool,inp="aa",
        profile="a3b-pair", W=24,C=6,selection=["f","t",1])
    self_tail=deepcopy(rec)
    self_tail["r"][3][0][1]="re"
    del self_tail["t"]
    add("T40-tail-new-activation",deepcopy(simple_call),defs={"f":plain("r",self_tail)},pool=nestpool,
        inp="aa",profile="a3b-pair", W=24,C=6,selection=["f","re",2])
    f=plain("r",{"r":["case_of","probe","a",[],"exit"],"probe":["call","g",["arg"]],
                 "arg":["local","f.p"],"exit":lit()})
    g=plain("r",{"r":["case_of","y","a",[[0,"re"],[1,"leaf"]],None],"y":["local","g.p"],
         "re":["call","f",["arg"]],"arg":["local","g.r.b0"],"leaf":lit()})
    add("T41-open-same-site-in-three-activations",deepcopy(simple_call),defs={"f":f,"g":g},pool=nestpool,
        inp="aa",profile="a3b-pair",W=36,C=8,schedule=hook("leaf","hold",fn="g"),
        selection=["d","entry",1])
    # Paid exact twin of Stop12's input program, selected same tuple.
    add("T42-tuple-commit-clean",{"r":["tuple",["l"]],"l":lit("e")},
         pool={"e":["tuple",[]],"none":["case","option",2,0,"e"]},inp="e",W=5,C=2,reserve=("e","none"))
    same_case={"r":["let","t","s"],"t":["case","a",0,"l"],"l":lit("e"),
               "s":["case","a",0,"m"],"m":lit("e")}
    add("T43-case-hit-ordered",deepcopy(same_case),pool={"e":["tuple",[]],"z":0},W=9,C=4,selection=["d","s",1])
    s={"r":["get","u","i"],"u":lit("t"),"i":lit("x")}
    gr={"z":0,"x":1,"y":2,"t":["tuple",["z","y"]]}
    add("T44-get-funded-slot",deepcopy(s),pool=gr,W=6,C=0)
    x=deepcopy(s);x["i"]=lit("y")
    add("T45-get-funded-miss",x,pool=gr,W=8,C=0)
    add("T46-length-funded",{"r":["length","u"],"u":lit("t")},pool=gr,W=5,C=2)
    return out

def collect(inputs):
    # Expected fields are never consumed by the author writer itself.
    sealed=json.loads((inputs/"compiler/m2/editions/E3/byte-cases.json").read_bytes())
    starts=[(x["offer"],x["observer"]) for x in sealed["interruptions"]]
    starts.extend((x,"linked-exact") for x in build_own())
    supplements=Path(__file__).with_name("proposed-frontiers")
    starts.extend((json.loads(path.read_bytes()),"linked-exact") for path in sorted(supplements.glob("V*.json")))
    # Buy the ordinary route independently only where it makes a requested distinction.
    ordinary={"T09-H08-pair-work-only-gap", "T34-rule-failure-duplicate-args", "T41-open-same-site-in-three-activations"}
    return starts+[(p,"ordinary") for p,_ in starts if p["start"] in ordinary]
