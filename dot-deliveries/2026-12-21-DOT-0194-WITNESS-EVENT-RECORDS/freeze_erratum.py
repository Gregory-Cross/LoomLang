"""Independent, immutable companion correction for two invalid authored offers."""
from pathlib import Path
import argparse
import hashlib
import json
from check_scope import audit_doc
from writer import byte_line,run

ROOT=Path(__file__).resolve().parent
BAD=("T37-rule-first-rejected-same-tag-nonempty","T37-rule-first-rejected-wrong-tag")
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--verify",action="store_true")
    option=ap.parse_args()
    old={x["name"]:x for x in json.loads((ROOT/"BASELINE.json").read_bytes())}
    manifest={}
    def put(name,b):
        path=ROOT/name
        if option.verify:assert path.read_bytes()==b,name
        else:
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(b)
        manifest[name]=sha(b)
    output=[]
    for prior in BAD:
        idx=old[prior]
        text=(ROOT/idx["file"]).read_bytes()
        assert sha(text)==idx["sha256"]
        old_run=json.loads(text)
        doc=old_run["offer"]
        original=byte_line(doc)
        original_faults=audit_doc(doc)
        assert original_faults==[["other","out","out-of-scope f.r0.p1"]]
        name=prior+"-R1"
        assert doc["program"]["definitions"]["other"]["sites"]["out"]==["local","f.r0.p1"]
        doc["program"]["definitions"]["other"]["sites"]["out"][1]="other.r0.p1"
        doc["start"]=name
        doc["context"]["program"]=name
        assert not audit_doc(doc)
        observer=idx["observer"]
        r=run(doc,observer)
        rj=byte_line(r).replace(name.encode("ascii"),prior.encode("ascii"))
        assert rj==byte_line(old_run["run"]),"inactive helper changed actual reaches"
        offer_file=f"erratum/proposed/{name}.json"
        record_file=f"erratum/records/{name}.json"
        put(offer_file,byte_line(doc))
        put(record_file,byte_line({"name":name,"offer":doc,"observer":observer,"run":r}))
        output.append({"name":name,"file":record_file,"offer_file":offer_file,"observer":observer,
            "sha256":manifest[record_file],"original_offer_sha256":sha(original),"replaces":prior,
            "original_scope_fault":original_faults,"records":len(r["records"]),
            "commits":r["commits"],"outcome":r["outcome"]})
    put("ERRATUM-INDEX.json",byte_line(output))
    for name in ("writer.py","check_scope.py","freeze_erratum.py","WRITER-FREEZE.sha256"):
        manifest[name]=sha((ROOT/name).read_bytes())
    b="".join(f"{h}  {n}\n" for n,h in sorted(manifest.items())).encode("ascii")
    f=ROOT/"ERRATUM-FREEZE.sha256"
    if option.verify:assert f.read_bytes()==b
    else:f.write_bytes(b)
    print("Both predecessor offers fail the written scope check. Each independently frozen R1 companion passed; normalized traces unchanged.")
    print("Supplementary manifest:",sha(b))
    print("Initial WRITER-FREEZE.sha256 remains",manifest["WRITER-FREEZE.sha256"])
if __name__=="__main__":main()
