"""Cross-check previously frozen hand expectations against this card's new paper writer.
This imports only the new authored writer, not the repository's old implementation.
"""
import json
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from writer import run, byte_line

def load(name):
    return json.loads((HERE/"proposed"/(name+".json")).read_text(encoding="utf-8"))

def projection(r):
    return r["projection"]["projection"]

def select(r):
    p=projection(r)
    return [p["selected_debit"],p["available"]]

def event(r,site,visit=1,kind=None):
    found=[x for x in r["records"] if x["site"]==site and x["visit"]==visit
           and (kind is None or x["event"]==kind)]
    assert len(found)==1, (site,visit,kind,found)
    return found[0]

def phases(e,kinds):
    assert [x["kind"] for x in e["fragments"]]==kinds
    assert all("replaces" not in x for x in e["fragments"] if x["kind"]=="FullHold")

def paid(r,n,tot,available):
    assert (r["outcome"],r["commits"],r["paid"],r["available"])==("return",n,tot,available)

def refused(e,axis,phase,before,prefix):
    assert set(e["terminal"])=={"refusal"}
    assert e["terminal"]["refusal"]["axis"]==axis and e["terminal"]["refusal"]["phase"]==phase
    assert e["event_debit"]==[0,0] and e["available_before"]==e["available_after"]==before
    assert e["committed_prefix"]==prefix and not e["holds"] and not e["release"]

def proposal_pair(d,w,c):
    x=json.loads(json.dumps(d))
    x["grant"]={"W":w,"C":c}
    return x

