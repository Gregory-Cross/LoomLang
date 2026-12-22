# 0248 · Shifts and the three natural bitwise operations

**PARTIAL — complete bounded paper arithmetic candidate; implementation qualification remains unperformed.** Every requested natural arithmetic kernel, contract, line-by-line normal-path proof, oversized-amount analysis, exact count formula and finite transcription panel is delivered. All **1,739,261 distinct-operation panel evaluations per modeled host size** (3,478,522 total across the two host models, not that many distinct inputs) agreed with Python integer arithmetic and canonical word encodings. All reached loop-count, access-range, width and output assertions passed. This is **not a compiled C implementation or Loom event/observer proof**. No installed edition, target binary or physical runtime behavior is claimed.

## 1. Source meaning, edges and standing

SOURCE: SHIFT.md:11–21 gives the two equations:

> left shift:   L(x,n) = x·2^n
> right shift:  R(x,n) = ⌊x / 2^n⌋

> c_L = a+n  if x>0,   c_L = 1  if x=0
> c_R = max(1, a−n)

SOURCE: BITWISE.md:11–17 says, “There is no fixed width.” Its equations are:

> AND(x,y) = Σ (x_i·y_i) 2^i
> OR(x,y)  = Σ max(x_i, y_i) 2^i
> XOR(x,y) = Σ ((x_i + y_i) mod 2) 2^i

SOURCE: from the same page 11, “every digit above an operand's width being 0.” The width sets at 19–25 distinguish equal/unequal lengths: AND uses {a} at equal bit width and [1,min(a,b)] otherwise; OR always has width max(a,b); XOR has width max(a,b) at unequal width and [1,max(1,a−1)] at equal width. These are logical bit widths, not counts of host words.

INFERENCE:
- AND(X,0)=0; OR(X,0)=X; XOR(X,0)=X. At binary positions where only the longer operand contributes, AND has zero and OR/XOR preserve that operand's digit. Identical operands yield themselves under AND/OR and zero under XOR. This holds also when the two slots name the same immutable content.
- A shift by 0 preserves the value, but it is still a construction. Left shift of zero is zero even for huge n. For nonzero X, left shift appends n zero low bits, raising width by n. For right shift, n>=a discards all digits and gives zero at width 1; n<a retains the top a−n digits, except input zero with n=0 still has width 1.
- There is no fixed truncating arithmetic size. For example 1<<32 is represented in two words [0,1]; 2^32>>32 is 1; 2^32 XOR 2^32 is one-word zero; AND of 2^32 and 1 is one-word zero while OR is two words [1,1]. An output equal to an operand cannot be treated as free or automatically reused by the physical kernel.

SOURCE: SHIFT.md:74 makes the zero and overshift edges explicit:

> A right shift by n ≥ a returns 0 at c=1 (D2045 decides the 0 for n>a).

> A left shift of zero returns 0 at c=1; its work is the left-shift row's, since the header a=1 does not tell 0 from 1.

> A machine-word overflow in a build, on a price the profile can establish, is a build fault: never an allowance cut and never "unavailable". Truncating the amount to a machine word, or wrapping a sum, is a defect of the build.

SOURCE: SHIFT.md:123 quotes D1954: “For a nonzero left shift the required digit count is the input width plus the shift amount. Compare the amount with the residual capacity by checked arithmetic before forming a shifted integer.” D2046 at SHIFT.md:155 says a huge left shift has “no special default” and the bound must be worked out safely and paid. SHIFT.md:56 and 60–62 propose the specific descriptor: no preflight-bound-unavailable case, certified work excess for b≥beta(W)+2, otherwise exact quote, then funded measurement and construction check. This is finer than declaring every physical overflow an allowance stop. Do not conflate the older general edge text with a host-word-width limit.

SOURCE: SHIFT.md:115 and BITWISE.md:106 quote D1844, “The evaluator includes left and right shift, AND, OR and XOR.” But the rules/charges await review; SHIFT.md:3,5 and BITWISE.md:3,5 call their numerical rows proposed. E3/EDITION.md:9,15,19–48 actually lists add, sub, compare and other forms, not these five operations. Missing operation rows reject the edition before execution, not a paid natural operation. No new E3 row is introduced here.

