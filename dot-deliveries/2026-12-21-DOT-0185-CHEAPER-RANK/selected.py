"""Emit exact selected paper fixtures, check one-short controls and bindings."""
from argparse import ArgumentParser
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from time import perf_counter
import json
import resource
import sys
from fixture import WIDTHS,ARMS,KS,ddoc,encode,emit
from paper_measure import measure
from short_names import alphadoc

MATCH_FIELDS=("status","answer","available","debit","paid_steps","greatest_open_frames",
              "modeled_records","modeled_event_stream_sha256","compact_model_bytes",
              "formed_misses","structural_by_kind","paid_by_operation","linked_exact_sample")
def stamp(b):return sha256(b).hexdigest()
def metrics(r):return {k:r[k] for k in MATCH_FIELDS}
def strip_only_json_whitespace(b):
    # No nonlexical changes to the JSON object or the written field order.
    result=bytearray()
    inside=False
    escaped=False
    for c in b:
        if not inside and c in b" \t\r\n":continue
        result.append(c)
        if escaped:escaped=False
        elif inside and c==92:escaped=True
        elif c==34:inside=not inside
    assert not inside and not escaped
    return bytes(result)
def positioned(d):
    # Independent alpha check: recover all targets as ordered positions.
    # Compare default, ignored and unreachable sites as well as live sites.
    fs=d["program"]["definitions"]
    definition={n:i for i,n in enumerate(fs)}
    graph=[]
    positions={}
    for n,q in fs.items():
        sites={x:i for i,x in enumerate(q["sites"])}
        param={x:i for i,x in enumerate(q["parameters"])}
        positions[n]=sites
        rows=[]
        for row in q["sites"].values():
            tag,*v=row
            if tag=="local":
                owner,t,*branch=v[0].split(".")
                assert owner==n
                v=[("branch",sites[t],*branch)] if branch else [
                    ("parameter",param[t]) if t in param else ("let",sites[t])]
            elif tag=="call":
                v=[definition[v[0]],tuple(sites[x] for x in v[1])]
            elif tag=="prim":
                v=[v[0],tuple(sites[x] for x in v[1])]
            elif tag=="tuple":
                v=[tuple(sites[x] for x in v[0])]
            elif tag in ("let","get"):
                v=[sites[x] for x in v]
            elif tag=="case":
                v[2]=sites[v[2]]
            elif tag=="case_of":
                v=[sites[v[0]],v[1],tuple((j,sites[b]) for j,b in v[2]),
                   None if v[3] is None else sites[v[3]]]
            else:
                assert tag=="literal",tag
            rows.append((tag,*v))
        graph.append((len(param),sites[q["root"]],rows))
    f,s,visit=d["selection"]
    return ({k:v for k,v in d.items() if k not in ("program","selection")},
            definition[d["program"]["entry"]],graph,
            (definition[f],positions[f][s],visit))
def executable_doc(t,prior,style,k,grant=None):
    if t in (4,6):
        d=json.loads((prior/'programs'/f'H{t}.json').read_bytes())
        if grant is not None:d["grant"]=grant.copy()
        return d
    d=ddoc(t,k,style,grant)
    x,_=alphadoc(d)
    assert positioned(x)==positioned(d)
    return x

def shrink(d,axis):
    q=deepcopy(d)
    q["grant"][axis]-=1
    return q

def measure_one(d,t):
    a=perf_counter()
    r=measure(d,"clock",t,fast=t==8)
    print("selected/controls",t,r["status"],r["answer"],r["paid_steps"],
          r["debit"],r["greatest_open_frames"],r["modeled_records"],
          r["compact_model_bytes"],round(perf_counter()-a,3),flush=True)
    return r

