"""Run frozen finite healthy starts. No mutant runtime or original scripts are executed."""
import json, collections, hashlib, pathlib
from panel import panel
from model import eval_start
from contrasts import CONTRASTS

def write(name,x):
    pathlib.Path(name).write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
def validate(start):
    defs=start["program"]["definitions"]; choice={"option":2,"order":3,"truth":2,**start["declarations"]}
    counts={"sites":0,"heads":0}
    for d,f in defs.items():
        seen=set()
        def visit(i,env):
            assert i in f["sites"] and i not in seen
            seen.add(i);x=f["sites"][i];op,*args=x
            if op=="local":assert args[0] in env
            elif op=="literal":assert args[0] in start["pool"]
            elif op=="let":
                visit(args[0],env);visit(args[1],env|{f"{d}.{i}"})
            elif op=="case":
                assert args[0] in choice and 0<=args[1]<choice[args[0]]
                visit(args[2],env)
            elif op=="tuple":
                for j in args[0]:visit(j,env)
            elif op=="call":
                assert args[0] in defs and len(args[1])==len(defs[args[0]]["parameters"]) and len(args[1])>0
                for j in args[1]:visit(j,env)
            elif op=="case_of":
                s,n,arms,otherwise=args;visit(s,env)
                ks=[k for k,b in arms];assert n in choice and len(ks)==len(set(ks)) and all(0<=k<choice[n] for k in ks) and (otherwise is not None or len(ks)==choice[n])
                for pos,(k,b) in enumerate(arms):visit(b,env|{f"{d}.{i}.b{pos}"})
                if otherwise is not None:visit(otherwise,env)
            else:raise AssertionError(op)
        def pattern(p):
            if p[0]=="var":return [p[1]]
            assert p[0]=="con" and p[1] in choice and 0<=p[2]<choice[p[1]] and len(p[3])<=1
            return [v for sub in p[3] for v in pattern(sub)]
        if "root" in f:
            visit(f["root"],{f"{d}.{p}" for p in f["parameters"]})
        else:
            for j,r in enumerate(f["rules"]):
                assert len(r["patterns"])==len(f["parameters"])
                names=[v for p in r["patterns"] for v in pattern(p)]
                assert len(names)==len(set(names))
                visit(r["body"],{f"{d}.r{j}.{v}" for v in names})
                counts["heads"]+=1
        assert seen==set(f["sites"])
        counts["sites"]+=len(seen)
    assert len(defs["main"]["parameters"])==1 and "root" in defs["main"]
    return counts

def facts(r,selection):
    o=r["ordinary"]; l=r["linked"];e=r["events"];s=r["structures"]; b=r["lexical"]
    fm={}
    for key in ("result","selected_debit","available"):fm[key]=l.get(key)
    fm["stop_axis"]=o.get("stop",{}).get("axis")
    fm["failure_args"]=o.get("failure",{}).get("arguments")
    fm["paid"]=r["paid"];fm["tuple_count"]=sum(x["op"]=="tuple" for x in e)
    fm["main_sites"]=[x["site"] for x in e if x["def"]=="main"]
    fm["local_binders"]=[x["detail"]["binder"] for x in e if x["op"]=="local"]
    calls=[x for x in e if x["op"]=="call"]
    selectors=[x for x in s if x["kind"]=="select"]
    matchers=[x for x in s if x["kind"]=="matcher"]
    transfers=[x for x in s if x["kind"]=="transfer"]
    for i,x in enumerate(selectors):
        for k in ("ordinal","position","binder","route","payload_reads","prefix"):fm[f"selection.{i}.{k}"]=x.get(k)
    for i,x in enumerate(calls):
        for k in ("arguments","witnesses"):fm[f"call.{i}.{k}"]=x["detail"][k]
        fm[f"call.{i}.quote"]=x["quote"]
    if calls:fm["last_call_witnesses"]=calls[-1]["detail"]["witnesses"]
    for i,x in enumerate(matchers):
        p=f"matcher.{i}.";a=x["attempts"]
        fm[p+"selected"]=x["selected"];fm[p+"prefix"]=x["prefix"];fm[p+"attempt_count"]=len(a)
        fm[p+"fail_positions"]=[y["fail_position"] for y in a]
        fm[p+"discarded"]=[z for y in a for z in y["discarded"]]
        fm[p+"probe_kinds"]=[z["kind"] for y in a for z in y["probes"]];fm[p+"paths"]=[z["path"] for y in a for z in y["probes"]]
    for label,key in (("transfer_modes","mode"),("transfer_depths","depth"),("transfer_acts","act"),("transfer_creators","creator"),("transfer_incoming","incoming")):
        fm[label]=[x[key] for x in transfers]
    fm["f_subject_visits"]=[x["visit"] for x in e if x["def"]=="f" and x["site"]=="s1"]
    fm["f_subject_acts"]=[x["act"] for x in e if x["def"]=="f" and x["site"]=="s1"]
    fm["selection_routes"]=[x["route"] for x in selectors];fm["selection_ordinals"]=[x["ordinal"] for x in selectors]
    fm["matcher_selected"]=[x["selected"] for x in matchers];fm["unreached_matchers"]=sum(x["kind"]=="unreached-matcher" for x in s)
    fm["lexical.let_enters"]=sum(x["kind"]=="let" and x["action"]=="scope-enter" for x in b)
    fm["lexical.let_exits"]=sum(x["kind"]=="let" and x["action"]=="scope-exit" for x in b)
    return fm

