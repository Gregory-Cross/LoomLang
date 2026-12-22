"""Replay symbolic holder accounting; no native code. Run under a 1 GiB ceiling."""
import hashlib,itertools,json
from pathlib import Path
from collections import defaultdict
from evaluator_r2 import Eval,KINDS,MUTATIONS,pairs
from evaluator_first_syntax import Eval as Original
HERE=Path(__file__).resolve().parent
def dump(p,obj):
    (HERE/p).write_text(json.dumps(obj,ensure_ascii=False,separators=(",",":"),sort_keys=True)+"\n",encoding="utf8")
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":")).encode()).hexdigest()
def rects(e):
    w,c=e["prefix"];a,b=e["request"];out=[]
    # Integer ranges inclusive; None means unbounded.
    if a:
        if b:out.append(("W",[w,w+a-1],[c,c+b-1],"both"))
        out.append(("W",[w,w+a-1],[c+b,None],"work"))
    if b:out.append(("C",[w+a,None],[c,c+b-1],"construction"))
    return out
def minrep(r):return (r[1][0],r[2][0])
def reps(r):
    return [(x,y) for x in sorted({r[1][0],r[1][1] if r[1][1] is not None else r[1][0]+1}) for y in sorted({r[2][0],r[2][1] if r[2][1] is not None else r[2][0]+1})]
def live_reachable(trace):
    # Independent ext-root reachability check: no use of evaluator's count ledger.
    live={};parents={}
    found={}
    max_h=0
    for e in trace:
        for sign,t,k,v,tag in e["changes"]:
            if sign=="+":live[t]=(k,v);parents[t]=e["site"] if k in "TC" else None
            else:del live[t]
        reach={v for t,(k,v) in live.items() if k not in "TC"}
        changed=True
        while changed:
            old=len(reach)
            reach.update(v for t,(k,v) in live.items() if k in "TC" and parents[t] in reach)
            changed=len(reach)!=old
        active=[(t,k,v) for t,(k,v) in live.items() if k not in "TC" or parents[t] in reach]
        counts=defaultdict(int)
        for t,k,v in active:counts[v]+=1
        max_h=max([max_h,*counts.values()])
        for kp,v,t1,t2 in pairs(active):
            key="-".join(kp)
            if key not in found:found[key]={"step":e["step"],"site":e["site"],"value":v,"tickets":[t1,t2],"action":e["action"]}
    return found,max_h
def check_ledger_trace(rows):
    owned={};previous=None
    for row in rows:
        for sign,t,k,v,tag in row["changes"]:
            if sign=="+":
                assert t not in owned; owned[t]=(k,v)
            else:
                assert owned.pop(t)==(k,v)
        c=defaultdict(int)
        for k,v in owned.values():c[v]+=1
        assert dict(c)=={k:v for k,v in row["owner_counts"].items() if v}==row["ledger_counts"]
    assert not owned
def check_doc(doc):
    # Independent resolved graph/tree/back-reference check on generated finite subset.
    defs=doc["program"]["definitions"]
    assert doc["program"]["entry"] in defs
    assert len(doc["offered"])==1 and doc["offered"][0] in doc["admissions"]
    for d,dr in defs.items():
        assert len(set(dr["parameters"]))==len(dr["parameters"])
        seen=set();sites=dr["sites"]
        def names(p):
            return [p[1]] if p[0]=="var" else [v for x in p[3] for v in names(x)]
        def walk(o,scope):
            assert o in sites and o not in seen
            seen.add(o);n=sites[o];k=n[0]
            if k=="local":assert n[1] in scope
            elif k=="literal":assert n[1] in doc["pool"]
            elif k=="let":
                walk(n[1],scope);walk(n[2],scope|{d+"."+o})
            elif k=="case_of":
                assert doc["context"]["descriptors"]["profile"]=="a3b-pair"
                walk(n[1],scope)
                for j,(v,b) in enumerate(n[3]):walk(b,scope|{d+"."+o+".b"+str(j)})
                if n[4] is not None:walk(n[4],scope)
            elif k=="case":walk(n[3],scope)
            elif k=="call":
                assert n[1] in defs and len(n[2])==len(defs[n[1]]["parameters"])>0
                for child in n[2]:walk(child,scope)
            elif k=="tuple":
                for child in n[1]:walk(child,scope)
            elif k=="prim":
                for child in n[2]:walk(child,scope)
            elif k in ("length","get"):
                for child in n[1:]:walk(child,scope)
            else:raise AssertionError(k)
        if "root" in dr:walk(dr["root"],{d+"."+p for p in dr["parameters"]})
        else:
            assert doc["context"]["descriptors"]["profile"]=="a3b-pair"
            for i,ru in enumerate(dr["rules"]):
                assert len(ru["patterns"])==len(dr["parameters"])
                x=[v for p in ru["patterns"] for v in names(p)]
                assert len(x)==len(set(x));walk(ru["body"],{d+".r"+str(i)+"."+v for v in x})
        assert seen==set(sites)
