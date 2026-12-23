# 0257 — long division in Lean text

**PARTIAL — complete proposed mathematical proof text; Lean checking NOT RUN.** All nine requested mathematical subjects are represented in a standalone core-only draft. 79 theorem declarations, with explicit proof bodies and accompanying human readings, and eight closed calculation examples are supplied. This is not a Lean-accepted certificate: core signatures, elaboration and local tactic normalization remain untested. The card expressly forbids compiling in this lane. 3,008 mathematical Python comparisons passed (8 named examples plus 3,000 seeded canonical pairs). The last two examples each reach an ordinary add-back. The root independently evaluated 1,196,208 normalized small-base windows, including 25,376 add-backs, and found the estimate and quotient identities correct; separate finite evidence, not Lean checking.

## SOURCE and scope

All five named input bytes were individually acquired as public Git blobs at their listed immutable commits and independently rehashed (desk.py; INPUT_BINDINGS.json). Base runtime pinned 7bae139e15a710fc57c1136afbb8a795c8b267cc; 0247 proof and C text and 0250 HANDOFF at their listed public prior commits. No unlisted import, prior Lean file, machine runner, or external library was read.

SOURCE: a1_nat.c:30–40 specifies allocation of 32-bit words from bit widths; :75–114 uses widened uint64_t carry/borrow and trims high zero words. a1_nat.h declares existing arithmetic and sizing, not installed divmod. The C in this card is the standalone candidate in the listed 0247 delivery, not installed runtime. SOURCE: 0247 PROOF.md, “Quotient estimate and correction”, “Multiply-subtract and the single add-back”, “Direct paths and normalization” and “Checked word and storage obligations”. 0250 HANDOFF.md explicitly recommends separating mathematical value/word invariants from direct buffer correspondence. Reproduced definitions of value and words are elementary little-endian recursion from that form (not claiming byte copying an unlisted Lean file).

## PROPOSED / INFERENCE — proof map, with line correspondence

| C lines of divmod_u32.c.txt | Lean definitions and theorems | Hand proof |
|---|---|---|
| 31–36 | topLower, value_lt_capacity, powMono, divmod_ok | Positive canonical divisor with N words ≥ B^(N−1); any shorter numerator < B^(N−1). Return zero and unchanged numerator. |
| 37–47 | oneWordStep, oneWord64, oneWordWhole, scan_ok | r<D<B implies rB+x<DB; digit and remainder fit. Induct from most significant end. |
| 50–64 | shiftChoice, normalizationChoice, scaleBound, normalizedDivisor, leftShiftWords, leftShiftValue, leftShiftWordsOk | Doubling positive top at most 31 times reaches half B below B. The power of two divides B, so normalized divisor still fits N words even accounting for lower carry. Multiply-and-carry preserves value; one extra carry word covers U. |
| 65–70 | prefixSandwich, estimateBounds, estimateRemainderExact, clippedRemBound | D=dK+z with z<K, W=qD+r with r<D. Since qd≤H=floor(W/K)<(q+1)(d+1) and q+1≤2d, q≤min(B−1,H/d)≤q+2. |
| 71–74 | prefixTwo, nextPrefix, decKeeps, twoTests, nextTestIdentity, shortCircuit, correctionUpdate64, correctionSides64 | T=floor(D/B^(N−2)), A likewise for W. qT≤A<(q+2)T, since T≥B≥q+1; reject aT>A at most twice. Cancel adB for exact C low-word comparison; when rem≥B the impossible test is skipped. |
| 76–87 | productSplit, productWords, subDigit_ok, mulSub, mulSub_ok, topBorrowSign | Product p has carry and low digit by split. Subtraction with borrow satisfies old+B*b_out=z+sub. Multiply recursive equality by B and cancel shared low-word borrow; final W+b_top B^(N+1)=value z+aD. Flag exactly negative sign. |
| 88–98 | windowStep, addWindow, addWindow_ok, windowStep_ok, correctValue_eq | No top borrow means a=q. If borrowed, a=q+1, W−aD=r−D. Adding D to wrapped value yields B^(N+1)+r, with r<B^(N+1); exactly one carry is dropped. No second add-back is required. |
| 65–99, global | digitsFixed, fixed_value, fixed_unique, wordNormalizedStep, scan, normalizedScan, normalizedScan_ok, replaceWindow, longDivision_ok | Upper prefix U/B^Q<D: X<B^M and V≥B^(N−1) imply X<VB^Q, preserved under scaling. At descending j buffer equals W B^j+low, low contains unvisited words. Replacing window by r accounts exactly qD B^j. No higher words survive since r<D<B^N. The next window is rB+next word. Recursive scan visits Q positions and accumulates q_j at the little-endian positions. Fixed-length bounded word encodings are unique, so value correspondence determines the limbs. |
| 101–109 | denorm, modHead, rightShiftWords, rightShiftValue, rightShiftWordsOk, trimAux, trim_value, trim_canonical, divmod_quotient_remainder_unique | X t=(Vt)Q+r' implies VQ≤X; cancellation gives r'=t(X−VQ), so shift-back exact. Adjacent higher limb supplies its remainder modulo t times B/t, lower part floor(old/t); positions disjoint. s=0 copies without full-width shift. Trim zero suffix, keeping [0] for zero. Consecutive positive multiples establish Euclidean uniqueness. |

