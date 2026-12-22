"""Choose a compact illustrative set from the frozen table, not a solver."""
import json
from pathlib import Path
from generate import emit, singles, two
D=Path(__file__).resolve().parent
rows=[json.loads(l) for p in sorted(D.glob("TABLE-*.jsonl")) for l in p.read_text().splitlines()]
dig={x["id"]:x for p in sorted(D.glob("DIGESTS-*.jsonl")) for x in map(json.loads,p.read_text().splitlines())}
good={}
for r in rows:
    cover=set()
    for a in r["expected_INFERENCE"].values():
        if a["status"]=="PRE_ENTRY":cover.update(g["reason"] for g in a["grounds"])
        else:cover.add(a["reason"])
    good[r["id"]]=cover
universe=set().union(*good.values())
# Direct representative choice by greedy coverage; bound via a set of reasons
# that are pairwise never witnessed by any one document.
pending=set(universe);chosen=[]
while pending:
    z=min(good,key=lambda k:(-len(good[k]&pending),dig[k]["bytes"],k))
    pending-=good[z];chosen.append(z)
conf={r:set() for r in universe}
for v in good.values():
    for r in v:conf[r]|=v-{r}
witness=[]
for r in sorted(universe,key=lambda r:(len(conf[r]),r)):
    if all(w not in conf[r] for w in witness):witness.append(r)
assert all(len(set(witness)&v)<=1 for v in good.values())
assert set.union(*(good[k] for k in chosen))==universe
out=D/"compact-examples";out.mkdir(exist_ok=True)
i=0
for p in sorted((D/"bases").glob("*.json")):
    x=json.loads(p.read_bytes())
    cases=((k,y) for path,k,y in singles(x))
    for k,y in __import__("itertools").chain(cases,two(x)):
        i+=1;k=f"doc-{i:04}"
        if k in chosen:
            raw=(emit(y)+"\n").encode()
            import hashlib
            assert hashlib.sha256(raw).hexdigest()==dig[k]["sha256"]
            (out/(k+".txt")).write_bytes(raw)
summary={"chosen":[{"id":k,"reasons":sorted(good[k]),"bytes":dig[k]["bytes"]} for k in chosen],"lower_bound_reasons":witness,"lower_bound":len(witness),"upper_bound":len(chosen),"proven_minimum":len(witness)==len(chosen),"meaning":"Each table document covers at most one of the listed lower-bound reasons."}
(D/"COMPACT-EXAMPLES.json").write_text(json.dumps(summary,indent=2)+"\n")
print(json.dumps({k:summary[k] for k in ("lower_bound","upper_bound","proven_minimum")}))
