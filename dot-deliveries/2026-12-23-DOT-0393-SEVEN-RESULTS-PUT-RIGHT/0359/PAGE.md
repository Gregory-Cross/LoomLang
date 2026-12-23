# Can a graph be drawn flat?

Here is a cube, drawn as two nested squares with four connecting edges.
The outer region counts as a face too: 8 vertices, 12 edges, 6 faces.

![A planar drawing of the cube, with numbered vertices and faces](cube.svg)

The clean drawing is beautiful, but it is not the certificate. The certificate
lists the edges in cyclic order around each vertex. Walk along an edge, turn
to the next outgoing edge at its other end, and continue until you return.
Label each edge's two directions separately, even if it is a loop.
Collect all these closed walks. They must use each direction exactly once.

For a connected graph draw the result on a sphere. Each closed face walk
is a disk boundary. Count V−E+F. If it is exactly 2, this rotation gives a
sphere, and you can remove a point from one face to get a drawing on paper.
A graph can have a bad rotation and still be planar: a failed proposed
rotation is not evidence of nonplanarity.

If the graph is disconnected, check each connected part separately and put
the drawings in disjoint disks. A single isolated vertex has one implicit
face, even though there are no edge directions. A bridge appears twice
on the same face. Two parallel edges may enclose a digon. A loop has two
distinct ends and can separate two faces. All are allowed by this checker.

What would prove it *cannot* be drawn flat? Consider K5 (every pair of
five vertices joined) or K3,3 (three vertices on each side, each cross-edge).
Neither can be drawn without crossings. You may stretch their edges into
paths, as long as the interiors of different paths never meet.
If such a subdivision occurs inside your graph, you have proved nonplanarity.
Kuratowski's theorem says at least one such obstruction exists for every
nonplanar graph. The checker only verifies an offered obstruction; it does
not find one. A missing path is not a proof of anything.

The proposed E3 start holds (n,edge list,mode,evidence).
Mode0 checks the outgoing orders, exact dart-to-position maps, face walks
and component forest. Mode1 checks a K5 subdivision; mode2 checks K3,3.
Vertices, edges, darts and all positions are zero-based. A path includes
vertex and edge IDs; inverse owners show its interiors do not meet others.
Only planar.0(empty), planar.1(empty), planar.2(empty) accept their respective
claims. A refused witness or work/construction stop decides neither truth.

Try the ten examples listed in GRAPHS.csv (their full inputs are in the archived
PANEL.json, see REPLAY.md), including the five regular solids and
the Petersen graph. In Petersen, remove vertex 0 and suppress its three
degree-two neighbors; the remaining paths connect a K3,3 subdivision.
For the cube the exact model price is W=42918, C=2641, 9674 paid events.
These units are logical work and construction, not milliseconds or memory.

A reader independently followed the triangle's two faces, counted the loop,
parallel pair and isolated vertex, and tried a false K3,3 plane certificate.
The genuine K3,3 rotation had three length-six face walks: 6−9+3=0, not 2.
It was refused, and the direct K3,3 paths accepted, on the Linux reference.

For the mathematical sources and proof, see PROOFS.md and SOURCES.md.
For exact replay, see REPLAY.md. The program is an E3 educational prototype,
not an installed or accepted compiler change.
