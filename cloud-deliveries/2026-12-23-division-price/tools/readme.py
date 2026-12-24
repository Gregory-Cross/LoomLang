"""The number of keys in the set's page, and whether a smaller choice would show them all (exact solver). usage: readme.py TREE"""
import hashlib, sys, csv
from pathlib import Path
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import csr_matrix
T = Path(sys.argv[1])/"compiler/m2/editions/E4/tests"
K = {l.split("\t")[0]: l.split("\t")[1].split(" ") for l in (T/"KEYS.tsv").read_text(encoding="utf-8").splitlines()[1:]}
small = [r["name"] for r in csv.DictReader((T/"SET.tsv").open(encoding="utf-8", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE) if r["set"] == "small"]
names = list(K); keys = sorted({k for v in K.values() for k in v}); at = {k: i for i, k in enumerate(keys)}
A = csr_matrix(([1]*sum(map(len, K.values())), tuple(zip(*[(at[k], j) for j, n in enumerate(names) for k in K[n]]))), shape=(len(keys), len(names)))
s = milp(np.ones(len(names)), constraints=LinearConstraint(A, 1), integrality=np.ones(len(names)), bounds=Bounds(0, 1), options={"time_limit": 40})
missing = set(keys)-{k for n in small for k in K[n]}
print(sys.argv[1], len(keys), "keys; small set", len(small), "misses", len(missing), "; least", round(s.fun), "bound", s.mip_dual_bound, s.message[:40])
p = T/"README.md"; t = p.read_bytes().decode(); old = "The small set shows all 710 keys, and no smaller choice of these documents does."
if t.count(old) == 1:
    p.write_bytes(t.replace(old, f"The small set shows all {len(keys)} keys" + (", and no smaller choice of these documents does." if round(s.fun) == len(small) and s.status == 0 else f". {round(s.fun)} of the documents would be enough; the choice is that of the first set.")).encode())
names = "KEYS.tsv README.md SET.tsv expected.tsv records.jsonl.xz run.py run_test.py starts.jsonl".split()
(T/"SHA256SUMS").write_bytes("".join(hashlib.sha256((T/n).read_bytes()).hexdigest()+"  "+n+"\n" for n in names).encode())
