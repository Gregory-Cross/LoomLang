# Review of 0376: positive, never negative, or negative somewhere

Written 2026-12-23T12:36:46Z. Expectations were fixed first (EXPECTATIONS.md).

## Verdict: PASS WITH NITS

SOURCE. No false answer was accepted in about 352,000 runs. Every form tried has an accepted certificate for its true class.
All prices are right, also for D6, E6, E7, E8, A8, A16 and A22, which the author never finished on the reference evaluator.
One bold sentence in INEQUALITIES.md is false as a general rule (finding 1). The proof under it is right and the checker doesn't use it, so it is a nit, but the one that should be fixed before anyone reads the page.

## What can be relied on, and for what

- `form.0`: q(x) > 0 for every real x other than 0. `form.1`: q ≥ 0 everywhere, and q = 0 at some x other than 0. `form.2`: q(x) < 0 for some x.
- The three answers exclude each other. `form.1` is not "at least semidefinite": a definite form is refused there. PAGE.md and PROOFS.md say so.
- Input: a symmetric matrix of whole numbers with signs. A matrix that isn't symmetric is refused, also when its form is fine.
- Any other result (`0` or `option.0(⟨⟩)`) says nothing about the form.
- It is a statement about the matrix. That the matrix belongs to an inequality is not checked by the program.

## Reading of PROOFS.md and PRICE.md

INFERENCE, line by line against the program graph. I found no missing case.
- Definite: T has h > 0 on its diagonal and zeros above, so T is invertible; all weights > 0. Both are checked, and both are needed.
- Semidefinite: weights ≥ 0 and the product give q ≥ 0; a nonzero x with A x = 0 excludes the definite case.
- Negative point: xᵀAx < 0 is strict. So the test "x is not zero" is redundant in this mode (it only refuses earlier).
- Denominators: only h and k, plain whole numbers, both checked > 0. No signed zero exists: `zrow.1(a)` is −a−1.
- Empty form: `form.0`; `form.1` and `form.2` are refused, since no nonzero vector exists.
- Symmetry: modes 0 and 1 would be sound without that check (the product is symmetric). In mode 2 it only keeps the stated domain.
- Existence proof: complete, including pivot 0 with a nonzero entry beside it.
- Price bound: holds for all accepted inputs. Each loop count, the ladder depth H+3 and the work per event follow from the graph. My recount of the blocks equals BLOCKS.json.

## Findings, by weight

1. **False heading** (SOURCE, INEQUALITIES.md item 3): "A quadratic with negative discriminant is strictly positive". Smallest example: −x²−xy−y² also has discriminant −3 and is negative at (1,0). Fixed in the patch.
2. **The author's 255 panel inputs and 8 reader inputs miss 22 guard losses that make the program unsound** (SOURCE, `native_confirm.log`, `guards_second.log`: all 22 confirmed on the reference evaluator). Six more are seen by the reader's inputs only, not by the panel. The program itself is right; the tests wouldn't notice a later break. Small inputs, the smallest of those tried, as (n, A, mode, certificate), signed numbers written plainly:

   | Guard lost (site) | Input then accepted | False answer |
   |---|---|---|
   | diagonal of T is h (triScan q33; also q0, q4, q8, q11, positiveProof q71) | (1, [[0]], 0, (1,1,[[0]],[1],())) | 0, true 1 |
   | T is zero above the diagonal (triScan q15, q19 twice) | (2, [[2,2],[2,2]], 0, (1,1,[[1,1],[1,1]],[1,1],())) | 0, true 1 |
   | h > 0 (positiveProof q33, q36) | (1, [[0]], 0, (0,1,[[0]],[1],())) | 0, true 1 |
   | k > 0 (positiveProof q45, q48) | (2, [[−1,0],[0,0]], 1, (1,0,[[1,0],[0,1]],[0,0],[0,1])) | 1, true 2 |
   | sum for the value, term2 q5: product of two negative numbers dropped | (2, [[1,1],[1,1]], 2, [−2,1]) | 2, true 1 |
   | A x = 0 (kernel q0, q4, q7 twice, positiveProof q173) | (1, [[1]], 1, (1,1,[[1]],[1],[1])) | 1, true 0 |
   | weight < 0 in mode 0 (weightScan q21) | (1, [[−1]], 0, (1,1,[[1]],[−1],())) | 0, true 2 |
   | weight < 0 in mode 1 (weightScan q31) | (2, [[−1,0],[0,0]], 1, (1,1,[[1,0],[0,1]],[−1,0],[0,1])) | 1, true 2 |
   | reused `cmp`, equal numbers taken as less (s16) | (1, [[−1]], 0, (1,2,[[1]],[1],())) | 0, true 2 |

   Reason: in the panel's wrong inputs of these kinds a second fault, mostly the product, also refuses. No panel input claims "singular" for a definite form with a correct product and a nonzero x.
3. **29 more losses go unseen**: 28 accept a wrong shape, a wrong kind, a matrix that isn't symmetric, or mode 3, but I found no false class for a legal matrix; one refuses a good negative point ((1, [[−1]], 2, [−1])).
   Examples: (1, [[−1,0]], 2, [1]), a row too long; (1, [[0]], 3, (1,1,[[1]],[0],[1])), mode 3; (2, [[−1,0],[1,0]], 2, [1,0]), not symmetric. The panel's own nonsymmetric inputs have a certificate that fails for other reasons too.
