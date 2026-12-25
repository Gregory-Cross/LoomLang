# 0683 · Every Pell equation has its evidence

**SEALED — unconditional source existence theorems kernel-checked for every nonsquare natural d, both for committed E3 program 10 and the separately named E4 draft program 10.** It proves a least positive x,y, the actual checked row list with length <2d, the exact logical price pair, and a derivation of the no-cut E3 source Runs judgment at that pair returning pell.0. This is an actual source-semantics theorem for the pinned program, not just a finite census or the classical existence assertion. All proof axioms are the standard allowed three only. The exact E4 draft proof closure and all_pell_e4_683 also passed, using that edition’s actual Returns and Runs and its own logical price pair. No native binary run, installation, or host-runtime guarantee.

## Sources and extension

**SOURCE.** All 719 named/manifest-bound public inputs rehashed before
use (INPUT-CHECK.json, INPUT_BINDINGS). From base
e2c7b8b8788e181c22b5c64bac4867cfd2c03094:
reference/lean/E3/LoomE3/Programs/Pell.lean supplies floorExact,
floorInvariant, normSign, solutionIndex, firstHit_minimal.
reference/lean/E3-shelf/Shelf/Pell/Period.lean adds complete,
dataRepeat, indexNorm, firstIndex, answerIndex, acceptedSmallest,
checkedRows/checkedAnswerSmallest. Shelf/Pell/Least.lean
least_iff and acceptsLeast provide conditional actual source
acceptance; Shelf/Pell/Shelf10.lean defines the exact graph.
No E3 patch was needed. The program's public example graph
examples/10-pell-least-solution/program.json has SHA-256
9b9779c56f89f0f79fdb631a16e7d11fcf33f7a5feeee366b2b06c36399cd963.

**SOURCE.** The separately card-bound joined proof branch
f1b422fe19b5f85da175ba1bb243521b67b140eb supplies the E4
draft program and conditional acceptsAnswer in e4/02-program-10.patch
with dependencies from e4/01-program-08.patch. Extracted E4 graph SHA
da406d607507a13d4b9e64f1aa8c6893639bc994e7dbc2513553a175229b6565.
It differs from the committed E3 graph: E3 implements mul through
its ladder, while the E4 draft uses the new primitive mul. Price
claims cannot be transported unchanged. Nothing here applies the
patch or claims the E4 draft is already integrated. Both bound graph
JSONs decode to the entire representation of the corresponding Lean
program (E3 9 definitions; E4 8 definitions, GRAPH-E3/4.log). These
are executed bound-reader representation comparisons, not extra
kernel theorems of the loaders.

**INFERENCE.** The previous closest theorem needs the evidence
that a continued-fraction period exists and has ended. The new proof
constructs it, not a mere disjoint existence proof for the Pell
equation. It does not assume a positive Pell solution, a period,
or the completeness theorem in advance. The exact statement is in
STATEMENT.md. Evidence: (d,x,y,0,s,rs) where s²<d<(s+1)², row
triples are the first positive-index period ending at (s,1,2s),
no interior denominator equals 1, and x,y are the prescribed
answer (same period once, odd length handled by squaring).

## What was proved

**SOURCE (actual Lean kernel).**
1. Reduced683.floor_exists683 derives the floor s from nonsquareness;
   the existing floorInvariant supplies the positive bounds and exact
   divisibility. reducedAt683 strengthens them to s<m+z on positive
   steps, so m>0 and z≤2s. stepIdentity683 proves m'+m=za and
   d=m'²+zz'. prior_den683, prior_a683 and prior_pair683 recover
   previous data on positive reduced steps. repeat_to_one683 pushes
   a repeat backwards until state 1; repeat_hit683 handles the
   unreduced initial predecessor separately; denom_one_data683
   proves z=1 implies the exact endpoint row.
2. PeriodExists683.small_repeat683 proves finite pigeonhole entirely
   in core Lean by deleting the last value and compressing remaining
   indices; code_inj683 proves injectivity of the integer code
   (m−1)*2s+(z−1). complete_exists683 gives a first complete period
   L≤s*(2s), with all interior denominators different from 1.
   cap_lt683 proves that bound is strictly <2d.
3. Evidence683 builds exactly the list of rows from states 1..L.
   checked_generated683 and evidence_exists683 combine the end
   certificate and every individual guard with the prior
   checkedAnswerSmallest theorem. This proves leastness of x,y
   and period existence together, without a mathematical axiom.
