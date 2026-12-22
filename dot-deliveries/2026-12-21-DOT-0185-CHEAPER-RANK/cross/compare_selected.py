"""Check author JSON metrics against already produced independent outputs."""
import json
import sys
from pathlib import Path
def lines(p):
    return [json.loads(s) for s in Path(p).read_text().splitlines()]
def pair(o):
    return [o["W"],o["C"]]
def main():
    d=Path(sys.argv[1])
    author=json.loads((d/"SELECTED.json").read_text())
    own=lines("BASELINE.jsonl")+lines("CANDIDATE.jsonl")
    by={(v["t"],v["variant"]):v for v in own if "variant" in v}
    cutoff={"W":"work-1","C":"construction-1"}
    fields=(
        ("status","status",lambda x:x),
        ("answer","value",lambda x:x),
        ("debit","debit",pair),
        ("available","available",pair),
        ("paid_steps","paid",lambda x:x),
        ("greatest_open_frames","max_open_frames",lambda x:x),
        ("modeled_records","records_of_defined_model",lambda x:x),
        ("grant","grant",pair),
    )
    for v in author["documents"]+author["stops"]:
        known=by[v["t"],cutoff.get(v.get("axis"),"exact")]
        for their,our,f in fields:
            assert f(v[their])==known[our],(v["t"],v.get("axis"),their,v[their],known[our])
        sample=v["linked_exact_sample"]
        assert pair(sample["available"])==known["sample"]["available"]
        assert sample["selected_debit"]==known["sample"]["debit"]
        print(v["t"],known["variant"], "agrees on return, debits, grant, frames, defined records, available and linked sample")
        if "stop" in v:
            actual=known["first_cut"]
            derived=[actual["deficit_W"],actual["deficit_C_image"][0]]
            sent=v["stop"]
            assert derived==sent["deficit"]
            assert sent["before"]==sent["after"] and pair(sent["after"])==actual["before"]
            assert sent["quote"]==[actual["request_W"],actual["request_C"]]
            assert sent["outcome"]=="refused"
            assert (sent["site"],sent["visit"],sent["activation"],sent["op"],sent["axis"]) == (
                actual["site"],actual["visit"],actual["activation"],actual["kind"],actual["axis"])
            print(v["t"],known["variant"],"deficits",derived, "author stop",sent, "independent",actual)
if __name__=="__main__":
    main()
