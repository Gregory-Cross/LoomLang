from pathlib import Path
import json,hashlib,copy
root=Path('q0304/delivery/new-docs');root.mkdir(exist_ok=True)
old=Path('workshop-base/prepared/public/compiler/m2/editions/E3')
docs=[]
def save(name,d,end,result,paid,count,why,linked=None,ordinary=None):
    d=copy.deepcopy(d); d['batch']="Dot0304";d['start']=name
    d['context']['program']="P"+name;d['context']['admission_map']="M"+name
    b=(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode()
    (root/(name+'.json')).write_bytes(b)
    docs.append(dict(id=name,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),outcome=end,result=result,
                     paid=paid,paid_events=count,linked=linked,ordinary=ordinary,reason=why))
def base():
    return dict(batch="Dot0304",start="x",context={"admission":"A0","admission_map":"M0","build":"B0","descriptors":{"canonical":"K0","hash":"H0","profile":"a3b-pair"},"export":"b","program":"P0","schedule":"no-external-interruption","scope":"serial-root"},
        pool={"e":["tuple",[]],"n":["case","option",2,0,"e"],"v0":0},
        admissions={"h0":"v0"},offered=["h0"],grant={"W":2,"C":0},declarations=[],builtin_pool=["e","n"],
        program={"entry":"d","definitions":{"d":{"parameters":["p"],"root":"out","sites":{"out":["literal","v0"]}}}},
        selection=["d","out",1])
def simple(): return base()
def fresh(name,modify,ending,why):
    d=base();modify(d);save(name,d,ending,None,[0,0],0,why)
# Exact named four gaps.
d=json.loads((old/'prices/Inside-F.json').read_bytes())
d["pool"]={"e":["tuple",[]],"none":["case","option",2,0,"e"],"t":["tuple",["v0","v1"]],"v0":0,"v1":1}
d["declarations"]=[]
save("N01-preceding-get",d,"return",1,[6,0],4,"E3-b get index 1 picks distinct second field; entry and two reads pay 3, get 3.",[[3,0],[0,0]])
d=base();d["grant"]={"W":4,"C":0};d["pool"]["a0"]=["case","a",1,0,"e"];d["admissions"]["h0"]="a0";d["declarations"]=[["a",1]]
d["program"]["definitions"]["d"]={"parameters":["p"],"root":"call","sites":{"call":["call","f",["arg"]],"arg":["local","d.p"]}}
d["program"]["definitions"]["f"]={"parameters":["p"],"rules":[{"patterns":[["con","a",0,[]]],"body":"out"}],"sites":{"out":["literal","v0"]}}
d["selection"]=["d","call",1]
save("N02-empty-content",d,"return",0,[4,0],4,"E3-c head empty payload tests shape, even rooted named empty; four unit events.",[[1,0],[1,0]])
d=base();d["pool"]["v1"]=1;d["pool"]["a0"]=["case","a",1,0,"e"];d["admissions"]["h0"]="v1";d["declarations"]=[["a",1]]
d["grant"]={"W":6,"C":0};d["program"]["definitions"]["d"]={"parameters":["p"],"root":"again","sites":{"again":["call","f",["arg"]],"arg":["local","d.p"]}}
d["program"]["definitions"]["f"]={"parameters":["p"],"rules":[{"patterns":[["con","a",0,[]]],"body":"done"},{"patterns":[["var","x"]],"body":"again"}],"sites":{"done":["literal","v1"],"again":["call","f",["arg"]],"arg":["literal","a0"]}}
d["selection"]=["f","again",1]
save("N03-self-restart",d,"return",1,[6,0],6,"E3-c first invocation chooses rule1, then self call on a.0(empty) tests rule0 anew; six unit events.",[[1,0],[1,0]])
same=copy.deepcopy(d);same["selection"]=["d","again",1]
save("N04-selection-definition",same,"return",1,[6,0],6,"Same occurrence name in distinct definitions; select d.again, event 3 not f.again event 5.",[[1,0],[3,0]])
t=json.loads((old/'derived/T4.json').read_bytes());t["selection"]=["d","again",1]
save("N05-selection-first-visit",t,"return",0,[12,0],12,"d.again first visit commits at prefix 5, remaining 7; second at prefix 9.",[[1,0],[7,0]])
# Public scheduled boundaries (E3-h), with exact reference-funded prefixes.
g=json.loads((old/'mixed/G28.json').read_bytes())
for i,(stage,paid,count,sample) in enumerate([("before-quote",[2,0],2,[[0,0],[18,10]]),("hold",[2,0],2,[[0,0],[18,10]]),("commit",[6,2],3,[[0,0],[14,8]])],6):
 d=copy.deepcopy(g);d["context"]["schedule"]={"selection":["d","n1",1],"after":stage,"cause":"timer"}
 save(f"N{i:02}-inner-{stage}",d,"host",None,paid,count,"E3-h interrupted inner case at selected phase; outer occurrence unreached.",sample)
