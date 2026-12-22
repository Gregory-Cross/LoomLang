"""Independently verify ranked mutation ledger evidence; never run its selectors."""
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

D=Path(__file__).resolve().parent.parent
ABSENT=object()
def digest(b):
    return sha256(b).hexdigest()
def wire(x):
    return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode()
def walk(root,path):
    for k in path:
        if isinstance(root,dict) and k in root:
            root=root[k]
        elif isinstance(root,list) and type(k) is int and 0<=k<len(root):
            root=root[k]
        else:
            return ABSENT
    return root
def abridge(v):
    if v is ABSENT:
        return {"omitted":True}
    w=wire(v)
    return v if len(w)<=650 else {"bytes":len(w),"sha256":digest(w)}
def main():
    if (D/"MUTATION-RESULTS.json").stat().st_size>500000:
        raise ValueError("local evidence size cap")
    r=json.loads((D/"MUTATION-RESULTS.json").read_bytes())
    raw=(D/"BASELINE.json").read_bytes()
    assert digest(raw)==r["baseline_sha256"]
    assert digest((D/"writer.py").read_bytes())==r["writer_sha256"]
    xi=json.loads(raw)
    supplement_raw=(D/"ERRATUM-INDEX.json").read_bytes()
    assert digest(supplement_raw)==r["erratum_index_sha256"]
    xs=json.loads(supplement_raw)
    excluded=set(r["excluded_original_names"])
    assert len(xi)==r["cases"]<=100 and len(xs)==len(excluded)==2
    assert {x["replaces"] for x in xs}==excluded
    omitted={}
    cases=[]
    for x in xi+xs:
        b=(D/x["file"]).read_bytes()
        assert digest(b)==x["sha256"]
        c=json.loads(b)
        of=D/x["offer_file"]
        y=json.loads(of.read_bytes())
        assert y==c["offer"] and c["name"]==x["name"] and c["observer"]==x["observer"]
        if x["name"] in excluded:
            assert y["program"]["definitions"]["other"]["sites"]["out"]==["local","f.r0.p1"]
            assert y["program"]["definitions"]["other"]["rules"][0]["patterns"][1]==["var","p1"]
            omitted[x["name"]]=y
            continue
        if "replaces" in x:
            control=deepcopy(omitted[x["replaces"]])
            control["program"]["definitions"]["other"]["sites"]["out"][1]="other.r0.p1"
            control["start"]=y["start"]
            control["context"]["program"]=y["context"]["program"]
            assert y==control
        size=of.stat().st_size
        sites=sum(len(o["sites"]) for o in y["program"]["definitions"].values())
        cases.append((c,size,sites))
    assert len(cases)==r["cases"]
    qual={x["id"] for x in r["results"]}
    assert len(qual)==r["mutants"]==len(r["results"])<=150
    demand={line.split(chr(9),1)[0] for line in (D/"DEMANDS.tsv").read_text().splitlines() if line.startswith("E") and chr(9) in line}
    scope={k for m in r["results"] for k in m["demand_ids"]}
    assert scope==demand
    n=0
    for m in r["results"]:
        reached,changed,equal=(m[k] for k in ("reached","changed","equal_when_reached"))
        assert reached==sorted(set(reached)) and sorted(changed+equal)==reached
        assert not (set(changed)&set(equal))
        assert all(0<=i<len(cases) for i in reached)
        want=m["outcome"]
        assert want==("detect" if changed else "reached-equal" if reached else "not-reached")
        if not changed:
            assert m["first_in_frozen_order"] is None and m["smallest_tested"] is None
            continue
        lo=min(changed,key=lambda i:(cases[i][1],cases[i][2],i))
        for k,i in (("first_in_frozen_order",min(changed)),("smallest_tested",lo)):
            proof=m[k];c,sz,ns=cases[i]
            assert [proof["index0"],proof["offer_bytes"],proof["written_sites"]]==[i,sz,ns], (m["id"],k)
            assert [proof["case"],proof["observer"]]==[c["name"],c["observer"]]
            f=proof["diff_fragment"];off=f["offset0"];win=f["window_start_offset0"]
            p=proof["path"];rs=c["run"]["records"]
            record=(rs[p[1]] if len(p)>1 and type(p[1]) is int else None)
            old=wire(record) if record is not None else b"".join(map(wire,rs))
            oldwin=bytes.fromhex(f["before_hex"]);newwin=bytes.fromhex(f["after_hex"])
            assert old[win:off+24]==oldwin, (m["id"],k,p,i,win,off,old[win:off+24].hex(),oldwin.hex())
            assert oldwin[:off-win]==newwin[:off-win]
            assert oldwin[off-win:off-win+1]!=newwin[off-win:off-win+1]
            assert abridge(walk(c["run"],p))==proof["before"]
            a=proof.get("anchor_record_index0")
            if a is not None:
                assert [proof[k] for k in ("site","visit","activation","event")]==[rs[a].get(k) for k in ("site","visit","activation","event")]
            n+=1
    counts=dict(Counter(x["outcome"] for x in r["results"]))
    assert counts==r["result_counts"]
    reg={m["id"]:m for m in r["results"]}
    for key,case,before,after in (
        ("M33","T33-call-bare-none-origin","d.l","d.s"),
        ("M34","T31-call-forwarder-returns",3,4)
    ):
        e=reg[key]["first_in_frozen_order"]
        assert e and e["case"]==case, key
        pairs=(e["before"],e["after"])
        if key=="M33":
            assert pairs[0]["kind"]=="Q-CaseNone"
            pairs=tuple(t["site"] for t in pairs)
        assert pairs==(before,after), (key,pairs)
        assert e["public_projection_object_unchanged"] and e["recorded_summed_debit_unchanged"]
    assert [m["id"] for m in r["results"] if m["outcome"]=="not-reached"]==["M31"]
    print(f'{len(cases)} admitted-model cases and their seals, two excluded originals and binder-only fixes; {len(qual)} plants; {len(scope)} demands.')
    print(f'{n} ranked first/smallest proofs verified in original byte windows and logical paths; {counts}.')
    print('M33 d.l Q-CaseNone → d.s supplying read; M34 caller Commit #3 → callee read #4; both projected output and debit unchanged.')
    print('M31 physical failed send remains NOT RUN. Rankings are conditional on the author-observed changed sets, not a global minimality proof.')

if __name__=="__main__":
    main()
