PASS WITH NITS (Smith normal form checker: PASS WITH NITS; integer obstruction checker: PASS WITH NITS)

# Review of 0354 · integer matrices in normal form
Neither checker accepted a wrong certificate or refused a right one. The nits concern the texts only, so the programs need no change.

## Findings, most severe first
1. **A stranger cannot write a certificate from the page.** SOURCE: PAGE.md:20-21 names the parts of the input. It does not give their exact order, does not say how a negative integer is written, and does not say that q ≥ 0 is asked. The encoding is only in PROOFS.md:2. The second checker's input order is not on the page either. PAGE.md.patch adds these.
2. **The page claims less than is true for the obstruction.** SOURCE: PAGE.md:38 says "a sufficient certificate", PROOFS.md:20 "can give a sufficient certificate". INFERENCE: it is also necessary. Every integrally insoluble system has such a certificate, also one insoluble over the rationals (there yA = 0 and g = |yb| + 1). PROOFS.md.patch gives the proof, in one paragraph. Evidence: 6,611 insoluble systems, each got a certificate and each was accepted.
3. **A third answer is not mentioned.** SOURCE: PAGE.md:24 knows 1 and 0. If the whole input is not a tuple (for example the natural 5), both programs return none, `option.0(⟨⟩)`. The cause is `length` of a non-tuple in `main`. It is never taken for a 1. Every wrong part inside a tuple of any length gave 0. The page patch adds a sentence.
4. **The page does not name the files of the programs.** SOURCE: PAGE.md:40 names graph.py, panel.py and native.py. The programs to run are PROGRAM-snf.json and PROGRAM-ob.json. No patch.
5. **FREEZE.md describes a slightly different design.** SOURCE: its first paragraph handles a zero tail separately. The program uses one rule, d_i·q_i = d_(i+1) with q_i ≥ 0, for all i. The two are equivalent. FREEZE.md is a dated record, so no patch.

## My questions from EXPECTED.md, answered by reading and by test
- Integers: zrow.0(a) = a, zrow.1(a) = −a−1. The form is unique, and there is no minus zero.
- Unimodular: both inverses are given and U·Ui = I and V·Vi = I are tested, for shapes first checked square. One side is enough.
- Shapes: every matrix's row count and every row's length are tested, so ragged rows are refused. m and n are explicit, so 0×n and 0×0 differ.
- Diagonal: every entry of D is read, also outside the square part. The sign is tested on all diagonal entries.
- Chain: 0 | x only for x = 0, so diag(0,2) is refused. With min(m,n) = 0 the length of q is 0 (truncated subtraction, right here).
- Obstruction: 0 < r < g forces g ≥ 2, so g = 1, 0 and negative g are refused. The separate test 0 < g is redundant and harmless.
- PROOFS.md: I found no gap in soundness, existence and uniqueness, including rank below min(m,n) and empty shapes. It does not state completeness of the first checker as a theorem. INFERENCE: it follows from the existence proof, because Ui, Vi, B and a q ≥ 0 always exist.

## What I ran (all with my own code; the package's scripts were read, not run)
SOURCE for all counts: attack-snf.txt, attack-ob.txt, prices.txt.
**Smith form**, against determinants and gcds of minors (mathside.py), 0 disagreements:
- all 78,125 1×1 inputs with seven entries in −2..2: 12 accepted
- all 16,807 2×2 D with q, entries −2..4: 17 accepted; 12,800 diagonal 3×3 with q: 70 accepted
- 65,610 inputs 1×2 and 2×1, over every pair (transform, inverse) of 2×2 matrices with entries −1..1: 124 accepted
- 1,550 true certificates from my own pivoting, shapes 0..4 × 0..4, entries to 1000: all accepted
- 25,000 random mutations: 896 accepted, all still true. 12,000 parts replaced by another kind of value: 434 accepted, all still true
- 178 wrong outer forms: 164 gave 0, 14 gave none
**Obstruction**, against solubility decided by gcds of minors of A and of (A|b), 0 disagreements:
- 11,500 systems (4,889 soluble, 6,611 insoluble): a certificate exists exactly for the insoluble ones, all accepted
- all 131,250 1×1 inputs, −2..2 with g −2..4 and r −1..4: 48 accepted; 19,968 with m = 0 or n = 0: 46 accepted, none with m = 0
- 25,000 mutations (2,091 accepted, all still true); 12,000 replaced parts (431 accepted, all still true); the same 178 outer forms
**Planted faults.** I planted 9 in the first program: product, inverse, diagonal, divisions, vecok, matok, z_isint each always 1; sign not tested; V·Vi not tested. All 9 were noticed. I planted 7 in the second, and 6 were noticed. The seventh drops 0 < g and changes no answer, as said above.
**Prices.** e3price.py is my own interpreter, written from the edition's price table.
- It gives the same answer, work, construction and event count as all 259 recorded rows (MODEL-R1.jsonl).
- On the reference evaluator all 259 certificates of the package ended with their exact grants. This includes the 4×4 and 5×5 cases and the 201 wrong cases that the package lists as not completed or not run. I read the record as a stream, without a file limit.
- 57 inputs of my own: same answer, work, construction and events on the evaluator. On the 52 with less than 60,000 work, one unit less work was cut on work and one unit less construction on construction.
- The page's two example certificates and its wrong diagonal gave 1, 1 and 0 on the evaluator at (50040,3743), (8129,619) and (43817,3226).
- The frontier rows are right in my interpreter: width 212603 costs 9,999,997 and 212604 costs 10,000,044. Work grows at each width from 2 to 1499.
- The bound of PRICE.md holds and is very loose. On 340 certificates with entries up to 10^30 the largest width stayed at least 9 bits below H. Events were at most 0.053 of 200(N+1)³(H+3), without the further huge factor.
**The same program.** The program inside the three reader starts equals PROGRAM-snf.json or PROGRAM-ob.json. I printed both programs as formulas and read them against graph.py. All 42 delivered files match OUTPUT_BINDINGS.json.

## NOT RUN
- The frontier start (width 212603) on the evaluator: I tried it once, and it did not end in 100 seconds. The number rests on two interpreters in Python.
- Generation of PROGRAM-*.json from graph.py, the package's scripts, and its input bindings (269 files). The Lean evaluator was not used.
- The linked-exact observer and interruptions. Shapes above 5×5.
- The patches change text only. They apply cleanly to the package files. With PAGE.md.patch the page has more than the 41 lines that REPORT.md states.

## Labels
PROPOSED: the two patches. Everything under "What I ran" is SOURCE from the result files, except: the three example runs and the frontier attempt were single commands without a results file.
To repeat: `python3 attack.py PACKAGE snf`, `python3 attack.py PACKAGE ob`, `python3 prices.py PACKAGE EVALUATOR`. The last line of prices.txt came from a separate run with the extra argument `widths`, after the first run was stopped for lack of memory at that part.