def run():
    docs=[json.loads(p.read_text()) for p in sorted((HERE/"starts").glob("*.json"))];assert len(docs)<=30
    (HERE/"traces").mkdir(exist_ok=True)
    pairs_all=defaultdict(list);order_all=defaultdict(list);summary=[];cutrows=[];mutrows=[];coverage=defaultdict(set)
    counters=defaultdict(int)
    for doc in docs:
        id=doc["start"];check_doc(doc)
        full=Eval(doc,(10000,10000)).run();grant=tuple(full["debit"])
        base=Eval(doc,grant).run();o=Original(doc,grant).run()
        assert base["outcome"]==o["outcome"] and base["debit"]==o["debit"] and base["sample"]==o["sample"]
        assert base["outcome"]==full["outcome"] and base["remaining"]==[0,0]
        check_ledger_trace(base["trace"])
        robust,max_h=live_reachable(base["trace"])
        # Full trace carries all counts and intervals and exact model record events.
        dump("traces/"+id+".json",base)
        profile=doc["context"]["descriptors"]["profile"]
        size=sum(len(d["sites"]) for d in doc["program"]["definitions"].values())
        for kp,wit in robust.items():
            pairs_all[kp].append({"id":id,"profile":profile,"sites":size,"events":base["event_count"],**wit})
        for a,b in itertools.combinations(base["intervals"].items(),2):
            ta,aa=a;tb,bb=b
            if aa["value"]!=bb["value"] or max(aa["start"],bb["start"])>=min(aa["end"],bb["end"]):continue
            kp="-".join(sorted((aa["kind"],bb["kind"])))
            order=aa["kind"]+"<"+bb["kind"] if aa["end"]<bb["end"] else bb["kind"]+"<"+aa["kind"] if bb["end"]<aa["end"] else "simultaneous"
            order_all[(kp,order)].append({"id":id,"profile":profile,"tickets":[ta,tb],"value":aa["value"],"ends":[aa["end"],bb["end"]],"sites":size})
        gs={grant}
        for i,e in enumerate(base["reached"]):
            assert e["terminal"]=="commit"
            for r in rects(e):
                test=reps(r);gs.add(minrep(r))
                assert len(test)<=4
                result=None
                for g in test:
                    cut=Eval(doc,g).run();counters["cut_corner_replays"]+=1
                    assert cut["outcome"]["kind"]=="stop" and cut["outcome"]["axis"]==r[0]
                    assert cut["outcome"]["site"]==e["site"] and cut["outcome"]["visit"]==e["visit"]
                    assert cut["debit"]==e["prefix"] and cut["reached"][-1]["alive"]==e["alive"]
                    check_ledger_trace(cut["trace"])
                    if g==minrep(r):result=cut
                assert result is not None
                # Every corner has same live owner positions. Prefix of healthy run plus
                # this cut's own trace suffix is replayable without storing duplicated prefixes.
                cut_event=result["reached"][-1]
                stop_index=next(j for j,q in enumerate(result["trace"]) if q["action"]=="refusal")
                suffix=result["trace"][stop_index:];cutrows.append({"id":id,"event":i+1,"visit":e["visit"],"activation":e["activation"],"site":e["site"],"row":e["row"],"grant_W":r[1],"grant_C":r[2],"shortage":r[3],"axis":r[0],"quote":e["request"],"prefix":e["prefix"],"representative":list(minrep(r)),"aliases":result["cut_pairs"],"alive":cut_event["alive"],"logical_projection":result["outcome"],"cleanup_steps":len(suffix),"cleanup_digest":digest(suffix),"sample":result["sample"],"zero_final":not result["final_nonzero"]});counters["cut_regions"]+=1
                if result["cut_pairs"]:counters["alias_cut_regions"]+=1
        for m,label in MUTATIONS.items():
            first=None;count=0;final=0;public=0;fullflag=False
            for g in sorted(gs):
                q=Eval(doc,g,mutation=m,save_trace=False).run()
                counters["mutation_runs"]+=1
                # A bookkeeping-only planted fault cannot modify the mathematical value/meter.
                # Verify it against independent baseline, not an assertion about runtime behaviour.
                normal=Eval(doc,g,save_trace=False).run()
                if q["first_difference"]:
                    count+=1
                    if first is None:first={"grant":list(g),"evidence":q["first_difference"]}
                    fullflag |= g==grant
                if q["final_nonzero"]: final+=1
                if (q["outcome"],q["sample"],q["debit"])!=(normal["outcome"],normal["sample"],normal["debit"]):public+=1
            if count:coverage[id].add(m)
            mutrows.append({"id":id,"mutation":m,"description":label,"replays":len(gs),"detected":count,"full_detected":fullflag,"final_nonzero":final,"public_changed":public,"first":first})
        summary.append({"id":id,"profile":profile,"written_sites":size,"paid_events":base["committed"],"outcome":base["outcome"],"grant":grant,"max_live_same_name":max_h,"robust_pairs":len(robust),"pinned_model_pairs":len(base["pairs"]),"reduced_grant_representatives":len(gs)-1})
        counters["full_events"]+=base["committed"]
        print(id,profile,"sites",size,"paid",base["committed"],"grant",grant,"result",base["outcome"]["kind"],"pairs",len(robust),"mut",len(coverage[id]),flush=True)
    # Bound all file sizes: cut JSONL shards (<= 235 KiB each), no redundant full trace.
    def shard(rows,name):
        k=1;lines=[];n=0
        for r in rows:
            s=json.dumps(r,separators=(",",":"),sort_keys=True)+"\n";sz=len(s.encode())
            assert sz<235000
            if n+sz>235000:
                (HERE/f"{name}-{k:02}.jsonl").write_text("".join(lines),encoding="utf8");k+=1;lines=[];n=0
            lines.append(s);n+=sz
        if lines:(HERE/f"{name}-{k:02}.jsonl").write_text("".join(lines),encoding="utf8")
    shard(cutrows,"CUT-REGIONS");shard(mutrows,"MUTATIONS")
    # Constructive pair witness and release-order witness, smallest in this bounded panel.
    table=[]
    for a,b in itertools.combinations_with_replacement(sorted(KINDS),2):
        kp=a+"-"+b
        ws=sorted(pairs_all[kp],key=lambda z:(z["sites"],z["events"],z["id"],z["step"]))
        orders={o:min(v,key=lambda z:(z["sites"],z["id"])) for (p,o),v in order_all.items() if p==kp}
        entry={"pair":kp,"a3a":next((z for z in ws if z["profile"]=="a3a-pair"),None),"a3b":next((z for z in ws if z["profile"]=="a3b-pair"),None),"smallest":ws[0] if ws else None,"release_orders_in_pinned_model":orders}
        table.append(entry)
    dump("PAIR-WITNESSES.json",table);dump("SUMMARY.json",summary)
    left=set(MUTATIONS);ranks=[]
    while left:
        best=max(coverage,key=lambda id:(len(coverage[id]&left),-int(id[1:])))
        new=coverage[best]&left
        if not new:break
        ranks.append({"id":best,"new":sorted(new),"cumulative":len(MUTATIONS)-len(left-new)})
        left-=new
    dump("RANKING.json",{"greedy_new_detection":ranks,"uncovered":sorted(left),"by_start":{id:sorted(v) for id,v in coverage.items()}})
    print("TOTAL",json.dumps({"starts":len(docs),"pairs_with_witness":sum(bool(x["smallest"]) for x in table),"mutations_detected":len(MUTATIONS)-len(left),**counters},sort_keys=True))
if __name__=="__main__":run()
