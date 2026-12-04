"""Passive regression controls for the integrated M1 build format."""
from pathlib import Path
from unittest.mock import patch
import argparse
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import machine
import production_ranges
from image import GateError, PE, agree, checked_file, read_json
from production_build import check_identity


def run(plan, dump, good):
    raw=checked_file(plan["image"])
    pe=PE(raw)
    checks=[]
    def expect(name,fn,status,check):
        try:
            rec=fn()
        except GateError as err:
            rec=err.record
        agree([rec["status"],rec["check"]],[status,check],"production negative control",case=name)
        checks.append({"case":name,"observed":{k:rec[k] for k in ("status","check","index","line","rva","section","offset","file_offset","expected","actual") if k in rec}})
        return rec
    first=next(iter(good["owned_assembly"]["program.o"]["functions"].values()))[0]
    leaf=good["resources"][0]["rva"]
    unwind=pe.values(pe.dirs[3][0],"<III")[2]
    for name,rva in [("owned instruction byte",first),("resource payload byte",leaf),("unwind byte",unwind)]:
        mutated=bytearray(raw);off=pe.offset(rva,1);mutated[off]^=1
        rec=expect(name,lambda:machine.compare(plan,bytes(mutated),dump),"MISMATCH","range byte")
        agree([rec["rva"],rec["file_offset"],rec["actual_byte"],rec["expected_byte"]],
              [rva,off,mutated[off],raw[off]],"production first differing byte evidence",case=name)
    r=read_json(checked_file(plan["build"]))
    cmd=r["commands"][0]
    held=dict(cmd["held_file"],file_index=True)
    expect("Boolean file index",lambda:check_identity(held,cmd["tool"],cmd["name"]),"MISMATCH","preserved file identity")
    # The actual candidate at index one is unreadable. A nominal row two does
    # not prove that a complete row one exists at a one-row allowance.
    start,size=pe.dirs[3];section=pe.section(start,12)
    original=pe.read
    def damaged(at,n):
        if at==start+12:raise GateError("INCOMPLETE","short exception record",rva=at)
        return original(at,n)
    with patch.object(production_ranges,"MAX_STATES",1):
        op=lambda:production_ranges._exception_ranges(pe,section,[],{"rva":start,"size":size},{},{},{})
        with patch.object(pe,"read",damaged):fault=expect("unreadable extra exception row",op,"INCOMPLETE","short exception record")
        agree(fault["index"],1,"first unreadable exception index")
        cap=expect("backed extra exception row",op,"CAPPED","production exception records")
        agree(cap["index"],1,"first backed extra exception index")
    return {"status":"PASS","checks":checks}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ("plan","plan_digest","listing","static","output"):
        parser.add_argument(arg)
    args=parser.parse_args()
    plan=machine.read_plan(Path(args.plan),args.plan_digest)
    good=read_json(Path(args.static).read_bytes())
    agree([good["status"],good["plan_sha256"]],["MATCH",args.plan_digest],"positive production control")
    report=run(plan,Path(args.listing).read_bytes(),good)
    machine.write_record(Path(args.output),report)
    print(report["status"],len(report["checks"]),"directed production controls")
