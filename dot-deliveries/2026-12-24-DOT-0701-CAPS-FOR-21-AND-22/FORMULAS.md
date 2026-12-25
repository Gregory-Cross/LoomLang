# Two ordinary typed mathematical allowance formulae (frozen)

Use bits(0)=1; bits(x)=1+floor(log2 x) for x>0. Work and logical
construction are whole numbers, not external time/space.
The exact source graphs are the new public shelf data from bound
whole-list series/23-proofs-21-22.patch. No arbitrary raw value shapes,
external parser, resource-limit or malformed-input probes.

## 21 colours

Typed question: n vertices, k claimed colours, n natural bit-mask
rows G, n natural assigned colour indices C, k listed clique
vertices Q. Use Q entries below n, an ordinary mathematical vertex
list. This includes incorrect proposed graph colouring/clique
identities; it is not a claim that the graph or evidence is correct.
We restrict normal mathematical k≤n for the source proof; the guard
for k>n is not a new operational claim. B is max(3,bits(n),bits(k),
bits(x) for every x in G,C,Q). For simple n-vertex graph rows one
can always replace the row width by n when n≥1.

Let N=n+1, K=k+1. Define

    T = 1+2*N+2*N²+K+K²
    W21 = 5000*(B+1)*T + 1
    C21 = 250*(B+1)*T.

The shared local scan bill is (5000(B+1),250(B+1)). The extra 1
is entry. The scan bodies themselves read no larger values:
natural subtraction, AND with 1 and right shifts do not enlarge
their natural operands. A tuple get/length costs its natural
index/length quote, and the compare result's order tag is consumed
structurally. No large tuple formation in this graph. E4 compare,
sub, right shift and bitwise quotes all obey W≤25(B+1), C≤B+1
using bits(4B+4)≤4B+5 (B≥3). For clarity, compare ≤20B+24,
sub ≤21B+22, bit ≤20B+21, right shift ≤21B+20, each below
25(B+1). Gets and length also fit. Reads, ordinary calls and
ruled leaf results have work 1. The longest definition main
has 151 written nodes plus 13 ruled helper literals; other
nodes after charged leaf helpers (edge has 7 sites) are fewer.
Thus ≤200 local charged events, including local call fee and
supporting nonrecursive eq/lt/edge helpers. Exclude work of
the subordinate recurrence calls, counted separately. The
local bill covers work and construction componentwise.

Rows and colours each do at most N bodies. Sym/edges inner
scan from j to 0, ≤j+1 bodies. Graph and colourGraph cover
outer n down to 0 plus their inner scans, bounded by N²
since adding outer/inner at i+1 costs ≤i+2, and
(i+2)²−(i+1)²=2i+3. Edge calls within scans are already
included in the local bill. CliqueMembers ≤K, cliqueGraph
with inner pairs ≤K². Entry main once. Thus T is sufficient,
irrespective of a wrong colour or clique and early rejection.
The proof of typed calls and actual exact source price is
in the report; distinguish kernel standing from this derivation.

Short form (three letters n,k,B, no more than four):

    W21short = 20000*(B+1)*(n+k+2)²+1
    C21short = 1000*(B+1)*(n+k+2)².

Because N,K≥1 and D=N+K, 1+2N+2N²+K+K²≤4D².

## 22 circuits

Two lists of gates, each a natural triple (op,a,b) referring
to earlier lines. Ordinary typed mathematical circuits have
n≥1 input variables, and gate op 0/1/2/3 = AND/OR/XOR/NOT
(NOT repeats its argument in both fields). Each prior-line
index is below n + number of earlier gates in its own list.
The two lists may implement different Boolean functions.
Let s be their total gate count; N=2^n. Set

    B=max(3,N+1,bits(n+s+1),bits(x) of each gate field)
    D=n+s+1
    R=9+3*s+3*n+n*(n+1)+2*s*D
    W22=20000*(B+1)*R+1
    C22=500*(B+1)*R.

The two gateValid scans advance k by one to their lengths
and use ≤s+2 bodies together (each branch makes at most
one recursive call). Input lines n+1 bodies, n columns,
each column's repeat loop ≤n+1 bodies since spans double
from 2^(i+1)≤N to N. The invariant 0≤v<2^span permits
a left shift by span and OR to form the doubled mask
v OR (v<<span) <2^(2*span). column initial bit pattern
has span 2h, h=2^i. All these natural values fit width
B≥N+1, including the main initialization 1<<N. In each
circuit the linked list has n+k entries at gate k; the
guard proves the two earlier-line indices a,b<n+k. The
source at indexes n+k−1−a or n+k−1−b, both in range.
Each lookup uses ≤D linked-list nodes. Gates scans
s+2 bodies, gateOp s, two at queries per reached gate
≤2*s*D. All gate bit ops on two N-bit masks stay ≤N;
NOT is XOR with all-ones N-bit mask. canswer invokes
find only when outputs differ, and each find halves
span from N to 1; ≤n+1 bodies, low offset remains<N.
Main circuit, crun, canswer each one. Sum gives R.

For each reached charged local node (including folded eq/lt
and one-rule literal calls), there are <200 such nodes:
max listed graph body gateValid has 83 written nodes plus
≤7 comparisons' helper chains of at most five additional
nodes each; other reached definitions shorter. Unreached
program 18 helpers are not charged. All actual shift amounts
≤N≤B; reserve width may be larger than actual width, but
mostOf(bits amount)≤2B+1, thus R_shift≤3B+1. Using crude
bits(z)≤z+1, E4 shift W≤64(B+1): a≤B, b≤B+1,
a+2b+2R_shift+4bits(2(R_shift+2))≤33B+32. Right
shift and all natural bit/compare/sub/add quotes also fit
64(B+1). C≤B+1 for arithmetic. Forming a linked pair uses
a natural with width≤B and a tail reference of header
contribution 1, giving ≤B+4 work and 3 construction;
case result construction uses only a small payload or found
index. No traversal charge for referenced linked tail.
Thus 20000(B+1) work and 500(B+1) construction covers
every local body and its folded nonrecursive helpers.
This is a paper cost derivation for ordinary typed gate
lists, not yet a Lean theorem until actual-source recursion
and quote composition checks close. It does not use either
circuit's equality.

Short form with at most four letters (n,s,B):
Since D=n+s+1≥2, R≤3D²+3D+6≤6D²,

    W22short=120000*(B+1)*(n+s+1)²+1
    C22short=3000*(B+1)*(n+s+1)².

These are logical allowance candidates, not minimum charges,
physical performance claims or guarantees for arbitrary raw
values.
