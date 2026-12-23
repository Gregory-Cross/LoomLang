# dot/0435 with dot/0436: certificates with the seven operations

**Verdict: PASS WITH NITS.** I found no wrong certificate that a program accepts at the sizes it was made for. One guard is missing in the generator, and one sentence promises too much. Both are in `domain.patch`.

Statements are SOURCE (read or run by me) unless marked. "Evaluator" is main with the four patches of the seven operations, built here with OCaml 4.14.1; all 18 staged files equal their pins.

## The claim
- **The contributor's:** "All five families have exact proposed E4 checking programs"; the 24 runs return the expected answer (0435 REPORT.md), and 18 of 24 were really run and match (0436 REPORT.md).
- **Mine:** five small programs check five known kinds of certificate, each for fixed shapes. A yes proves the stated fact for the input shown.
- **Too large?** Only in MATHEMATICIAN.md line 2: "A given 200-digit number has a recursively checkable prime proof". It is not a given number but one built so that it has such a proof.
- **Known mathematics:** Pocklington's criterion with one prime factor, chained as in Pratt's certificates; Kronecker substitution for products packed in one large number; Euclid's lemma for the factorization. **Nothing new**, and the contributor says so.

## Why a yes is a proof
| Kind | The hypothesis that does the work |
|---|---|
| prime | n = kq+1 with q prime and n < q². For a prime p dividing n, the order of a mod p divides kq but not k (that is the gcd test), so q divides it and p > q > sqrt(n) |
| matrix | every sum is below the base: N·255² < 2^22, so N ≤ 64. Then two equal packed numbers have equal digits, because the claimed entries are checked to be below the base too |
| polynomial | the same with 32 (or 64) products in a coefficient |
| factorization | product plus two prime chains |
| colouring | three masks, pairwise disjoint, whose union is every point |

INFERENCE: none of these hypotheses is missing in the programs, except N ≤ 64, which only the text states.

## Wrong certificates (`attack.txt`, `wall.txt`)
- **Primes:** all steps with q ≤ 13, n < q²+3q, k one of four values and every witness: 145,491 asked, 617 accepted, none for a composite. 60 long chains with one number changed: none accepted for a composite.
- **Graphs:** 30,000 random ones on 12 points agree with a direct judge. **Matrices and polynomials:** 5,000 cases with changed entries, exchanged entries, false hints and carries that keep the packed number: no difference.
- **Damaged inputs:** 612 with a tuple for a number, a number for a tuple, missing or extra members. Only extra members at the end of a row or of the whole input are accepted; nothing reads them, and the statement stays true.
- **One wrong certificate is accepted, outside their sizes:** the generator takes N = 65. There a false product (first entry 32,321, true value 4,226,625) gets the answer 1, in my reader and in the evaluator. Their text names the limit; the code does not. `domain.patch` refuses to build it.
- **Planted faults** (one inner check that always says yes) are seen: 36 composites, 8,414 false graphs and 557 false products get through (`planted.txt`).

## Right ones that are refused
- **Most primes.** 5, 11, 13, 17, 19, 23, 31 have no certificate of this form. Below 10^6 only 2,589 of 78,498 primes (3.3 %) have one (`reach.txt`). So 35 = 5·7 can't be certified as a factorization either.
- PROPOSED: rows with several prime factors of n−1 would reach every prime (Pratt), at the cost of a longer row.
- True products with an entry of 256 or more, other shapes than the one written into the program, negative numbers.

## Runs
- **16 starts drawn with seed 59** from 0435 and 0444 (`draw.txt`): answer, W, C and number of events equal in all 16. 12 have a stated record digest: all 12 equal, byte for byte. A planted wrong C is reported (`drawbad.txt`).
- **All 33 stated 0435 answers** that returned equal my own reader of the programs (`mini.py`), and so do 46 of the inputs above on the evaluator.
- **What 0436 left NOT RUN:** `rest.txt` has it. The matrix runs of size 32 and 64 and the right 200-digit prime finish, with exactly the prices of the model. The prime took 809 seconds on a busy machine; its record has 226 MB. The largest record is that of matrix 64, 1.5 GB.

## Prices
- The contributor gives measured numbers and claims no formula. The work depends on the numbers, not only on their count.
- INFERENCE: the number of paid events of an accepted matrix check is 97N²+160N+73. I took it from sizes 2, 8 and 32; it holds at 64 and at 1, 3, 5 and 13 on the evaluator (`count.txt`).
- The price of `and` and `or` is the undecided one. It enters primes and colourings, not matrices and polynomials.

**NOT RUN:** the wrong 200-digit prime; compiled programs; the starts on the older evaluator (profile a3b); the other observer.
