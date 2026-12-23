"""Independent finite audit by direct family arithmetic and written-site tape templates.
No imports from generator/model. No compiler/native invocation.
"""
import json,collections,itertools
from pathlib import Path
P=Path(__file__).resolve().parent
D={x["start"]:x for x in map(json.loads,(P/"STARTS.jsonl").read_text().splitlines())}
A={}
for p in sorted(P.glob("ANSWERS-*.jsonl")):
    for l in p.read_text().splitlines():
        row=json.loads(l);assert row["start"] not in A;A[row["start"]]=row
def width(n):return len(bin(n)[2:])
def input_value(d):
    v=d["pool"][d["admissions"][d["offered"][0]]]
    return v if isinstance(v,int) else int("".join(reversed(v[2])),2)
def prefix(i,d):
    """Absolute tape of intended healthy continuation or first scheduled boundary."""
    x=input_value(d); K=[];E=lambda name,w=1,c=0:K.append((name,w,c))
    E("main.entry")
    if i<=10:
        k=2+(i-1)%3; assert x==2**64+i
        m=d["program"]["definitions"]["main"]["sites"]
        assert m["dk"]==["literal","n"+str(k)]
        assert m["getF"]==["get","fd","fi"] and d["pool"]["n2"]==2
        def mseq(names): 
            for s in names.split():E("main."+s)
        mseq("ax aone");E("main.addA",296,65)
        mseq("ba bone");E("main.subB",295,65)
        mseq("cb cx");E("main.cmpC",300,2)
        mseq("db dc dk");E("main.tupD",70+width(k),4)
        mseq("ed");E("main.lenE",3,2)
        mseq("fd fi");E("main.getF",4,0)
        mseq("gf");E("main.caseG",width(k)+2,2)
        mseq("hg hp")
        for op in ("add","sub","compare"):
            mseq("wg_"+op+" w1_"+op);E("main.wrong_"+op,3)
        mseq("wgg wgi");E("main.getWrong",3)
        mseq("wlg");E("main.lenWrong",2)
        mseq("ogd ogi");E("main.getOutside",4)
        mseq("ih iz");E("main.initialOrder",width(k)+21,2)
        mseq("in ia startLoop")
        for n in range(k,0,-1):
            E("loop.oldN");E("loop.oneN")
            # n in 1..4; width control p=4 throughout.
            E("loop.stepN",4*width(n)+19,width(n-1))
            E("loop.oldA");E("loop.oneA");E("loop.stepA",296,65)
            E("loop.cmpN");E("loop.zeroN")
            E("loop.nextMode",24 if n<=2 else 23+(width(n-1)-2)*1,2)
            # equal widths 1,1: 2+3+16+1+2=24; width 2 vs 1: 2+1+3+16+1=23
            E("loop.passN");E("loop.passA");E("loop.jump")
        E("loop.done")
        return K,{"end":"returned","result":x+k}
    if i<=20:
        assert x in range(2,7)
        E("main.xread");E("main.one")
        # Width 2 or 3 here, p=4. Work = 4a+20; exact construction width of sum.
        E("main.sum",4*width(x)+20,width(x+1))
        return K,{"end":"returned","result":x+1}
    if i<=25:
        E("main.x1");E("main.x2");E("main.outer")
        return K,{"end":"failure","failure":{"held":[],"payload":{"definition":"f","arguments":[x,x]}}}
    if i<=40:
        E("main.xread");E("main.one");E("main.some",3,2)
        return K,{"end":"interruption"}
    raise AssertionError(i)

def negative(i,d,a):
    why={41:"missing-required-grant",42:"visit-zero",43:"unknown-occurrence",44:"structural-selection",45:"undeclared-choice",46:"duplicate-parameter-name",47:"disconnected-site",48:"nullary-call",49:"multiple-grounds",50:"B14-live-analysis-primitive-operand"}[i]
    if i<=45: assert a["end"]=="pre-entry" and a["report"]["cause"]==why
    else:assert a["end"]=="tool-error" and a["reason"]==why
    assert a["paid_count"]==0 and a["projection"] is None
    if i==41:assert "W" not in d["grant"]
    elif i==42:assert d["selection"][2]==0
    elif i==43:assert d["selection"][1] not in d["program"]["definitions"]["main"]["sites"]
    elif i==44:assert d["program"]["definitions"]["main"]["sites"][d["selection"][1]][0]=="let"
    elif i==45:assert d["program"]["definitions"]["main"]["sites"]["bad"][1]=="unknown"
    elif i==46:assert d["program"]["definitions"]["helper"]["parameters"]==["x","x"]
    elif i==47:assert len(d["program"]["definitions"]["main"]["sites"])==2 and d["program"]["definitions"]["main"]["root"]=="root"
    elif i==48:assert d["program"]["definitions"]["main"]["sites"]["root"][2]==[]
    elif i==49:assert "W" not in d["grant"] and d["selection"][2]==0 and a["count"]==2
    else:assert d["program"]["definitions"]["main"]["sites"]["sum"][2][0]=="analysis"

