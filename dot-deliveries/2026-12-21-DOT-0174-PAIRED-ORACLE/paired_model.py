"""Desk reference for only the pinned obtained Add/Sub rules; independent of Loom implementation."""
from __future__ import annotations
import argparse, collections, hashlib, json, re
from pathlib import Path

FILES = {
    "add-obtained": "add-obtained-starts.json",
    "add-grid": "add-grid-starts.json",
    "sub-obtained": "sub-obtained-starts.json",
}
ABS = {"state": "absent"}
PIN = "c951da7fc4994818d94298b0dccbdc467b598026"

def no_dup(pairs):
    d = {}
    for k,v in pairs:
        if k in d:
            raise ValueError(f"duplicate key: {k}")
        d[k] = v
    return d

def parse_json(path):
    return json.loads(path.read_bytes(), object_pairs_hook=no_dup,
                      parse_constant=lambda s: (_ for _ in ()).throw(ValueError(s)))

def load_starts(base):
    starts=[]
    for (table,filename),expected in zip(FILES.items(),(5,18,28)):
        rows=parse_json(base / "reference/ocaml" / filename)
        assert type(rows) is list and len(rows)==expected
        for i,row in enumerate(rows,1):
            assert set(row)=={"case","grant","events"} and type(row["case"]) is str
            g=row["grant"]
            assert type(g) is list and len(g)==2 and all(type(n) is int and 0<=n<=10**6 for n in g)
            es=row["events"]
            assert type(es) is list and 1<=len(es)<=3
            for e in es:
                assert set(e)=={"site","op","left","right","interrupt"}
                assert type(e["site"]) is str and e["site"] and type(e["interrupt"]) is bool
                assert e["op"]==("Sub" if table.startswith("sub") else "Add")
                assert not (e["op"]=="Sub" and e["interrupt"])
                for k in ("left","right"):
                    assert type(e[k]) is str and re.fullmatch(r"0|[1-9][0-9]{0,8}",e[k])
            assert all(not e["interrupt"] for e in es[:-1])
            starts.append({"key":f"{table}:{row['case']}","table":table,"index":i,
                           "grant":g,"events":es,"admission":"obtained operands, serial single scope",
                           "observer_policy": "ordinary / operation-specific linked exact; select final written event"})
    assert len({s["key"] for s in starts})==len(starts)==51
    return starts

def bits(n):
    assert type(n) is int and n>=0
    return n.bit_length() or 1

def width_possibilities(op,a,b):
    m=max(a,b)
    if op=="Add":
        return [a+1] if a==b and a>=2 else [m,m+1]
    if a<b: return [1]
    if a==b: return list(range(1,max(1,a-1)+1))
    if a==b+1: return list(range(1,a+1))
    return [a-1,a]

def debit_pair(a,b):
    return [a[0]+b[0],a[1]+b[1]]

def minus(a,b):
    z=[a[0]-b[0],a[1]-b[1]]
    assert min(z)>=0
    return z

class Payloads:
    """The input adapter validates naturals and supplies headers; the evaluator reads only via read()."""
    def __init__(self, event):
        self._actual=tuple(int(event[k]) for k in ("left","right"))
        self.headers=tuple(map(bits,self._actual))
        self.open=False
        self.reads=[]
    def read(self, pos, phase):
        self.reads.append([pos,phase])
        if not self.open:
            raise PermissionError("payload access before work hold")
        return self._actual[pos]

def binary_value(op,x,y):
    """Independent digit-by-digit value after work is held; final borrow truncates natural Sub."""
    k=max(bits(x),bits(y))
    z=0; flow=0; states=[]
    for i in range(k):
        a=(x>>i)&1; b=(y>>i)&1
        t = a+b+flow if op=="Add" else a-b-flow
        out=t&1
        next_flow=(t>>1) if op=="Add" else int(t<0)
        states.append([i,a,b,flow,out,next_flow])
        z|=out<<i
        flow=next_flow
    if op=="Add": z|=flow<<k
    elif flow: z=0
    return z,states

