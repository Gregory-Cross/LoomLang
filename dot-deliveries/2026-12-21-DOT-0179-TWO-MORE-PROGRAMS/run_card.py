"""Generate and check paper fixtures; bounded standard library author evidence."""
from argparse import ArgumentParser
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from itertools import combinations, permutations
import json
from pathlib import Path
from time import monotonic
from build_programs import (HERE, canon_doc, graph_specs, labelled_edges, micro_docs,
                            tree_doc, write)
from independent_graphs import kirchhoff, mask_for, orbit_classes, write_bits
from paper_meter import Engine, bits, load


SELECTORS = ("W","C","WC")
NAME_KIND = {"TREE-K3":"tree","TREE-K4":"tree","TREE-K5":"tree","TREE-C4":"tree",
             "TREE-TRIANGLE-PLUS-ISOLATE":"tree","TREE-WRONG-ACCEPT-CYCLE":"tree",
             "CANON-P3":"canon","CANON-P4":"canon","CANON-WRONG-MAX":"canon"}
ANCHORS = {"TREE-K3":3,"TREE-K4":16,"TREE-K5":125,"TREE-C4":4,"TREE-TRIANGLE-PLUS-ISOLATE":0}
EXPECTED_MICRO = {"MICRO-REUSE":(2,2,2,0),"MICRO-WRAP-GET":(2,5,10,2),
                  "MICRO-LENGTH-LITERAL":(2,2,2,0),"MICRO-LENGTH":(2,3,5,2),
                  "MICRO-ONE-POSITION":(2,4,4,0),"MICRO-TWO-POSITIONS":(2,5,5,0),
                  "MICRO-DIRECT":(1,4,27,1),"MICRO-CHOOSE":(1,7,53,3)}


def scan_trail(t):
    a = []
    while t:
        assert type(t) is tuple and len(t)==2 and len(a)<10
        v,t=t
        a.append(v)
    return tuple(a)


class Instrumented(Engine):
    """The borrowed 0176 evaluator plus independent observations at completed helpers."""
    def __init__(self,d):
        super().__init__(d)
        self.candidates=[]
        self.depth_in=dict()

    def invoke(self, name, args, act, frames):
        self.depth_in[name]=max(self.depth_in.get(name,0),frames)
        got=super().invoke(name,args,act,frames)
        if name=="score":
            self.candidates.append((tuple(sorted(scan_trail(args[1]))),got.value))
        elif name=="rowcode":
            self.candidates.append((scan_trail(args[2]),got.value))
        return got

    def run(self):
        o=super().run()
        o["complete_candidates"] = self.candidates
        o["max_frames_at_definition"] = self.depth_in
        o["charged_form_events"] = sum(o["paid_by_operation"].get(k,0)
             for k in ("tuple","case","add","compare","length"))
        return o


def evaluate(d):
    return Instrumented(d).run()


