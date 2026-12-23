# Can you prove a matching is largest without searching for one?

You know graphs; you do not need to know Loom to understand the claim.
There are four left vertices L1–L4 and three right vertices R1–R3.
Here is the graph, given by the neighbors of each left vertex:
```
L1: R1
L2: R1
L3: R2 R3
L4: R3
```
A matching uses edges with no shared endpoint. Try these three:
```
L1--R1   L3--R2   L4--R3
```
Could four be possible? We also give a *vertex cover*: R1, L3, L4.
Every edge touches one of those three vertices. Any matching takes
a different cover vertex for each of its disjoint edges. So it
can have at most three edges. The exhibited matching has three.
It is therefore largest, and the cover is smallest. There is no
need to enumerate every other matching.

Here is another certificate on the same graph. S={L1,L2} and
T={R1}. Every neighbor of S belongs to T, but |T|=1<2=|S|.
A matching covering every left vertex would match L1,L2 to distinct
right vertices. Impossible. This does NOT say there is no matching.
It says there is no *left-complete* matching.

## Give those certificates to a checker, not a search program

Input: ordered left and right vertex counts, adjacency rows,
and a tagged certificate. Sparse rows list increasing right IDs.
Dense rows contain one 0/1 field per right ID. In the certificate
each side has one (mate,mark) pair per vertex: mate=0 if absent.
Positive reciprocal mates are claimed matching partners; mark=1
puts that vertex in the cover. Hall uses zero mates and marks S/T.

The first sparse example can be written in this readable notation:
```
4, 3, [(1),(1),(2,3),(3)]
matching-cover
  left  [(1,0),(0,0),(2,1),(3,1)]
  right [(1,1),(3,0),(4,0)]
```
This illustrates the format; the actual E3 resolved JSON input
has explicit tuple/case tags and pooled value labels.
The matching checker checks every mate, reciprocal, edge,
cover mark, dimension, row and count before saying
`largest-matching.0(⟨⟩)`.
The Hall checker instead checks zero mates, every marked left
vertex's neighbors, and the strict inequality, then says
`no-complete-matching.0(⟨⟩)`.
A wrong or malformed certificate gets no conclusion.
A stopped computer has not established mathematical invalidity.

## What Loom adds

The candidate E3 program performs only exact natural comparisons,
tuple indexing, counting, addition and case selection. Its work
and construction are charged in explicit units; a successful
checker returns only after those checks have been paid.
Checking can be much cheaper than finding a certificate, but
that is not assumed or measured as a universal inequality here.
The proof above says *why* a successful return suffices.
The finite tests say how this particular candidate behaves.
Neither an example nor exact accounting by itself proves the checker.

Open PROOFS.md for the argument and representation boundaries.
PROGRAM.json is the resolved E3 candidate (not accepted syntax).
For a reproducible run, see COMMANDS.md and the frozen input samples
in starts/; actual evaluator captures are Linux author evidence.
See RESULTS.md for work/construction counts and explicit limits.
The evaluator is not a released compiler. No discovery,
installation, universal timing or novelty claim is made here.
