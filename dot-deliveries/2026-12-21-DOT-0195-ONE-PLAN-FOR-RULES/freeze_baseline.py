"""First-arm freeze; only the sequential evaluator runs here."""
import argparse,hashlib,json
from pathlib import Path
from reference import evaluate
from starts import fixed,population,SEED,CASES

BASE=Path(__file__).resolve().parent
OBS=("ordinary","linked-exact")

def wire(o):
    return (json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(",",":"),
                       allow_nan=False)+"\n").encode()

def compact(o):
    return (json.dumps(o,ensure_ascii=False,separators=(",",":"),
                      allow_nan=False)+"\n").encode()

def sha(x):
    return hashlib.sha256(x).hexdigest()

def summary(r):
    return [r["status"],sha(wire(r)),sum(len(a.get("accesses",[])) for a in r.get("matcher",[]))]

def reproduce(inputs):
    out={}
    olds=json.loads((inputs/"reference/ocaml/b14-program-starts.json").read_bytes())
    assert len(olds)==43
    results=[]
    for x in olds:
        row={"id":x["start"],"profile":"b4-pair","offer_sha256":sha(compact(x)),
             "observations":{o:evaluate(x,o) for o in OBS}}
        results.append(row)
    out["B14-LINEAR.jsonl"]=b"".join(wire(row) for row in results)
    rs=[]
    for x in population():
        legacy=x["context"]["descriptors"]["profile"]
        assert legacy=="a3b-pair"
        row=[x["start"],sha(compact(x)),*[summary(evaluate(x,o)) for o in OBS]]
        assert all(rep[0]=="classified" for rep in row[2:]),row
        rs.append(row)
    assert len(rs)==CASES
    out["SEEDED-LINEAR.jsonl"]=b"".join(wire(r) for r in rs)
    rs=[]
    for kind,claim,x in fixed():
        label=x["start"]
        obs={"kind":kind,"target_fault":claim,"label":label,"offer_sha256":sha(compact(x)),
             "observations":{o:evaluate(x,o) for o in OBS}}
        assert all(r["status"]=="classified" for r in obs["observations"].values()),obs
        out["ranked/"+label+".json"]=compact(x)
        out["ranked/"+label+".records.json"]=wire(obs)
        rs.append([label,kind,claim])
    out["RANKED-LINEAR.json"]=wire(rs)
    return out

def main():
    p=argparse.ArgumentParser()
    p.add_argument("inputs",type=Path)
    p.add_argument("--verify",action="store_true")
    a=p.parse_args()
    records=reproduce(a.inputs.resolve())
    h={}
    for name,data in records.items():
        f=BASE/name
        if a.verify:
            assert f.read_bytes()==data,name
        else:
            f.parent.mkdir(exist_ok=True,parents=True)
            f.write_bytes(data)
        h[name]=sha(data)
    for file in ("reference.py","starts.py","freeze_baseline.py"):
        h[file]=sha((BASE/file).read_bytes())
    manifest="".join(f"{digest}  {f}\n" for f,digest in sorted(h.items())).encode()
    f=BASE/"FIRST-FREEZE.sha256"
    if a.verify:
        assert f.read_bytes()==manifest
    else:
        f.write_bytes(manifest)
    print(f"Frozen source-order paper evaluator: B14=43 starts each at two observers; seeded E3={CASES} or {CASES*2} observations; ranked=10.")
    print(f"seed={SEED}; sha256(FIRST-FREEZE.sha256)={sha(manifest)}; files={len(h)}")
if __name__=="__main__":
    main()
