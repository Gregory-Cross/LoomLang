"""Manually expected, normalized source-clause pair cases. No target documents."""
from copy import deepcopy as cp
import json
from pathlib import Path
from desk_model import classify,node
HERE=Path(__file__).resolve().parent
def loc(id="r",binder="E.x"): return node("local",id,binder=binder)
def lit(id,label="v"): return node("literal",id,label=label)
def base():
    return dict(label="",route="a3b-pair",export="b",scope="serial-root",
      grant={"W":10,"C":10},offered=["h"],admitted={"h":"v"},declarations=[],
      definitions={"E":{"params":["x"],"root":loc()}},entry="E",
      catalogue={"v":1},reserved=[],selection=["E","entry",1],
      schedule="no-external-interruption")
def defn(d,f,params,root): d["definitions"][f]={"params":params,"root":root}
def ruledef(d,params,pats,body): d["definitions"]["F"]={"params":params,"rules":[{"patterns":pats,"body":body}]}
def var(x): return {"op":"var","name":x}
def analysis(id="a",choice="option",branches=None,els=None):
    return node("analysis",id,choice=choice,subject=loc(id+"s"),branches=branches or [],**{"else":els})
def pair(id,ref,healthy,fault,cause,kind="pre-entry",obs="linked-exact",count=None):
    pairs.append({"id":id,"source":ref,"good":cp(healthy),"fault":cp(fault),
        "observer":obs,"expected_good":"admitted","expected_kind":kind,
        "expected_cause":cause,"expected_count":count})
pairs=[]; controls=[]; overlaps=[]
def control(id,ref,d,obs="linked-exact"):
    controls.append({"id":id,"source":ref,"model":cp(d),"observer":obs,"expected":"admitted"})
def overlap(id,ref,d,kind,count=None,obs="linked-exact"):
    overlaps.append({"id":id,"source":ref,"model":cp(d),"observer":obs,"expected_kind":kind,"expected_count":count})
