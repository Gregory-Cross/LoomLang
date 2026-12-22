"""Independent controls for the new trusted-adapter runner and shrinker."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import monotonic

from freeze_cases import A,B,B8,document,primitive

HERE=Path(__file__).resolve().parent
D=HERE.parent
sys.path.insert(0,str(D))
import model
import runner
import shrinker
assert all(Path(m.__file__).resolve().parent==D for m in (model,runner,shrinker))


def pkey(d):
    return d["context"]["descriptors"]["profile"]


def basic_bytes(x):
    return json.dumps(x,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode("utf8")


def compare_model(d,o,m):
    return model.evaluate(deepcopy(d),o,mutant=m,evidence=True)


def call_pad(d):
    d=deepcopy(d)
    d["pool"]["unreferenced"]="natural",8,"11111111"
    # This becomes a genuine list at the document boundary.
    d["pool"]["unreferenced"]=list(d["pool"]["unreferenced"])
    d["program"]["definitions"]["spare"]={"parameters":["x"],"sites":{"s":["literal","unreferenced"]},"root":"s"}
    return d


def b8_rooted(d):
    p=d["pool"]
    defs=d["program"]["definitions"]
    q=[d["admissions"][h] for h in d["offered"]]
    q.extend(d["builtin_pool"])
    q.extend(n[1] for f in defs.values() for n in f["sites"].values() if n[0]=="literal")
    seen=set()
    while q:
        x=q.pop()
        if x in seen:
            continue
        seen.add(x)
        v=p[x]
        if isinstance(v,list) and v:
            if v[0]=="tuple":
                q.extend(v[1])
            if v[0]=="case":
                q.append(v[4])
    return any(p[x]==["tuple",[]] for x in seen) and any(
        isinstance(p[x],list) and len(p[x])==5 and p[x][:4]==["case","option",2,0]
        and p[p[x][4]]==["tuple",[]] for x in seen)


def deck():
    def wrong_kind_private(d):
        a=compare_model(d,"linked-exact",0)
        e=a["events"][-1]
        if not (e.get("row")=="divmod.wrong-kind" and e.get("phase")=="WorkCheck"):
            return False
        b=deepcopy(a)
        b["events"][-1]["fragments"][1]="PairCheck"
        return runner.logical_view(a)==runner.logical_view(b) and a["events"][-1]["fragments"]!=b["events"][-1]["fragments"]

    vk=primitive("shrink-kind",B8,"divmod","a","n",(7,2))
    yield "B8 private fragment on work refusal",vk,wrong_kind_private

    g=document("shrink-get",A,{"z":0,"a":7,"b":9,"c":12,"t":["tuple",["a","b","c"]],"i":2},
               {"p":["get","l","r"],"l":["literal","t"],"r":["literal","i"]},"p",grant=(7,0))
    def get_last(d):
        a,b=(compare_model(d,"ordinary",n) for n in (0,21))
        return a["events"][-1].get("subrow")=="get.inside" and runner.logical_view(a)!=runner.logical_view(b)
    yield "E3 last legal index",g,get_last

    t=document("shrink-tuple",A,{"z":0,"a":7,"b":12},
               {"p":["tuple",["l","r","s"]],"l":["literal","a"],"r":["literal","a"],"s":["literal","b"]},"p",grant=(28,10))
    def charge_duplicate(d):
        a,b=(compare_model(d,"linked-exact",n) for n in (0,7))
        return (a["projection"].get("result")==b["projection"].get("result") and
                a["events"][-1].get("row")=="tuple.form" and
                a["projection"]["selected_debit"]!=b["projection"]["selected_debit"])
    yield "E3 repeated tuple positions quote twice",t,charge_duplicate

    l=primitive("shrink-sample",A,"compare","b","c",(31,2))
    l["selection"]=["d","l",1]
    def keep_commit_sample(d):
        a,b=(compare_model(d,"linked-exact",n) for n in (0,15))
        return (
            a["projection"].get("result")==b["projection"].get("result")
            and a["projection"]["selected_debit"]==b["projection"]["selected_debit"]==[1,0]
            and a["projection"]["available"]!=b["projection"]["available"]
        )
    yield "E3 earlier selected Commit not terminal pair",l,keep_commit_sample

    x=document("shrink-size",A,{"z":0,"a":7,"b":3},
               {"p":["prim","sub",["l","r"]],"l":["literal","a"],"r":["literal","b"]},"p",grant=(34,2))
    def size_unpaid(d):
        a,b=(compare_model(d,"linked-exact",n) for n in (0,16))
        e,v=a["events"][-1],b["events"][-1]
        return (
            e.get("row")==v.get("row")=="sub.natural" and e["phase"]=="WorkCheck"
            and runner.logical_view(a)==runner.logical_view(b)
            and "AbstractSizeRead" not in e["fragments"] and "AbstractSizeRead" in v["fragments"]
        )
    yield "E3 work cut before size measurement",x,size_unpaid

    f={
        "parameters":["k"],
        "sites":{"q":["literal","a"],"r":["literal","b"]},
        "rules":[{"patterns":[["var","p"]],"body":"q"},{"patterns":[["con","A",0,[]]],"body":"r"}],
    }
    y=document("shrink-rules",B,{"z":0,"a":7,"b":3},
               {"p":["call","f",["c"]],"c":["case","A",0,"e"],"e":["tuple",[]]},"p",
               bind=[["A",1]],extra={"f":f},grant=(16,4))
    def keep_first(d):
        a,b=(compare_model(d,"ordinary",n) for n in (0,12))
        return (a["projection"].get("result") is not None and b["projection"].get("result") is not None
                and a["projection"]["result"]!=b["projection"]["result"])
    yield "E3 earlier generic rule wins over later constructor",y,keep_first


def independent_shrinks():
    rows=[]
    for name,d,predicate in deck():
        original=call_pad(d)
        profile=pkey(original)
        sent=0
        def pred(candidate):
            nonlocal sent
            sent+=1
            assert pkey(candidate)==profile
            # Check source-specific condition independent of the model's admission.
            if profile==B8:
                assert b8_rooted(candidate),candidate["start"]
            assert all(compare_model(candidate,o,0)["status"]=="classified" for o in ("ordinary","linked-exact"))
            return predicate(candidate)
        s=shrinker.shrink(original,pred,max_attempts=250)
        counts=s["invalid_candidates"]+s["duplicates_or_not_smaller"]+s["predicate_rejections"]+len(s["reductions"])
        assert counts==s["attempts"]<=250
        assert sent==s["predicate_calls"]==1+s["predicate_rejections"]+len(s["reductions"])
        assert s["initial_bytes"]==len(basic_bytes(original))
        assert s["final_bytes"]==len(basic_bytes(s["document"]))<s["initial_bytes"]
        assert s["stop"]=="transform-fixpoint" and predicate(s["document"])
        assert all(i["bytes_before"]>i["bytes_after"] for i in s["reductions"])
        assert all(n["bytes_before"]==i["bytes_after"] for i,n in zip(s["reductions"],s["reductions"][1:]))
        assert "spare" not in s["document"]["program"]["definitions"]
        rows.append({**s,"purpose":name,"profile":profile})
    name,d,_=next(iter(deck()))
    calls=[]
    s=shrinker.shrink(d,lambda c:calls.append(c) is None,max_attempts=0)
    assert s["stop"]=="attempt-cap" and s["attempts"]==0 and len(calls)==1
    s=shrinker.shrink(d,lambda c:False)
    assert s["stop"]=="initial-predicate-false" and s["predicate_calls"]==1 and not s["reductions"]
    d=deepcopy(d)
    d["program"]["definitions"]["d"]["sites"].pop("l")
    s=shrinker.shrink(d,lambda c:(_ for _ in ()).throw(AssertionError("invalid input sent to predicate")))
    assert s["stop"]=="invalid-initial" and s["predicate_calls"]==0
    d=primitive("b8-roots-required",B8,"compare","b","c",(31,2))
    d["builtin_pool"]=[]
    assert not b8_rooted(d)
    s=shrinker.shrink(d,lambda c:True,max_attempts=0)
    roots={"expected_source_status":"not-in-model-domain", "shrink_classification":s["stop"],
           "evaluated":compare_model(d,"ordinary",0)["status"], "calls":s["predicate_calls"]}
    return rows,roots


def independent_adapter():
    def argv(mode):
        return [sys.executable,"-B",str(HERE/"standin.py"),mode]
    r=document("runner-leaf",A,{"z":0},{"p":["literal","z"]},"p",grant=(2,0))
    expected={
        "right-leaf":"pass","wrong-type":"wrong","hang":"timeout","crash":"crash",
        "stdout-long":"stdout-cap","stderr-long":"stderr-cap","malformed":"malformed",
    }
    cases=[]
    for mode,k in expected.items():
        for o in ("ordinary","linked-exact"):
            got=runner.judge(r,o,argv(mode),timeout=0.25,stdout_cap=224,stderr_cap=224)
            assert got["kind"]==k,(mode,o,got)
            if mode=="stdout-long":
                assert got["stdout_bytes"]==225
            if mode=="stderr-long":
                assert got["stderr_bytes"]==225
            cases.append({"mode":mode,"observer":o,"kind":k,"stdout_bytes":got["stdout_bytes"],
                          "stderr_bytes":got["stderr_bytes"],"returncode":got["returncode"]})
    req=basic_bytes({"document":r,"observer":"ordinary"})+b"\n"
    expired=runner.run_child(argv("right-leaf"),req,deadline=monotonic()-1)
    assert expired["kind"]=="total-budget" and expired["returncode"] is None
    mix=runner.run_deck(390193,4,argv("mixed"),profile=A,timeout=0.25,seconds=12,
                        stdout_cap=224,stderr_cap=224,shrink_attempts=3)
    assert mix["status"]=="DIFFERENCES"
    assert mix["random_documents_started"]==4
    assert mix["counts"]=={"timeout":2,"crash":2,"stdout-cap":2,"wrong":2},mix["counts"]
    for kind,s in mix["first_by_kind"].items():
        assert s["classification"]["kind"]==kind
        m=s["minimization"]
        assert 0<=m["attempts"]<=3 and pkey(m["document"])==A
        assert runner.judge(m["document"],s["observer"],argv("mixed"),
                            timeout=0.25,stdout_cap=224,stderr_cap=224)["kind"]==kind
    return cases,mix


def main():
    shrinks,roots=independent_shrinks()
    transports,mixed=independent_adapter()
    binding={k:sha256((D/k).read_bytes()).hexdigest() for k in ("runner.py","shrinker.py","model.py","generator.py")}
    out={"bindings":binding,"shrinks":shrinks,"B8_unrooted_control":roots,"single_adapter":transports,"mixed_deck":mixed}
    (HERE/"RUNNER-RESULTS.json").write_text(json.dumps(out,ensure_ascii=False,indent=2,sort_keys=True)+"\n",
                                           encoding="utf8",newline="\n")
    print("Six local shrink fixpoints", [(r["profile"],r["initial_bytes"],r["final_bytes"],r["attempts"]) for r in shrinks])
    print("B8 source root control",roots)
    print("Fourteen single-adapter classifications; mixed deck counted",mixed["counts"])


if __name__=="__main__":
    main()