def main():
    source=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else HERE.parent.parent/"inputs"
    deck=json.loads((source/"compiler/m2/editions/E3/byte-cases.json").read_bytes())
    names=sorted(p.stem for p in (HERE/"proposed").glob("*.json"))
    assert len(names)==12
    bounds={x:run(load(x),"linked-exact") for x in names}
    ordinary={x:run(load(x),"ordinary") for x in names}
    # Both observer purchases have identical logical execution modulo copied
    # observer names. Projection is checked independently below.
    for name in names:
        l,o=bounds[name],ordinary[name]
        for k in ("commits","paid","available","assignments","formed_misses","outcome"):
            assert l[k]==o[k], (name,k)
        assert "selected_debit" not in projection(o) and "available" not in projection(o)
        assert [{k:v for k,v in e.items() if k!="observer"} for e in l["records"]]==[
                {k:v for k,v in e.items() if k!="observer"} for e in o["records"]]
    T=bounds["H1-paid-tuple"]
    paid(T,3,[5,2],[0,0])
    e=event(T,"d.n0")
    assert e["committed_prefix"]==2 and e["available_before"]==[3,2] and e["requested"]==[3,2]
    phases(e,["Quote","PairCheck","FullHold","Stage","Commit"])
    k=e["fragments"][1]
    assert k["work_affordable"] and k["construction_affordable"]
    x=e["obtained_positions"][0]
    assert x["position"]==1 and x["paid_event"]==2 and x["origin"]["site"]=="d.n1"
    assert x["contribution"]["amount"]==1
    c=e["terminal"]["commit"]
    assert c["ord"]==3 and c["reference"]==["formed",1] and c["interned"] is False
    assert c["debit"]==[3,2] and c["available"]==[0,0] and not e["release"]
    assert T["formed_misses"]==1 and select(T)==[[3,2],[0,0]]
    assert "meaning_manifest" not in e["start_context"]
    R=bounds["H1-repeat-tuple"]
    paid(R,5,[9,4],[0,0])
    z=[event(R,"d."+s) for s in ("t1","t2")]
    assert [(x["event_debit"],x["available_after"]) for x in z]==[([3,2],[4,2]),([3,2],[0,0])]
    assert [x["terminal"]["commit"]["interned"] for x in z]==[False,True]
    assert [x["terminal"]["commit"]["reference"] for x in z]==[["formed",1]]*2
    print("H1 paid formation, ordered slot origin and same-content hit independently match")

    for n,C,ok,deficit in (("H2-work-refused",2,True,0),("H2-both-short",1,False,1)):
        R=bounds[n]
        e=event(R,"d.n0")
        refused(e,"work","PairCheck",[23,C],3)
        phases(e,["Quote","PairCheck"])
        w=e["fragments"][-1]
        assert e["requested"]==[24,2] and w["work_deficit"]==1 and w["work_affordable"] is False
        assert w["construction_affordable"] is ok and w["construction_deficit"]==deficit
        assert [x["paid_event"] for x in e["obtained_positions"]]==[2,3]
        assert [x["origin"]["visit"] for x in e["obtained_positions"]]==[1,2]
        assert "digit_inspection" not in w and select(R)==[[0,0],[23,C]]
    assert projection(ordinary["H2-work-refused"])==projection(ordinary["H2-both-short"])
    R=bounds["H2-paid"]
    paid(R,4,[27,2],[0,0])
    e=event(R,"d.n0")
    phases(e,["Quote","PairCheck","FullHold","Stage","Commit"])
    c=e["terminal"]["commit"]
    assert c["digit_inspection"]==[[0,1,1]] and c["alternative"]==1
    print("H2 both affordability variants and the one-unit funded Compare companion match")

    R=bounds["H3-unmatched"]
    assert R["outcome"]=="failure" and R["paid"]==[3,0] and R["commits"]==3
    assert projection(R)["failure"]=={"held":[],"payload":{"definition":"f","arguments":[1]}}
    assert R["records"][-2]["event"]=="call" and R["records"][-1]["event"]=="rule-selection"
    e=R["records"][-1]
    assert e["selection"]=="unmatched" and e["callee"]=="f" and e["callee_activation"]!=e["activation"]
    assert e["call_paid_event"]==3
    x=e["rejected"][0]
    assert x["rule"]==0 and x["parameter_position"]==1 and x["discarded"]=={}
    assert x["tests"][0]["payload_depth"]==0 and x["tests"][0]["actual_kind"]=="natural"
    assert x["tests"][0]["slot_reads"]==[]
    assert e["arguments"][0]["paid_event"]==2 and select(R)==[[1,0],[0,0]]
    assert e["start_context"]["meaning_manifest"]=={
        "head_coverage":{"f":"coverage-unestablished"},"possible_effects":["unmatched-call"]}
    U=bounds["H3-call-unfunded"]
    assert U["outcome"]=="cut" and U["records"][-1]["selection"]=="unreached" and U["commits"]==2
    assert U["assignments"]==1 and "failure" not in projection(U)
    S=bounds["H3-scheduled-hold"]
    assert S["outcome"]=="scheduled" and not any(x["event"]=="rule-selection" for x in S["records"])
    print("H3 paid unmatched, work-refused ready call, and scheduled call are distinct")

    P=next(x for x in deck["interruptions"] if x["offer"]["start"]=="Stop11")
    R=run(P["offer"],"linked-exact")
    e=event(R,"d.n0")
    phases(e,["Quote","PairCheck","FullHold","HostStop","Release"])
    assert e["release"]==[[3,2]] and list(e["terminal"])==["stop"]
    assert e["terminal"]["stop"]==P["terminal_stop"] and R["commits"]==2
    assert e["outstanding_final"]==[0,0] and e["event_debit"]==[0,0]
    texts=(HERE/"HAND.md").read_text(encoding="utf-8").split("~~~json")
    assert len(texts)==3
    exact_sub,exact_projection=[z.split("~~~",1)[0].strip()+"\n" for z in texts[1:]]
    canonical=lambda x:(json.dumps(x,ensure_ascii=False,separators=(",",":"),sort_keys=True)+"\n").encode()
    assert canonical(e["terminal"]["stop"])==exact_sub.encode()
    assert canonical(R["projection"])==byte_line(R["projection"])==exact_projection.encode()==P["expected_projection_line"].encode()
    print("H4 Stop11 hand, nested source stop facts and full linked projection match; no full private byte comparison")

    for name,n,offset in (("H5-three-open",1,0),("H5-closed-decoy",2,4)):
        R=bounds[name]
        a=R["records"]
        assert len(a)==8+offset and R["commits"]==n and R["outcome"]=="cut"
        k=lambda x:[x["site"],x["visit"],x["activation"]]
        enter=[k(x) for x in a if x["event"]=="analysis-enter" and x["site"] in ("d.n0","d.n1","d.n2")]
        expected=["d.n0","d.n1","d.n2"]
        assert [v[0] for v in enter]==expected and [v[1] for v in enter]==[1,1,1]
        s=event(R,"d.n3")
        refused(s,"work","WorkCheck",[0,0],n)
        cuts=[x for x in a if x["event"]=="analysis-subject-cut"]
        assert [k(x) for x in cuts]==list(reversed(enter))
        assert all(k(x["originating_stop"])==k(s) and x["committed_prefix"]==n for x in cuts)
        assert select(R)==[[0,0],[0,0]]
    print("H5 all three reversed subject-close identities match; earlier closed decoy never closed again")

    R=bounds["H6-reach-counter"]
    paid(R,9,[13,4],[0,0])
    z=[e for e in R["records"] if e["site"]=="f.t" and e["event"]=="tuple"]
    assert len(z)==2 and z[0]["activation"]>z[1]["activation"]
    assert [(x["visit"],x["committed_prefix"],x["available_before"],x["available_after"]) for x in z]==[
        (1,7,[6,4],[3,2]),(2,8,[3,2],[0,0])]
    assert z[0]["obtained_positions"][0]["origin"]["kind"]=="Q-CaseNone"
    assert select(R)==[[1,0],[12,4]] and select(bounds["H6-sample-inner"])==[[3,2],[3,2]]
    assert projection(ordinary["H6-reach-counter"])==projection(ordinary["H6-sample-inner"])
    print("H6 same-site recursive expression arrival differs from priced reach; inner first claim matches")
    print("PASS 12 frozen proposed offers under each observer + named Stop11; source semantics only.")

if __name__=="__main__":
    main()