# C03/C05 document shape.
g=base(); d=cp(g); del d["reserved"]; pair("P01","E3 11; PI 114",g,d,"desk-top-shape","document")
d=cp(g); d["rule_mode"]="guard-free-first-match"; pair("P02","E3 11; PI 114",g,d,"desk-top-shape","document")
d=cp(g); d["export"]="other"; pair("P03","E3 11; PI 114",g,d,"export","document")
d=cp(g); d["scope"]="other"; pair("P04","E3 11; PI 114",g,d,"scope","document")
d=cp(g); d["offered"]=[]; pair("P05","E3 11; PI 114",g,d,"offered-arity","document")
g=base(); g["definitions"]["E"]["root"]=lit("r"); d=cp(g); d["definitions"]["E"]["params"]=["x","y"]; pair("P06","E3 11; PI 114",g,d,"plain-unary-entry","document")
d=cp(base()); d["grant"]["X"]=1; pair("P07","E3 11; PI 18",base(),d,"grant-members","document")
# C04/C08 naming and arity.
g=base(); g["declarations"]=[["ok",0]]; d=cp(g); d["declarations"][0][0]="ok."; pair("P08","E3 15; PI 32",g,d,"choice-spelling","document")
g=base(); g["definitions"]["E"]={"params":["x"],"root":lit("r")}; d=cp(g); d["definitions"]["E"]["params"]=["entry"]; pair("P09","E3 15; PI 56",g,d,"parameter-spelling","document")
d=cp(g); d["definitions"]["E"]["params"]=[""]; pair("P10","E3 15; PI 56",g,d,"parameter-spelling","document")
g=base(); d=cp(g); d["definitions"]["E"]["root"]["binder"]="E.y"; pair("P11","E3 15; PI 56",g,d,"binder-unique-in-scope","document")
g=base(); defn(g,"F",["a","b"],lit("r")); d=cp(g); d["definitions"]["F"]["params"]=["a","a"]; pair("P12","E3 15; PI 56",g,d,"distinct-parameters","document")
g=base(); defn(g,"F",["z"],lit("r")); g["definitions"]["E"]["root"]=node("call","r",target="F",args=[loc("a")]); d=cp(g); d["definitions"]["E"]["root"]["args"].append(lit("b")); pair("P13","E3 15; PI 56",g,d,"positive-call-arity","document")
g=base(); ruledef(g,["x"],[var("y")],loc("r","F.r0.y")); d=cp(g); d["definitions"]["F"]["rules"][0]["body"]["binder"]="F.x"; pair("P14","E3 15; PI 56",g,d,"binder-unique-in-scope","document")
g=base(); g["definitions"]["E"]["root"]=node("prim","r",operator="add",left=loc("a"),right=lit("b")); d=cp(g); d["definitions"]["E"]["root"]["operator"]="divmod"; pair("P15","E3 11,15; PI 118",g,d,"primitive-spelling","document")
# Grounds.
g=base(); d=cp(g); del d["grant"]["W"]; pair("P16","E3 81,102",g,d,"missing-required-grant")
d=cp(g); d["grant"]={}; pair("P17","E3 81,102",g,d,"missing-required-grant")
d=cp(g); d["selection"]=["E","entry",0]; pair("P18","E3 82,102",g,d,"visit-zero"); control("U01","E3 102 ordinary ignores visit",d,"ordinary")
d=cp(g); d["selection"]=["unknown","entry",1]; pair("P19","E3 83,102",g,d,"unknown-occurrence"); control("U02","E3 102 ordinary ignores identity",d,"ordinary")
g=base(); g["definitions"]["E"]["root"]=node("let","l",init=lit("init"),body=loc("r","E.l")); d=cp(g); d["selection"]=["E","l",1]; pair("P20","E3 84,102",g,d,"structural-selection"); control("U03","E3 102 ordinary structural choice",d,"ordinary")
g=base(); d=cp(g); d["admitted"]={}; pair("P21","E3 85,102",g,d,"unadmitted-handle")
g=base(); d=cp(g); d["declarations"]=[["option",2]]; pair("P22","E3 86,104",g,d,"built-in-choice-redeclared")
g=base(); g["declarations"]=[["alpha",2]]; d=cp(g); d["declarations"].append(["alpha",2]); pair("P23","E3 86,104",g,d,"duplicate-choice-declaration")
g=base(); g["declarations"]=[["alpha",2]]; g["catalogue"]["v"]={"choice":"alpha","count":2}; d=cp(g); d["declarations"]=[["alpha",3]]; pair("P24","E3 87,104",g,d,"choice-descriptor-outside-program")
g=base(); g["definitions"]["E"]["root"]=node("case","r",choice="option",alt=0,payload=loc("p")); d=cp(g); d["definitions"]["E"]["root"]["choice"]="other"; pair("P25","E3 88,106",g,d,"undeclared-choice")
g=base(); g["definitions"]["E"]["root"]=analysis(els=lit("e")); d=cp(g); d["definitions"]["E"]["root"]["choice"]="other"; pair("P26","E3 90,106",g,d,"undeclared-analysis-choice")
g=base(); g["definitions"]["E"]["root"]=analysis(branches=[(0,lit("a0")),(1,lit("a1"))],els=lit("e")); d=cp(g); d["definitions"]["E"]["root"]["branches"][1]=(0,lit("a1")); pair("P27","E3 91,106",g,d,"duplicate-branch-number")
g=base(); g["definitions"]["E"]["root"]=analysis(branches=[(0,lit("a0")),(1,lit("a1"))]); d=cp(g); d["definitions"]["E"]["root"]["branches"].pop(); pair("P28","E3 92,106",g,d,"incomplete-case-coverage")
g=base(); ruledef(g,["x"],[var("y")],loc("r","F.r0.y")); d=cp(g); d["definitions"]["F"]["rules"]=[]; pair("P29","E3 93,106",g,d,"empty-rule-definition")
g=base(); ruledef(g,["x"],[var("a")],lit("r")); d=cp(g); d["definitions"]["F"]["rules"][0]["patterns"].append(var("b")); pair("P30","E3 94,106",g,d,"rule-head-arity")
g=base(); ruledef(g,["x","y"],[var("a"),var("b")],loc("r","F.r0.a")); d=cp(g); d["definitions"]["F"]["rules"][0]["patterns"][1]=var("a"); pair("P31","E3 95,106",g,d,"duplicate-pattern-variable")
g=base(); ruledef(g,["x"],[{"op":"con","choice":"option","alt":0}],lit("r")); d=cp(g); d["definitions"]["F"]["rules"][0]["patterns"][0]["choice"]="other"; pair("P32","E3 96,106",g,d,"undeclared-pattern-choice")
g=base(); defn(g,"F",["x"],node("analysis","a",choice="option",subject=loc("s","F.x"),branches=[],**{"else":lit("e")})); d=cp(g); d["route"]="a3a-pair"; pair("P33","E3 98,106",g,d,"missing-operation-row")
g=base(); ruledef(g,["x"],[var("y")],loc("r","F.r0.y")); d=cp(g); d["route"]="a3a-pair"; pair("P34","E3 98,106",g,d,"missing-operation-row")
# Scheduling and B14 (semantic, ordinary AST).
g=base(); g["schedule"]={"selection":["E","r",1],"after":"hold","cause":"desk"}; d=cp(g); d["schedule"]["after"]="later"; pair("P35","E3 120; PI 128",g,d,"schedule-contract","document")
d=cp(g); d["schedule"]["selection"]=["E","r",0]; pair("P36","E3 120",g,d,"schedule-contract","document")
g=base(); g["definitions"]["E"]["root"]=node("length","r",subject=loc("s")); d=cp(g); d["definitions"]["E"]["root"]["subject"]=analysis(els=lit("e")); pair("P37","E3 112",g,d,None,"B14")
g=base(); g["definitions"]["E"]["root"]=node("length","r",subject=node("let","l",init=lit("i"),body=loc("s","E.l"))); d=cp(g); d["definitions"]["E"]["root"]["subject"]["body"]=analysis(els=lit("e")); pair("P38","E3 112",g,d,None,"B14")
# Healthy unusual controls (ordinary desk mode).
g=base(); g["grant"]={"W":0,"C":0}; control("U04","E3 102 zero present",g)
g=base(); g["selection"]=["E","r",19]; control("U05","E3 102 valid visit need not reach",g)
g=base(); g["offered"]=[""]; g["admitted"]={"":"v"}; control("U06","E3 15 empty handle",g)
g=base(); g["catalogue"]={"":1}; g["admitted"]={"h":""}; control("U07","E3 15 empty label",g)
g=base(); g["declarations"]=[["",0]]; control("U08","E3 15 empty declared choice",g)
g=base(); g["declarations"]=[["x",0]]; g["definitions"]["E"]["root"]=analysis(choice="x"); control("U09","E3 106 zero count coverage",g)
g=base(); g["definitions"]["E"]["root"]=node("tuple","r",fields=[]); control("U10","E3 47 empty tuple",g)
g=base(); g["definitions"]["E"]["root"]=node("prim","r",operator="sub",left=loc("s"),right=loc("s"),repeat=True); control("U11","E3 15 repeated prim position",g)
g=base(); g["declarations"]=[["é",1],["e\u0301",1]]; control("U12","PI 18 preserved normalization",g)
g=base(); g["declarations"]=[["»,λ",1]]; g["declarations"][0][0]="λ »"; control("U13","PI 18; E3 15 Unicode scalar names",g)
g=base(); g["catalogue"]["unrooted"]=7; control("U14","E3 13 healthy off-root value",g)
g=base(); g["reserved"]=["v","v"]; control("U15","E3 13,104 repeated root paths",g)
g=base(); g["schedule"]={"selection":["E","r",19],"after":"commit","cause":"never-reached"}; control("U16","E3 120 latent legal hook",g)
g=base(); g["schedule"]={"selection":["E","entry",1],"after":"before-quote","cause":"stop"}; control("U17","E3 120 different observer selection",g)
g=base(); defn(g,"F",["a","b"],lit("r")); control("U18","E3 15 unused positive arity",g)
g=base(); ruledef(g,["x"],[var("y")],loc("r","F.r0.y")); g["definitions"]["F"]["rules"].append({"patterns":[var("y")],"body":loc("r1","F.r1.y")}); control("U19","E3 106 variable scope restarts per head",g)
g=base(); g["route"]="a3a-pair"; control("U20","E3 9 ordinary profile",g)
g=base(); g["label"]=""; control("U21","E3 15 empty batch/start label abstraction",g)
# Explicit precedence and exact count tests.
d=cp(pairs[15]["fault"]); d["scope"]="other"; overlap("X01","E3 75 document before missing grant",d,"document")
d=base(); d["grant"]={}; d["selection"]=["unknown","entry",0]; overlap("X02","E3 102 independent selection/visit and grant",d,"multi",3)
d=base(); d["selection"]=["unknown","entry",0]; overlap("X03","E3 102 ordinary ignores semantic selection",d,"admitted",None,"ordinary")
d=base(); d["declarations"]=[["x",1],["x",1]]; d["definitions"]["E"]["root"]=analysis(choice="x",branches=[(0,lit("a0")),(0,lit("a1"))]); overlap("X04","E3 104,106 unresolved count suppresses coverage; duplicate branch independent",d,"multi",2)
d=base(); d["declarations"]=[["option",2],["option",2]]; overlap("X05","E3 104 built-in redeclaration and repeat separately",d,"multi",3)
d=cp(pairs[-2]["fault"]); d["grant"]={"W":1}; overlap("X06","E3 108,112 sole ground before screen",d,"pre-entry")
d=cp(pairs[-2]["fault"]); d["route"]="a3a-pair"; overlap("X07","E3 106,108 missing analysis row before screen",d,"pre-entry")
d=base(); ruledef(d,["x"],[var("a"),var("a")],lit("r")); overlap("X08","E3 106 head arity and repeated variable independent",d,"multi",2)
d=base(); d["catalogue"]["v"]={"choice":"other","count":1}; d["reserved"]=["v"]; overlap("X09","E3 104 path multiplicity",d,"multi",2)
d=base(); d["scope"]="other"; d["export"]="other"; overlap("X10","E3 75 document refusal; internal diagnostic priority open",d,"document")
def main():
    rows=[]; checks=0
    for p in pairs:
        good=classify(p["good"],p["observer"]); actual=classify(p["fault"],p["observer"])
        assert good["kind"]==p["expected_good"],(p["id"],"good",good)
        assert actual["kind"]==p["expected_kind"],(p["id"],actual)
        if actual["kind"]=="pre-entry": assert actual["ground"]["cause"]==p["expected_cause"],(p["id"],actual)
        elif actual["kind"]=="document": assert actual["reasons"]==[p["expected_cause"]],(p["id"],actual)
        checks+=2; rows.append({"id":p["id"],"good":good,"fault":actual})
    for u in controls:
        actual=classify(u["model"],u["observer"]); assert actual["kind"]==u["expected"],(u["id"],actual)
        checks+=1; rows.append({"id":u["id"],"actual":actual})
    for x in overlaps:
        actual=classify(x["model"],x["observer"]); assert actual["kind"]==x["expected_kind"],(x["id"],actual)
        if x["expected_count"] is not None: assert actual["count"]==x["expected_count"],(x["id"],actual)
        checks+=1; rows.append({"id":x["id"],"actual":actual})
    (HERE/"DESK-CASES.json").write_text(json.dumps({"pairs":pairs,"controls":controls,"overlaps":overlaps},ensure_ascii=False,indent=2)+"\n")
    (HERE/"DESK-RESULTS.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2)+"\n")
    print(f"{len(pairs)} pairs, {len(controls)} healthy unusual controls, {len(overlaps)} precedence contrasts, {checks} expected decisions matched.")
if __name__=="__main__": main()
