# B. Polynomials with evidence: mend

**Verdict: mend, and it is mended here.** The program delivered isn't a new one: it is the shelf's program 12 with three of its 53 definitions written with the product and the division of edition 4. That saves 3 to 20 % of the work, which alone isn't worth a program. The delivery is worth having for two other things: it shows that program 12 has a third answer that its page never mentioned (*these two are the factors*), and its census showed that the program refuses much good evidence. So:

- **Take** the third answer: page, `run.py` and a proof, for both editions.
- **Mended**: a program for edition 4 under number 12 that takes **any prime and any degree**, not only 2, 3, 5, 7 and degree 6.
- **Leave** the rest: a page of its own, his Lean file (facts about lists of degrees, no program), his rival.

**The owner's question:** *Shall program 12 of the shelf also show that a polynomial has factors, and get a second program for edition 4 that takes any prime and any degree?*

## What may be said in public

"If a run of program 12 returns `answer.1` or `answer.2`, the polynomial has no factors over the fractions; if it returns `answer.0`, it is the product of the two that were handed in. Proved in Lean for every input, for the program and the written rules, on both editions. Every polynomial with factors has evidence that the program takes. Not every one without: 0 is *not shown*, never *has factors*." Not that the evaluator or `run.py` is proved, nor that evidence can always be found.

## 1. The mathematics

Each kind of evidence is enough for exactly the test that the program makes: [PROOF.md](PROOF.md), mine, with his compared at the end. His proofs are right. His page does say that 0 is "nothing shown, not a factorization". New in mine: x⁴ − 10x² + 1 has no evidence at *any* shift. His report doesn't say that `irreducibleRun` has been proved on every input for the program that he changed.

## 2. The programs (SOURCE, all run here on Linux)

| | His program | The mended one |
|---|---|---|
| 30 questions, 25 wrong pieces of evidence, 12 wrong shapes, answers written before ([ask.py](checks/ask.py)) | 67 of 67 | 67 of 67. Two answers differ as they should: degree 7, and the prime 11 |
| against the program of edition 3, drawn and damaged ([same.py](checks/same.py)) | 381 inputs, 0 different | 341 inputs, 0 different; 14 of them right evidence at the prime 11 that the old one refuses |
| 32 wrong claims, each for one test that a careless checker forgets ([wrong_yes.py](checks/wrong_yes.py)) | not run | 32 refused |
| 6 changed definitions ([plant.py](checks/plant.py)) | not run | 6 noticed |

`run.py` stops at a record of 64 MiB; three of the 67 are longer, and were run without that limit.

## 3. In Lean

No `sorry`, only Lean's three axioms. New: `productRun`, `product_iff`, `product_exists` (edition 3, 182 lines), and for the mended program all of that, `irreducibleRun`, `yes_iff_good`, `accepts` and `isPrime_iff`. **The proofs for edition 4 are borrowed, not copied**: 3,000 lines of ../E3-shelf are read again by `borrow`, and 260 lines are new, half of them the text of the six new definitions and the list of what to read otherwise.

## 4. Would somebody use it?

- **The example for the page:** can an angle of 60° be divided into three with ruler and compass? Only if x³ − 3x − 1 splits. One prime and one factor show that it doesn't.
- **How much evidence is there?** Polynomials without factors, drawn with coefficients from −100 to 100, that have evidence of kind 1 or 2 ([reach.py](checks/reach.py), 400 of each degree):

| Degree | His program, and the old one | Parts modulo primes to 13, Eisenstein to 59 | Primes to 59, shifts −5 to 5 |
|---|---|---|---|
| 2, 3 | 89 %, 83 % | 98 %, 93 % | 100 %, 100 % |
| 4, 5, 6 | 75 %, 74 %, 70 % | 90 %, 90 %, 86 % | 100 %, 100 %, 100 % |

- **Price against a fair rival** for degree 2 and 3, which tries only divisors of the constant ([rival.py](checks/rival.py), [rival.txt](logs/rival.txt)). It is **cheaper for small constants**: 5962 work against 16623 for x³ − 3x − 1. For x³ + x + 1000003 it pays 725246, the evidence 16705. His rival, which tries every number up to the largest coefficient, made the evidence look better than it is. For degree 4 and more nobody has written a rival: open.
- **In a minute:** the evaluator, about 1.5 GB of record: a part of degree 6 modulo 3 (17 s), a product of 20 by 20 (17 s; 40 by 40 isn't done after 60 s), Eisenstein at degree 200 (12 s). Compiled, about four times as fast: a part of degree 6 modulo 7 took 33 s against 127 s, 3.6 GB, all bytes the same. Through `run.py`, with its 64 MiB, a visitor gets much less: parts of degree 3, or 4 modulo 2.

## 5. The patches

Against tree `97fc6860`, in this order: [18-proofs-12.patch](../series/18-proofs-12.patch) (proofs only, no question for the owner) and [k-factors-or-none.patch](../owner/k-factors-or-none.patch) (page, two inputs, program, `run.py`, catalogue). Together they gave tree `2895e557`. (After that only six sentences of the page changed, for a visitor: [VISITORS.md](../VISITORS.md). The checks on all five patches together are in [joined.txt](../joined.txt).) On it: `run.py all` 54 of 54 `MATCH` (48 before); pages 465 as printed, 0 not; the full check of `E4-shelf` passed, 124 files read again by the kernel, and of `E3-shelf`, 70 files; no old fingerprint moved. Planted faults on 12: those in [logs/faults.txt](logs/faults.txt), all noticed. [PAGE.md](PAGE.md) is the page as a visitor sees it.

## Open

1. My lines need another reader: `Prime.lean`, `Values.lean` (its list of exchanged words), `Product.lean`, the audit's part on 12, five lines of `run.py`, the page.
2. Edition 4's program tries every possible divisor of a part, p + p² + … of them. A shorter test for parts that can't be split would open degree 4 to 6 at larger primes to visitors. PROPOSED.
3. Other shifts than 0 and 1. By the table they add little beside kind 2.
4. The page's sentence on ruler and compass is a classical theorem, not checked here.
5. NOT RUN: Windows; a browser; the fault sets of both folders as a whole (only those named above).

Lessons: read the program that a delivery changed before the delivery: it had the third answer, and a proof, already.
New ideas: PROPOSED · `borrow` in the shelf's proofs too, so that a program for a new edition needs a few hundred lines, not a copy (reference/lean/E4-shelf: 08, 10 and 13 are copies) · measure for each checker what share of true claims has evidence that it takes, not only that false ones fail (examples)
