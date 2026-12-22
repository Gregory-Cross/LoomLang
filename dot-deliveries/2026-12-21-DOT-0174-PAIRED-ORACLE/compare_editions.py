"""Post-freeze scoring. Never changes the rule evaluator or its saved predictions."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import re

ABS={"state":"absent"}
OBS=("ordinary","linked-exact")
ADD="docs/spec/evaluator/CASES-ADD.md"
SUB="docs/spec/evaluator/SUB.md"
BASE="reference/ocaml/BASELINE.json"

def no_dup(items):
    d={}
    for k,v in items:
        if k in d: raise ValueError(k)
        d[k]=v
    return d

def read_json(path):
    return json.loads(path.read_bytes(),object_pairs_hook=no_dup)

def nums(s): return [int(x) for x in re.findall(r"\d+",s)]
def pair(s):
    assert re.fullmatch(r"\(\d+,\d+\)",s),s
    return nums(s)
def arr(s):
    assert s[0] in "{[" and s[-1] in "}]"
    a=nums(s)
    return list(range(a[0],a[1]+1)) if s.startswith("[") else a

def table_rows(lines,lo,hi):
    for i in range(lo,hi+1):
        s=lines[i-1].strip()
        assert s.startswith("| ") and s.endswith(" |"), (i,s)
        yield i,[x.strip() for x in s[1:-1].split("|")]

def event(site,op,a,b,interrupt):
    return {"site":site,"op":op,"left":str(a),"right":str(b),"interrupt":interrupt}

def signature(g,es):
    return (tuple(g),tuple((e["site"],e["op"],e["left"],e["right"],e["interrupt"]) for e in es))

def checksum_file(path):
    for line in (path/"PRECOMPARISON.sha256").read_text().splitlines():
        h,n=line.split()
        assert hashlib.sha256((path/n).read_bytes()).hexdigest()==h,(n,h)

def compare(public,out):
    checksum_file(out)
    pred=read_json(out/"PREDICTIONS.json")["predictions"]
    assert len(pred)==102 and len({(r["key"],r["observer"]) for r in pred})==102
    index={(r["key"],r["observer"]):r for r in pred}
    sig=collections.defaultdict(list)
    for r in pred:
        if r["observer"]=="ordinary":
            s=r["start"]
            sig[signature(s["grant"],s["events"])].append(r["key"])
    assert len(sig)==51, "do not collapse starts to equal values or shared shape"
    checks=[]; pairs=[]; unproved=[]
    def rec(source,line,scope,field,expected,actual,case):
        checks.append({"case":case,"source":source,"line":line,"scope":scope,"field":field,
                       "paper":expected,"model":actual,
                       "status":"MATCH" if expected==actual else "DIFFERENCE"})
    def unknown(source,line,scope,field,expected,case,why):
        unproved.append({"case":case,"source":source,"line":line,"scope":scope,"field":field,
                         "paper":expected,"model":ABS,"status":"NOT ESTABLISHED","reason":why})
    def join(src,line,case,g,es):
        kk=sig.get(signature(g,es),[])
        if len(kk)!=1:
            pairs.append({"paper":case,"line":line,"source":src,"grant":g,"events":es,
                          "keys":kk,"status":"UNMATCHED_OR_AMBIGUOUS"})
            return None,None
        k=kk[0]; a,b=(index[k,o] for o in OBS)
        pairs.append({"paper":case,"line":line,"source":src,"grant":g,"events":es,"model_key":k,
                      "status":"FULL_AVAILABLE_START_MATCH",
                      "observer_convention":{"ordinary":"same result or primary named stop; no readings",
                                             "linked-exact":"same selected event and respective operation's scoped purchase"},
                      "paper_context":{"definition":"pilot" if src==ADD else "trial","visit":1,
                                       "boundary":"b","scope":"root","admission":"obtained",
                                       "descriptor":"pilot-pair" if src==ADD else "sub-pair",
                                       "raw_subject_identity":"paper only, not in JSON start"}})
        return a,b
    def common(src,line,case,a,b,ordinary,debit,remaining):
        targ={"result":int(ordinary),"stop":ABS} if ordinary.isdigit() else {
            "result":ABS,"stop":{"cause":"controlled_host_interruption" if ordinary.startswith("host(") else ordinary}}
        targ.update(public_actions=[],later_readable_state=[])
        rec(src,line,"ordinary","$.ordinary",targ,a["ordinary"],case)
        rec(src,line,"linked-exact","$.ordinary",targ,b["ordinary"],case)
        if ordinary.startswith("host("):
            why="The start contains a Boolean interrupt schedule and the rules describe a controlled stop; no fixture-specific cause token was predicted."
            named=ordinary.removeprefix("host(").removesuffix(")")
            unknown(src,line,"ordinary","$.ordinary.stop.named_cause",named,case,why)
            unknown(src,line,"linked-exact","$.ordinary.stop.named_cause",named,case,why)
        for k,p in [("debit",debit),("remaining",remaining)]:
            rec(src,line,"linked-exact","$.bought."+k,p,b["bought"][k],case)
        rec(src,line,"private","$.events[-1].debit",debit,a["events"][-1]["debit"],case)
        rec(src,line,"private","$.events[-1].remaining",remaining,a["events"][-1]["remaining"],case)
    def ex(src,line,scope,enc,x,y,C,op,case):
        vals=nums(enc)
        assert vals==[int(x),int(y),C],(enc,x,y,C)
        exp="max(0,bits(x+y)-C)" if op=="Add" else "max(0,bits(max(x-y,0))-C)"
        exact={"expression":exp,"descriptor":"pilot-pair" if op=="Add" else "sub-pair",
               "row":op,"effective_C":C,"evaluated":False,"site":"add.site" if op=="Add" else "sub.site",
               "visit":1,"bound_operand_positions":["left","right"]}
        actual={k:scope[k] for k in ("expression","descriptor","row","effective_C","evaluated")}
        actual.update(site=scope["event"]["site"],visit=scope["event"]["visit"],
                      bound_operand_positions=[r["position"] for r in scope["ordered_references"]])
        rec(src,line,"linked-exact","$.bought.bound_expression (semantic binding, not identifier bytes)",exact,actual,case)
        evs=[f"nat:{x}",f"nat:{y}"]
        # Preserve two positions and any repeated NAME in the paper evidence. Adapter proves role and subject,
        # never claims these paper raw references are a historical executable's actual reference objects.
        unknown(src,line,"paper opaque identity","$.bought.bound_expression.ordered_references",evs,case,
                "Ordered paper values are mapped to equally labelled operand slots; machine raw references were not supplied.")
    def no_build(src,line,case,e,pre):
        phases=[x["phase"] for x in e["transitions"]]
        rec(src,line,"private","$.events[-1].transitions absence of full hold / stage / commit",
            [],[p for p in phases if p in ("hold_full_pair","stage_private","commit")],case)
        rec(src,line,"private","$.events[-1].transitions[-1].held",[0,0],e["transitions"][-1]["held"],case)
        rec(src,line,"private","$.events[-1].remaining after refusal",pre,e["remaining"],case)

    add=(public/ADD).read_text().splitlines()
    assert add[33].startswith("| ID |")
    for line,cells in table_rows(add,36,55):
        id,inputs,grant,branch,ws,ordinary,debit,remaining,sup=cells
        case="Add-"+id; x,y=pair(inputs); g=pair(grant)
        a,b=join(ADD,line,case,g,[event("add.site","Add",x,y,branch=="H")])
        if not a: continue
        common(ADD,line,case,a,b,ordinary,pair(debit),pair(remaining))
        e=a["events"][0]; bq=b["bought"]
        w_s,sz=ws.split("; ")
        rec(ADD,line,"private","$.events[0].quote.work",int(w_s),e["quote"]["work"],case)
        rec(ADD,line,"private","$.events[0].phase",{"W":"WorkCheck","C":"ConstructionCheck","H":"StagedBeforeCommit","K":"Commit"}[branch],e["phase"],case)
        rec(ADD,line,"private","$.events[0].size_pass_reached",branch!="W",e["size_pass_reached"],case)
        if branch=="W":
            rec(ADD,line,"private","$.events[0].possible_widths_under_work_refusal",arr(sz.removeprefix("widths ")),e["possible_widths_under_work_refusal"],case)
            work,ds,status,be=sup.split(", ",3)
            for k,p in [("work_deficit",int(work)),("construction_deficit_image",arr(ds)),
                        ("construction_status",{"U":"undetermined","OK":"sufficient","Sht":"short"}[status])]:
                rec(ADD,line,"linked-exact","$.bought."+k,p,bq[k],case)
            ex(ADD,line,bq["bound_expression"],be,x,y,g[1],"Add",case)
        else:
            rec(ADD,line,"private","$.events[0].measured_construction",int(sz.removeprefix("c=")),e["measured_construction"],case)
            if branch=="C": rec(ADD,line,"linked-exact","$.bought.construction_deficit",int(sup),bq["construction_deficit"],case)
            if branch=="H":
                ph,rrv,pr=sup.split(", ")
                for k,p in [("phase",ph),("reservation_at_interruption",pair(rrv)),("prior_committed_pair",pair(pr))]:
                    rec(ADD,line,"linked-exact","$.bought."+k,p,bq[k],case)
        if branch in ("W","C"):
            no_build(ADD,line,case,e,g)
        if branch=="W":
            rec(ADD,57,"private","$.events[0].payload_reads",[],e["payload_reads"],case)
        if branch=="K":
            rec(ADD,32,"linked-exact","$.bought.branch_supplement_keys",[],
                [k for k,v in bq.items() if k not in {"selected_site","selected_index","selected_visit","debit","remaining"} and v!=ABS],case)
    schedule=[]
    for line,cells in table_rows(add,13,15):
        s,x,y,which=cells
        schedule.append(event(s,"Add",int(x.removeprefix("nat:")),int(y.removeprefix("nat:")),which!="uninterrupted"))
    a,b=join(ADD,9,"Add-21",[90,8],schedule)
    if a:
        for i,(line,row) in enumerate(table_rows(add,19,21)):
            site,result,debit,prior,remain=row;e=a["events"][i]
            for field,targ in [("debit",pair(debit)),("prior_committed",pair(prior)),("remaining",pair(remain)),("event.site",site)]:
                actual=e["event"]["site"] if field=="event.site" else e[field]
                rec(ADD,line,"private",f"$.events[{i}]."+field,targ,actual,"Add-21")
            rec(ADD,line,"private",f"$.events[{i}].result_committed",int(result) if result.isdigit() else ABS,e["result_committed"],"Add-21")
        common(ADD,21,"Add-21",a,b,"host(fixture-interrupt)",[0,0],[33,4])
        got=a["events"][2]
        for k,p,v in [
            ("$.last_committed_event_debit",[33,3],a["last_committed_event_debit"]),
            ("$.cumulative_committed",[57,4],a["cumulative_committed"]),
            ("$.events[2].measured_construction",4,got["measured_construction"]),
            ("$.events[2].result_staged",8,got["result_staged"]),
            ("$.events[2].interruption_reservation",[33,4],got["interruption_reservation"]),
            ("$.events[2].transitions@sample_interruption.available",[0,0],next(t["available"] for t in got["transitions"] if t["phase"]=="sample_interruption")),
            ("$.events[2].transitions[-1].held",[0,0],got["transitions"][-1]["held"]),
            ("$.prefix[*].site",["prep.one","prep.two"],[x["site"] for x in a["prefix"]]),
            ("$.events[2].transitions ending",["sample_interruption","discard_staging","release"],[t["phase"] for t in got["transitions"]][-3:]),
        ]: rec(ADD,23,"private",k,p,v,"Add-21")
        for k,p in [("phase","StagedBeforeCommit"),("reservation_at_interruption",[33,4]),("prior_committed_pair",[57,4])]:
            rec(ADD,26,"linked-exact","$.bought."+k,p,b["bought"][k],"Add-21")
    sub=(public/SUB).read_text().splitlines()
    assert sub[51]=="## Fixed starts and expected paper records"
    work_rows={c[0]:(ln,c) for ln,c in table_rows(sub,103,114)}
    con_rows={c[0]:(ln,c) for ln,c in table_rows(sub,122,127)}
    for line,cols in table_rows(sub,66,93):
        case,l,r,headers,grant,work,ph,reach,demand,desc,debit,remain=cols
        x,y=int(l.removeprefix("nat:")),int(r.removeprefix("nat:"));g=pair(grant)
        a,b=join(SUB,line,case,g,[event("sub.site","Sub",x,y,False)])
        if not a: continue
        e=a["events"][0]; q=b["bought"]; ordinary=desc.removesuffix(" stop").removeprefix("return ")
        common(SUB,line,case,a,b,ordinary,pair(debit),pair(remain))
        for k,p,v in [
            ("headers",pair(headers),e["headers"]),("pre_attempt",g,e["pre_attempt"]),
            ("quote.work",int(work),e["quote"]["work"]),("phase",ph,e["phase"]),
            ("size_pass_reached",reach=="yes",e["size_pass_reached"]),
        ]: rec(SUB,line,"private","$.events[0]."+k,p,v,case)
        rec(SUB,line,"linked-exact","$.bought.pre_attempt",g,q["pre_attempt"],case)
        if demand.endswith("measured"):
            rec(SUB,line,"private","$.events[0].measured_construction",nums(demand)[0],e["measured_construction"],case)
        elif demand.endswith("by width"):
            rec(SUB,line,"private","$.events[0].quote.known_from_width_alone",nums(demand)[0],e["quote"]["known_from_width_alone"],case)
        else:
            assert demand=="q"
            rec(SUB,line,"private","$.events[0].quote.measured_construction",ABS,e["quote"]["measured_construction"],case)
        if ph in ("WorkCheck","ConstructionCheck"):
            rec(SUB,line,"linked-exact","$.bought.phase",ph,q["phase"],case)
            rec(SUB,line,"linked-exact","$.bought.primary_reason",ordinary,q["primary_reason"],case)
            no_build(SUB,line,case,e,g)
        if ph=="WorkCheck":
            ln,row=work_rows[case]
            _,w,wd,width,cd,ds,lo,st,eb=row
            is_q=cd=="q"
            for k,p,v in [
                ("requested_work",int(w),q["requested_work"]),("work_deficit",int(wd),q["work_deficit"]),
                ("width_check.possible_widths",arr(width),q["width_check"]["possible_widths"]),
                ("requested_construction.term","bits(max(x-y,0))" if is_q else nums(cd)[0],
                 q["requested_construction"]["term"] if is_q else q["requested_construction"]),
                ("construction_deficit_image",arr(ds),q["construction_deficit_image"]),
                ("construction_deficit_lower_bound",int(lo),q["construction_deficit_lower_bound"]),
                ("construction_status",st,q["construction_status"]),
            ]: rec(SUB,ln,"linked-exact","$.bought."+k,p,v,case)
            ex(SUB,ln,q["bound_expression"],eb,x,y,g[1],"Sub",case)
            for name,p,v in [("payload_reads",[],e["payload_reads"]),
                             ("transitions[ever nonzero hold]",[],[t["held"] for t in e["transitions"] if t["held"]!=[0,0]]),
                             ("always available",[g],[t["available"] for t in e["transitions"]][:1] if all(t["available"]==g for t in e["transitions"]) else [t["available"] for t in e["transitions"]]),
                             ("result_staged",ABS,e["result_staged"])]:
                rec(SUB,99,"private","$.events[0]."+name,p,v,case)
        elif ph=="ConstructionCheck":
            ln,row=con_rows[case]
            _,requested,deficit,released,free=row
            rec(SUB,ln,"linked-exact","$.bought.requested pair",pair(requested),[q["requested_work"],q["requested_construction"]],case)
            rec(SUB,ln,"linked-exact","$.bought.deficit pair",pair(deficit),[q["work_deficit"],q["construction_deficit"]],case)
            t=next(t for t in e["transitions"] if t["phase"]=="size_pass")
            rec(SUB,ln,"private","$.events[0].transitions@size_pass.held",pair(released),t["held"],case)
            rec(SUB,ln,"private","$.events[0].transitions@size_pass.available",pair(free),t["available"],case)
            rec(SUB,118,"private","$.events[0].transitions[-1].phase","release",e["transitions"][-1]["phase"],case)
        else:
            rec(SUB,129,"private","$.prefix length",1,len(a["prefix"]),case)
            rec(SUB,129,"private","$.events[0].transitions sequence",["quote_headers","check_work","hold_work","size_pass","check_construction","hold_full_pair","stage_private","commit"],[t["phase"] for t in e["transitions"]],case)
            rec(SUB,129,"private","$.events[0].transitions[-1].held",[0,0],e["transitions"][-1]["held"],case)
            rec(SUB,60,"linked-exact","$.bought.refusal_supplements",[],
                [k for k,v in q.items() if k not in {"selected_site","selected_index","selected_visit","pre_attempt","debit","remaining"} and v!=ABS],case)
    for src,ln,nm,st in [(ADD,5,"Add paper shared header","pilot/pilot-pair/B0/P0/A0/K0/H0/root/b"),(SUB,56,"Sub paper shared header","trial/sub-pair/B0/paper-sub/A0/K0/H0/root/b")]:
        unknown(src,ln,"scope","paper raw header identifiers",st,nm,
                "Model fixed descriptor and role-by-site, visit, scope and source start only; no implementation or historic identifiers were assigned.")
    paper={x["model_key"]:x for x in pairs if "model_key" in x}
    rback=[{"model_key":r["key"],"paper":paper[r["key"]]["paper"] if r["key"] in paper else None,
            "status":"MATCHED" if r["key"] in paper else "EXTRA_JSON_CONTROL"}
           for r in pred if r["observer"]=="ordinary"]
    assert len(pairs)==49 and len(rback)==51
    diff=[x for x in checks if x["status"]=="DIFFERENCE"]
    return {"paper_to_model":pairs,"model_to_paper":rback,"field_checks":checks,
            "field_differences":diff,"not_established":unproved},pred

def baseline(public,pred):
    base=read_json(public/BASE)
    rows=base["runner_input_map"]
    assert len(rows)==94 and len({(a["table"],a["case"],a["observer"]) for a in rows})==94
    rmap={(r["start"]["table"]+"-starts.json",r["key"].split(":",1)[1],r["observer"]):r for r in pred}
    inventory=[]; joined=set(); counts=collections.Counter(); witnesses=0
    for n,row in enumerate(rows,1):
        table,case,obs=row["table"],row["case"],row["observer"]
        a=row["argv"]; kind=a[5]
        assert a[:2]==[case,obs] and obs in ("ordinary","trial-exact")
        counts[table,obs]+=1
        base_row={"base_map_index":n,"key":row["key"],"case":case,"table":table,"observer_label":obs,
                  "record_counts_as_asserted":row["lines"],"offset_as_asserted":row["offset"],
                  "byte_length_as_asserted":row["bytes"],"digest_as_asserted":row["sha256"]}
        if kind=="graph":
            assert "graph-starts.json" in table
            inventory.append(base_row|{"status":"GRAPH_NOT_COMPARED"})
            continue
        assert kind=="obtained"
        key=(table,case,"ordinary" if obs=="ordinary" else "linked-exact")
        assert key in rmap
        r=rmap[key];s=r["start"];f=11
        assert (len(a)-f)%5==0 # 11 header fields then flat groups of 5
        ev=[event(a[i],a[i+1],a[i+2],a[i+3],a[i+4]=="interrupt") for i in range(11,len(a),5)]
        checks={"ordered_request":signature(list(map(int,a[7:9])),ev)==signature(s["grant"],s["events"]),
                "schedule_tokens":all(a[i] in ("none","interrupt") for i in range(15,len(a),5)),
                "selected":a[10]==s["events"][-1]["site"],"baseline_inventory_count":row["lines"]["start"]==1,
                "witness_count_convention":row["lines"]["witness"]==len(r["events"]),
                "one_projection_count":row["lines"]["projection"]==1,
                "obtained_invocation":a[6]=="0" and a[9]=="normal","observer_label_coverage":True}
        joined.add((r["key"],r["observer"])); witnesses+=row["lines"]["witness"]
        inventory.append(base_row|{"status":"OBTAINED_METADATA_ONLY","source_key":r["key"],
                        "projection_convention":key[2],"checks":checks})
    missing=[{"model_key":r["key"],"observer":r["observer"],"status":"EXTRA_GRID_NOT_IN_BASE47"}
             for r in pred if (r["key"],r["observer"]) not in joined]
    assert len(joined)==66 and len(missing)==36
    fixture=[]
    for f in base["fixtures"]:
        if f["path"] in {"add-obtained-starts.json","sub-obtained-starts.json"}:
            raw=(public/"reference/ocaml"/f["path"]).read_bytes()
            fixture.append({"path":f["path"],"declared_bytes":f["bytes"],"declared_sha256":f["sha256"],
                            "match":len(raw)==f["bytes"] and hashlib.sha256(raw).hexdigest()==f["sha256"]})
    return {"edition_label":base["base"],"source_model_pin":pred[0].get("pin", "c951da7fc4994818d94298b0dccbdc467b598026"),
            "count_by_table_observer":[[*k,v] for k,v in sorted(counts.items())],
            "obtained_receipt_witness_count":witnesses,"source_fixture_checks":fixture,
            "model_outside_baseline":missing,"entries":inventory,
            "scope":"Declared historical roster and part counts only. No decode, private evidence, exit comparison, digest preimage, model-log/output identity or runtime qualification."}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--public-root",type=Path,default=Path("public"))
    p.add_argument("--out",type=Path,default=Path("out"))
    a=p.parse_args()
    x,pred=compare(a.public_root,a.out)
    base=baseline(a.public_root,pred)
    for file,obj in [("CROSSWALK_AND_FIELDS.json",x),("BASELINE_INVENTORY.json",base)]:
        (a.out/file).write_text(json.dumps(obj,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    print("paper",len(x["paper_to_model"]),"model",len(x["model_to_paper"]),"joins",
          sum("model_key" in p for p in x["paper_to_model"]))
    print("field scores",collections.Counter((r["scope"],r["status"]) for r in x["field_checks"]),
          "unavailable",collections.Counter(r["scope"] for r in x["not_established"]))
    if x["field_differences"]: print(x["field_differences"][:3])
    print("baseline",collections.Counter(r["status"] for r in base["entries"]),
          "metadata checks",collections.Counter((k,v) for r in base["entries"] for k,v in r.get("checks",{}).items()),
          "outside",len(base["model_outside_baseline"]),"witness labels",base["obtained_receipt_witness_count"])

if __name__=="__main__": main()
