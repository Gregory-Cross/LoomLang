# 0250 · Multiplication proved as Lean text

**PARTIAL — complete mathematical Lean 4 core proof draft; Lean checking NOT RUN by the card's express rule.** The file delivers the five algorithmic definitions, value and carry theorem, row and whole product, every word bound, lengths and trimming, as well as a structural proof connecting the fixed-array-shaped recursion to the smaller active-window recursion. All ten small expected results and the frozen finite desk panel agree. This is not a claim that Lean elaborated the file, or that any C implementation or new Loom operation was qualified. Independent Lean and C correspondence review remains separate.

## 1. Source and scope

SOURCE: all five exactly listed public files were acquired as individually hash-verified Git blobs. The current runtime naturals files are from LoomLang 7bae139e15a710fc57c1136afbb8a795c8b267cc and the prior 0246 packet's PROOF.md, REPORT.md and mul_annotated.c.txt from the sealed public author branch commit 19300229117ec2178631426f38b17c5773dd2c5a. INPUT_BINDINGS.json lists their repository paths and exact checked digests. The designated Acer1 byte checks preceded acquisition; desk.py rechecked each cloud input. The numbered C line references here refer to that 61-line mul_annotated.c.txt.

SOURCE: runtime a1_nat.c:29–40 defines physical size/reserve; :75–114 uses widened 64-bit operations over 32-bit words for add/sub, and a1_nat.h:5–14 exposes no multiplication entry. We make no installed claim. Prior 0246 PROOF.md is an arithmetic normal-path proof under explicit caller premises; the REPORT.md is PARTIAL (no target compile or adapter proof). It records exactly the bound (B−1)^2+2(B−1)=B²−1 and the untouched destination after each row. We formalize these arithmetic facts, not the memory contract or proposed metering.

## 2. Definitions, proofs and C line map

PROPOSED: Multiplication.lean imports Lean only, from the Lean 4 distribution. No external mathematical library or solver. All word/digit data are natural numbers with the explicit proposition words, not silent machine-width types. The low-first value function V is Horner evaluation: V([])=0, V(d::t)=d+B*V(t). Induction yields Σd_i B^i. B=4,294,967,296=2^32.

| C reference | Lean counterpart | Scope |
|---|---|---|
| 6–7, 16–18 | B, value, words | Representation of a list of mathematical digits; not byte order |
| 30–32 | zeros, bufferFull | Full zero buffer of length nx+ny |
| 37, 43–47 | accumulator, step | Reset carry to zero per row; exact v, low v%B, high v/B |
| 42–51 | overwriteRow; row | Process pairs of y and old buffer words; at exhaustion store final carry |
| 36–52 | bufferRows; rows | Freeze the completed low word, recur on the remaining buffer/window |
| 22, 30–52 | bufferFull; full | Direct full buffer and active zero window; proved equal |
| 54–59 | trimAux, trim, cProduct | Drop precisely a high zero suffix; retain [0] if wholly zero |

Two functional forms are intentionally defined. The first (overwriteRow/bufferRows) models the exact fixed buffer after the already finalized prefix is separated, even keeping inactive words. The second (row/rows) keeps only ny active words, appends one carry, then passes its tail of ny words to the next row. This is not a different multiplication algorithm. buffer_rows_agree proves the lists equal under alignment; buffer_full_agree instantiates initialization. C normal-path pointer reads and writes are still premises, not proved by a list function.

**Step.** step_value is the Euclidean division equality low+B*carry=v=a*b+d+c. accumulator_lt uses each a,b,d,c<B and exact monotonicity. step_words maintains the carry bound; accumulator_u64 gives the precise 64-bit numerical limit. In particular, the worst permitted accumulator is exactly B²−1, and the low/high pair both fit below B.

**Row.** row_value states V(row a ys zs c)=a*V(ys)+V(zs)+c whenever lengths match. For the empty lists the result is [c]. For head b,d: the tail recursion returns value a*V(bs)+V(ds)+newCarry. Multiply that by B, then add low. Collect low+B*newCarry and replace it by a*b+d+c; this gives a*(b+B*V(bs))+(d+B*V(ds))+c. The arithmetic is isolated in row_algebra; row_words and row_length establish range and ny+1 output positions.

**Whole product.** rows_value proves V(rows ys xs zs)=V(xs)*V(ys)+V(zs). For the empty x list the old window is returned. Otherwise define r=row a ys zs 0. Applying the inductive outer hypothesis to high r and factoring V(r)=low r+B*V(high r) yields V(r)+B*V(as)*V(ys)=V(xs)*V(ys)+V(zs). full_value uses the zero window; full_words and full_length are separate inductions. The direct buffer equivalence additionally proves that overwriteRow touches only the active words and the one following zero. At each completed row the next tail is exactly the ny updated active words followed by one fewer untouched zero; induction over x supplies the exact same array as the active-window calculation. Thus buffer_full_value is a theorem about the C-shaped list update, not about an unrelated product definition.