def run(start,observer,fault=None):
    assert observer in ("ordinary","linked-exact")
    initial=list(start["grant"]); committed=[0,0]; available=list(initial); held=[0,0]
    prefix=[]; ledger=[]; ordered_visits=collections.Counter(); published=ABS
    ordinary={"result":ABS,"stop":ABS,"public_actions":[],"later_readable_state":[]}
    selected_index=len(start["events"])-1
    for i,e in enumerate(start["events"]):
        op=e["op"]; site=e["site"]; ordered_visits[site]+=1
        definition=ABS # these JSON starts supply sites, not a separate definition key
        loc={"definition":definition,"site":site,"visit":ordered_visits[site],"event_index":i}
        desc="pilot-pair" if op=="Add" else "sub-pair"
        pre=list(available); prior=list(committed)
        v=Payloads(e); a,b=v.headers; m=max(a,b); p=bits(2*(a+b+2)); R=m+1 if op=="Add" else a
        T=4*p; w=a+b+R+T+2*(m+1)
        S=width_possibilities(op,a,b)
        D=sorted({max(0,s-pre[1]) for s in S})
        status="sufficient" if D[-1]==0 else "short" if D[0]>0 else "undetermined"
        def rest_opaque(k):
            return {"source_key":start["key"],"event_index":i,"position":k,
                    "raw_reference":ABS}
        ordered=[rest_opaque("left"),rest_opaque("right")]
        bound={"expression":"max(0,bits(x+y)-C)" if op=="Add" else "max(0,bits(max(x-y,0))-C)",
               "descriptor":desc,"row":op,"event":loc,"ordered_references":ordered,
               "effective_C":pre[1],"evaluated":False}
        row={"event":loc,"operation":op,"descriptor":desc,"ordered_inputs":[e["left"],e["right"]],
             "ordered_references":ordered,"schedule_before_commit":e["interrupt"],
             "pre_attempt":pre,"prior_committed":prior,"prefix_before":[x["event_index"] for x in prefix],
             "headers":[a,b],"quote":{"a":a,"b":b,"m":m,"p":p,"R":R,"T":T,"work":w,
                                       "measured_construction":ABS,"known_from_width_alone":ABS},
             "possible_widths_under_work_refusal":ABS,"deficit_image":ABS,"deficit_status":ABS,
             "construction_deficit_lower_bound":ABS,"bound_expression":ABS,
             "size_pass_reached":False,"measured_construction":ABS,"result_staged":ABS,"result_committed":ABS,
             "binary_digit_columns":ABS,"work_deficit":max(0,w-pre[0]),"construction_deficit":ABS,
             "interruption_reservation":ABS,"stop":ABS,"phase":ABS,
             "debit":[0,0],"transitions":[],"payload_reads":[],"remaining":ABS}
        def step(phase,**extra):
            assert min(available+held+committed)>=0 and debit_pair(debit_pair(available,held),committed)==initial
            row["transitions"].append({"phase":phase,"available":list(available),"held":list(held),
                                       "committed":list(committed),**extra})
        def holding(pair,phase):
            nonlocal available,held
            available=minus(available,pair); held=debit_pair(held,pair)
            step(phase)
        def release(phase="release"):
            nonlocal available,held
            available=debit_pair(available,held); held=[0,0]
            step(phase)
        step("quote_headers",allowed=["ordered immutable reference slots","validated width headers","balances"],
             excludes="operand payload")
        reverse=(fault=="construction_first")
        if not reverse: step("check_work",fits=pre[0]>=w)
        if pre[0]<w and fault=="premature_read":
            try: v.read(0,"work_refusal")
            except PermissionError:
                row["guard_violation"]="caught"
                step("guard_refused_premature_read")
            else: raise AssertionError("premature read was not blocked")
        def measure(phase):
            v.open=(held[0]==w or reverse)
            x,y=(v.read(j,phase) for j in (0,1))
            z=x+y if op=="Add" else max(x-y,0)
            signed_price=(op=="Sub" and fault=="signed_underflow")
            c=bits(abs(x-y) if signed_price else z)
            alt,columns=binary_value(op,x,y)
            assert alt==z and (signed_price or bits(alt)==c)
            row["size_pass_reached"]=True
            row["measured_construction"]=c
            row["quote"]["measured_construction"]=c
            row["binary_digit_columns"]=columns
            step(phase,measurement=c,allowed=["ordered operand digits"],forms_result_node=False)
            return z,c
        zr=measure("fault_measure_before_work") if reverse else None
        if reverse and pre[1]>=zr[1]: step("fault_check_work_after_construction",fits=pre[0]>=w)
        if reverse and pre[1]<zr[1]:
            z,c=zr
            row["phase"]="ConstructionCheck"; row["stop"]="construction"
            row["construction_deficit"]=c-pre[1]
            step("fault_construction_first",fits=False)
        elif pre[0]<w:
            row["possible_widths_under_work_refusal"]=S; row["deficit_image"]=D
            row["deficit_status"]=status; row["construction_deficit_lower_bound"]=D[0]
            row["bound_expression"]=bound
            if len(D)==1: row["construction_deficit"]=D[0]
            if len(S)==1: row["quote"]["known_from_width_alone"]=S[0]
            row["phase"]="WorkCheck"; row["stop"]="work"
            step("width_only_refusal",widths=S,image=D,status=status)
        else:
            holding([w,0],"hold_work")
            z,c=zr if reverse else measure("size_pass")
            row["construction_deficit"]=max(0,c-pre[1])
            step("check_construction",fits=pre[1]>=c)
            if pre[1]<c:
                row["phase"]="ConstructionCheck"; row["stop"]="construction"
                release()
            else:
                holding([0,c],"hold_full_pair")
                row["result_staged"]=z
                step("stage_private",value=z)
                if e["interrupt"]:
                    row["phase"]="StagedBeforeCommit"; row["stop"]="controlled_host_interruption"
                    row["interruption_reservation"]=list(held)
                    step("sample_interruption",prior_committed=prior)
                    if fault=="publish_staged":
                        ordinary["later_readable_state"]=[{"leaked_staging":z}]
                        step("fault_publish_staged")
                    step("discard_staging")
                    release()
                else:
                    paid=list(held)
                    if fault=="omit_preparation_debit" and i<selected_index:
                        release("fault_release_paid_prep")
                        paid=[0,0]
                    else:
                        committed=debit_pair(committed,held); held=[0,0]
                    published=z; row["result_committed"]=z; row["phase"]="Commit"; row["debit"]=paid
                    prefix.append({"event_index":i,"site":site,"result":z,"debit":paid})
                    step("commit")
        row["payload_reads"]=v.reads
        row["remaining"]=list(available)
        ledger.append(row)
        assert held==[0,0]
        if row["stop"]!=ABS:
            ordinary["stop"]={"cause":row["stop"]}
            break
    terminal=ledger[-1]
    if terminal["stop"]==ABS: ordinary["result"]=published
    got=ledger[selected_index] if selected_index<len(ledger) else None
    sampled=[0,0] if got is None else got["debit"]
    if fault=="preceding_debit" and got and got["stop"]=="controlled_host_interruption" and prefix:
        sampled=prefix[-1]["debit"]
    exact={"selected_site":start["events"][selected_index]["site"],"selected_index":selected_index,
           "selected_visit":1 if got is None else got["event"]["visit"],"debit":sampled,
           "remaining":available if got is None or got["phase"]!="Commit" else got["remaining"],
           "phase":ABS,"prior_committed_pair":ABS,"reservation_at_interruption":ABS,
           "pre_attempt":ABS,"requested_work":ABS,"requested_construction":ABS,
           "work_deficit":ABS,"construction_deficit":ABS,"construction_deficit_lower_bound":ABS,
           "construction_deficit_image":ABS,"construction_status":ABS,"bound_expression":ABS,
           "width_check":ABS,"primary_reason":ABS}
    if got is not None:
        sub=(got["operation"]=="Sub")
        if sub:
            exact["pre_attempt"]=got["pre_attempt"]
            if got["stop"]!=ABS:
                exact["phase"]=got["phase"]; exact["primary_reason"]=got["stop"]
                exact["requested_work"]=got["quote"]["work"]
                c=got["measured_construction"] if got["size_pass_reached"] else got["quote"]["known_from_width_alone"]
                exact["requested_construction"]=c if c!=ABS else {"term":"bits(max(x-y,0))","binding":got["bound_expression"]}
        if got["stop"]=="work":
            exact.update(work_deficit=got["work_deficit"],
                 construction_deficit_image=got["deficit_image"],construction_status=got["deficit_status"],
                 bound_expression=got["bound_expression"])
            if sub:
                exact["construction_deficit"]=got["construction_deficit"]
                exact["construction_deficit_lower_bound"]=got["construction_deficit_lower_bound"]
                exact["width_check"]={"headers":got["headers"],"possible_widths":got["possible_widths_under_work_refusal"]}
        elif got["stop"]=="construction":
            exact["construction_deficit"]=got["construction_deficit"]
            if sub: exact["work_deficit"]=got["work_deficit"]
        elif got["stop"]=="controlled_host_interruption":
            exact.update(phase=got["phase"],prior_committed_pair=got["prior_committed"],
                         reservation_at_interruption=got["interruption_reservation"])
    return {"key":start["key"],"observer":observer,"start":start,"ordinary":ordinary,
            "bought":exact if observer=="linked-exact" else ABS,"events":ledger,"prefix":prefix,
            "last_committed_event_debit":prefix[-1]["debit"] if prefix else ABS,
            "cumulative_committed":committed,"final_available":available,
            "selected_commit_reached":bool(got and got["phase"]=="Commit")}

def build(base):
    starts=load_starts(base)
    rows=[run(s,o) for s in starts for o in ("ordinary","linked-exact")]
    assert len(rows)==102 and all(len(r["events"])<=3 for r in rows)
    for r in rows:
        if r["events"][-1]["stop"]=="work":
            assert not r["events"][-1]["payload_reads"]
            assert not r["events"][-1]["size_pass_reached"]
    return {"pin":PIN,"schema":"obtained-pair-predictions-v1","absent_field":ABS,"predictions":rows}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--public-root",type=Path,default=Path("public"))
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    d=build(a.public_root)
    a.output.write_text(json.dumps(d,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    outcomes=collections.Counter((r["events"][-1]["operation"],str(r["ordinary"]["stop"].get("cause","returned"))) for r in d["predictions"] if r["observer"]=="ordinary")
    print("Starts",len(d["predictions"])//2,"projections",len(d["predictions"]),
          "max events",max(len(r["events"]) for r in d["predictions"]))
    print(sorted(outcomes.items()))

if __name__=="__main__":
    main()
