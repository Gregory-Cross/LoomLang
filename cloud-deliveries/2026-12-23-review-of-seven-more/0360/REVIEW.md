# 0360 · polynomials that do not factor · review
Written 2026-12-23T11:32:29Z

**Verdict: PASS WITH NITS.** The program stands: no false claim was accepted, and the proofs match the graph. One section of the page has to be corrected before it is shown: its example for "one prime isn't enough" is settled by one prime.

## What can be relied on
- SOURCE (own reading of all 53 definitions) answer.0 means an exact product of two monic, nonconstant integer factors. answer.1 means Eisenstein with p in 2, 3, 5, 7 on F or F(x+1). answer.2 means full, verified factorizations modulo listed primes whose degree sums share no degree from 1 to n/2, for n at most 6. Each positive answer is a proof about the offered polynomial. A refusal says nothing.
- The missing case I looked for isn't there. Degree 0, the empty list, leading zeros and nonmonic input stop at f_monic. The sign coding has no minus zero. Unreduced coefficients, the constant 1, padded factors, repeated factors (counted with multiplicity), composite moduli, no rows, no factors, p^2 | 0 for a zero constant, and negative residues are all handled. Degree 1 is accepted with one valid row, rightly.
- Wrong kinds never give a positive answer. They give 0, or option.0 where a comparison on a wrong kind is passed on. No call can be unmatched: both ruled definitions end in a rule of variables only.
- All twelve W/C/E triples of TABLE.md, and the fixed-family figures at widths 2, 1024, 416392 and 416393, agree with my metered model.

## Findings
**1. The page's two-prime example needs only one prime. Correct before use.** PAGE.md "Sometimes one prime isn't enough", F=1+5x²+3x³+x⁴. F is irreducible modulo 7, and 7 is an accepted prime. The certificate mod [7, F] returns answer.2 on the evaluator, [416009,30503], 81437 events. The certificate with 2 and 3 is correct; the sentence around it is not. MATHEMATICS.md ("only these two primes are needed") and REPORT.md ("Genuine multi-prime") carry the same example, though both say they claim nothing about other primes. Since the page's point is that the degree method does more than single primes, the panel shows no case of that.
Fix (PROPOSED, corrections.patch): G=1−7x²+3x³+x⁴. It has the same factors modulo 2 and 3, so the same rows. It is (x+2)(x³+x²+x+3) modulo 5 and (x+2)(x³+x²+5x+4) modulo 7, and has no Eisenstein certificate with either shift. No prime at all works, since its discriminant is 33489=183² (short proof in the patch). Evaluator: answer.2, [54074,4657], 11716 events; the claims "G irreducible mod 5" and "mod 7" return 0.

**2. The author's 287 inputs and 8 reader cases leave 29 of 92 guards untested. Three of the losses let a false theorem through. Gap in the tests, not in the program.** Each guard was replaced by "true". The three were confirmed on the evaluator with the changed program:
| Lost guard | Smallest input that exposes it | False statement accepted |
|---|---|---|
| f_claim: second factor monic, nonconstant | F=x, factors (x) and (1) | x factors |
| f_resvalid: coefficient < p | F=x², p=2, factor [2,0,1] | x² is irreducible |
| f_irred: top coefficient 1 | F=x⁴+x²+1, p=2, factors [1,1,1,0] twice | x⁴+x²+1=(x²+x+1)(x²−x+1) is irreducible |

The 225 wrong certificates are nine patterns with 25 numbers each, all refused with 0. The constant factor is always the first one. 5 and 7 occur in no author input, so losing either prime also goes unnoticed. The other unnoticed losses are: shift in {0,1}, composite modulus in a modular row (tested only for Eisenstein), no rows, degree limit, constant modular factor, tuple lengths, and guards that only keep a run finite. One guard is redundant: "factor list not empty" in f_rowok, since the empty product 1 never equals a residue list of positive degree. added-inputs.json holds 34 inputs; with them every other guard loss is noticed. PROPOSED: add them to the tests.

