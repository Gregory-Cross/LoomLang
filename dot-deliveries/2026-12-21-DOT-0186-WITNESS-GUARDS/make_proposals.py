"""New bounded B15 paper fixtures; no implementation under test."""
import copy,json,sys
from pathlib import Path

def plain(params,root,sites,cond=(),check=None):
    q={"parameters":params,"root":root,"sites":sites,"conditions":list(cond)}
    if check:
        q["result_check"]=check
    return q

def lit(ref):
    return ["literal",ref]

def local(ref):
    return ["local",ref]

def call(name,positions,membership=None):
    return ["call",name,positions,membership or {}]

def con(choice,num,sub=()):
    return ["con",choice,num,list(sub)]

def var(x):
    return ["var",x]

def loose_rules(params,rows,sites,cond=(),check=None):
    q={"parameters":params,"rules":[{"patterns":p,"body":b} for p,b in rows],"sites":sites,"conditions":list(cond)}
    if check:
        q["result_check"]=check
    return q

def known_test(ref="v4",check=None):
    return plain(["p"],"body",{"body":lit(ref)},check=check)

def nth(name,p=0):
    return plain(["p","q"],"body",{"body":local(name+"."+("p" if p==0 else "q"))})

def two_stage_test():
    return loose_rules(["p","q"],[([con("ch0",0),var("y")],"yes"),([var("x"),var("y")],"no")],{"yes":lit("v4"),"no":lit("v3")})

def template(b,start,about,q,W,C=0,off="v5",pick=None,extra=None,maps=None):
    z=copy.deepcopy(b)
    z.pop("fixture_key",None) # not a registered executable fixture
    z["batch"]="B15-PAPER-0186"
    z["start"]=start
    z["context"]["program"]=start
    z["context"]["admission_map"]="PAPER"
    z["program"]={"entry":"d0","definitions":q}
    z["grant"]={"W":W,"C":C}
    z["admissions"]={"h0":off}
    z["selection"]=pick or ["d0",q["d0"]["root"],1]
    if extra:
        z["pool"].update(extra)
        for table in z["result_maps"].values():
            for p in extra:
                table[p]="accepted"
    if maps:
        for m,t in maps.items():
            z["result_maps"][m].update(t)
    return z,about