for i,(stage,paid,count) in enumerate([("before-quote",[8,0],8),("hold",[8,0],8),("commit",[9,0],9)],9):
 d=copy.deepcopy(t);d["context"]["schedule"]={"selection":["d","again",2],"after":stage,"cause":"timer"}
 save(f"N{i:02}-visit2-{stage}",d,"host",None,paid,count,"E3-h second recursive call after the earlier selected sample; prior prefix 8 or paid ninth.",[[1,0],[7,0]])
d=copy.deepcopy(same);d["context"]["schedule"]={"selection":["f","again",1],"after":"before-quote","cause":"timer"}
save("N12-scheduled-definition",d,"host",None,[4,0],4,"Target f.again not d.again; 4 prior unit payments; selected d.again retained.",[[1,0],[3,0]])
d=copy.deepcopy(g);d["selection"]=["d","entry",1]
save("N13-entry-sample",d,"return","a.0(a.1(2))",[9,4],4,"Selected entry sample differs from all later events.",[[1,0],[19,10]])
# Syntax/ground candidates with a separately predicted no-entry reason.
fresh("N14-empty-param",lambda d:d["program"]["definitions"]["d"].update(parameters=[""]),"tool-error","E3-a parameter names nonempty")
fresh("N15-dot-param",lambda d:d["program"]["definitions"]["d"].update(parameters=["p.q"]),"tool-error","PI binder names contain no dot")
fresh("N16-entry-param",lambda d:d["program"]["definitions"]["d"].update(parameters=["entry"]),"tool-error","E3-a reserves parameter name entry")
fresh("N17-entry-site",lambda d:d["program"]["definitions"]["d"].update(root="entry",sites={"entry":["literal","v0"]}),"tool-error","E3-a reserves occurrence entry")
fresh("N18-disconnected",lambda d:d["program"]["definitions"]["d"]["sites"].update(extra=["literal","v0"]),"tool-error","E3-a resolve all written sites, disconnected invalid")
fresh("N19-duplicate-param",lambda d:d["program"]["definitions"].update(f={"parameters":["p","p"],"root":"x","sites":{"x":["literal","v0"]}}),"tool-error","E3-a distinct parameters even uncalled")
fresh("N20-missing-C",lambda d:d["grant"].pop("C"),"pre-entry","E3-a missing construction grant produces configuration ground")
fresh("N21-builtin-redeclared",lambda d:d.update(declarations=[["option",2]]),"pre-entry","E3-a built-in declaration is single ground")
fresh("N22-duplicate-choice",lambda d:d.update(declarations=[["a",1],["a",1]]),"pre-entry","E3-a duplicate declaration is single ground")
def case_modify(d,choice,ordinal,decl):
    d["declarations"]=decl;d["program"]["definitions"]["d"]={"parameters":["p"],"root":"out","sites":{"out":["case",choice,ordinal,"payload"],"payload":["literal","e"]}}
fresh("N23-unknown-constructor",lambda d:case_modify(d,"a",0,[]),"pre-entry","E3-a undeclared written constructor")
fresh("N24-bad-ordinal",lambda d:case_modify(d,"a",1,[["a",1]]),"pre-entry","E3-a constructor ordinal equals count")
def pattern_modify(d,p,decl,params=["p"]):
    d["declarations"]=decl;d["program"]["definitions"]["f"]={"parameters":params,"rules":[{"patterns":p,"body":"x"}],"sites":{"x":["literal","v0"]}}