**3. PRICE.md leaves the width of p and of the shift out of B.** So the step "W≤30(H+2) per charged event" is false for F=x with p=2^999 (refused): H=28, limit 900, one comparison costs 1050. Fixed by one clause in the patch. INFERENCE: the total bound is still not beaten by any input one could write down, because it is about 10^195 to 10^202 times the true work on my sample. "Conservative" is right, but it can't be used to choose a grant; the patch says so.

**4. The page says "the method is incomplete" but shows no example.** One lies close to its own: x⁴−x²+1 has no certificate of any kind here. In the patch. In the box of degree at most 4 and coefficients from −2 to 2, 5 of 446 irreducible polynomials have none: x⁴−x²+1, x⁴+2x³+2x²−2x+1, x⁴+x³+2x²−x+1 and the last two with x replaced by −x. Among irreducible x²+bx+c with |b|,|c|≤20 it is 17 of 1506, for example x²+8x−5.

## Evidence
Own runner graphrun.py executes PROGRAM.json itself. oracle.py decides over Q by Kronecker's method and modulo p by a sieve of products; the author divides. The oracle agreed with a separate product table on all 625 monic quartics with |coefficient|≤2.
| Check | Runs | Result |
|---|---|---|
| Runner against evaluator (value, W, C, events) | 86 | 86 agree: 13 accepted, 67 refused with 0, 6 with option.0; 50 grants one short, all stop |
| Eisenstein, box above, p=0..11, shift 0..3 | 37440 | 125 accepted, all right |
| Factor claims, all pairs of lists of length ≤3, product and product+1; all pairs of length ≤2 against degree ≤2; one per reducible f | 77525 | 1251 accepted, all right |
| Modular: p=2 all monic factor lists of the right degree; p=3 the same to degree 3 and all lists with the right product at degree 4; no rows | 102995 | 352 accepted, all right |
| Modular: all 15 sets of primes with true factors; p=5, 7 every joining of true factors | 16516 | 5087 accepted, all right |
| Random, seed 1, 240 s, degree 2..6, nine kinds of tampering | 243252 on 33131 polynomials | 47637 accepted, all right |
| Large coefficients to 2^200 (seed 361) | 3056 | 719 accepted, all right |
| Wrong kind at every place of 9 certificates; one field more or fewer | 5192 + 276 | 112 accepted, each still a true certificate; all runs end |
| Added inputs on the evaluator | 33 of 34 (the 34th by stream.py) | as expected |
| Guards removed | 92 | author 63, added inputs 28, redundant 1 |
| Equality moved to a neighbour branch | 66 | author 35, added inputs 8, no effect 23 |
| Price bound, 400 random certificates | 400 | widest number at most 0.41 H |

"Right" means equal to the oracle's verdict on the certificate and to Kronecker on the claim. The box alone held 69,741 false irreducibility claims about reducible polynomials (eight classes), all refused. The 23 moves without effect: either both branches have the same text, or a zero is trimmed later (the inputs are monic), or a residue p is absorbed by the next subtraction.
Commands, with A the author's folder and V the folder of loomrun.py: validate.py V A; attack.py A box|mod|rows|large|kinds; attack.py A random 1 240; mutants.py A; planted.py A V; added_on_evaluator.py V A; stream.py V/evaluator A; price.py A.

## Not covered
- Capped: native run of the family at width 416392 gave no result in 540 s. Native agreement up to width 16384; the 10M frontier stays model-only, as the author says.
- p=3 at degree 4 and p=5, 7: not every wrong factor list, only those named above. Composite moduli in modular rows: with that guard lost I found no false claim for 4 and 6 (two factors, box above); NOT RUN beyond.
- NOT RUN: author's scripts, rebuild of PROGRAM.json by graph.py (its bound helper files are not in this folder), linked observer. The author's native logs were only counted: 241 distinct inputs passed, as reported.
- The random part stops by the clock, so another machine draws a different number of cases from the same seed.
- The patch changes three files bound in OUTPUT_BINDINGS.json, so their hashes need renewing. POLYNOMIALS.json P09 and the reader's example F stay true as certificates.
