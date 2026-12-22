"""Supplement to count distinct written pattern lists, not merely draws."""
import argparse
import json
from pathlib import Path
from random import Random
from freeze_baseline import compact, OBS, sha, summary, wire
from reference import evaluate
from starts import B,C,E,N,P,V,offer,population

HERE=Path(__file__).resolve().parent
SEED=19502
TOTAL=256

def key(heads):
    return compact(heads)

def originals():
    return {key([h["patterns"] for h in d["program"]["definitions"]["f"]["rules"]]) for d in population()}

def extra():
    rng=Random(SEED)
    seen=originals()
    def pattern(depth, name):
        if not depth or rng.randrange(3)==0:
            return V(name)
        t,i=rng.choice(B)
        return P(t,i) if not rng.randrange(3) else P(t,i,pattern(depth-1,name))
    def compatible(p):
        if p[0]=="var":
            return N(rng.randrange(1,40))
        return C(p[1],p[2],compatible(p[3][0]) if p[3] else E)
    n=0
    for _ in range(4096):
        k,r=rng.randint(1,3),rng.randint(1,6)
        heads=[[pattern(4,"x"+str(p)) for p in range(k)] for __ in range(r)]
        sig=key(heads)
        if sig in seen:
            continue
        seen.add(sig)
        n+=1
        vals=[compatible(p) for p in heads[rng.randrange(r)]]
        if n%3==0:
            vals[-1]=N(70)
        if n%5==0:
            vals[-1]=vals[0]
        yield offer(f"U{n:03d}",heads,vals)
        if n==TOTAL:
            return
    raise AssertionError("supplement proposal cap")

def source():
    rows=[]
    for d in extra():
        record=[d["start"],sha(compact(d)),*[summary(evaluate(d,o)) for o in OBS]]
        assert all(x[0]=="classified" for x in record[2:])
        rows.append(wire(record))
    assert len(rows)==TOTAL
    return b"".join(rows)

def freeze(verify):
    seal=source()
    files={"SUPPLEMENT-LINEAR.jsonl":seal}
    items={**files,**{f:(HERE/f).read_bytes() for f in ("SUPPLEMENT-FREEZE.md","supplement.py")}}
    manifest="".join(f"{sha(v)}  {f}\n" for f,v in sorted(items.items())).encode()
    files["SUPPLEMENT-FREEZE.sha256"]=manifest
    for f,b in files.items():
        if verify:
            assert b==(HERE/f).read_bytes(),f
        else:
            assert not (HERE/f).exists(),"would overwrite supplement freeze"
            (HERE/f).write_bytes(b)
    print("supplement source-frozen",sha(manifest),len(originals()),"initial distinct",TOTAL,"new distinct")

def compare(verify):
    import compare as cmp
    def corp(unused):
        records={r[0]:r for r in map(json.loads,(HERE/"SUPPLEMENT-LINEAR.jsonl").read_text().splitlines())}
        for d in extra():
            x=records[d["start"]]
            assert x[1]==sha(compact(d))
            yield "seeded-E3",d,{o:x[j] for j,o in enumerate(OBS,2)}
    cmp.corpus=corp
    doc,rows=cmp.report(None)
    doc["seed"]=SEED
    doc["seeded_rule_sets"]=TOTAL
    doc["standing"]="separate distinct written-head-list supplement"
    doc["initial_distinct_written_head_lists"]=len(originals())
    doc["distinct_written_head_lists_combined"]=len(originals())+TOTAL
    data={"SUPPLEMENT-COMPARISON.json":wire(doc),"SUPPLEMENT-DIFFERENCES.jsonl":b"".join(wire(r) for r in rows)}
    for f,b in data.items():
        if verify:
            assert b==(HERE/f).read_bytes(),f
        else:
            assert not (HERE/f).exists(),f
            (HERE/f).write_bytes(b)
    for r in doc["cells"]:
        if r["observer"]=="linked-exact":
            counts=[r.get(x,0) for x in ("source_reads","plan_reads","fewer_reads","equal_reads","more_reads",
                    "public_diff","paid_or_event_diff","logical_diff","ordered_path_fact_diff","attributed_access_diff")]
            print(r["plan"],counts)
    print("supplement differences",len(rows),"combined distinct written vectors",doc["distinct_written_head_lists_combined"])

def main():
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=("freeze","compare","verify"))
    a=p.parse_args()
    if a.phase=="freeze":
        freeze(False)
    else:
        freeze(True)
        compare(a.phase=="verify")

if __name__=="__main__":
    main()