fresh("N25-head-arity",lambda d:pattern_modify(d,[],[]),"pre-entry","E3-a head pattern vector count mismatch")
fresh("N26-duplicate-var",lambda d:pattern_modify(d,[["var","x"],["var","x"]],[],["p","q"]),"pre-entry","E3-a repeat variable in head")
fresh("N27-pattern-choice",lambda d:pattern_modify(d,[["con","a",0,[]]],[]),"pre-entry","E3-a unknown pattern choice")
fresh("N28-pattern-ordinal",lambda d:pattern_modify(d,[["con","a",1,[]]],[["a",1]]),"pre-entry","E3-a invalid pattern alternative")
fresh("N29-nested-pattern",lambda d:pattern_modify(d,[["con","a",0,[["con","b",0,[]]]]],[["a",1]]),"pre-entry","E3-a recursively validate nested constructor even in uncalled f")
fresh("N30-empty-rule",lambda d:d["program"]["definitions"].update(f={"parameters":["p"],"rules":[],"sites":{}}),"pre-entry","E3-a empty ruled definition")
for name,selection in [("N31-selection-zero",["d","out",0]),("N32-selection-missing",["d","absent",1])]:
 d=base();d["selection"]=selection
 save(name,d,"pre-entry",None,[0,0],0,"Linked selection invalid; ordinary ignores observer selection.",ordinary=dict(outcome="return",result=0,paid=[2,0],paid_events=2))
def natural_len(d):
 d["pool"]["t"]=["tuple",["v0","v0","v0"]];d["admissions"]["h0"]="t";d["grant"]={"W":5,"C":2}
 d["program"]["definitions"]["d"]={"parameters":["p"],"root":"out","sites":{"out":["length","arg"],"arg":["local","d.p"]}}
d=base();natural_len(d)
save("N33-length-three",d,"return",3,[5,2],3,"Length arity 3 needs 2 digits; entry/read 2 and length (3,2).",[[3,2],[0,0]])
# Specific range/choice ground controls.
def root_case(d,choice,count,ordinal,decl):
 d["declarations"]=decl;d["pool"]["a0"]=["case",choice,count,ordinal,"e"];d["admissions"]["h0"]="a0"
fresh("N34-root-unknown",lambda d:root_case(d,"a",1,0,[]),"pre-entry","E3-a rooted undeclared choice")
fresh("N35-root-count",lambda d:root_case(d,"a",2,0,[["a",1]]),"pre-entry","E3-a rooted descriptor count mismatch")
fresh("N36-root-ordinal",lambda d:root_case(d,"a",1,1,[["a",1]]),"pre-entry","E3-a rooted alternative equals count")
def analysis(d,branches,otherwise,decl=[["a",2]]):
 d["declarations"]=decl
 d["program"]["definitions"]["d"]={"parameters":["p"],"root":"out","sites":{"out":["case_of","sub","a",branches,otherwise],"sub":["local","d.p"]}}
 for _,s in branches: d["program"]["definitions"]["d"]["sites"][s]=["literal","v0"]
 if otherwise: d["program"]["definitions"]["d"]["sites"][otherwise]=["literal","v0"]
fresh("N37-analysis-coverage",lambda d:analysis(d,[[0,"one"]],None),"pre-entry","E3-a incomplete coverage with no else")
fresh("N38-analysis-duplicate",lambda d:analysis(d,[[0,"one"],[0,"two"]],"else"),"pre-entry","E3-a one duplicated branch number")
fresh("N39-analysis-range",lambda d:analysis(d,[[2,"one"]],"else"),"pre-entry","E3-a branch ordinal equals choice count")
fresh("N40-analysis-choice",lambda d:analysis(d,[[0,"one"]],"else",[]),"pre-entry","E3-a analysis names unknown choice")
# More exact terminal and price controls.
d=base();d["program"]["definitions"]["d"]={"parameters":["p"],"root":"out","sites":{"out":["tuple",["l","r"]],"l":["literal","v0"],"r":["literal","v1"]}};d["pool"]["v1"]=1;d["grant"]={"W":8,"C":3}
save("N41-distinct-tuple",d,"return","⟨0,1⟩",[8,3],4,"Entry and two literal reads cost 3; tuple work 1+1+2+1=5, C=3.",[[5,3],[0,0]])
d=copy.deepcopy(g);d["context"]["schedule"]={"selection":["d","n1",2],"after":"hold","cause":"timer"}
save("N42-unreached-schedule",d,"return","a.0(a.1(2))",[9,4],4,"Target second visit of singly reached inner constructor never occurs.",[[3,2],[11,6]])
(droot:=root.parent/"NEW-PREDICTIONS.json").write_text(json.dumps(docs,indent=2,ensure_ascii=False)+"\n")
print(len(docs))