def fingerprint(data):
    return sha256(json.dumps(data,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode("ascii")).hexdigest()


def exact_grant(d):
    broad=evaluate(d)
    assert broad["status"] == "returned", broad["first_stop"]
    d["grant"]=broad["debit"]
    result=evaluate(d)
    assert result["status"]=="returned" and result["available"]=={"W":0,"C":0}
    assert result["answer"]==broad["answer"]
    assert result["greatest_open_frames"] == broad["greatest_open_frames"]
    return result


def summary(r):
    fields = ("status","answer","first_stop","paid_steps","debit","available",
              "greatest_open_frames","activations","tail_self_reuses","node_reaches",
              "paid_by_operation","debit_by_operation","structural_by_kind","charged_form_events",
              "formed_misses","witnesses_assigned","linked_exact_sample","max_frames_at_definition",
              "modeled_event_stream_sha256")
    o={k:r[k] for k in fields}
    o["candidate_count"]=len(r["complete_candidates"])
    o["candidate_answer_histogram"]=sorted(Counter(v for _,v in r["complete_candidates"]).items())
    o["candidate_digest"]=fingerprint(r["complete_candidates"])
    return o


def correct_candidates(kind,n,edges,o,mutant=False):
    paths=tuple(x for x,_ in o["complete_candidates"])
    if kind=="tree":
        expected=set(combinations(sorted(edges),n-1))
    else:
        expected=set(permutations(range(n)))
    assert set(paths)==expected and len(paths)==len(expected)
    for trial, observed in o["complete_candidates"]:
        if kind=="tree":
            actual=kirchhoff(n,trial)
            assert actual in (0,1)
            if mutant:
                assert actual==0 and observed==1
            else:
                assert observed==actual
        else:
            inv={old:new for new,old in enumerate(trial)}
            actual=write_bits(n, ((inv[u],inv[v]) for u,v in edges))
            assert observed==actual
    return len(paths)


def case_lines(results):
    for k,v in results.items():
        d=v["debit"]
        print(k, v["status"], v["answer"], v["paid_steps"], d["W"],d["C"],
              v["charged_form_events"],v["formed_misses"],v["greatest_open_frames"],v["candidate_count"],
              flush=True)


def census(calibrate_only=False,check_existing=False):
    starts,results={},{}
    found={}
    canonical={n:orbit_classes(n) for n in (3,4)}
    cand_inventory={}
    tree_spec={}
    for folder,name,n,es,mutant in graph_specs():
        kind=NAME_KIND[name]
        d=(tree_doc if kind=="tree" else canon_doc)(name,n,es,mutant)
        r=exact_grant(d)
        ccount=correct_candidates(kind,n,es,r,mutant)
        lo=hi=None
        if kind=="tree":
            expect=kirchhoff(n,es)
            if mutant:
                assert expect==0 and r["answer"]==1
            else:
                assert expect==ANCHORS[name]==r["answer"]
            tree_spec[name]={"n":n,"edges":es,"laplacian_determinant":expect,"subsets":ccount}
        else:
            (lo,hi)=canonical[n][0][mask_for(n,es)]
            expect=lo
            assert r["answer"] == (hi if mutant else lo)
            assert min(v for _,v in r["complete_candidates"])==lo
            assert max(v for _,v in r["complete_candidates"])==hi
            if mutant:
                assert hi != lo
        found[name]={"n":n,"input_edges":es,"correct_answer":expect,"variant":mutant,
                     "min_orbit_code":lo,"max_orbit_code":hi}
        starts[name]=(folder,d)
        results[name]=summary(r)
        cand_inventory[name]=r["complete_candidates"]
    for name in ("TREE-K4","CANON-P4"):
        _,d=starts[name]
        full=results[name]
        operand=full["answer"]
        a=bits(operand)
        p=bits(2*(a+1+2))
        w=a+1+3*(a+1)+4*p
        c=a
        rt=["main",d["program"]["definitions"]["main"]["root"]]
        assert full["linked_exact_sample"] == {"selected_debit":[w,c],
                                               "available":{"W":0,"C":0},"basis":"selected-commit"}
        for k in SELECTORS:
            short=deepcopy(d); nn=name+"-SHORT-"+k
            short["start"]=short["context"]["program"]=nn
            for t in k:
                short["grant"][t]-=1
            r=evaluate(short)
            assert r["status"]=="allowance-stop" and r["answer"] is None
            a0=r["first_stop"]
            assert a0["op"]=="add" and a0["site"]==rt and a0["visit"]==1
            assert a0["axis"]==("work" if "W" in k else "construction")
            assert r["paid_steps"]==full["paid_steps"]-1
            assert r["debit"]=={"W":full["debit"]["W"]-w,"C":full["debit"]["C"]-c}
            assert r["available"]=={"W":w-("W" in k),"C":c-("C" in k)}
            assert a0["deficit"][0]==int("W" in k)
            assert r["complete_candidates"]==cand_inventory[name]
            assert r["linked_exact_sample"]=={"selected_debit":[0,0],
                "available":r["available"],"basis":"admitted-end-no-selected-commit"}
            if "W" in k:
                assert a0["sizing"]=="unreached"
                assert a0["construction_deficit_image"]==([0,1] if k=="W" else [1,2])
            else:
                assert a0["sizing"]=="work-held" and a0["released"]==[w,0]
                assert a0["deficit"]==[0,1]
            starts[nn]=("controls",short)
            results[nn]=summary(r)
    for d in micro_docs():
        name=d["start"]
        r=exact_grant(d)
        o=(r["answer"],r["paid_steps"],r["debit"]["W"],r["debit"]["C"])
        if name in EXPECTED_MICRO:
            assert o==EXPECTED_MICRO[name], (name,o,EXPECTED_MICRO[name])
        else:
            assert name=="MICRO-BARE-NONE" and o==(1,6,31,3),o
            assert r["structural_by_kind"]["analysis-select"]==2
        starts[name]=("controls",d)
        results[name]=summary(r)
    case_lines(results)
    orbit_rows=[]
    if not calibrate_only:
        def resolved_natural_program(d):
            f=deepcopy(d["program"])
            for definition in f["definitions"].values():
                for row in definition["sites"].values():
                    if row[0]=="literal":
                        number=d["pool"][row[1]]
                        assert type(number) is int and number>=0
                        row[1]=number
            return f
        n=4
        oracle,parts=canonical[n]
        slots=labelled_edges(n)
        for mask in range(1<<len(slots)):
            es=tuple(uv for j,uv in enumerate(slots) if mask & (1<<j))
            name=f"CANON-64-{mask:02}"
            d=canon_doc(name,n,es)
            if check_existing:
                record=load(HERE/"programs/CANON-P4.json")
                assert resolved_natural_program(d)==resolved_natural_program(record)
            r=evaluate(d)
            assert r["status"]=="returned",r["first_stop"]
            assert r["answer"]==oracle[mask][0],(mask,r["answer"],oracle[mask])
            ccount=correct_candidates("canon",n,es,r)
            assert ccount==24
            orbit_rows.append({"mask":mask,"present_edges":es,"name":r["answer"],"orbit_size":len(parts[r["answer"]]),
                               "paid_steps":r["paid_steps"],"debit":r["debit"],"depth":r["greatest_open_frames"],
                               "activated":r["activations"],"formed_misses":r["formed_misses"],
                               "candidate_digest":fingerprint(r["complete_candidates"])})
        got=Counter(r["name"] for r in orbit_rows)
        assert len(got)==11 and sorted(got.values())==sorted(map(len,parts.values()))
        assert got == Counter({k:len(v) for k,v in parts.items()})
        print("CANON-64",len(orbit_rows),"labelled",len(got),"orbits",
              sum(x["paid_steps"] for x in orbit_rows),"paid_steps",
              sum(x["depth"] for x in orbit_rows),"summed_per_run_maxima",
              sum(r["debit"]["W"] for r in orbit_rows),"work",
              sum(r["debit"]["C"] for r in orbit_rows),"construction",flush=True)
    return starts,results,{"examples":found,"tree_determinants":tree_spec,
                          "orbit_partition_n4":canonical[4][1],"canon_64":orbit_rows}


def blobs(starts,results,independent,out):
    for name,(folder,d) in starts.items():
        write(out/folder/(name+".json"),d)
    write(out/"RESULTS.json",results)
    write(out/"INDEPENDENT.json",independent)


def main():
    a=ArgumentParser(description=__doc__)
    a.add_argument("--check-existing",action="store_true",
                   help="recompute in memory and require equality with saved bytes/JSON")
    a.add_argument("--pilot",action="store_true",help="skip in-memory 64-start census and do not write")
    parsed=a.parse_args()
    t=monotonic()
    starts,results,independent=census(parsed.pilot,parsed.check_existing)
    if parsed.check_existing:
        assert not parsed.pilot
        def check_bytes(path,obj):
            fresh=json.dumps(obj,indent=2,ensure_ascii=True,allow_nan=False)+"\n"
            assert path.read_bytes()==fresh.encode("utf-8"),path.name
        for name,(folder,d) in starts.items():
            path=HERE/folder/(name+".json")
            assert d==load(path)
            check_bytes(path,d)
        check_bytes(HERE/"RESULTS.json",results)
        check_bytes(HERE/"INDEPENDENT.json",independent)
        print(f"verified byte-for-byte {len(starts)} documents + 2 evidence files (no writes)",
              flush=True)
    elif not parsed.pilot:
        blobs(starts,results,independent,HERE)
        print(f"wrote {len(starts)} documents + 2 evidence files",flush=True)
    print(f"runtime_s {monotonic()-t:.3f}",flush=True)


if __name__=="__main__":
    main()