def check_tape(i,d,a,g,tape,out):
    left=list(g);wanted=[];expected=out.copy();visits=collections.Counter()
    sched=d["context"]["schedule"]
    for site,w,c in tape:
        visits[site]+=1;visit=visits[site]
        scheduled=(isinstance(sched,dict) and ["main","some",1]==sched["selection"] and site=="main.some")
        if scheduled and sched["after"]=="before-quote":
            expected={"end":"interruption"};break
        if left[0]<w:
            expected={"end":"work-cut"};break
        if left[1]<c:
            expected={"end":"construction-cut"};break
        if scheduled and sched["after"]=="hold":
            expected={"end":"interruption"};break
        left[0]-=w;left[1]-=c;wanted.append((site,visit,w,c,*left))
        if scheduled and sched["after"]=="commit":
            expected={"end":"interruption"};break
    assert a["end"]==expected["end"],(i,a["end"],expected)
    for field in ("result","failure"):
        if field in expected:assert a[field]==expected[field],(i,field)
    got=[(p["site"],p["visit"],*p["debit"],*p["available"]) for p in a["paid"]]
    assert wanted==got,(i,next(((j,x,y) for j,(x,y) in enumerate(zip(wanted,got)) if x!=y),None))
    assert a["available"]==left and a["committed_pair"]==[g[j]-left[j] for j in (0,1)]
    if a["end"] in ("work-cut","construction-cut","interruption"):
        assert a["stop"]["site"]==site and a["stop"]["visit"]==visit
        if a["end"]=="interruption":
            assert a["stop"]["after"]==sched["after"] and a["stop"]["cause"]==sched["cause"]
            assert a["stop"]["outstanding_at_stop"]==([w,c] if sched["after"]=="hold" else [0,0])
    selection=d["selection"]; chosen=[p for p in wanted if p[0]==".".join(selection[:2]) and p[1]==selection[2]]
    expected_sample={"selected_debit":list(chosen[0][2:4]),"available":list(chosen[0][4:6])} if chosen else {"selected_debit":[0,0],"available":left}
    assert a["linked_exact_sample"]==expected_sample
    return len(wanted)

def main():
    count=0;events=0;ordinary_checks=0;ordinary_extra=0;ends=collections.Counter();short=collections.Counter()
    for i in range(1,51):
        sid=f"S{i:02}";d=D[sid];row=A[sid];a=row["actual"];F=row["minimum_sufficient"]
        ends[a["end"]]+=1
        ordinary=row["ordinary_override"]
        if i in (42,43,44,49):
            assert ordinary is not None
            if i==49:
                assert ordinary["end"]=="pre-entry" and ordinary["report"]["cause"]=="missing-required-grant"
                assert ordinary["paid_count"]==0
            else:
                assert ordinary["end"]=="returned" and ordinary["result"]==(1 if i==44 else 0)
                assert ordinary["committed_pair"]==([3,0] if i==44 else [2,0])
                wanted=["main.entry","main.init","main.body"] if i==44 else ["main.entry","main.root"]
                assert [e["site"] for e in ordinary["paid"]]==wanted
                assert "linked_exact_sample" not in ordinary
                of=row["ordinary_minimum_if_linked_refused"]; assert of==ordinary["committed_pair"]
                ov=row["ordinary_grant_replays_if_linked_refused"]
                assert ov["full"]["end"]=="returned" and ov["full"]["result"]==ordinary["result"] and ov["full"]["available"]==[0,0]
                assert ov["work_minus_one"]["end"]=="work-cut" and ov["work_minus_one"]["stop"]["site"]==wanted[-1]
                assert ov["construction_minus_one"]=={"invalid_grant":"negative axis"}
                ordinary_extra+=2
        else: assert ordinary is None
        ordinary_checks+=1
        if i>=41:negative(i,d,a);count+=1;continue
        tape,out=prefix(i,d)
        expected_F=[sum(x[j] for x in tape) for j in (1,2)]
        if 26<=i<=30:expected_F=[3,0]
        assert expected_F==F,(sid,expected_F,F)
        events+=check_tape(i,d,a,[d["grant"][x] for x in ("W","C")],tape,out);count+=1
        for n,v in row["derived_grant_replays"].items():
            if n=="full":g=F
            elif n=="work_minus_one":g=[F[0]-1,F[1]]
            else:g=[F[0],F[1]-1]
            if min(g)<0:assert v=={"invalid_grant":"negative axis"};short["invalid negative"]+=1;continue
            events+=check_tape(i,d,v,g,tape,out);count+=1;short[n+":"+v["end"]]+=1
        if i<=10:
            matches=[z for z in a["structural"] if z["kind"]=="first-match"]
            k=2+(i-1)%3
            assert [z["rule"] for z in matches]==[1]*k+[0]
            assert [z["tail_replacement"] for z in matches]==[False]+[True]*k
            assert all(z["rejected_head_first_failed_position"]==[[0,1]] for z in matches[:-1])
            assert a["result"]==input_value(d)+k
    assert count==160
    cov=json.loads((P/"COVERAGE.json").read_text())
    fs=set(cov["written_form_documents"]);assert len(fs)==14
    assert min(cov["written_form_documents"].values())>=5 and min(cov["reached_form_documents"].values())>=5
    pairs={tuple(x) for x in cov["reached_pairs"]}
    assert pairs==set(itertools.combinations(sorted(fs),2))
    assert len(cov["quote_row_documents"])==18 and min(cov["quote_row_documents"].values())>=5
    print(json.dumps({"primary_documents":50,"ordinary_observer_checks":ordinary_checks,"ordinary_extra_grant_checks":ordinary_extra,"observer_specific_differences":4,"finite_transcript_checks_including_variants":count,"paid_steps_compared":events,"end_counts":dict(ends),"derived_ends":dict(short),"form_pairs":len(pairs),"wide_inputs":10,"tail_recursive_returns":10,"overlapping_complete_heads":10},indent=2))
if __name__=="__main__":main()