The file uses mathematical naturals. High-prefix algorithm is not replaced by full W/D except as specification in the theorem and in the one-word path (where C uses direct division). Regular windows compute the clipped estimate, two prefix tests, actual digitwise subtraction and conditional add-back. The stream scans the padded position count. This is a mathematical functionalization, not execution of pointer arithmetic.

## INFERENCE — 64-bit bounds

Independent theorems: pair64 (two words <B²); productIntermediate64 (a*d+c≤(B−1)^2+B−1); shift64 (factor 2^s≤2^31, carry <B); subtractionIntermediate64 (old+B<2B, sub≤B); addBackIntermediate64 (x+d+c≤2B−1); correctionSides64 (left product <B², right pair <B² under guard); correctionUpdate64 (rem+d<2B); clippedRemBound (initial mathematical rem<2B); oneWord64 (word-sized dividend/remainder/quotient); rightShiftWordsOk (result word <B). Normalization proves 0≤s≤31. Conceptual A and aT may exceed 64 bits; C forms neither.

No claim about actual machine object representations, pointer extents, aliasing, physical memory, allocator, compiler ABI, promotions outside this candidate, host performance or installed evaluator. These remain premises/separate review. Array capacities and indices not simulated.

## Core and uncertainty

Lean core only. No local admitted theorem or imported proof file, external solver invocation, C/Lean execution or foreign function asserted correct. General scan lemma takes a named step-theorem premise and is instantiated in the paths. CORE-FACTS.txt lists literal Nat references; UNCERTAIN.md details expected signatures and alternative proofs. These are intended core facts, not verified installed signatures. Eight by-decide examples are NOT RUN in Lean; checked separately in Python.

The explicit proof bodies and human readings are all present, but tactic reduction and name checking remain open. In particular check direct induction elaboration in mulSub_ok, addWindow_ok, scan_ok, fixed_unique, divmod_ok and cancellation/rearrangement in prefixTwo and denorm. Reviewer must distinguish notation correction from missing formal argument. If Lean rejects a mathematical proof step, report it rather than altering its premises.

## Executed finite evidence

Eight named examples plus 3,000 seeded random canonical positive pairs at independently sized 1–8 words, seed 257, Python 3.12.16 serial 1 GiB ceiling. 3,008 cases, 1,326 short, 395 single-word, 1,287 normalized; 3,859 quotient windows: 2,979 zero next-prefix decrements, 845 one, 35 two; 2 add-backs (one per final named example). All reconstructed equations, integer oracle, correction obligations and bounds passed. The model is Python independent integer oracle plus C-shaped subtract/add-back, not a Lean interpreter. Parent separately checked 1,196,208 normalized windows at bases 4/8 lengths 2/3 and base16 length2, including 25,376 add-backs; no violation of estimate/correction and Euclidean equations. These are finite only.

The final two example divisors are [B−1,B−1,B/2]. W=D−1 and W=2D−1 have a passing prefix estimate but low word causes borrow; one add-back returns D−1 and decreases quotient digit. All eight expected list outputs in LOG.txt.

Commands and replay in COMMANDS.md, desk.py, FREEZE.md, PRE-RUN.sha256, HASH-CHECK.txt, LOG.txt. Initial proof-text and final refinements distinguished by PRIOR-PRE-RUN.sha256 and PRE-RUN.sha256; desk code/panel unchanged.
