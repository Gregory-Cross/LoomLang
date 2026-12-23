# REVIEW, reader 2: result 0319, whole Pratt certificates in edition 3 and draft edition 4

Written 2026-12-23T07:24:17Z. Paths and lines are those of dot-deliveries/2026-12-22-DOT-0319-PRIME-NUMBERS-WITH-CERTIFICATES/.

## Verdict

| Part | Verdict |
|---|---|
| PROGRAM-E3.json, PROGRAM-E4.json | **PASS.** A composite number can't get the answer prime. Every prime has an accepted certificate. |
| PROOF.md | **PASS.** Every step holds. One useful sentence is missing (N2). |
| Runs, prices, NOT RUN | **PASS.** All reproduced; the omissions are stated honestly. |
| The author's test panel | **PASS WITH NITS.** It would not notice the loss of three necessary guards (N1). The delivered programs have all three. |
| FIRST-PRIME.md | **PASS WITH NITS.** Mathematically honest, but two sentences are wrong as written, and a newcomer can't follow the last instructions (N3 to N5). |

**Can we use it?** Yes. (a) As a public example of a certificate whose check is a real theorem: after N3 to N5. (b) As a test of recursion, compare, tuples and `mul`/`divmod` in edition 4 with known prices: now. (c) As a certificate checker inside other examples, for primes of up to about 10 digits in E3 and some of 19 digits in E4 under a grant of 10^7: now. Not as a primality test: somebody must first factor n-1, outside Loom.

## What must be corrected first

**N1 · CERTIFICATES-01.jsonl and REPORT.md line 15 ("the finite panel tests implementation").** SOURCE. All 241 wrong proofs are about primes. Only `prime0` and `prime15` claim that a non-prime is prime. I dropped each guard in turn and gave the author's 307 inputs to the damaged programs. Three damaged programs pass all 307 and yet call 4 a prime:

| Dropped guard | Site | Edition | Certificate that 4 is prime |
|---|---|---|---|
| leaf only for n = 2 | prime.s20 | E3, E4 | `[4,["claim",0,["pcert",0,[]]]]` |
| g^(n-1) = 1 mod n | prime.s127 | E3, E4 | `[4,["claim",0,["pcert",1,[2,[[3,1,1,["pcert",1,[2,[[2,1,1,["pcert",0,[]]]]]]]]]]]]` |
| g < n | prime.s82 | E4 only | `[4,["claim",0,["pcert",1,[5,[[3,1,1,["pcert",1,[2,[[2,1,1,["pcert",0,[]]]]]]]]]]]]` |

The real evaluators confirm all of these answers (eight.txt). PROPOSED: add the eight false claims at the top of eight.txt to the panel, expected `refused`. Together with the author's inputs they see every guard whose loss makes a false statement possible. This is a gap in the tests, not a fault of the programs.

**N2 · PROOF.md line 21, after "Modulus checked ≥2 before invoking".** PROPOSED text: "The guard g<n is necessary here. For t=1 pow returns g itself, unreduced: with n=4, q=3, t=1 and g=5 the test g^t≠1 would pass although 5≡1 mod 4, and 4 would be accepted. In E3 the same guard protects only the precondition of addmod."

**N3 · FIRST-PRIME.md line 3.** "A prime has no positive divisors except 1 and itself" also describes 1. PROPOSED: "A prime is a whole number greater than 1 whose only positive divisors are 1 and itself."

**N4 · FIRST-PRIME.md lines 15 to 21.** "A proper divisor of n would have no inverse" is false for the divisor 1. The words "must repeat only after n−1 steps" hide the reason, and the page never states the general rule. Lines 15-16 also say that a missed prime fails "the product test" but not why the child certificates matter. PROPOSED text:

> The rule for n > 2: write n−1 as a product of primes, and find g with g^(n−1) of remainder 1, but g^((n−1)/q) not of remainder 1 for every prime q that divides n−1. Each q needs its own certificate, down to 2; otherwise a composite "factor" could hide a prime that was never tested. The product of all factors, with multiplicity, must be n−1, so that none is missing.
>
> Why this works: let d be the least positive exponent for which g^d has remainder 1. Then d divides n−1. If d were smaller than n−1, d would divide (n−1)/q for some prime q, and that test would have failed. So d = n−1, and the powers of g give n−1 different remainders, all with an inverse modulo n. These are all the remainders 1, …, n−1. A divisor of n strictly between 1 and n has no inverse modulo n. So there is none, and n is prime.
>
> The certificate has to be found first, and for that somebody must factor n−1. Loom doesn't do this. It only checks.