4. AcceptedE3683.all_pell_e3_683 uses the actual base least_iff
   and returns_of_value, then the actual Returns judgment at price p
   to construct Runs shelf none input p o with o.result=.returned least.
   The theorem is universally quantified over d and nonsquareness.
   The source is compiled with Lean 4.34.0 core, no mathlib, no sorry,
   no native_decide in the new proof. Axiom prints are [propext,
   Classical.choice, Quot.sound] or subsets.
5. Size683.row_payload683 and scalar_count683 kernel PASS: every
   generated row has m≤s,z,a≤2s and 1+3L<1+6d scalar fields.
   In AcceptedE4683.all_pell_e4_683, the same evidence construction
   joins the E4 draft’s exact acceptsAnswer (rebuilt all of its
   dependencies from the bound patches) to prove the corresponding
   E4 Returns and Runs at an existential edition-specific price.
   All axioms are exactly the permitted standard three.

The whole-number page (PROOF-PAGE.md) explains the finite return proof,
norm identity and parity argument. It cites the prior integer
solutionIndex/firstHit_minimal theorem for the difficult statement
that every positive norm-one solution occurs among convergents.
These are recompiled from the named base. No real square root,
rational approximation, Lagrange axiom, or numeric search is used
in the universal theorem.

## Evidence length

**INFERENCE.** Each positive row has 1≤m≤s, 1≤z≤2s, 1≤a≤2s.
Thus L≤2s²<2d; actual period consists of 3L natural fields plus
the whole part s. Their binary payload is at most
(1+3L)·bits(2s), O(d log d), excluding tuple headers, question
fields, encoding overhead or the logical E3/E4 work/construction
price. Among the finite panel the largest binary natural payload is 707 bits
for d=991 (d=919 has 693); compact JSON evidence alone is 614
bytes (612 for d=919), excluding the question/allowance. These are
derived exact serialization measures in SIZE-CENSUS.json, not price.
The mathematical answers x,y can be much larger:
the maximum of the four convergent fields is initially ≤s and each
update multiplies this maximum by at most 2s+1. Thus p,q≤(2s+1)^L
before squaring, and either parity gives x,y≤2(2s+1)^(2L)+1.
This is a coarse whole-number magnitude bound, not a tight
question-field, wire-size or host-memory bound.

**SOURCE (finite author computation).** The frozen panel expected
969 nonsquare natural d in 2..1000 to terminate with exact guards,
first endpoint, and least answer via norm-one convergent. The final
integer-only enumeration independently agrees between forward
recurrence stop at z=1 and a pair-cycle traversal using the inverse
test, and independently constructs the first norm-one convergent
from its coefficients. All 969 passed (ENUMERATION.json).
The longest period has 60 rows, tied at **d=919 and d=991**;
the freeze expected length 60 at 991 and the second maximizer is
a finding. The largest least positive x is for d=661:
16421658242965910275055840472270471049 (38 decimal digits),
paired with y=638728478116949861246791167518480580.
The entire row lists, x and y are retained for reproducibility.
R0's independent reconstruction had the odd terminal coefficient
in the wrong place; its assertion failed and is preserved. R1 changes
that check only, not the primary source recurrence, bound or
predicted answers; it passes. No extrapolation from the census:
the universal existence and length conclusions come from Lean.

**SOURCE/INFERENCE.** Independent page reader checked d=7 and d=13;
see READER.md. d=7 period four, (8,3); d=13 period five, (649,180).
The reader noted the endpoint index before the last coefficient and
the reduced predecessor qualification. This validates the page on
two hand examples, not independent native or kernel replay.

## Standing, reproduction and proposed wording

**SOURCE.** Lean4.34.0 core, shared build/run lock, one thread and
8 GiB virtual-address cap; author follow-ups 120 CPU/150 wall seconds,
base modules 180 CPU/240 wall. Finite enumeration 1 GiB and 30 s
CPU/wall. Logs preserve failures and exact source/object hash records.
No native evaluator, installed program, Windows, fault/limit probes
or independent kernel re-execution were run. The graph representation
checks use the bound reader, not a kernel theorem about a file parser.

**PROPOSED.** PAGE-SENTENCE.md gives the sentence for the user
page, with the exact theorem scope and no minimum-price promise.