SOURCE: SHIFT.md:55 and BITWISE.md:56 both specify the wrong-kind request `(h(x)+h(n)+1, 0)` (or y instead of n) and “return the admitted none,” without natural sizing or emission. BITWISE.md:112 quotes D1946, “A construction pays on every occurrence, even if its content is already interned, happens to equal an operand, or dies at once.” This is why the candidate always writes its own output storage, even for equal contents.

SOURCE: SHIFT.md:60–62 and BITWISE.md:61–63 make the primary work refusal first, with header-derived width/deficit set; no payload reads or debit at a work cut. A funded size pass determines exact c before the construction check, even at zero C. A construction shortfall releases the hold and prevents staging. Right shifts with b>beta(a) bypass sizing of the amount; bitwise operations always make the funded size pass, even if the header determines c. On successful funding, the logical result c digits are constructed in private staging and publication is joint. RESULT.md:9–13 puts checked-result forwarding after a returned body and distinguishes accepted, rejected and exhausted separately.

SOURCE: CASES-SHIFT-BITWISE.md:7–18 reports two left shifts by 2^64 with a=1 and the same work fee 73786976294838206864: zero has c=1; one has c=18446744073709551617, and at C=5 the latter stops for construction before staging. At W=1000000 both stop for work with a certificate; the construction-deficit image has both zero and very large members. Its right-shift example 20–22 distinguishes 5>>3 (two amount digits read) from 5>>4 (header proof, zero amount payload read), despite both returning zero. At 26–30 the reported outside-model AND(6,3) returns 2 under C=2, whereas OR/XOR request c=3 and stop for construction. These are source-reported observations, **not** captures replayed here.

## 2. Candidate and proof

PROPOSED: the standalone `shift_bitwise.c.txt` gives all five value functions and read-only size counterparts, a private space-count helper, a checked long-amount decoder and explicit zero paths. It follows the word count, uint32_t and uint64_t patterns in a1_nat.c:29–40,75–114 and apparent count/limbs interface in a1_nat.h:5–14. It defines its own word_nat shape rather than claiming the ABI of the uninspected m1_nat.h. It has no project includes or allocation side effects.

PROOF.md contains:
1. the exact caller obligations, value contracts and physical output sizes for each function;
2. the proof covering every C line, using base 2^32 and the definition by sums of binary powers, including signedness, range of every access, shift-count guards, canonical padding and zero;
3. exact inner step counts, not equated with reference price;
4. proof for arbitrary long shift amounts, including a comparison that refuses a size_t representation only when the exact width exceeds its limit;
5. a separate paper compiler pass, with smallest ordinary edge controls.

The exact pre-trim storage is K(c)=floor((c−1)/32)+1 words =4*K(c) octets under the stated host. There is no trim step because an exact logical size was measured and the high padding bits are zero. Count and result pointer do not change through emission, every word is written, and no input storage is overwritten. Source inputs may alias one another; result must be independently staged. The caller checks the actual allocation and lifetime, not merely numeric byte count. For nonzero left with a+D>M (M=SIZE_MAX), sizing returns a representation limitation, not a Loom work/construct stop. Zero-left still works regardless of D; right-overshift gives one zero without needing to decode an enormous amount. No huge output materialized in testing.

## 3. Frozen healthy transcription evidence

SOURCE (executed desk model): the C-to-Python counterpart lines are identified in desk.py; the same 32-bit limb model, 64-bit intermediate bounds and exact count formulas are checked for size_t/PTRDIFF_MAX models 32/31 and 64/63 value bits. Python's independent whole-integer operators are the comparison oracle. The frozen candidate, model and panel have unchanged hashes in PRE-RUN.sha256. The fixture lengths 1..6 have 40, 88, 121, 142, 157 and 171 distinct canonical selected arrays respectively (719 total); zero is the one-word zero. The eight-word extreme alphabet contains 0,1,2^31,2^31−1,0x55555555,0xaaaaaaaa,2^32−2,2^32−1. All ordered length pairs are represented, selected patterns and seeded random values, not all possible word arrangements.

| Operation | Cases per size_t model | Zero-valued results | Size-phase columns or amount digits | Emission loop iterations | Output word stores |
|---|---:|---:|---:|---:|---:|
| Left | 94,189 | 131 | 570,886 amount | 604,544 | 604,675 |
| Right | 94,189 | 16,744 | 521,078 amount | 230,872 | 247,615 |
| AND | 516,961 | 80,061 | 10,624,983 columns | 1,425,280 | 1,425,280 |
| OR | 516,961 | 1 | 516,961 columns | 2,568,596 | 2,568,596 |
| XOR | 516,961 | 719 | 1,159,003 columns | 2,549,529 | 2,549,529 |