**N5 · FIRST-PRIME.md lines 37-46.** "logical cells", "start", "linked-exact observations", "ledger checks" and "capture" are not explained. Line 44 says "Use checker.py to generate a complete start", but checker.py has no command line: it only defines functions. PROPOSED: replace lines 43-46 by "`captures/E3-p2.json` is a complete input for the evaluator of edition 3 and `captures/E3-p2-ordinary.jsonl` is its whole record; RUN.md tells how to repeat all runs." Put one sentence before line 36: "Loom gives every step a price in two units, work and construction (the size of the values it makes); a run stops when its allowance of either is spent." Drop "(630 logical cells)" and "linked-exact".

**N6 · RUN.md line 3 and REPORT.md line 11 ("no source change", "Linux build shell/linker only").** The sources use `List.find_index` and `List.filter_mapi`, which OCaml 4.14.1 doesn't have. The build of 0302 supplies them in its own `compat.ml`. PROPOSED: add "with 0302's stand-in `compat.ml` for two missing functions of the standard library". I built with a stand-in of my own and got the same bytes in all 297 records that he completed or retried.

**N7 · optional, PROPOSED.** A refused proof returns `truth.0`, or `none` for some wrong kinds, beside `prime.0`, `composite.0`, `unknown.0`. A reader of a record sees `truth.0`, not a word for "refused". For the public version a fourth constant `refused.0` would be clearer.

## Evidence

**A. Mathematics (INFERENCE; written before I opened PROOF.md, see EXPECTED.md).** S: if `check` returns prime.0 on (n, claim.0(c)), n is prime; if it returns composite.0, n is composite. Proof by structural induction on c. The step passes only if the rows give n-1 = product of q_i^e_i, with each q_i prime by induction, q_i t_i = n-1, g^(t_i) != 1 and g^(n-1) = 1 mod n. So the order of g is n-1, and all of 1..n-1 are units. Wrong kinds give `none`; an analysis of `none` selects no branch, so no guard can be passed by accident. Helpers: mulstep(x,y,p) = (y mod p, floor(y/p)·x) for 1 <= p <= y, and the same modulo n for mmstep and powstep.

The named cases: n = 0, 1 refused by prime.s0 and s9; n = 2 only by the leaf; a factor listed twice and exponent 0 refused by the order and e > 0; a child for another number refused, since the child is checked for q itself; g = 0, 1, >= n refused by bounds; g = n-1 has order 2 and serves only n = 3; prime powers, squares and Carmichael numbers have no unit of order n-1.

PROOF.md, step by step: strong induction (q < n is checked before the child: right); complete factor list; t = m/q; order argument; count of units; completeness by roots of x^(m/q)-1 and the product of elements of orders q^k (right, including 1 < g < p); mulstep, addmod (one subtraction suffices, since a+b < 2n), mmstep, powstep, the shortcuts 0, 1, 2; termination (the child is smaller, i rises, k falls, p doubles from 1); prices. All hold. The statements about cost are upper bounds and say so.

**B. Attack by program.** interp.py holds two evaluators of the graphs written by me. They, my definition of acceptance (spec.py) and the author's frozen answers, W, C and counts agree on 307 x 2 inputs (test_interp.txt).

| Search | Result |
|---|---|
| Box search, n = 0..80, E3 and E4: g in 0..n+3 and 2n-1..2n+1; q, t in 0..n+1; e in 0..bits(n)+1, n-1, n; children from an accepted certificate of every number, the leaf, two malformed; any number of rows (all states (prev, acc) are walked; paths over 12 rows would be cut, but q rises and acc at least doubles, so 7 suffice) | no n outside the primes accepted; all 22 primes have an accepted certificate; 17,463,455 row runs in E3 (search.txt) |
| Targeted: 334 composites (all <= 400, Carmichael 561, 1105, 1729, 2465, 2821, pseudoprimes, squares, powers), near-right certificates | 1,126,755 per edition, 44,716 of them with g^(n-1) = 1; none accepted |
| One-place changes at every depth, primes <= 40, factor claims for n <= 20 | 11,667 per edition; no difference from my definition (mutate.txt) |
| Helpers mul, addmod, mmul, pow, prod against Python integers | 243,082 per edition, no error (helpers.txt) |

