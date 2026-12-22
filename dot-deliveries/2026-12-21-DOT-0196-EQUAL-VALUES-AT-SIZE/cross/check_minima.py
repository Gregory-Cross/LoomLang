"""Independent arithmetic and transport check of the declared toy matrix.

Does not import or execute the table or fault modules. It proves only the
threshold minima under the stated toy policy and checks the ledger's census.
"""
import hashlib
import json
from fractions import Fraction
from itertools import product
from pathlib import Path
import sys


def expect(data):
    s = 4
    room = data["initial_cells"]
    a = Fraction(data["threshold"])
    while not (s <= max(1, int(a*room))):
        room += room
    at = max(1,int(a*room))
    assert (room,at)==(data["admission_capacity"],data["admission_limit"])
    return room, at


def main(path):
    summary = json.loads((path/"TOY-TABLE-RESULTS.json").read_bytes())
    matrix = summary["matrix"]
    file = (path/matrix["file"]).read_bytes()
    assert hashlib.sha256(file).hexdigest()==matrix["sha256"] and len(file)==matrix["bytes"]
    ids = {}
    for shard in summary["shards"]:
        transcript=(path/shard["file"]).read_bytes()
        assert hashlib.sha256(transcript).hexdigest()==shard["sha256"] and len(transcript)==shard["bytes"]
        rows=json.loads(transcript)["rows"]
        assert len(rows)==shard["rows"]==384
        for r in rows:
            k=r["fault"],r["route"],r["initial_cells"],r["threshold"]
            assert k not in ids
            ids[k]=r
    routes=["crowd","rear","spread","split"]
    n0=list(product([1,8,16,64],["1/2","3/4","1"]))
    faults=[f"F{i:02}" for i in range(1,33)]
    assert set(ids)=={(f,r,c,t) for f,r,(c,t) in product(faults,routes,n0)}
    counts={s:sum(r["status"]==s for r in ids.values()) for s in ("modeled-difference","no-distinction","CAPPED")}
    totals=summary["totals"]
    assert len(ids)==totals["policy_fault_cells"] and 3*sum(r["attempts"] for r in ids.values())==totals["three_models_runs"]
    assert tuple(counts.values())==tuple(totals[k] for k in ("differences","no_difference","capped"))
    threshold_proofs=0
    for (f,r,c,t), row in ids.items():
        actual, limit = expect(row)
        # Larger distances do not alter the incomplete-vs-match distinction
        # before first migration matters or before the previously legal
        # physical array is full. Pinned four initial entries in these arms.
        if f in ("F25","F27"):
            target = (limit if f=="F25" else actual)-4+1
            assert row["status"]=="modeled-difference" and row["minimum"]["n"]==target
            assert row["attempts"]==1 and row["search_from"]==target
            threshold_proofs+=1
        elif f=="F26" and r=="crowd":
            # After a copy, its never-deleted cluster from cell zero has the
            # same home for all keys. New keys append until the next growth.
            assert row["status"]=="no-distinction"
            threshold_proofs+=1
    lines=file.decode().splitlines()[3:]
    assert len(lines)==32
    for f,ln in zip(faults,lines):
        cells=ln.split("\t")
        assert cells[0]==f and len(cells)==16
        for (c,t), cell in zip(n0,cells[4:]):
            for r, mark in zip(routes,cell.split("/"),strict=True):
                row=ids[f,r,c,t]
                expected=(str(row["minimum"]["n"]) if row["status"]=="modeled-difference" else
                          ("CAPPED" if row["status"]=="CAPPED" else "-"))
                assert mark==expected
    print(f"Independent table-arithmetic checks: {threshold_proofs} cells "
          f"(96 first-migration/full-array, 12 unchanged crowded cluster); "
          f"{len(ids)} ledger cells and shard bindings reconciled. No other fault run re-executed.")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
