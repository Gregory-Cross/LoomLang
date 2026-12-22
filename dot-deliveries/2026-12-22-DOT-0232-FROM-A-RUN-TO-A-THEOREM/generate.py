"""New standalone toy census; not a Loom evaluator, genuine provenance, or verifier."""
import itertools
import json
from pathlib import Path

DIR = Path(__file__).resolve().parent

def generate(n_values):
    rows = []
    for n in n_values:
        pairs = list(itertools.combinations(range(n), 2))
        for size in range(len(pairs)+1):
            for chosen in itertools.combinations(pairs, size):
                degrees = [0]*n
                mask = 0
                for i,j in chosen:
                    degrees[i] += 1
                    degrees[j] += 1
                    mask |= 1 << pairs.index((i,j))
                rows.append(dict(n=n, mask=mask, edges=size, degrees=degrees))
    return sorted(rows, key=lambda r:(r["n"],r["mask"]))

def create():
    all_rows=generate([1,2,3])
    c_rows=generate([3])
    specs=[
        ("C","one-edge-count","count",c_rows,{"count":sum(r["edges"]==1 for r in c_rows)}),
        ("M","first-triangle","minimum",all_rows,{"n":3,"mask":next(r["mask"] for r in all_rows if r["n"]==3 and r["edges"]==3)}),
        ("U","degree-sum","bounded-universal",all_rows,{"cases":len(all_rows),"holds":all(sum(r["degrees"])==2*r["edges"] for r in all_rows)}),
        ("T","edge-count-table","table",all_rows,{"counts":{str(n): [sum(r["n"]==n and r["edges"]==e for r in all_rows) for e in range(n*(n-1)//2+1)] for n in (1,2,3)}}),
    ]
    return [
        {"schema":"toy-v1","id":ident,"question":q,"domain":"labelled-simple-undirected",
         "bound":3,"order":"n-then-mask-lex-pairs","kind":kind,"scope":"declared-finite-only",
         "end":"complete-model","qualification":"desk-only-external-unverified",
         "manifest":{"semantic":"toy-hand-argument-not-Loom","coverage":"finite-mask-proof",
                     "machine":"UNVERIFIED","prose":"scoped-paper-only"},
         "provenance":{"producer":"fictional-model","run":"toy-"+ident,"authenticated":False},
         "rows":rows,"result":answer}
        for ident,q,kind,rows,answer in specs
    ]

if __name__ == "__main__":
    records=create()
    path=DIR/"EXAMPLES.json"
    path.write_text(json.dumps(records,sort_keys=True,indent=2)+"\n")
    print("generated",len(records),"toy records")
    for r in records:
        print(r["id"],len(r["rows"]),json.dumps(r["result"],sort_keys=True))
