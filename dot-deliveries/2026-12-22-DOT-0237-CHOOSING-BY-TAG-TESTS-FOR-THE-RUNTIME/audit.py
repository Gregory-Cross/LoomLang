"""Independent checks of the emitted healthy desk ledgers and paper document envelopes.
No compiler execution. Deliberately not an E3 private-record or admission checker.
"""
import json,hashlib,pathlib
from panel import panel

p=pathlib.Path(".")
r=json.loads((p/"RECORDS.json").read_text());results=json.loads((p/"CONTRAST-RESULTS.json").read_text())
cases=[];n=0
for key,x in r.items():
    rec=x["record"];w,c=x["grant"];prefix=[];seen=set();visits={};assigned=set()
    for y in rec["events"]:
        assert y["before"]==[w,c]
        q=y["quote"]
        dv=[max(0,q[0]-w),max(0,q[1]-c)]
        assert y["deficit"]==dv
        k=(y["def"],y["site"]);visits[k]=visits.get(k,0)+1
        assert visits[k]==y["visit"]
        if y["op"]=="call":
            assert q==[1,0]
            a=y["detail"]["witnesses"]
            assert len(a)==len(y["detail"]["arguments"]) and len(a)==len(set(a))
            assert all(z not in assigned and z in seen for z in a)
            assigned.update(a)
        if y["status"]=="paid":
            assert dv==[0,0] and y["debit"]==q
            w-=q[0];c-=q[1]
            prefix.append(y)
            assert y["ordinal"]==len(prefix);seen.add(y["ordinal"])
        else:
            assert dv!=[0,0] and y["debit"]==[0,0] and y["ordinal"] is None
            assert y is rec["events"][-1]
            assert rec["ordinary"]["stop"]["axis"]==("work" if dv[0] else "construction")
        assert y["after"]==[w,c]
        n+=1
    assert rec["final"]==[w,c] and rec["paid"]==len(prefix)
    s=[z for z in prefix if [z["def"],z["site"],z["visit"]]==x["selection"]]
    assert len(s)<=1
    expected={**rec["ordinary"],"selected_debit":s[0]["debit"] if s else [0,0],"available":s[0]["after"] if s else [w,c]}
    assert expected==rec["linked"]
    for z in rec["structures"]:
        if z["kind"]=="matcher":
            assert z["incoming"] in seen
            assert z["prefix"]>=z["incoming"]
            a=z["attempts"];assert [t["rule"] for t in a]==list(range(len(a)))
            assert all(t["fail_position"] is not None for t in a[:-1])
            if z["selected"] is None:assert all(t["fail_position"] is not None for t in a) and z["substitution"]=={}
            else:assert a[-1]["rule"]==z["selected"] and a[-1]["fail_position"] is None
        if z["kind"]=="select":assert z["payload_reads"]==(1 if z["route"]=="arm" else 0)
    # Proposed document envelope with explicitly illustrative identities.
    # No installed descriptor or actual fixture receipt supplied.
    st=x["program"]
    doc={"batch":"0237-paper","start":f"p{len(cases)+1:02d}","context":{"admission":"A0-paper","admission_map":"M0-paper","build":"B0-paper","descriptors":{"canonical":"K0","hash":"H0","profile":"a3b-pair"},"export":"b","program":f"P{len(cases)+1:02d}-paper","schedule":"no-external-interruption","scope":"serial-root"},"pool":st["pool"],"admissions":{"h":st["input"]},"offered":["h"],"grant":{"W":x["grant"][0],"C":x["grant"][1]},"declarations":st["declarations"],"program":st["program"],"selection":x["selection"],"builtin_pool":st["builtin_pool"]}
    cases.append({"contrast_case":key,"status":"PAPER-CANDIDATE-UNBOUND","document":doc,"observers":["ordinary","linked-exact"],"normalized_ordinary":rec["ordinary"],"normalized_linked":rec["linked"]})
for x in results:assert x["actual"]==x["correct"] and x["actual"]!=x["alternative"]
st=list(panel())
shape=len({json.dumps(a["program"],sort_keys=True) for _,a in st})
sites=[sum(len(d["sites"]) for d in a["program"]["definitions"].values()) for _,a in st]
out={"distinct_program_encodings":shape,"largest_written_sites":max(sites),"hand_records":len(r),"hand_event_rows":n,"observer_checks":2*len(r),"all_hand_expectations":len(results)}
print(json.dumps(out))
(p/"PAPER-STARTS.json").write_text(json.dumps(cases,ensure_ascii=False,indent=2)+"\n")
(p/"AUDIT-RESULTS.json").write_text(json.dumps(out,indent=2)+"\n")
# Keep individual files comfortably below 200 KB without changing JSON data.
raw=json.dumps(r,ensure_ascii=False,separators=(",",":"))+"\n"
assert json.loads(raw)==r
(p/"RECORDS.json").write_text(raw)
