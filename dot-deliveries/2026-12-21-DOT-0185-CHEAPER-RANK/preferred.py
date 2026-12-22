"""Emit and measure the preferred nonsparse symmetric exact H8 fixture."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import sys
from fixture import encode
from selected import executable_doc, measure_one, metrics, shrink, strip_only_json_whitespace

def retain(path,b):
    if path.exists():
        assert path.read_bytes()==b,(path,"already emitted")
    else:
        path.write_bytes(b)
    return (len(b),sha256(b).hexdigest())

def main():
    a=ArgumentParser(description=__doc__)
    a.add_argument("--prior",type=Path,required=True)
    a.add_argument("--calibration",type=Path,required=True)
    a.add_argument("--emit-only",action="store_true")
    a.add_argument("--author-cuts",action="store_true")
    p=a.parse_args()
    sys.setrecursionlimit(8192)
    c,=json.loads(p.calibration.read_bytes())
    assert (c["t"],c["mode"],c["k"],c["status"])==(8,"sym-special",2,"returned")
    d=executable_doc(8,p.prior,"sym-special",2,c["debit"])
    q=Path("preferred")
    q.mkdir(exist_ok=True)
    files={}
    for name,b in (("H8.json",encode(d,True)),("H8.min.json",encode(d))):
        n,h=retain(q/name,b.encode())
        files[name]={"bytes":n,"sha256":h}
    assert strip_only_json_whitespace((q/"H8.json").read_bytes())==(q/"H8.min.json").read_bytes()
    assert files["H8.min.json"]["bytes"]<=16300
    for axis in ("W","C"):
        b=encode(shrink(d,axis)).encode()
        name=f"H8-{axis}-short.json"
        n,h=retain(q/name,b)
        files[name]={"bytes":n,"sha256":h}
    print("preferred H8, grant and exact subject bytes",d["grant"],files,flush=True)
    if p.emit_only:return
    r=measure_one(d,8)
    assert r["status"]=="returned" and r["answer"]==8 and r["available"]=={"W":0,"C":0}
    for k in ("debit","paid_steps","modeled_records","greatest_open_frames"):
        assert r[k]==c[k],k
    old=next(a for a in json.loads((p.prior/"PANEL.json").read_bytes())["runs"]
             if (a["t"],a["arm"])==(8,"clock"))
    for k in ("compatibility_table","matrix_order_mates"):
        assert r[k]==old[k],k
    assert len(r["compatibility_table"])==105
    # The exact lens records are freshly bound to this renamed subject.
    data=dict(arm="sym-special",group=2,grant=d["grant"],subjects=files,**metrics(r),
              stages=r["stages"],records_by_kind=r["records_by_kind"],
              compact_model_bytes_by_kind=r["compact_model_bytes_by_kind"],
              compatibility_entries_matching_0178=105*105)
    (q/"VALUES.json").write_text(json.dumps({"pairings":r["matrix_order_mates"],
        "matrix":r["compatibility_table"],"answer":r["answer"]},separators=(",",":"))+"\n")
    if p.author_cuts:
        checks=[]
        for axis in ("W","C"):
            x=measure_one(json.loads((q/f"H8-{axis}-short.json").read_bytes()),8)
            assert x["status"]=="allowance-stop"
            assert x["first_stop"]["axis"]=={"W":"work","C":"construction"}[axis]
            assert x["first_stop"]["deficit"][0 if axis=="W" else 1]==1
            checks.append(dict(axis=axis,stop=x["first_stop"],**metrics(x)))
        data["author_cut_checks"]=checks
    (q/"RESULTS.json").write_text(json.dumps(data,indent=2)+"\n")

if __name__=="__main__":main()
