# Shortest walk
shortest.0(⟨a,b⟩) means the minimum directed walk cost is a−b;
the driver checks that this equals the question's distance.
A rejected witness does not show the claimed shortest distance false.
A stop or a different returned distance does not show the claim.

Vertices and edge IDs here start at 1. Each edge [u,v,w] has signed cost.
S and T mark sets closed forward from s and backwards from t; their
intersection contains every s→t walk. Potentials P on the relevant set
give P[v]−P[u]≤cost(u,v). Sum along a walk to get a lower bound.
The supplied edge path must attain the same difference.

Here only the edge 1→2 has cost 2. P=[0,2], path=[1], so distance is 2.
The false input uses potential [0,3] and claims 3; the inequality fails.
Edit only the question's distance from 2 to 3: the graph and witness
still establish 2. The driver must show UNKNOWN for the changed claim,
not SHOWN from an unrelated good proof. It never finds a path.

Frozen examples (answer, paid [W,C]):
- [input-1.json](input-1.json): `{"result":"shortest.0(⟨2,0⟩)"}`, [3678, 222].
- [input-2.json](input-2.json): `{"result":"truth.0(⟨⟩)"}`, [3015, 181].

Run from root: `python -B examples/run.py 09-shortest-walk --evaluator /path/to/evaluator`.
See [shelf](../README.md) for edited input, image SHA and limits.