def build(original):
    b=original[0]
    def T(*args,**kwargs):
        return template(b,*args,**kwargs)
    return [
        T("Q01-same-pair-repeat","Both named memberships run on distinct witnesses of the same reference, no test memo.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x","y"],{"1":"t","0":"t"}),"x":local("d0.p"),"y":local("d0.p")}),
            "d1":nth("d1"),"t":known_test()},9),
        T("Q02-reversed-positions","Condition explicitly takes [1,0], with distinguishable refs; prior membership only on position 1 uses its own value.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x","y"],{"1":"m"}),"x":local("d0.p"),"y":lit("v5")}),
            "d1":plain(["p","q"],"ret",{"ret":local("d1.p")},[{"test":"t","on":[1,0]}]),
            "m":loose_rules(["p"],[([con("ch0",0)],"yes"),([var("x")],"no")],{"yes":lit("v4"),"no":lit("v3")}),
            "t":two_stage_test()},9,off="v6"),
        T("Q03-implicit-purchase","Buy T1, not the outer written call; later tail does not resample.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"],{"0":"t"}),"x":local("d0.p")}),
            "d1":plain(["p"],"ret",{"ret":local("d1.p")}),"t":known_test()},6,pick=["d0","go.membership(1)",1]),
        T("Q04-mapped-guard-reject","Definition does have a map, but rejecting guard suppresses body and check.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"],{"0":"t"}),"x":local("d0.p")}),
            "d1":plain(["p"],"ret",{"ret":lit("v2")},check="R2"),"t":known_test("v3")},5),
        T("Q05-checked-body-cut","Checked body reached but literal cannot pay; the map stays unread.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"]),"x":local("d0.p")}),
            "d1":plain(["p"],"ret",{"ret":lit("v2")},check="R2")},3),
        T("Q06-checked-body-fails","Mapped ruled body cannot return because its own paid call is unmatched.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"]),"x":local("d0.p")}),
            "d1":loose_rules(["p"],[([con("ch0",1)],"ret")],{"ret":lit("v2")},check="R2")},4),
        T("Q07-not-truth","Test paid and returns natural 1, not truth.1(empty). Void the prefix as a tool error.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"],{"0":"t"}),"x":local("d0.p")}),
            "d1":plain(["p"],"ret",{"ret":local("d1.p")}),"t":known_test("v2")},7),
        T("Q08-truth-nonempty","Test paid and returns truth.1(1), not the empty-payload truth verdict.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"],{"0":"t"}),"x":local("d0.p")}),
            "d1":plain(["p"],"ret",{"ret":local("d1.p")}),"t":known_test("v9")},7,extra={"v9":["case","truth",2,1,"v2"]}),
        T("Q09-repeat-implicit-site","Two evaluations of the same guarded recursive site; buy visit 2 with distinct fresh activation.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"]),"x":local("d0.p")}),
            "d1":loose_rules(["p"],[([con("ch0",1,(var("x"),))],"again"),([var("x")],"end")],{"again":call("d1",["tail"],{"0":"t"}),"tail":local("d1.r0.x"),"end":lit("v1")}),
            "t":known_test()},12,off="v8",pick=["d1","again.membership(1)",2]),
        T("Q10-nested-exhaust","Inner implicit test's own named result map exhausts; containing implicit test is a body-cut, same propagated stop.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"],{"0":"outer"}),"x":local("d0.p")}),
            "d1":plain(["p"],"ret",{"ret":local("d1.p")}),
            "outer":plain(["p"],"in",{"in":call("h",["x"],{"0":"inner"}),"x":local("outer.p")}),
            "h":plain(["p"],"ret",{"ret":lit("v4")}),
            "inner":known_test(check="R3")},7,pick=["outer","in.membership(1)",1],maps={"R3":{"v4":"exhausted"}}),
        T("Q11-guarded-argument","Inner normal call is itself guarded; later outer membership exhausts/fails without altering any inner payment.",{
            "d0":plain(["p"],"go",{"go":call("d1",["nested"],{"0":"f"}),"nested":call("inner",["x"],{"0":"t"}),"x":local("d0.p")}),
            "d1":plain(["p"],"ret",{"ret":local("d1.p")}),
            "inner":plain(["p"],"ret",{"ret":local("inner.p")}),
            "t":known_test(),"f":known_test("v3")},9,pick=["d0","nested",1]),
        T("Q12-condition-not-head","Definition condition rejects before either matching head; never fall through to a different head.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"]),"x":local("d0.p")}),
            "d1":loose_rules(["p"],[([con("ch0",0)],"one"),([var("x")],"two")],{"one":lit("v1"),"two":lit("v2")},[{"test":"f","on":[0]}]),
            "f":known_test("v3")},6),
        T("Q13-rejected-result-keeps-sample","Purchase written call Commit; result rejects after body but cannot erase the earlier debit/snapshot.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"]),"x":local("d0.p")}),
            "d1":plain(["p"],"ret",{"ret":lit("v2")},check="R2")},5),
        T("Q14-exhausted-result-keeps-sample","Result-check stop has its own axis; selected paid call stays sampled before the body.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"]),"x":local("d0.p")}),
            "d1":plain(["p"],"ret",{"ret":lit("v2")},check="R3")},5),
        T("Q15-paid-positive-result-use","Pass result check then a consuming local read in caller; compare with implicit nonexistent check.",{
            "d0":plain(["p"],"let0",{"let0":["let","go","after"],"go":call("d1",["x"]),"x":local("d0.p"),"after":local("d0.let0")}),
            "d1":plain(["p"],"ret",{"ret":lit("v2")},check="R1")},5,pick=["d0","go",1]),
        T("Q16-implicit-has-condition","Implicit test's own conditions are outside this trial and must give a document error before entry.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"],{"0":"t"}),"x":local("d0.p")}),
            "d1":plain(["p"],"ret",{"ret":local("d1.p")}),
            "t":plain(["p"],"ret",{"ret":lit("v4")},[{"test":"g","on":[0]}]),"g":known_test()},8),
        T("Q17-test-zero-arity","Malformed implicit test cannot import a free nullary route.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"],{"0":"t"}),"x":local("d0.p")}),
            "d1":plain(["p"],"ret",{"ret":local("d1.p")}),
            "t":plain([],"ret",{"ret":lit("v4")})},7),
        T("Q18-positive-formation-in-test","Test builds truth.1 from an empty literal, exact C=2; property remains same even if content already interned.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"],{"0":"t"}),"x":local("d0.p")}),
            "d1":plain(["p"],"ret",{"ret":local("d1.p")}),
            "t":plain(["p"],"ret",{"ret":["case","truth",1,"unit"],"unit":lit("v0")})},9,2,off="v1",pick=["t","ret",1]),
        T("Q19-held-result-requires-pooled-map","An allowed tuple formation can produce a reference a supplied complete map does not mention; paper frontier, not a measured map verdict.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"]),"x":local("d0.p")}),
            "d1":plain(["p"],"ret",{"ret":["tuple",["u"]],"u":lit("v1")},check="R1")},10,2,off="v1"),
        T("Q20-test-reject-with-different-args","Retain the whole vector in original parameter order even when one argument position was checked.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x","y"],{"1":"t"}),"x":local("d0.p"),"y":lit("v2")}),
            "d1":nth("d1"),"t":known_test("v3")},6,off="v1"),
        T("Q21-condition-repeated-test","Same input-position vector and definition occur as condition 1 and 2; both runs are paid.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"]),"x":local("d0.p")}),
            "d1":plain(["p"],"ret",{"ret":local("d1.p")},[{"test":"t","on":[0]},{"test":"t","on":[0]}]),"t":known_test()},8),
        T("Q22-failed-test-blocks-next","First membership test pays then is unmatched; second test must not run.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x","y"],{"0":"f","1":"t"}),"x":local("d0.p"),"y":lit("v5")}),
            "d1":nth("d1"),"t":known_test(),
            "f":loose_rules(["p"],[([con("ch0",0)],"yes")],{"yes":lit("v4")})},8,off="v6"),
        T("Q23-cut-has-incoming-construction","One-unit-short work variant should preserve positive execution construction through a test-body cut.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"],{"0":"t"}),"x":local("d0.p")}),
            "d1":plain(["p"],"ret",{"ret":local("d1.p")}),"t":known_test()},3,2),
        T("Q24-unknown-selection-role","Only the exact declared implicit occurrence can be bought; role mismatch is configuration, ordinary still available.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"],{"0":"t"}),"x":local("d0.p")}),
            "d1":plain(["p"],"ret",{"ret":local("d1.p")}),"t":known_test()},6,pick=["d0","go.condition(1)",1]),
        T("Q25-null-unreached-known","Missing-test refusal is established before execution even under zero grant, unlike omitted position.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"],{"0":None}),"x":local("d0.p")}),
            "d1":plain(["p"],"ret",{"ret":local("d1.p")})},0),
        T("Q26-membership-reject-before-true-condition","A true condition cannot stand in for unknown membership; the failed guard suppresses the later condition.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"],{"0":"f"}),"x":local("d0.p")}),
            "d1":plain(["p"],"ret",{"ret":local("d1.p")},[{"test":"t","on":[0]}]),
            "f":known_test("v3"),"t":known_test()},8),
        T("Q27-checked-argument-failure-stops-later","Left ordinary call has rejected result; right literal and all guards of enclosing caller are unreached.",{
            "d0":plain(["p"],"go",{"go":call("d1",["bad","y"],{"1":"t"}),"bad":call("inner",["x"]),"x":local("d0.p"),"y":lit("v6")}),
            "d1":nth("d1"),"t":known_test(),"inner":plain(["p"],"ret",{"ret":lit("v2")},check="R2")},8,pick=["d0","bad",1]),
        T("Q28-checked-implicit-reject","Implicit test returns truth.1 but this test itself has its result rejected; propagate result-failure before interpreting the verdict.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"],{"0":"t"}),"x":local("d0.p")}),
            "d1":plain(["p"],"ret",{"ret":local("d1.p")}),"t":known_test(check="R2")},7,maps={"R2":{"v4":"rejected"}}),
        T("Q29-condition-with-two-nested-origins","Call operand results originate at caller-site Commits, not at the internal body readings; condition reuses both, with no assignment.",{
            "d0":plain(["p"],"go",{"go":call("d1",["nx","ny"]),"nx":call("l",["x"]),"ny":call("r",["y"]),"x":local("d0.p"),"y":lit("v2")}),
            "d1":plain(["p","q"],"ret",{"ret":local("d1.q")},[{"test":"t","on":[1,0]}]),
            "l":plain(["p"],"ret",{"ret":local("l.p")}),"r":plain(["p"],"ret",{"ret":local("r.p")}),
            "t":plain(["p","q"],"ret",{"ret":lit("v4")})},11),
        T("Q30-unaffordable-entry","Zero execution W reaches entry with refusal; absent W gives a configuration refusal instead.",{
            "d0":plain(["p"],"root",{"root":local("d0.p")})},0),
        T("Q31-selected-result-control","Contrast the nonchargeable map settlement with separately priced ordinary or implicit call.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"]),"x":local("d0.p")}),
            "d1":plain(["p"],"ret",{"ret":lit("v2")},check="R1")},4,pick=["d0","go.result",1]),
        T("Q32-unpaid-written-does-not-match","T1 complete; one unit short at ruled written call; matched body must remain unreached.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"],{"0":"t"}),"x":local("d0.p")}),
            "d1":loose_rules(["p"],[([var("x")],"ret")],{"ret":local("d1.r0.x")}),"t":known_test()},4),
        T("Q33-condition-reject-before-next","First of two syntactically distinct conditions fails; with buy on condition 2 its absent sample is exact.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"]),"x":local("d0.p")}),
            "d1":plain(["p"],"ret",{"ret":local("d1.p")},[{"test":"t","on":[0]},{"test":"u","on":[0]}]),
            "t":known_test("v3"),"u":known_test()},6,pick=["d0","go.condition(2)",1]),
        T("Q34-earlier-map-not-current","A nested earlier call uses R2, the following ordinary call uses R3; consult the named map, not earlier/first.",{
            "d0":plain(["p"],"go",{"go":call("d1",["nx"]),"nx":call("x",["z"]),"z":local("d0.p")}),
            "d1":plain(["p"],"out",{"out":lit("v2")},check="R3"),
            "x":plain(["p"],"out",{"out":lit("v1")},check="R2")},7),
        T("Q35-return-result-before-reading","No checking a residual left reference: a mapped call gets v2=1 even though caller supplies v1=0.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"]),"x":local("d0.p")}),
            "d1":plain(["p"],"out",{"out":lit("v2")},check="R2")},4,off="v1"),
        T("Q36-matcher-binding-inspection","A test succeeds by actually reading first-head substituted truth.1 payload vs false fallback.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"],{"0":"t"}),"x":local("d0.p")}),
            "d1":plain(["p"],"ret",{"ret":local("d1.p")}),
            "t":loose_rules(["p"],[([con("ch0",1,(var("v"),))],"yes"),([var("x")],"no")],{"yes":local("t.r0.v"),"no":lit("v3")})},6,off="v9",extra={"v9":["case","ch0",2,1,"v4"]}),
        T("Q37-later-argument-must-not-run","First ordinary child cuts at its working quote; later child has no read. At the exact zero balance a fabricated later attempt is private only.",{
            "d0":plain(["p"],"go",{"go":call("d1",["nx","y"],{"0":"t"}),"nx":call("x",["z"]),"z":local("d0.p"),"y":lit("v2")}),
            "d1":nth("d1"),"x":plain(["p"],"out",{"out":lit("v1")}),"t":known_test()},2),
        T("Q38-positive-construction-then-cut","Earlier case formation has paid C=2 and is the bought sample; a later implicit test cuts. Do not roll back these paid cells.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"],{"0":"t"}),"x":["case","ch0",0,"empty"],"empty":lit("v0")}),
            "d1":plain(["p"],"ret",{"ret":local("d1.p")}),"t":known_test()},6,3,pick=["d0","x",1]),
        T("Q39-bare-head-priority","Both ordinary clone heads match; select first; neither performs a new predicate.",{
            "d0":plain(["p"],"go",{"go":call("d1",["x"]),"x":local("d0.p")}),
            "d1":loose_rules(["p"],[([con("ch0",0)],"first"),([var("x")],"second")],{"first":lit("v1"),"second":lit("v2")})},4),
    ]

if __name__=="__main__":
    starts=json.loads(Path("../inputs/reference/ocaml/b15-program-starts.json").read_text())
    pairs=build(starts)
    dest=Path(sys.argv[1] if len(sys.argv)>1 else "proposed")
    dest.mkdir(exist_ok=True)
    for d,about in pairs:
        (dest/(d["start"]+".json")).write_text(json.dumps(d,indent=2,ensure_ascii=False)+"\n")
    Path("PROPOSED-INDEX.json").write_text(json.dumps([{"id":d["start"],"goal":why,"sites":sum(len(f["sites"]) for f in d["program"]["definitions"].values())} for d,why in pairs],indent=2,ensure_ascii=False)+"\n")
    print("authored templates",len(pairs))
