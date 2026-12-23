# Planar triangle
planar.0(empty) proves the stated undirected graph admits a plane drawing.
A rejected rotation or an allowance stop proves neither nonplanarity nor planarity.

The graph has vertices 0,1,2 and edges [0,1], [1,2], [2,0].
Dart IDs 2e and 2e+1 give the two directions of edge e.
The rotations list their cyclic order at each vertex; darts rows bind
each dart's vertex, local position, face, face position and reversal.
Faces list all closed boundary walks, including the outside face.
The forest records a component root, depth and parent edge per vertex.
The two triangle face walks [0,2,4] and [1,5,3] give V−E+F=3−3+2=2.
Connected components are checked separately, not assumed connected.

Input 2 omits a dart from a face. It must reject; the graph is still planar.
Try changing the first face's last 4 to 5: the two faces repeat a dart
and omit another. No accepted plane certificate should result.

Frozen examples (answer, paid [W,C]):
- [input-1.json](input-1.json): `{"result":"planar.0(⟨⟩)"}`, [11210, 694].
- [input-2.json](input-2.json): `{"result":"truth.0(⟨⟩)"}`, [4815, 322].

Run from root: `python -B examples/run.py 11-planar-triangle --evaluator /path/to/evaluator`.
See [shelf](../README.md) for edited input, image SHA and limits.
