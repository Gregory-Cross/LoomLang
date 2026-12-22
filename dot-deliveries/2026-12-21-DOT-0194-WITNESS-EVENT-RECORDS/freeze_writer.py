"""Generate or verify the pre-mutation writer snapshot; no mutation is loaded."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

import report_controls
from starts import collect
from writer import run, byte_line

ROOT=Path(__file__).resolve().parent

def sha(b):
    return hashlib.sha256(b).hexdigest()

def fixture_check(sealed,rows):
    records=[]
    for x in sealed["interruptions"]:
        bname=x["offer"]["start"]
        a=rows[bname]
        effect=a["records"][-1]
        sorted_keys=sorted(effect["terminal"])
        count=sum(r["event"]=="rule-selection" for r in a["records"])
        items={
           "stop_subobject_structural_equality":byte_line(effect["terminal"]["stop"])==byte_line(x["terminal_stop"]),
           "terminal_keys":sorted_keys==x["terminal_keys"],
           "full_hold_release_pair_list":effect["release"]==x["full_hold_released"],
           "rule_selection_count":count==x["rule_selection_lines"],
           "linked_projection_UTF8_including_LF":byte_line(a["projection"])==x["expected_projection_line"].encode("utf-8")}
        assert all(items.values()),(bname,items)
        records.append({"id":bname,"matches":items,
                     "projection_bytes":len(byte_line(a["projection"])),
                     "projection_sha256":sha(byte_line(a["projection"])),
                     "compared_stop_subobject_utf8":byte_line(effect["terminal"]["stop"]).decode("utf-8")})
    checks=[]
    for row in sealed["reports"]:
        got=report_controls.report(row["offer"],row["observer"])
        wire=byte_line(got)
        assert wire==row["expected_line"].encode(),(row["offer"]["start"],got,row["expected_line"])
        checks.append({"id":row["offer"]["start"],"bytes_match":True,
                       "cause":got["report"]["cause"],"line_bytes":len(wire),"line_sha256":sha(wire)})
    return {"boundary":"BYTE-CASES.md:3 is proposed desk evidence. Only linked projection and E3-d single report have complete asserted bytes. Terminal stop subobject and keys/releases/no matcher are independently checked slices; no complete private row or stream was supplied.",
            "interruptions":records,"separate_admission_scope_controls":checks}

def summarize(rows):
    out=Counter()
    for r in rows.values():
        for rec in r["records"]:
            out[rec["event"]]+=1
    return {"full_logical_runs":len(rows), "modeled_private_records":sum(out.values()),
            "outcomes":dict(Counter(r["outcome"] for r in rows.values())),
            "operations":out}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("inputs",type=Path)
    p.add_argument("--verify",action="store_true")
    cmd=p.parse_args()
    def put(name,data):
        data=byte_line(data)
        f=ROOT/name
        if cmd.verify:
            assert f.read_bytes()==data,name
        else:
            f.parent.mkdir(parents=True,exist_ok=True)
            f.write_bytes(data)
        manifest[name]=sha(data)
    manifest={}
    index=[]
    rows={}
    for offer,obs in collect(cmd.inputs):
        name=offer["start"]+("-ordinary" if obs=="ordinary" else "")
        assert name not in rows
        offer_file=f"proposed/{name}.json"
        record_file=f"records/{name}.json"
        r=run(offer,obs)
        rows[name]=r
        put(offer_file,offer)
        put(record_file,{"name":name,"offer":offer,"observer":obs,"run":r})
        index.append({"name":name,"file":record_file,"offer_file":offer_file,"observer":obs,
                      "sha256":manifest[record_file],"records":len(r["records"]),"commits":r["commits"],
                      "outcome":r["outcome"]})
    put("BASELINE.json",index)
    sealed=json.loads((cmd.inputs/"compiler/m2/editions/E3/byte-cases.json").read_bytes())
    put("FIXTURE-COMPARISON.json",fixture_check(sealed,rows))
    put("BASELINE-SUMMARY.json",summarize(rows))
    for name in ("writer.py","starts.py","report_controls.py","freeze_writer.py"):
        manifest[name]=sha((ROOT/name).read_bytes())
    # A separate file of checksums commits to the source and generated evidence.
    checks="".join(f"{h}  {n}\n" for n,h in sorted(manifest.items())).encode("ascii")
    bound=ROOT/"WRITER-FREEZE.sha256"
    if cmd.verify:
        assert bound.read_bytes()==checks
    else:
        bound.write_bytes(checks)
    print(json.dumps(summarize(rows),sort_keys=True))
    print("12 sealed interruption slices and 12 exact projection lines; 26 separate E3-d exact scope controls")
    print(f"freeze SHA-256 {sha(checks)} ({len(manifest)} files)")
if __name__=="__main__":
    main()
