"""Independent desk check of fixed B14 and source-derived finite controls.

Intentionally limited to these documents, not a production reader/evaluator.
No reference image, output capture, authored model, or CASES-MATCH is read.
"""
import json
from pathlib import Path
from collections import Counter
from copy import deepcopy

HERE = Path(__file__).resolve().parent
INPUT = HERE.parent / "q0183" / "inputs" / "reference" / "ocaml" / "b14-program-starts.json"
BUILTIN = {"option": 2, "order": 3, "truth": 2}
EMPTY = ("tuple", ())
NONE = ("case", "option", 2, 0, EMPTY)

def txt(v):
    if type(v) is int: return str(v)
    if v[0]=="tuple": return "⟨"+",".join(map(txt,v[1]))+"⟩"
    assert v[0]=="case"
    return f"{v[1]}.{v[3]}("+txt(v[4])+")"

def value(pool,k):
    e=pool[k]
    if type(e) is int:return e
    if e[0]=="tuple":return ("tuple",tuple(value(pool,x) for x in e[1]))
    assert e[0]=="case"
    return ("case",e[1],e[2],e[3],value(pool,e[4]))

def rooted(s):
    """Resolve only the acquired formats used by the fixed/proposed subset."""
    ds=s["program"]["definitions"]
    decl=dict(s["declarations"])
    overlap=set(decl)&set(BUILTIN)
    assert not overlap and len(decl)==len(s["declarations"])
    decl.update(BUILTIN)
    def chk(e):
        if type(e) is int:return False
        if e[0]=="tuple":return any(map(chk,e[1]))
        return (decl.get(e[1])!=e[2] or not 0<=e[3]<e[2] or chk(e[4]))
    faults=[]
    def pats(p,seen,d,i):
        if p[0]=="var":
            if p[1] in seen:faults.append(("admission","duplicate-head-variable",f"{d}.r{i}"))
            seen.add(p[1])
        else:
            assert p[0]=="con" and len(p[3])<=1
            if p[1] not in decl:faults.append(("admission","unknown-head-choice",f"{d}.r{i}"))
            elif p[2]>=decl[p[1]]:faults.append(("admission","head-ordinal",f"{d}.r{i}"))
            for child in p[3]:pats(child,seen,d,i)
    def bind_names(p):
        if p[0]=="var": yield p[1]
        else:
            for child in p[3]:yield from bind_names(child)
    for d,body in ds.items():
        reached=set()
        def walk(n,scopes):
            assert n not in reached,(s["start"],d,n)
            reached.add(n)
            form=body["sites"][n]
            tag=form[0]
            if tag=="local":
                if scopes.count(form[1])!=1:
                    faults.append(("document","unresolved-or-ambiguous-local",f"{d}.{n}"))
                return
            if tag=="literal":
                if chk(value(s["pool"],form[1])):
                    faults.append(("admission","literal-descriptor",f"{d}.{n}"))
                return
            if tag=="call":
                assert len(form[2])==len(ds[form[1]]["parameters"])
                for a in form[2]:walk(a,scopes)
                return
            if tag=="let":
                walk(form[1],scopes)
                walk(form[2],scopes+[f"{d}.{n}"])
                return
            if tag=="case_of":
                walk(form[1],scopes)
                for j,(_,arm) in enumerate(form[3]):
                    walk(arm,scopes+[f"{d}.{n}.b{j}"])
                if form[4] is not None:walk(form[4],scopes)
                return
            raise AssertionError((d,n,tag))
        if "rules" in body:
            if not body["rules"]:faults.append(("admission","empty-rule-list",d))
            for i,r in enumerate(body["rules"]):
                if len(r["patterns"])!=len(body["parameters"]):
                    faults.append(("admission","head-arity",f"{d}.r{i}"))
                seen=set()
                for p in r["patterns"]:pats(p,seen,d,i)
                names=sorted({x for p in r["patterns"] for x in bind_names(p)})
                walk(r["body"],[f"{d}.r{i}.{x}" for x in names])
        else:walk(body["root"],[f"{d}.{a}" for a in body["parameters"]])
        assert set(body["sites"])==reached
    [h]=s["offered"]
    if h not in s["admissions"]:faults.append(("admission","unadmitted-handle",h))
    elif chk(value(s["pool"],s["admissions"][h])):faults.append(("admission","offered-descriptor",h))
    if "W" not in s["grant"]:faults.append(("configuration","missing-W","export b"))
    if "C" not in s["grant"]:faults.append(("configuration","missing-C","export b"))
    return decl,faults

