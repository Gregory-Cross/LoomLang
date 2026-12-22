"""Verify the independent bounded results against the sealed public summaries."""
from pathlib import Path
import json
import sys

here = Path(__file__).resolve().parent

def read(p):
    return json.loads(p.read_bytes())

def local(s):
    return read(here / (s + ".json"))

def nums(d):
    return [d["W"], d["C"]]

def main():
    p = Path(sys.argv[1]) / "dot-deliveries/2026-12-21-DOT-0185-CHEAPER-RANK"
    old = read(p / "preferred/RESULTS.json")
    for axis in ("W","C"):
        base = read(p / "preferred/H8.min.json")
        base["grant"][axis] -= 1
        assert base == read(p / f"preferred/H8-{axis}-short.json")
    hs = {
        4:(2,[6430,743],2365,3128,5,3),
        6:(4,[74186,8688],36192,47417,5,15),
        8:(8,[2522590,370420],1384669,1858633,55,105),
    }
    for t,e in hs.items():
        rank,pair,paid,recs,frames,case_visit=e
        for short in ("","-W","-C"):
            v=local(f"H{t}"+short)
            w=local(f"H{t}"+short+"-prior-wire")
            assert v["frames"]==frames
            for k in v.keys() & w.keys() - {"prior_0185_paper_encoding","logical_sizes","profile","declared_caps","tail_policy","reduced_grant","private_last_record"}:
                assert v[k]==w[k],(t,short,k)
            prior=w["prior_0185_paper_encoding"]
            assert prior["records"]==v["private_records"]
            assert prior["tenth_bytes_by_record"][str(prior["records"])]==prior["bytes"]
            assert sum(prior["records_by_kind"].values())==prior["records"]
            assert sum(prior["bytes_by_kind"].values())==prior["bytes"]
            for x in v["logical_sizes"].values():
                assert sum(x["records_by_kind"].values())==v["private_records"]+1
                assert sum(x["bytes_by_kind"].values())==x["bytes"]
                assert x["tenth_bytes_by_record"][str(v["private_records"]+1)]==x["bytes"]
            if not short:
                assert (v["answer"],v["debit"],v["paid"],v["private_records"])==(rank,pair,paid,recs)
            else:
                stop=v["first_stop"]
                if short=="-W":
                    assert (v["paid"],stop["operation"],stop["axis"],stop["request"],stop["visit"])==(paid-1,"local","work",[1,0],1)
                if short=="-C":
                    assert (v["paid"],stop["operation"],stop["axis"],stop["request"],stop["visit"])==(paid-10,"case","construction",[3,2],case_visit)
                assert v["answer"] is None and v["status"]=="allowance-stop"
            if t==8:
                historical = old if not short else next(x for x in old["author_cut_checks"] if x["axis"]==short[1:])
                assert prior["sha256"]==historical["modeled_event_stream_sha256"]
                assert prior["bytes"]==historical["compact_model_bytes"]
                assert v["debit"]==nums(historical["debit"])
                assert v["available"]==nums(historical["available"])
                assert v["paid"]==historical["paid_steps"]
                assert v["private_records"]==historical["modeled_records"]
                if not short:
                    assert prior["bytes_by_kind"]==historical["compact_model_bytes_by_kind"]
                    assert prior["records_by_kind"]==historical["records_by_kind"]
                else:
                    assert prior["last_private_record"]==historical["stop"]
            print(f"H{t}{short}: matched named semantic summary; prior private stream {prior['records']} rows, {prior['bytes']} bytes, {prior['sha256']}")
        x=local(f"H{t}")
        if t<8:
            for ext,policy in (("-let-only","let-only"),("-no-reuse","off")):
                y=local(f"H{t}"+ext)
                assert y["frames"]==x["unbounded_counterfactual_frames_at_def_activation"][policy][0]
                assert y["answer"]==rank and y["debit"]==pair
        else:
            y=local("H8-let-only")
            assert y["status"]=="CAPPED" and y["frames"]==1024
            assert x["unbounded_counterfactual_frames_at_def_activation"]["let-only"][0]>1024
        print("  counterfactual open frames (depth, definition, activation)",x["unbounded_counterfactual_frames_at_def_activation"])
    print("No real E3 byte stream, native execution, or physical storage bound checked.")

if __name__=="__main__":
    main()
