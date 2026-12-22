"""Check frozen writer ledger relations without calling the writer.

This checks internal consistency and named separating cases. It is not a
second evaluator or a measurement of compiled/physical execution.
"""
import hashlib
import argparse
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
def load1(p): return json.loads((ROOT/p).read_bytes())
def vkey(r): return r["definition"],r["occurrence"],r["visit"]
def skey(r): return *vkey(r),r["activation"]
def amounts(a,b,delta): return [x+delta*y for x,y in zip(a,b,strict=True)]
def get(r,kind):
    return next(x for x in r["fragments"] if x["kind"]==kind)

def check_rowset(r):
    grant=r["offer"]["grant"]
    expected=[grant["W"],grant["C"]]
    paid=[0,0]; count=0; ids={}; used=set(); visits={}; subjects=[]; captured=None
    by_key=set(); sample=None
    obs=r["observer"]
    records=r["run"]["records"]
    for row in records:
        et=row["event"]
        if et in ("analysis-enter","private-event") or row["kind"]=="private-event":
            k=vkey(row)
            before=visits.get(k[:2],0)
            assert k[2]==before+1,(r["name"],k)
            visits[k[:2]]=k[2]
        if et=="analysis-enter":
            subjects.append(skey(row));continue
        if et in ("analysis-select","analysis-subject-cut"):
            assert subjects.pop()==skey(row),(r["name"],skey(row))
            continue
        if row["kind"]!="private-event":
            continue
        fd=[x["kind"] for x in row["fragments"]]
        terminal=row["terminal"]
        assert row["available_before"]==expected
        assert row["committed_pair"]==paid and row["committed_prefix"]==count
        assert skey(row) not in by_key; by_key.add(skey(row))
        if "Quote" in fd:
            q=get(row,"Quote")
            assert fd[0]=="Quote" and row["debit_attempted"]
            for j,ass in enumerate(q.get("ordered_assignments",[]),1):
                t=ass["paid_event"]; assert ass["position"]==j and t not in used and t in ids
                assert ids[t]==ass["producer"]
                used.add(t)
        if "PairCheck" in fd:
            q=get(row,"PairCheck")
            w,c=row["requested"]
            assert q["work_affordable"] is (w<=expected[0])
            assert q["construction_affordable"] is (c<=expected[1])
            assert q["work_deficit"]==max(0,w-expected[0]) and q["construction_deficit"]==max(0,c-expected[1])
        for h in (x for x in row["fragments"] if x["kind"]=="FullHold"):
            assert "replaces" not in h and h["pair"] in row["holds"]
        if "refusal" in terminal:
            assert "FullHold" not in fd and "Stage" not in fd and "Commit" not in fd
            assert row["event_debit"]==[0,0]
        if "commit" in terminal:
            assert fd[-2:]==["Stage","Commit"],(r["name"],fd)
            q=terminal["commit"]
            count+=1; assert q["ord"]==count and q["debit"]==row["event_debit"]==row["requested"]
            expected=amounts(expected,q["debit"],-1);paid=amounts(paid,q["debit"],1)
            assert q["available"]==expected
            ids[count]={x:row[x] for x in ("definition","occurrence","site","visit","activation")}
            if list(vkey(row))==r["offer"]["selection"]:sample=[q["debit"],expected]
        if "stop" in terminal:
            stop=terminal["stop"]
            if stop["after"]=="before-quote":
                assert fd==[] and row["requested"] is None and row["attempted_debit"] is None
                assert not row["debit_attempted"] and row["request_prefix"]==row["holds"]==row["release"]==[]
                assert row["event_debit"]==[0,0] and "scheduled_stage" not in stop
            elif stop["after"]=="hold":
                assert fd[-3:]==["FullHold","HostStop","Release"] and "Commit" not in fd and "Stage" not in fd
                assert row["release"]==[stop["outstanding_at_stop"]]==[get(row,"FullHold")["pair"]]
                assert list(terminal)==["stop"] and stop["scheduled_stage"]=="after_full_hold"
            else:
                assert set(terminal)=={"stop","commit"} and stop["scheduled_stage"]=="after_commit"
                assert stop["outstanding_at_stop"]==[0,0]
            assert stop["committed_prefix"]==count and stop["committed_pair"]==paid
        assert row["available_after"]==expected and row["outstanding_final"]==[0,0]
    if r["run"]["outcome"]!="failure":
        assert not subjects,"unfinished subject stack after return or cut"
    else:
        assert not any(t["event"]=="analysis-subject-cut" for t in records)
    assert r["run"]["commits"]==count and r["run"]["paid"]==paid and r["run"]["available"]==expected
    assert r["run"]["assignments"]==len(used)
    q=r["run"]["projection"]["projection"]
    if obs=="linked-exact":
        assert [q["selected_debit"],q["available"]]==(sample if sample is not None else [[0,0],expected])
    else:
        assert not {"selected_debit","available"}.intersection(q)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--erratum",action="store_true")
    args=ap.parse_args()
    entries=load1("BASELINE.json")
    replacements=load1("ERRATUM-INDEX.json") if args.erratum else []
    excluded={row["replaces"] for row in replacements}
    if args.erratum:
        from check_scope import audit_doc
        entries=[e for e in entries if e["name"] not in excluded]+replacements
    mm={}
    for ent in entries:
        data=(ROOT/ent["file"]).read_bytes()
        assert hashlib.sha256(data).hexdigest()==ent["sha256"]
        r=json.loads(data); assert r["name"]==ent["name"]
        if args.erratum:
            assert not audit_doc(r["offer"]),r["name"]
        check_rowset(r)
        mm[ent["name"]]=r["run"]
    def events(name,track):
        return [r for r in mm[name]["records"] if r["event"]==track]
    h=events("T09-H08-pair-work-only-gap","tuple")[0]
    assert h["available_before"]==[8,4] and h["requested"]==[9,3] and get(h,"PairCheck")["construction_affordable"]
    h=events("T10-H08-both-axes","tuple")[0]
    assert h["available_before"]==[8,2] and h["requested"]==[9,3] and not get(h,"PairCheck")["construction_affordable"]
    a,b=events("T03-twice-hit","tuple")
    assert a["event_debit"]==b["event_debit"] and len(get(a,"Stage")["slots"])==2
    assert get(a,"Stage")["reference"]==get(b,"Stage")["reference"]
    assert get(a,"Stage")["interned"] is False and get(b,"Stage")["interned"] is True
    e=events("T13-tuple-before-quote-child","literal")[-1]
    assert e["pending_construction"][0]["positions"][0]["contribution"]["amount"]==1
    assert not events("T13-tuple-before-quote-child","tuple")
    e=events("V02-second-word-hook","literal")[-1]
    assert e["visit"]==2 and "contribution" not in e["pending_operands"][0]["positions"][0]
    assert mm["V02-second-word-hook"]["paid"]==[2,0]
    a,b=events("T39-reached-not-arrival","tuple")
    assert a["visit"]==1 and b["visit"]==2 and a["activation"]>b["activation"]
    a,b,c=events("T41-open-same-site-in-three-activations","analysis-subject-cut")
    assert a["site"]==b["site"]==c["site"]=="f.r" and a["visit"]>b["visit"]>c["visit"]
    assert a["activation"]>b["activation"]>c["activation"]
    assert not events("T36-failure-is-not-a-subject-cut","analysis-subject-cut")
    first=events("T33-call-bare-none-origin","call")[0]
    i=get(first,"Quote")["ordered_assignments"][0]
    assert i["producer"]["site"]=="d.s" and i["origin"]["kind"]=="Q-CaseNone"
    end="-R1" if args.erratum else ""
    a=events("T37-rule-first-rejected-same-tag-nonempty"+end,"rule-selection")[0]
    b=events("T37-rule-first-rejected-wrong-tag"+end,"rule-selection")[0]
    assert a["rejected"][0]["tests"][-1]["slot_reads"]==[0]
    assert b["rejected"][0]["tests"][-1]["slot_reads"]==[]
    assert a["rule"]==b["rule"]==1
    assert list(events("V04-three-open-one-closed","analysis-subject-cut")[i]["site"] for i in range(3))==["d.a2","d.a1","d.a0"]
    print(f"{len(entries)} frozen record sets: balance, paid ordinal, issue/hold/refusal/stop, supplier injectivity, actual reached visits, pending analyses and both samples consistent.")
    print("Named source-sensitive controls checked: H08 both grants, formation cache hit, formation vs primitive pending header, actual arrival/reach reentry, same-site three-activation cuts, call origin/supplier, failed/matched tag read and nested cut stack.")
    if args.erratum:
        print("Final population is 65 original valid under the narrow scope check and 2 separately frozen companions; all passed the same written-scope audit.")
    else:
        print("Initial ledger only: 2 T37 fixture inputs subsequently rejected by written scope; they are not valid E3 offers.")
    print("Ledger assertions only; no compiled/physical replay.")
if __name__=="__main__":
    main()