def model(s):
    decl,faults=rooted(s)
    if faults:
        assert len(faults)==1,(s["start"],faults)
        a,b,c=faults[0]
        return {"outcome":"document-error" if a=="document" else "pre-entry",
            "ground":{"class":a,"cause":b,"locus":c},"paid":0}
    class Terminal(Exception):pass
    ds=s["program"]["definitions"]
    W=s["grant"]["W"]; C=s["grant"]["C"]
    timeline=[]; matches=[]; visits=Counter(); npaid=0; assigned=set(); active=0
    bought=None
    def event(d,n,k,a,asgn=()):
        nonlocal npaid,W,bought
        assert len(timeline)<128
        visits[(d,n)]+=1
        loc=(d,n,visits[(d,n)])
        row={"site":f"{d}.{n}","visit":loc[2],"kind":k,"activation":a,"before":[W,C]}
        if k=="call":
            assert len(asgn)==len(set(asgn))
            assert None not in asgn and not assigned.intersection(asgn)
            assert all(i<=npaid for i in asgn)
            row["ordered_origins"]=list(asgn)
            assigned.update(asgn)
        timeline.append(row)
        if not W:
            row["status"]="WorkCheck"
            if k=="call":row["selection"]="unreached"
            raise Terminal({"outcome":"work-stop","site":row["site"],"visit":loc[2],"activation":a})
        W-=1; npaid+=1
        row.update({"status":"Commit","ordinal":npaid,"remaining":[W,C],"debit":[1,0]})
        if list(loc)==s["selection"]:bought=[[1,0],[W,C]]
        return npaid
    def test(p,v,trail,access,env):
        if p[0]=="var":
            env[p[1]]=v
            access.append(["bind-reference",trail,p[1],txt(v)])
            return None
        _,name,number,children=p
        access.append(["read-header",trail])
        if type(v) is int or v[0]!="case":return "not-case"
        if (v[1],v[2])!=(name,decl[name]):return "choice"
        if v[3]!=number:return "ordinal"
        access.append(["read-case-payload-after-tag",trail])
        if not children:return None if v[4]==EMPTY else "non-empty-payload"
        return test(children[0],v[4],trail+".payload",access,env)
    def invoke(d,args,a):
        body=ds[d]
        if "root" in body:
            return ev(d,body["root"],{d+"."+p:v for p,v in zip(body["parameters"],args)},a)
        entry={"definition":d,"activation":a,"args":[txt(v) for v in args],"tried":[]}
        matches.append(entry)
        for j,r in enumerate(body["rules"]):
            tentative={}; access=[]; fail=None
            for pos,(p,v) in enumerate(zip(r["patterns"],args),1):
                fail=test(p,v,f"p{pos}",access,tentative)
                if fail:break
            rec={"rule":j,"logic_access":access,"bindings":{n:txt(v) for n,v in tentative.items()}}
            entry["tried"].append(rec)
            if fail:
                rec["failure"]=[pos,fail]
                continue
            entry["selected"]=j
            env={d+f".r{j}."+n:v for n,v in tentative.items()}
            return ev(d,r["body"],env,a)
        raise Terminal({"outcome":"failure","failing_definition":d,
            "arguments":[txt(v) for v in args],"held":[]})
    def ev(d,n,env,a):
        nonlocal active
        f=ds[d]["sites"][n];tag=f[0]
        if tag=="literal":return value(s["pool"],f[1]),event(d,n,tag,a)
        if tag=="local":return env[f[1]],event(d,n,tag,a)
        if tag=="let":
            v,_=ev(d,f[1],env,a)
            return ev(d,f[2],{**env,f"{d}.{n}":v},a)
        if tag=="call":
            got=[ev(d,g,env,a) for g in f[2]]
            origin=event(d,n,"call",a,[o for _,o in got])
            active+=1
            v,_=invoke(f[1],[v for v,_ in got],active)
            return v,origin
        if tag=="case_of":
            v,_=ev(d,f[1],env,a)
            if type(v) is int or v[0]!="case" or (v[1],v[2])!=(f[2],decl[f[2]]):
                return NONE,None
            for j,(number,body) in enumerate(f[3]):
                if v[3]==number:return ev(d,body,{**env,f"{d}.{n}.b{j}":v[4]},a)
            assert f[4] is not None
            return ev(d,f[4],env,a)
        raise AssertionError((d,n,tag))
    try:
        active=1
        entry=s["program"]["entry"]
        event(entry,"ENTRY","entry",active)
        [h]=s["offered"]
        v,_=invoke(entry,[value(s["pool"],s["admissions"][h])],active)
        out={"outcome":"return","value":txt(v)}
    except Terminal as t:
        out=t.args[0]
    return dict(out,paid=npaid,remaining=[W,C],sample=bought or [[0,0],[W,C]],
                activations=active,timeline=timeline,selection_evidence=matches)