Every selected x receives each amount 0..130 for both shifts, 719*131=94,189 cases each; 3,595 each have word-aligned amounts. There are 7,094 right header skips and 16,743 one-word zero fills (D>=a); zero input with D=0 is the additional zero-valued right result. The bitwise functions each compare 719²=516,961 ordered pairs including every pairing of input word lengths 1..6. The table is per host-size model; both give identical normal panel results and counts. All 3,478,522 numeric observations agreed; the two host models repeat the same ordinary input grid, so they are not independent data sets. Counts are source-loop/control-flow counts, not hardware timing or actual memory-access instrumentation. DESK.json supplies all counters including each length pair and the exact big-amount controls.

Separate oversized amount plan/edge controls, in each model on 4 fixed inputs and 11 amounts:

| Modeled size_t bits | Left zero | Left positive width representable (plan only) | Left positive width outside size_t | Right header-zero |
|---|---:|---:|---:|---:|
| 32 | 11 | 9 | 24 | 44 |
| 64 | 11 | 18 | 15 | 44 |

The two modes process 2,068 and 2,580 left amount digits respectively; 24 and 12 exact decoder-overflow detections respectively. These are ordinary mathematical width classifications, not target failure tests. No large output allocation or left-shift construction was attempted. For the zero-left/right branches the one-word output was compared, not a large intermediate. Source case n=2^64 with X=0 vs 1 is included. A representable width can still be unallocatable; no allocation claim follows.

INFERENCE (separate root hand/model check): a supplementary independent limb reconstruction control reported 2,096 comparisons (8 values × 131 amounts × 2 directions) against Python's operations with no disagreement. This is not part of the frozen panel count and is not native C execution. The root also read the C draft and checked the conditional value-loop proof, exact count, right indices and the zero/credit distinction. It remains same-lane author evidence.

## 4. Open parts / reason for PARTIAL

All eight requested desk tasks have corresponding material. What is **not** established:

1. Target C compilation, independent native-library comparison, ABI/layout compatibility with the project, real object extents, allocation/alignment/lifetimes, actual machine execution and integration. This is a C paper file, not a postimage. The card explicitly excludes native work and existing-source edits. The line-by-line proof establishes only the stated conditional ordinary-operation contract.
2. No complete arbitrary-width price/width/credit implementation; a physical size_t-limited adapter cannot express every permitted logical width. A later adapter must distinguish a semantic credit shortage from a host resource limitation. Source pages' size/quote/refusal, ordered operand read provenance, full reservations, interning, actual backing capacity, commit/abort, result checking and observer records are not implemented or tested by this unit. The candidate's amount plan is arithmetic-only and does not preserve a full amount/read witness for zero-fill. It does not claim actual backing-read order.
3. No missing-row/profile standing change, independently reviewed verdict, compiler acceptance or installation; independent review and qualification remain separate. No production float or other guard result relevant here, and no invalid-pointer/failure/resource exhaustion experiment, mutation or benchmark. The finite script passed its own bounded healthy inputs only.
4. No independent replay of the outside-model capture cited by CASES-SHIFT-BITWISE.md. Its historical source observations are reported as SOURCE statements on the page; they are not our run.

The first useful independent check is compile the standalone file in the reviewer's separately controlled environment, compare all five valid-operation outputs and exact sizing with an independent integer library, and then prove the adapter to the funded logical phases and observed backing reads before considering installation. This recommendation does not identify those steps as completed.

## 5. Reproduction and binding

SOURCE: public files acquired individually from exact Git blobs in separate cloud scratch, via bare fetch of the pinned public commit (and the prior public 0246 delivery commit for its report), then `git cat-file blob <commit>:<path>` and SHA-256 of the exact bytes. All match the specified public input hashes verified locally by the root. No unlisted technical files were read. INPUT_BINDINGS.json names only the eight public files, preserving their original bytes and pinned commits; the prior report provides the form and its limits, not an arithmetic oracle. No repository source edited. COMMANDS.md and DESK.json record the bounded run and exact counts; HANDOFF.md records the work and its remaining gates. OUTPUT_BINDINGS.json binds the delivery files (excluding itself).