**Trim.** trimAux_suffix proves the original list equals the retained prefix plus a block of zeros. trimAux_top proves the prefix is empty or has nonzero last digit; a wholly zero list is converted to [0]. trim_suffix preserves the exact prefix property on nonempty original capacity. trim_value preserves the numerical value, trim_words preserves digit bounds, and trim_length gives 1≤count≤capacity. Consequently cProduct_value, cProduct_words, cProduct_length, cProduct_canonical together give the full arithmetic contract (C's logical prefix, subject to caller domain). No inequality on the valid mathematical value is substituted for a structural equality.

HUMAN-READING.md gives the two- or three-sentence arithmetic proof beside every named theorem, including helper lemmas. CORE-FACTS.md lists each core law used by name and the alternate elaboration/rewrites in uncertain places. The proof uses only explicit induction, constructor cases, known equations and arithmetic regrouping. The independent reviewer must check actual core names, recursion equations, tactic behavior and theorem assumptions.

## 3. Bounds transferred to the proposed C text

INFERENCE:
- Simple normal-path numerical assumptions: all input words and old active output words < B, incoming carry < B; step_words shows these remain true after each step. accumulator_u64 proves v ≤ 18,446,744,073,709,551,615. Each nonnegative product or partial sum is bounded by the full v. The two projections fit in a word. None of this is itself a theorem about the C promotion rules or bit instructions.
- buffer_full_length proves the exact mathematical capacity nx+ny, and row_length proves ny+1 touched positions in one row including its carry store. Hand index inequalities corresponding to C 42,45,51 are 0≤i<nx, 0≤j<ny ⇒ i+j≤nx+ny−2 and i+ny≤nx+ny−1. These are elementary consequences of the stated iteration ranges, **not separate Lean theorems in this file**. buffer_rows_agree formally proves the structural aligned-window counterpart (including untouched zero destination).
- Mathematical trim length between one and nx+ny follows from cProduct_length and exact prefix removal. On positive canonical inputs, hand bound B^(nx−1)≤V(xs)<B^nx and B^(ny−1)≤V(ys)<B^ny gives product in [B^(nx+ny−2),B^(nx+ny)); hence its canonical count is nx+ny−1 or nx+ny. If either input is [0], product is [0]. These sharp positive length alternatives are a hand consequence, not an additional Lean theorem. The coded length claim is exactly the untrimmed length and trimmed nonempty upper bound plus the retained-prefix and canonicality claims.
- C 20–28 checks positive lengths, representability of their addition, storage envelope and the canonical top. Those scalar checks do not establish actual caller storage, validity, lifetime or disjointness. This proof cannot discharge those conditions and makes no promise of allocation or publication.

## 4. Ten examples and bounded independent check

SOURCE (executed cloud desk evidence): the ten list equations in Multiplication.lean are closed examples with by decide for the later Lean reviewer. They are not compiled yet. DESK.json independently tests them against the original integer operation and canonical encoding:

| x | y | expected product words |
|---|---|---|
| [0] | [0] | [0] |
| [0] | [1,2] | [0] |
| [1] | [1] | [1] |
| [2] | [3] | [6] |
| [7] | [0,1] | [0,7] |
| [B−1] | [2] | [B−2,1] |
| [B−1] | [B−1] | [1,B−2] |
| [1,1] | [1,1] | [1,2,1] |
| [0,1] | [0,1] | [0,0,1] |
| [B−1,B−1] | [2] | [B−2,B−1,1] |

The first model transcribes row/rows, the second transcribes overwriteRow/bufferRows, and a third independent Python loop transcribes C 30–58 using indexed reads, bit mask and right shift. The direct integer oracle uses a positional sum and repeated divmod for canonical encoding. FREEZE.md and PRE-RUN.sha256 bind the model and exact Lean text before the run.

| Panel | Ordered mathematical input pairs |
|---|---:|
| Ten examples, parsed from the proposed Lean file | 10 |
| Canonical alphabet all pairs, lengths 1–3 | 15,625 |
| Random lengths 1–6, forty per length pair, seed 250 | 1,440 |
| Total (panels may overlap) | **17,075** |

The parent independently checked a further 800 fixed-seed healthy 1–8-word input pairs with a direct C-shaped schoolbook buffer versus mathematical integers; all agreed (supplementary author desk check, not Lean checking).

No disagreements; assertions verified 549,857 step-level splitting and range checks, 742,794 row-subproblem checks, 210,012 outer subproblem checks, 48,178 overwrite rows and 48,178 buffer-equivalence recursion checks, 136,684 direct C-shaped inner model steps, 113,432 trim-prefix subproblem checks and 17,075 final trim checks. The repeated recursive counts are **model checks, not independent input counts or machine instructions**. The peak accumulator reached B²−1 exactly. Positive length and canonical input hypotheses held on all tested pairs. The model is frozen, the file isn't Lean-checked, and finite agreement does not establish a universal theorem.

## 5. Verdict limits and review

The deliverable addresses each card point as a complete proposed proof text:
1. core-only explicit names and exact subarguments, uncertainty ledger;
2. value, step, row and product with C correspondence;
3. named step/row/product/word/length/trim theorems;
4. complete scripts with no admitted lemma, alternate reasoning where elaboration is uncertain;
5. human proof beside every theorem;
6. ten exact closed examples (Python checked, Lean to check);
7. precise arithmetic scope and named numerical bounds.

NOT RUN: Lean compilation, proof elaboration, axiom listing, replay of any theorem on a Lean executable, validation of the specific Lean distribution or core fact signatures, any C compile or independent implementation/library comparison, installed run, observer or reference evaluator. There is no owner decision or new Loom arithmetic admission. The prior runtime does not gain a multiplication row because a list theorem is proposed. The independent reviewer should first run the frozen Lean text unchanged, report every failed elaboration and assumption, then repair notation only under their separate authority and independently compare the C-shaped recurrence with C. The author work is PARTIAL solely as machine-checked/implementation qualification is outside the permitted lane; the paper theorem list is supplied in full.

Lessons: Prove the direct buffer/active-window equality rather than treating the latter as an assumed implementation equivalence. Distinguish exact arithmetic value, canonical list shape and host object premises.
New ideas: The same explicit buffer-refinement boundary is a useful template for the subsequent division, where quotient/correction facts must be proved before the C-shape correspondence and any implementation review.