def starts():
    x=json.loads(INPUT.read_text())
    assert len(x)==43 and x[0]["start"]=="G08"
    return x

def make(s,tag,W,offer,select=None):
    r=deepcopy(s)
    r["batch"]="B14-desk-proposals"
    r["start"]=tag
    r["context"].update({"program":tag,"admission_map":tag})
    r["grant"]={"W":W,"C":0}
    r["admissions"]={"h0":offer}
    r["pool"]={"v0":0,"v1":["case","q",1,0,"v0"],"v2":["tuple",[]],
               "v3":["case","q",1,0,"v2"]}
    r["declarations"]=[["q",1]]
    r["program"]={"entry":"d0","definitions":{
        "d0":{"parameters":["p"],"sites":{"n0":["call","d1",["n1"]],
             "n1":["local","d0.p"]},"root":"n0"},
        "d1":{"parameters":["p"],"sites":{"n0":["literal","v0"]},
             "rules":[{"patterns":[["con","q",0,[]]],"body":"n0"}]}
        }}
    r["selection"]=select or ["d0","n0",1]
    return r

def controls(s):
    out=[]
    for tag,W,offer in (("C01-Nonempty-At-Call",3,"v1"),("C02-Nonempty-Funded",4,"v1"),
                        ("C03-Empty-Positive",4,"v3")):
        out.append(make(s,tag,W,offer))
    fail=make(s,"C04-Failed-Head-Discards",5,"v1")
    d0=fail["program"]["definitions"]["d0"];d1=fail["program"]["definitions"]["d1"]
    d0["sites"]["n0"][2].append("n2");d0["sites"]["n2"]=["literal","v0"]
    d1["parameters"].append("q")
    d1["rules"]=[
        {"patterns":[["con","q",0,[["var","x"]]],["con","q",0,[]]],"body":"n0"},
        {"patterns":[["var","x"],["var","y"]],"body":"n1"}]
    d1["sites"]["n1"]=["local","d1.r1.x"]
    out.append(fail)
    for tag,W in (("C05-Recursion-Second-Head",8),("C06-Recursion-Late-Cut",7),
                  ("C07-Recursion-Refused-Selected",6)):
        r=make(s,tag,W,"v3",["d1","n1",2])
        r["declarations"]=[["q",2]]
        r["pool"]={"v0":0,"v1":["case","q",2,0,"v0"],
                   "v2":["case","q",2,1,"v1"],"v3":["case","q",2,1,"v2"]}
        r["program"]["definitions"]["d1"]={
            "parameters":["p"],
            "sites":{"n0":["local","d1.r0.x"],"n1":["call","d1",["n2"]],
                     "n2":["local","d1.r1.x"]},
            "rules":[{"patterns":[["con","q",0,[["var","x"]]]],"body":"n0"},
                     {"patterns":[["con","q",1,[["var","x"]]]],"body":"n1"}]}
        out.append(r)
    both=make(s,"C08-Both-Positions-Fail",4,"v0")
    d0=both["program"]["definitions"]["d0"]; d1=both["program"]["definitions"]["d1"]
    d0["sites"]["n0"][2].append("n2");d0["sites"]["n2"]=["local","d0.p"]
    d1["parameters"].append("q");d1["rules"][0]["patterns"].append(["con","q",0,[]])
    out.append(both)
    alias=deepcopy(both);alias["start"]="C09-Aliased-Position-Witnesses"
    alias["context"].update({"program":alias["start"],"admission_map":alias["start"]})
    alias["grant"]["W"]=5;alias["selection"]=["d0","n2",1]
    d1=alias["program"]["definitions"]["d1"]
    d1["rules"][0]["patterns"]=[["var","a"],["var","b"]];d1["sites"]["n0"]=["local","d1.r0.b"]
    out.append(alias)
    dead=make(s,"C10-Dead-Rule-Still-Checked",4,"v0")
    d1=dead["program"]["definitions"]["d1"]
    d1["rules"]=[{"patterns":[["var","x"]],"body":"n0"},
                 {"patterns":[["con","q",1,[]]],"body":"n1"}]
    d1["sites"]={"n0":["local","d1.r0.x"],"n1":["literal","v0"]}
    out.append(dead)
    for tag,collide in (("C11-Ambiguous-Written-Binder",True),("C12-Distinct-Resolved-Binders",False)):
        r=make(s,tag,5,"v1")
        n="b0" if collide else "x"
        r["program"]["definitions"]["d1"]={
            "parameters":["p"],"rules":[{"patterns":[["var",n]],"body":"r0"}],
            "sites":{"r0":["case_of","n1","q",[[0,"n2"]],None],
                     "n1":["local","d1.r0."+n],"n2":["local","d1.r0.b0"]}}
        out.append(r)
    mismatch=make(s,"C13-Count-Admission-Not-Matcher",4,"v3")
    mismatch["pool"]["v3"][2]=2
    out.append(mismatch)
    return out

