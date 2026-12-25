"""Independent mathematical checks of the stated problem; no import of search."""
import json
from pathlib import Path
from itertools import combinations
r=json.loads(Path("record.json").read_text())
edges={(0,1),(1,2),(2,3),(3,4),(0,4)}
assert {tuple(sorted(e)) for e in r["edges"]}==edges
w=r["results"]["3"]["found"]
assert len(w)==5 and set(w)<=set(range(3))
assert len([e for e in edges if w[e[0]]==w[e[1]]])==0
# A two-colouring is completely specified by a subset of the five vertices.
# Enumerate subsets by cardinality rather than the producer's tuple order.
counts=[]
for size in range(6):
    counts.append(sum(all((i in S)!=(j in S) for i,j in edges)
                      for S in map(set,combinations(range(5),size))))
assert counts==[0]*6 and r["results"]["2"]=={"found":None,"visited":32,"complete":True}
print(json.dumps({"checked_witness":w,"negative_subsets_examined":sum(1 for mask in range(32)),"valid_by_size":counts}))
