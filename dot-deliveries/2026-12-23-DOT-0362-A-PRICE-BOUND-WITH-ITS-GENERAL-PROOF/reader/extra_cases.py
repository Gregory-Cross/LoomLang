"""Supplementary controls, authored after first implementation."""
import json,copy
cases=json.load(open("cases.json"));base=next(x["input"] for x in cases if x["name"]=="plain")
cases=[]
def add(name,status,change,causes=None):
    d=copy.deepcopy(base);change(d);cases.append(dict(name=name,input=d,status=status,causes=causes))
def setroot(d,s):d["definitions"]["main"].update(sites=s,root="a")
def analysis(sub="p"):
    return {"analysis":["case_of","subject","option",[[0,"selected"]],"fallback"],"subject":["local",sub],"selected":["literal","n"],"fallback":["literal","n"]}
add("let-body-peeling","B14-REFUSAL",lambda d:setroot(d,{"a":["length","b"],"b":["let","i","analysis"],"i":["literal","n"],**analysis("main.x")}))
add("let-init-not-peeled","ADMITTED-SUBSET",lambda d:setroot(d,{"a":["length","b"],"b":["let","analysis","finish"],"finish":["local","main.b"],**analysis("main.x")}))
def called(d):
    setroot(d,{"a":["length","b"],"b":["call","f",["c"]],"c":["local","main.x"]})
    d["definitions"]["f"]={"params":["p"],"sites":analysis("f.p"),"root":"analysis"}
add("call-not-peeled","ADMITTED-SUBSET",called)
def ruled(d,first_all_var=True):
    setroot(d,{"a":["call","f",["b"]],"b":["local","main.x"]})
    pattern=["var","x"] if first_all_var else ["con","option",0,[]]
    d["definitions"]["f"]={"params":["p"],"rules":[{"patterns":[pattern],"body":"simple"},{"patterns":[["var","y"]],"body":"bad"}],"sites":{"simple":["literal","n"],"bad":["length","analysis"],**analysis("f.r1.y")}}
add("post-cover-dead-b14","ADMITTED-SUBSET",ruled)
add("pre-cover-live-b14","B14-REFUSAL",lambda d:ruled(d,False))
add("profile-grounds-before-b14","PRE-ENTRY-ONE",lambda d:(d.update(profile="a3a-pair"),setroot(d,{"a":["length","analysis"],**analysis("main.x")})),["missing-operation-row"])
add("grant-grounds-before-b14","PRE-ENTRY-ONE",lambda d:(d.update(grant={"C":1}),setroot(d,{"a":["length","analysis"],**analysis("main.x")})),["missing-required-grant"])
add("tree-before-grant","DOCUMENT-ERROR",lambda d:(d.update(grant={}),setroot(d,{"a":["length","missing"]})))
add("zero-count-covered","ADMITTED-SUBSET",lambda d:(d.update(choices=[["z",0]], selection=["main","entry",1]),setroot(d,{"a":["case_of","b","z",[],None],"b":["local","main.x"]})))
add("zero-count-constructor","PRE-ENTRY-ONE",lambda d:(d.update(choices=[["z",0]]),setroot(d,{"a":["case","z",0,"b"],"b":["local","main.x"]})),["case-number-out-of-range"])
add("pool-cycle-offroot","DOCUMENT-ERROR",lambda d:d["pool"].update(c=["tuple",["c"]]))
add("pool-dangling-offroot","DOCUMENT-ERROR",lambda d:d["pool"].update(c=["tuple",["unavailable"]]))
add("pool-choice-offroot","ADMITTED-SUBSET",lambda d:d["pool"].update(c=["case","unbound",0,1,"n"]))
add("disconnected-cycle","DOCUMENT-ERROR",lambda d:d["definitions"]["main"]["sites"].update(b=["length","c"],c=["length","b"]))
add("scope-subject-cannot-read-branch","DOCUMENT-ERROR",lambda d:setroot(d,{"a":["case_of","b","option",[[0,"c"]],"e"],"b":["local","main.a.b0"],"c":["local","main.a.b0"],"e":["local","main.x"]}))
add("rule-param-hidden","DOCUMENT-ERROR",lambda d:d["definitions"].update(f={"params":["x"],"rules":[{"patterns":[["var","p"]],"body":"a"}],"sites":{"a":["local","f.x"]}}))
add("non-entry-entry-selection","PRE-ENTRY-ONE",lambda d:(d.update(selection=["f","entry",1]),d["definitions"].update(f={"params":[],"root":"a","sites":{"a":["literal","n"]}})),["structural-selection"])
with open("extra_cases.json","w") as f:json.dump(cases,f,indent=2)