def synopsis(d):
    status=d["outcome"]
    if status=="return": key=d["value"]
    elif status=="failure":key=d["failing_definition"]+"("+",".join(d["arguments"])+")"
    elif status=="work-stop":key=d["site"]+"@"+str(d["visit"])
    else:key=d["ground"]["cause"]
    return [status,key,d["paid"],d.get("remaining"),d.get("sample")]

def expected():
    """Hand list over the five source cut classes and all 43 fixed starts."""
    normal={
        "G01":"2","G02":"5","G03":"5","G04":"ch1.1(2)","G05":"ch0.0(⟨⟩)",
        "G06":"2","G07":"2","G08":"ch1.0(5)","G09":"5","G10":"5","G11":"2",
        "G13":"2","G15":"5","G17":"5","G21":"2","G22":"5","G24":"5",
        "G26":"2","G27":"ch1.1(2)"}
    failed={
        "G12":("d1(ch0.1(2))",3,2),"G14":("d1(ch0.1(2),5)",4,2),
        "G16":("d1(ch0.1(ch1.1(2)))",3,2),"G18":("d1(ch0.0(⟨⟩))",3,2),
        "G19":("d1(2)",3,2),"G20":("d2(ch0.1(2))",5,2),
        "G23":("d1(ch0.1(2))",3,5),"G25":("d1(ch0.1(2))",4,4)}
    stops={
        "G28":("d0.n2@1",2),"G29":("d0.n3@1",1),"G30":("d0.n2@1",2),
        "G31":("d0.n0@1",4),"G32":("d0.n0@1",5),"G33":("d1.n1@2",5),
        "G34":("d0.n5@1",1),"G35":("d0.n5@1",2),"G36":("d1.n0@1",4)}
    rejected={
        "G37":"empty-rule-list","G38":"duplicate-head-variable","G39":"unknown-head-choice",
        "G40":"head-ordinal","G41":"head-arity","G42":"unadmitted-handle","G43":"missing-C"}
    return normal,failed,stops,rejected

