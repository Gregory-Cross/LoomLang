"""Chooses the smallest set: as few documents as possible such that every fault is noticed and every testable sentence is tested, and among these the
shortest. An exact minimum (integer program, scipy's HiGHS), not a greedy one.  python3 -B choose.py CANDIDATES FAULTS MATRIX.. > chosen.json
A sentence is tested by a document that notices a fault breaking it; a sentence that no fault breaks, by a new document written for it."""
import collections, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import classes, documents, matrix
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import lil_matrix
def need(faults, noticed, ids):
    """What must be met: name -> the documents that meet it."""
    u = {"fault " + f["id"]: set(noticed[f["id"]]) for f in faults}
    for s in ids:
        if s in classes.CLASS: continue
        fs = [f["id"] for f in faults if s in f["breaks"]]
        u["sentence " + s] = set().union(*(noticed[i] for i in fs)) if fs else {"new/" + n for n, d in documents.DOCS.items() if s in d["tests"]}
    return u
MUST = {"new/canonical-is-K0", "new/hash-is-H0"}                    # the decision: only the coming edition refuses them
def main():
    docs = dict(matrix.load(sys.argv[1])); faults = [json.loads(l) for l in open(sys.argv[2], encoding="utf-8")]; noticed = {}
    for p in sys.argv[3:]:
        for r in map(json.loads, open(p)): noticed.setdefault(r["id"], set()).update(n for n in r["noticed"] if n in docs)
    ids = [l.split("\t")[0] for l in open(Path(__file__).resolve().parents[1] / "rules/sentences.tsv", encoding="utf-8")]
    u = need(faults, noticed, ids); empty = [k for k, v in u.items() if not v]; names = sorted(docs); at = {n: i for i, n in enumerate(names)}
    rows = [v for v in u.values() if v]; A = lil_matrix((len(rows), len(names)))
    for i, v in enumerate(rows):
        for n in v: A[i, at[n]] = 1
    low = np.array([1.0 if n in MUST else 0.0 for n in names])
    r = milp([1 + len(docs[n]) * 1e-6 for n in names], integrality=np.ones(len(names)), bounds=Bounds(low, 1), constraints=LinearConstraint(A.tocsr(), 1), options=dict(time_limit=50))
    chosen = [n for n, x in zip(names, r.x) if x > .5]; print(json.dumps(dict(chosen=chosen, unmet=empty, status=r.message, bound=r.mip_dual_bound, count=len(chosen)), indent=0))
if __name__ == "__main__": main()