def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("--prior",type=Path,required=True)
    p.add_argument("--style",choices=ARMS,required=True)
    p.add_argument("--k",type=int,choices=KS,required=True)
    p.add_argument("--skip-t8-shorts",action="store_true")
    p.add_argument("--emit-only",action="store_true",
                   help="write only the documents at independently replayable exact grants")
    p.add_argument("--calibration",type=Path,default=None,
                   help="previously verified H8 candidate costs from the recorded panel")
    a=p.parse_args()
    sys.setrecursionlimit(8192)
    if a.calibration is None:
        e=executable_doc(8,a.prior,a.style,a.k)
        trial=measure_one(e,8)
        assert trial["status"]=="returned" and trial["answer"]==8
        debit=trial["debit"]
    else:
        s=json.loads(a.calibration.read_text())
        trial=next(r for r in s if (r["t"],r["k"],r["mode"])==(8,a.k,a.style))
        assert trial["status"]=="returned" and trial["answer"]==8
        debit=trial["debit"]
    h8=executable_doc(8,a.prior,a.style,a.k,debit)
    sizes=emit(a.prior/"programs",h8)
    if a.emit_only:
        print("emitted",sizes,"H8",debit)
        return
    hist=json.loads((a.prior/"PANEL.json").read_text())
    old={r["t"]:r for r in hist["runs"] if r["arm"]=="clock"}
    output={"method":{"t8_style":a.style,"t8_k":a.k,"t8_calibrated_work":debit,
                      "scope":"paper model only, no installed run",
                      "max_vmemory_kib":1048576},
            "documents":[], "stops":[],"values":[]}
    ctl=Path("allowance-cuts");ctl.mkdir(exist_ok=True)
    for t in WIDTHS:
        pretty=Path("programs")/f"H{t}.json"; minify=Path("compact")/f"H{t}.json"
        dp,dm=(p.read_bytes() for p in (pretty,minify))
        assert json.loads(dp)==json.loads(dm)
        assert strip_only_json_whitespace(dp)==dm
        d=json.loads(dp)
        r=measure_one(d,t)
        assert r["status"]=="returned" and r["answer"]=={4:2,6:4,8:8}[t]
        assert r["debit"]==d["grant"] and r["available"]=={"W":0,"C":0}
        for key in ("compatibility_table","matrix_order_mates"):
            assert r[key]==old[t][key],(t,key)
        if t<8:
            assert dp==(a.prior/"programs"/f"H{t}.json").read_bytes()
            archival=old[t]["exact_grant_replay"]
            assert all(r[key]==archival[key] for key in
                ("status","answer","available","linked_exact_sample",
                 "compact_model_bytes","compact_model_bytes_by_kind","modeled_event_stream_sha256")),(t,r)
        output["documents"].append(dict(t=t,**sizes[t],readable_sha256=stamp(dp),
            minified_sha256=stamp(dm),fits_advisory_16300=sizes[t]["minified"]<=16_300,
            unchanged_0178_readable=t<8,grant=d["grant"],**metrics(r),stages=r["stages"],
            records_by_kind=r["records_by_kind"],
            compact_model_bytes_by_kind=r["compact_model_bytes_by_kind"]))
        output["values"].append(dict(t=t,answer=r["answer"],matrix=r["compatibility_table"],
                                     pairings=r["matrix_order_mates"]))
        if t==8 and a.skip_t8_shorts:
            output["stops"].append(dict(t=8,status="NOT RUN",reason="operator explicit skip"))
            continue
        for axis in ("W","C"):
            q=shrink(d,axis)
            b=encode(q)
            p=ctl/f"H{t}-{axis}-short.json"
            p.write_text(b)
            assert all(q[k]==d[k] for k in d if k!="grant")
            cut=measure_one(q,t)
            expected="work" if axis=="W" else "construction"
            assert cut["status"]=="allowance-stop" and cut["first_stop"]["axis"]==expected,cut
            assert cut["first_stop"]["deficit"][0 if axis=="W" else 1]==1
            output["stops"].append(dict(t=t,axis=axis,path=str(p),sha256=stamp(b.encode()),
                 grant=q["grant"],stop=cut["first_stop"],**metrics(cut)))
        # Keep the peak bounded information local to the model process.
    values=output.pop("values")
    Path("OBSERVED-VALUES.json").write_text(json.dumps(values,separators=(",",":"))+"\n")
    Path("SELECTED.json").write_text(json.dumps(output,indent=2)+"\n")
    print("peak_rss_kib",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
if __name__=="__main__": main()
