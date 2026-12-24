# Packed matching and tight-cover certificate mathematics

**SOURCE (Lean 4.34.0 core, run on Linux by Dot).**
The four final modules import the unmodified, explicitly
SHA-bound 0591 MatchingMath.lean. The exact existing theorem
Matching15.optimal is reused, not re-proved.

Final pure theorems (no premises, arbitrary naturals and lists):
  MatchingPacked605.packedCheck_iff (l r : Nat) (G M : List Nat) (A B : Nat):
    packedCheck l r G M A B=true ↔ TightGood l r G M A B
  MatchingPacked605.packedCheck_maximum (l r : Nat) (G M : List Nat) (A B : Nat)
    (h : packedCheck l r G M A B=true):
    Matching15.Maximum (rowGraph l r G) (matchGraph l r M)
The kernel lists only propext, Classical.choice, Quot.sound.
This is the exact typed mathematical wrapper/guard/descending
loop, not the arbitrary raw Loom-value/source execution theorem.
Source binding, refusal vs normal result, and finite allowance
are separate obligations of the lead's source bridge.

## Proof and interface

1. MatchingPacked605.lean. Decode maskList n a as the list
of indices <n with testBit true, graph rows as their pairs
(i,j), matching as those i<l whose mate is <r, and sentinel
r means unmatched. ShapeGood includes G/M lengths=l, row width
<2^r, each mate<=r, A<2^l,B<2^r. Matching iff all proposed
edges exist and right indices are distinct. Left distinctness
follows from the list of left indices. Cover iff uncovered
left rows have every edge endpoint in B.

Tight local condition: every matching edge has not both
endpoints covered, and every selected left/right vertex
belongs to a matching edge; coverage already gives at least
one endpoint. Use prior Matching15.endpoint and its injective
nodup list of chosen tagged endpoints. This list embeds into
the tagged cover list. Local tightness makes the reverse
membership hold, so equal length. Conversely equal length
forces reverse membership (otherwise erase the missing
vertex and get a strictly smaller upper-bound list).
Distinct matching right endpoints mean an edge with both
selected cannot have its right tagged endpoint chosen via
another matching edge; equivalently exactly one selected.
Matched vertex membership follows directly from reverse
membership. This proves tight_local_iff, not a heuristic
population-count replacement. canonical_iff_tight translates
the fixed pointwise form to the previous theorem. canonical_maximum
applies Matching15.optimal.

2. MatchingBits605.lean. Right-shift zero iff bit bound;
(x>>>i)&1 is the natural indicator of testBit. XOR of two
indicators is one iff exactly one endpoint selected.
a&b=a iff every true bit of a is true in b; when a<2^n
only indices below n need testing. Used is OR of one-hot
matched right labels, with exact membership. scanUsed rejects
a repeated right label or an initially used label; soundness
and completeness prove success iff list nodup and initially
disjoint; starting zero gives the exact OR mask and distinctness.
B&Used=B is exactly covered right labels in matching.
bit_iff_canonical connects the bit guards to CanonicalGood.

3. MatchingScan605.lean. Exact typed descending k/Used Boolean
recurrence: check row bound, row subset when uncovered,
m<r edge/one-endpoint/unused guard, set Used by OR; m=r
requires unselected left; m>r rejects. Base B&Used=B.
scan_spec factors this into each local guard and successful
Used scan over descending matched rights. Descending list
is reverse of active-left mapped rights; membership and nodup
preserved, so both scan orders exactly equivalent.
scan_initial_iff and scan_tight_iff prove initial Used zero
with input lengths/cover bounds, both directions.

4. MatchingForm605.lean. typed wrapper checks list lengths and
both cover width bounds via shift, then exact descending scan.
packedCheck_iff therefore requires no hypotheses about the
typed lists or naturals. Malformed row width, out-of-range
mate, and too-long cover masks fail. rowGraph_good verifies
simple bounded graph (left/right tags distinct), maskCover_good
verifies distinct bounded cover labels. packedCheck_maximum
invokes prior exact optimal theorem; no assumption that
arbitrary false input proves matching impossible.

## Reproduction and limits

Compile exact bound 0591 math-author/MatchingMath.lean first,
then MatchingPacked605, MatchingBits605, MatchingScan605,
MatchingForm605, with -j1 -s65536, LEAN_PATH pointing to
fresh target object directory, 8 GiB virtual-address cap,
150s maximum per invocation and shared build lock. All final
modules kernel exit0; no sorry/admit in final source. Initial
elaboration failures corrected in separate frozen revisions;
their sorryAx error outputs were not successful builds.
The theorem is universal over the fixed typed packed form.
It is not an inverse encoding of every possible abstract graph
outside that form, nor proof of any native/installed run,
source correspondence, or exact run budget.