def main():
    ss=starts(); result={s["start"]:model(s) for s in ss}
    normal,failed,stops,rejected=expected()
    for s in ss:
        g=s["start"];d=synopsis(result[g])
        if g in normal:e=["return",normal[g],s["grant"]["W"],[0,0],[[1,0],[0,0]]]
        elif g in failed:
            detail,n,w=failed[g];e=["failure",detail,n,[w,0],[[0,0],[w,0]]]
        elif g in stops:
            site,n=stops[g];e=["work-stop",site,n,[0,0],[[0,0],[0,0]]]
        else:e=["pre-entry",rejected[g],0,None,None]
        assert d==e,(g,d,e)
    print("Fixed source-derived hand/evaluator match:",len(result),dict(Counter(x["outcome"] for x in result.values())))
    controls_=controls(ss[0])
    aims={
        "C01-Nonempty-At-Call":["failure","d1(q.0(0))",3,[0,0],[[1,0],[0,0]]],
        "C02-Nonempty-Funded":["failure","d1(q.0(0))",3,[1,0],[[1,0],[1,0]]],
        "C03-Empty-Positive":["return","0",4,[0,0],[[1,0],[1,0]]],
        "C04-Failed-Head-Discards":["return","q.0(0)",5,[0,0],[[1,0],[1,0]]],
        "C05-Recursion-Second-Head":["return","0",8,[0,0],[[1,0],[1,0]]],
        "C06-Recursion-Late-Cut":["work-stop","d1.n0@1",7,[0,0],[[1,0],[0,0]]],
        "C07-Recursion-Refused-Selected":["work-stop","d1.n1@2",6,[0,0],[[0,0],[0,0]]],
        "C08-Both-Positions-Fail":["failure","d1(0,0)",4,[0,0],[[1,0],[0,0]]],
        "C09-Aliased-Position-Witnesses":["return","0",5,[0,0],[[1,0],[2,0]]],
        "C10-Dead-Rule-Still-Checked":["pre-entry","head-ordinal",0,None,None],
        "C11-Ambiguous-Written-Binder":["document-error","unresolved-or-ambiguous-local",0,None,None],
        "C12-Distinct-Resolved-Binders":["return","0",5,[0,0],[[1,0],[2,0]]],
        "C13-Count-Admission-Not-Matcher":["pre-entry","offered-descriptor",0,None,None]}
    new_results={}
    p=HERE/"PROPOSED-STARTS"
    p.mkdir(exist_ok=True)
    for s in controls_:
        tag=s["start"]
        d=model(s)
        assert synopsis(d)==aims[tag],(tag,synopsis(d),aims[tag])
        (p/(tag+".json")).write_text(json.dumps(s,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        new_results[tag]=d
    assert new_results["C02-Nonempty-Funded"]["selection_evidence"][0]["tried"][0]["failure"]==[1,"non-empty-payload"]
    late=new_results["C04-Failed-Head-Discards"]["selection_evidence"][0]["tried"]
    assert late[0]["bindings"]=={"x":"0"} and late[0]["failure"]==[2,"not-case"]
    assert late[1]["bindings"]=={"x":"q.0(0)","y":"0"}
    paid=new_results["C05-Recursion-Second-Head"];assert paid["activations"]==4
    assert [a["selected"] for a in paid["selection_evidence"]]==[1,1,0]
    prv=new_results["C08-Both-Positions-Fail"]["selection_evidence"][0]["tried"][0]
    assert prv["failure"]==[1,"not-case"] and prv["logic_access"]==[["read-header","p1"]]
    call=next(r for r in new_results["C09-Aliased-Position-Witnesses"]["timeline"] if r["kind"]=="call")
    assert call["ordered_origins"]==[2,3]
    packs={"fixed":result,"proposed":new_results,"scope":"value, funded/cut, visits/activations and selected sample in a finite hand-authored B14 source subset; not expected archive/native"}
    (HERE/"HAND-SCOPE-REPLAY.json").write_text(json.dumps(packs,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print("Proposed controls:",len(new_results),"; typed no-payload/late binding/repeated activation/positional witness controls CHECKED")
    print("Fixed per-start paid events:",sum(x["paid"] for x in result.values()))
if __name__=="__main__":main()
