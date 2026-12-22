"""Measure serial fixed 4/6/8 Loom fixtures. No external uses."""
from hashlib import sha256
from time import perf_counter
from collections import Counter
import argparse
import json
import resource
import sys
from pathlib import Path
from fixture import WIDTHS, KS, NORMAL, ddoc, encode, names
from paper_measure import measure
from short_names import alphadoc

def digest(obj):
    return sha256(json.dumps(obj,separators=(",",":"),sort_keys=True).encode()).hexdigest()

def table_summary(r, archived):
    keys=("compatibility_table","matrix_order_mates")
    if r["status"]!="returned":
        return
    assert r["answer"]==archived["answer"],(r["t"],r["mode"],r["answer"])
    assert all(r[k]==archived[k] for k in keys),(r["t"],r["mode"])
    r["matrix_exact_against_0178"]=len(r[keys[0]])**2
    r["actual_pairing_order_sha256"]=digest(r[keys[1]])
    r["actual_table_sha256"]=digest(r[keys[0]])
    for k in keys: r.pop(k)

def run(args):
    sys.setrecursionlimit(8192)
    historical=json.loads((args.prior/"PANEL.json").read_text())
    old={r["t"]:r for r in historical["runs"] if r["arm"]=="clock"}
    rows=[]
    for t, k, mode, bt, frames in args.cases:
        fault=("bad-left-tail-shape" if args.reproduce_rejected_trim and
               mode in ("trim","trim-sym") else None)
        doc=ddoc(t,k,"group" if mode=="let-only" else mode,fault=fault)
        a=perf_counter()
        r=measure(doc,"clock",t,fast=t==8,branch_tail=bt,frame_cap=frames)
        r.update(mode=mode,k=k,branch_tail=bt,limit_frames=frames)
        if mode=="group" and k==NORMAL and r["status"]=="returned":
            assert all(r[j]==old[t][j] for j in
                  ("paid_steps","debit","modeled_event_stream_sha256","compact_model_bytes",
                   "greatest_open_frames","stages","records_by_kind"))
        if args.stage=="groups" and r["status"]=="returned" and k!=NORMAL:
            lim=max(5,3+({4:3,6:15,8:105}[t]-1)//k)
            assert r["greatest_open_frames"]==lim,(t,k,r["greatest_open_frames"],lim)
        if r["status"]=="returned" or mode!="let-only":
            table_summary(r,old[t])
        r["readable_bytes"]=len(encode(doc,True).encode())
        r["compact_bytes"]=len(encode(doc).encode())
        r["alpha_short_sites_compact_bytes"]=len(encode(names(doc)).encode())
        r["alpha_all_compact_bytes"]=len(encode(alphadoc(doc)[0]).encode())
        r["rejected_draft"]=bool(fault)
        r["written_sites"]=sum(len(f["sites"]) for f in doc["program"]["definitions"].values())
        r["seconds"]=round(perf_counter()-a,3)
        r["peak_rss_kib"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        rows.append(r)
        args.out.write_text(json.dumps(rows,indent=2)+"\n")
        print(t,k,mode,r["status"],r["answer"],r["paid_steps"],r["debit"],r["greatest_open_frames"],
              r["modeled_records"],r["compact_model_bytes"],r["alpha_short_sites_compact_bytes"],
              r["first_stop"] if r["status"]!="returned" else None,r["seconds"],flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage",choices=("groups","alternatives","let-only","one"))
    p.add_argument("--prior",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--t",nargs="+",type=int,choices=WIDTHS,default=WIDTHS)
    p.add_argument("--k",nargs="+",type=int,choices=KS,default=KS)
    p.add_argument("--arm",nargs="+",default=("skinny","trim","sym","trim-sym","trim-sym-special"))
    p.add_argument("--reproduce-rejected-trim",action="store_true")
    a=p.parse_args()
    if a.stage=="groups": a.cases=[(t,k,"group",True,64) for t in a.t for k in (NORMAL,*a.k)]
    elif a.stage=="alternatives": a.cases=[(t,k,m,True,64) for t in a.t for k in a.k for m in a.arm]
    elif a.stage=="let-only": a.cases=[(4,NORMAL,"let-only",False,64),(6,NORMAL,"let-only",False,64),
                                      (6,NORMAL,"let-only",False,256)]
    else: a.cases=[(t,k,m,True,64) for t in a.t for k in a.k for m in a.arm]
    run(a)
if __name__=="__main__": main()