4. **The step from inequality to matrix is only claimed** (SOURCE). INEQUALITIES.md says "Full rational sums proved by the checker", without saying that this begins at A. I expanded the three differences as polynomials: all three matrices are right, the third for 2(x²+xy+y²). Patch adds the sentence.
5. **PAGE.md doesn't say how a refusal looks** (`0` or `option.0(⟨⟩)`, both occur), nor the order of the input's fields or how signed numbers are written. The first is in the patch. A reader finds the rest only in PROOFS.md.
6. **The price bound is proved but far too large to grant by.** E8: work 415,347, bound 17,618,160,382,680. The largest share of the work bound I met was 3.4·10⁻⁷. PRICE.md calls it conservative, without a number.

## Coverage

All runs with `P.run` of an own evaluator, compared with my own reading of the rules (`valid`) and, for each stated class, with all principal minors (`decide`). No code of the author ran.

| Check | Box | Cases | Accepted 0 / 1 / 2 | Refused | Faults |
|---|---|---:|---|---:|---:|
| cheat, n=2 | every T in [−2,2]⁴ (any shape), w in [−2,2]², h,k in 0..2; A solved from the product (h or k = 0: two fixed A) | 82,812 | 40 / 74 / 0 | 82,698 | 0 |
| points | n=1: a,x in [−4,4]; n=2: all A in [−2,2]⁴, x in [−2,2]²; n=3: symmetric A, x in [−1,1] | 35,389 | 0 / 0 / 8,958 | 26,431 | 0 |
| complete | n=0; n=1 in [−20,20]; n=2 in [−6,6]³ | 2,239 | 247 / 30 / 1,962 | 0 | 0 |
| complete | n=3, all symmetric A in [−2,2]⁶ | 15,625 | 96 / 145 / 15,384 | 0 | 0 |
| mutations | n≤2, 131 forms, every field, kind, length and mode changed once, honest and fake certificates | 207,550 | 68 / 105 / 1,381 | 205,996 | 0 |
| large, drawn | n=3..6, 700 forms, scaled, changed and cheating certificates, up to 14,037 digits (binary) | 7,724 | 330 / 507 / 554 | 6,333 | 0 |

- Price bound: checked on every accepted input of the last row.
- A_n, n = 1..38: work of n = 1..22 equals the author's; n = 23..38 all stop at 10,000,000. So A22 is the largest of that family, as claimed. The floor for n ≥ 39 (10,430,394) is right.
- Reference evaluator, streamed (`native_big.log`), all four numbers equal to the author's prediction; with one work less, n ≤ 8 stop:

| Form | Work | Construction | Events |
|---|---:|---:|---:|
| D6 | 271,548 | 23,301 | 38,321 |
| E6 | 245,629 | 20,812 | 35,818 |
| E7 | 323,951 | 26,842 | 49,445 |
| E8 | 415,347 | 33,857 | 66,131 |
| A8 | 560,792 | 51,397 | 71,083 |
| A16 | 3,424,054 | 339,789 | 391,097 |
| A22 | 8,309,283 | 848,570 | 903,756 |

- Own evaluator against the reference on 85 more inputs of all five endings: answer, work, construction and events equal in all.
- Guards (`guards.py`): every branch of every `case_of` in all 29 definitions sent to each differing other branch, and the exit for "no such case" too; one at a time, 762 changes, 13,999 inputs with n ≤ 3. Unsound 68 (40 seen by the panel, 6 by the reader only, 22 by neither); lax 35 (28 unseen); refusing a good input 83 (1 unseen); endless 7; no difference 67; branch never taken 486; not buildable 16 (the exit has no content to pass on).
- `guards_second.py`: every loss first found lax or without a difference tried again on 20,405 further inputs with legal 2×2 forms. Seven turned out unsound, three of them unseen; they are counted above. The rest is "no false class found", not a proof.
- The 67 without a difference are redundant (INFERENCE): exits followed by a test that refuses "none"; "too short" (a later read gives none); the natural-number test of n; the nonzero test in mode 2; one of the two mirrored halves of the symmetry test; shortcuts for a factor 0, which change only prices.
- The 486 never taken are copies for "i > n", which the count from 0 can't reach, and exits for kinds excluded before (INFERENCE from the graph, and no input of mine reaches them).
- Planted faults (`plant.log`): every sweep failed on a program without a guard (54 to 5,351 faults in the small boxes; 9 and 38 in the drawn one). The drawn sweep doesn't notice a lost weight test in mode 1; the exhaustive one does.
- OUTPUT_BINDINGS.json: 108 files, all hashes right.

## What belongs into the tests

EXTRA-INPUTS.jsonl: 27 small inputs in PANEL.json's form, with the right answer. The first 23 see all 51 losses that neither the panel nor the reader sees; the last four are the two reader cases (zero weight, zero value) and the two false claims from the second look (k = 0, term2).

## Patch

patches/0376-inequalities-and-page.patch: findings 1, 4 and part of 5. `git apply --check` passes on a copy. Hashes in OUTPUT_BINDINGS.json must be renewed after it.

## NOT RUN

- The ten reused definitions weren't compared with the bound 0361 library: that file wasn't in my material. They were tested here as part of the program.
- The author's scripts, archive and reader replay (read, not run); the cited web pages; the literature claims.
- Completeness by enumeration above n = 3 (only drawn). Admission limits for dimensions above 22.
- One script, large_and_price.py, took 173 seconds beside other work, more than the wanted minute; its last arguments shorten it.
- After the guard logs were made, `mutate` got a step that drops unreachable sites, which the reference requires. The 19 confirmations use it; the logs weren't made again.

Commands: `E3_TOOLS=<folder of e3.py> LOOM_EVAL=<evaluator> python3 checks/<script> <author's folder> …`; each script's first lines give the rest.
