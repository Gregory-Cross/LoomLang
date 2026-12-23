# Counting holes, and a twist that fractions forget

![Ring, filled triangle, hollow sphere, and twisted square](shapes.svg)

Suppose you have a shape made from points, edges, and triangular faces.
We count connected pieces, independent rings, and hollows like the inside of a closed shell.
A ring here means an unfilled loop, not the surface of a doughnut.
The fourth number is not another count: it records the orders of any *torsion* classes.
This can distinguish shapes that ordinary counts cannot.

## A ring by hand

Take points 0, 1, 2 and edges 01, 02, 12, with no face.
Orient edges from smaller to larger point. The loop 01 + 12 − 02 has no boundary:
arrivals and departures cancel at every point.
Every loop made from these edges is an integer multiple of that loop.
There is no triangular face to fill it, so it gives one free ring.
The picture has one piece, one ring, no hollow, no twist.

Now add the face 012. Its boundary is 01 + 12 − 02.
The same loop exists as a path but is now the edge of a filled face; it no longer counts as a hole.
The resulting triangle has one piece, no ring, no hollow.
Four faces of a tetrahedron make a closed shell with a hollow, not a filled tetrahedron.

## What the checker does

1. Every edge connects two different listed points. Each triangle gives three existing edges.
   Make sure no triangle or edge is listed twice. Each boundary of a face cancels exactly at vertices.
2. Inside each piece pick tree edges joining all points without rings. Each leftover edge closes
   a unique loop using those tree edges. These loops form an integer basis: every cycle has
   a unique list of integer coefficients in this basis. We don't divide by anything.
3. Every filled face supplies an instruction saying a particular combination of those loops is zero.
   The checker verifies a sequence of reversible integer changes simplifying all instructions.
   A diagonal 1 wipes out a ring, a diagonal 0 leaves an independent ring, and a diagonal 2
   says a loop is nonzero but *twice* that loop is zero in the quotient. That is order-two torsion.
4. Check the reversible changes and remaining diagonal, not just its claimed answer.

A Klein bottle is a square identified along opposite edges, reversing one pair as in the picture.
Its answer: one piece, one free ring, no hollow, and one torsion class of order two.
The six-point projective plane has one piece, no free ring or hollow, the same order-two torsion.
Working only with fractions misses this twist: if 2x=0, fractions allow division by 2, forcing x=0.
Integers do not allow that. The integer normal forms prove the twist explicitly.

For the hand ring our independent Linux reader saw `homology.0(⟨1,1,0,⟨⟩⟩)`.
It returned zero for claims of a sphere or no ring. Filled triangle returned `homology.0(⟨1,0,0,⟨⟩⟩)`.
The four exact starts are in `reader/R1/` (restore large files using ARCHIVE.json and replay commands).
These are actual reference-evaluator records, not a released compiler and not a proof of every implementation.
The projective plane returned `homology.0(⟨1,0,0,⟨2⟩⟩)` and the Klein bottle `homology.0(⟨1,1,0,⟨2⟩⟩)`,
for 279302 and 1488307 work. A later reviewer ran both to the end on the reference evaluator; our own
first runs were cut off, because their records are longer than our limit.
A stop provides no conclusion. See REPORT.md for prices, scope, actual and model evidence.

SOURCE: Hatcher, *Algebraic Topology*, §2.1 and §2.2, https://pi.math.cornell.edu/~hatcher/AT/AT.pdf,
read on 2026-12-23. INFERENCE: the hand edge cancellation, integer tree-loop basis and twist explanation.
PROPOSED: checked E3 certificate representation. No claim this is new topology.