def main():
    all_starts=dict(panel()); assert len(all_starts)==len(list(panel()))
    counts=collections.Counter();form_sites=collections.Counter();records={};case_rows=[]
    for name,start in all_starts.items():
        v=validate(start);counts["validated_programs"]+=1;counts["written_sites"]+=v["sites"];counts["written_heads"]+=v["heads"]
        for W in range(33):
            for C in range(9):
                outcome=eval_start(start,[W,C],("main","entry",1));counts["runs"]+=1
                counts["projections"]+=2
                counts["reached_events"]+=len(outcome["events"])
                counts["max_events"]=max(counts["max_events"],len(outcome["events"]))
                counts["paid"]+=outcome["paid"]
                key=next(k for k in ["result","stop","failure"] if k in outcome["ordinary"])
                if key=="stop":key+="-"+outcome["ordinary"]["stop"]["axis"]
                counts[key]+=1
                for x in outcome["structures"]:form_sites[x["kind"]]+=1
    # Hand cases independently predeclared. Full records attached only for distinct targeted starts.
    outcomes=[];check_counts=collections.Counter()
    for c in CONTRASTS:
        name=c["case"];g=c["grant"];sel=c["selection"]
        key=f"{name}({g[0]},{g[1]})/"+'.'.join(map(str,sel))
        if key not in records:
            r=eval_start(all_starts[name],g,sel);records[key]={"case":name,"grant":g,"selection":sel,"record":r,"program":all_starts[name]}
        r=records[key]["record"];actual=facts(r,sel).get(c["fact"])
        status="MATCH" if actual==c["correct"] and actual!=c["alternative"] else "DISAGREEMENT"
        outcomes.append({**c,"key":key,"actual":actual,"status":status});check_counts[status]+=1
    for key in records:
        selected=[c["id"] for c in outcomes if c["key"]==key and c["status"]=="MATCH"]
        case_rows.append({"key":key,"contrast_ids":selected,"count":len(selected)})
    case_rows.sort(key=lambda x:(-x["count"],x["key"]))
    write("SUMMARY.json",{"counts":counts,"structures":form_sites,"hand_contrasts":check_counts,"distinct_hand_cases":len(records),"view_counts":dict(collections.Counter(c["view"] for c in outcomes if c["status"]=="MATCH"))})
    write("CONTRAST-RESULTS.json",outcomes);write("COVERAGE.json",case_rows)
    # Avoid duplicated panel data, retain every named hand case and its projected record.
    write("RECORDS.json",records)
    print(json.dumps({"counts":counts,"structures":form_sites,"hand":check_counts,"distinct_hand_cases":len(records)}))
    for o in outcomes:
        if o["status"]!="MATCH":print("DIFF",o["id"],o["correct"],o["actual"])
if __name__=="__main__":main()