*Planted faults (n <= 16; every line in plant-*.txt).* Dropping one guard makes a composite pass for: the leaf's n = 2, q·t = n-1, child prime, power != 1, whole product, final power, the call of `rows`, the call of `prime`, and in E4 g < n; dropping d·e = n makes a prime composite. Dropping a shape guard (row length 4, two fields, empty payload, strict order of q) only admits other certificates of true statements. My search saw no change for 24 guards in E3 and 23 in E4. Each is truly redundant, by these reasons:

- kind guards on q, e, t, n, g, len, d, e: the next comparison refuses a wrong kind;
- n > 1 and n > 2: each branch tests n again, or 1 < g < n fails;
- g > 1: 0 fails the final power and 1 fails the first row;
- q < n, t >= 1, t <= n-1: follow from q·t = n-1;
- e >= 1: q would be missing in the product; e <= n-1 and the test after `prod`: the cut in `prod` gives 0, which is never n-1;
- len > 0: the empty product is 1, not n-1;
- d, e > 1 and < n: two of them follow from the other two and d·e = n (not all four may go);
- g < n in E3 only: from g >= n every value of addmod stays >= n, so the final power is never 1.

A gap of the box: the wrong operator at mulstep.s32 is not seen for n <= 16, since it first acts at 6 x 6. helpers.py sees it. Also my first version of the search lost the primes 7, 11, 13; the test of completeness showed this. The fault was in my harness, not in the programs. 103 of the 210 flipped literals in E3 (plant-flip3.txt) gave no change; I did not analyse these one by one.

**C. Real evaluators (SOURCE; real.txt, big.txt).** E3: reference evaluator built here. E4: the public draft e4.mjs (hash as in RUN.md) and, as a second judge that the author didn't use, the patched reference of the edition branch.

- All 307 inputs ran to the end on all three: 921 runs, no difference in answer, W, C or number of paid events. The running pair equals the sum of the debits in every line.
- Input bytes are the author's in all runs. Output bytes equal his SHA-256 in all 297 (E3) and 290 (E4) ordinary runs that he completed. The patched reference has other bytes, as its author says (it keeps the old value names).
- Every row that he marks NOT RUN is now run: 10 in E3 and 17 in E4, up to n = 262139 (E3 W 1,018,873, C 89,297; E4 W 336,289, C 11,916). All equal his predictions. The whole E3 record for it has 325 MB, so his limit of 64 MB was the cause, as he says.
- "Largest within 10^7 work NOT ESTABLISHED" is honest, but the examples can be much larger. Run here: 2147483647 in E3 (W 9,011,333, C 927,007) and 1945555039024054273 = 27·2^56+1 in E4 (W 5,257,178, C 50,966, record 25 MB). The latter is a much better public example than 7. Neither is claimed to be the largest.
- The price comparison of powers (20 rows; the linear variant written here): all reproduced, including the case where linear is cheaper.

**D. FIRST-PRIME.md.** The numbers are right (3^6, 3^3, 3^2 mod 7; both prices; 4·5 != 15). It is careful about what a failure means. For a mathematician the gaps are N3 to N5: the general rule, why children are needed, and the cost of finding a certificate.

## NOT RUN

- Windows, the compiler, the author's scripts (read only), the Node version of the author (here 22, with a larger heap and without --jitless; with --jitless only p2 and unknown17, same bytes).
- Exhaustive search beyond n = 80, or with other malformed values than those in mutate.py. The proof covers them.
- The certificate of 2147483647 with a missing row in E3; E4 with flipped literals and exchanged operators (E3 only).
- The author's 161 input hashes, and his "separate desk audit": it is not in the delivery, so I can't confirm it.
- The full text of Pratt's paper. The theorem is proved here and in PROOF.md, so nothing depends on it.

Lessons: Wrong proofs of true statements don't test soundness. Drop each guard once and ask whether the panel sees it; also demand completeness of a search, since it shows faults of the harness.
New ideas: a small tool that drops each guard of any Loom checker in turn and lists those that no test sees (plant.py and panel_strength.py do this for one program); primes k·2^m+1 as cheap large examples; a constant `refused.0` for public checkers.
