# 0280, common divisor with evidence: review

**Verdict: PASS WITH NITS.** The theorem, the invariants, the signs, the bounds and every number I recomputed are right. The checker accepts
no false certificate in the stated domain. Nothing in the result must change. Six small things should be added to the text or the checker.

"SOURCE" below means I read it or ran it. Lines are lines of the author's REPORT.md. I read the author's scripts and did not run them.

## Still open: the nits
1. **The start for the future form has two faults, not one** (line 25, "one clearly marked future form"; the profile is a placeholder).
   SOURCE: the evaluator stops first at the profile name: `unknown site form at .../s17/0` comes also when divmod and mul are already gone.
   With the profile set to `a3b-pair` it stops at `unknown E3 primitive at .../s13/1`. Both must change. `START-FUTURE-E3.json` here runs.
   The report states openly that this form is not E3 and was not run, so this is no false claim.
2. **The checker does not test lengths** (line 9, "a certificate of exactly the admitted shape"). A certificate with a sixth field is accepted
   with answer 1, and so is a request with a fourth field; W, C are unchanged (1969, 150). SOURCE: evaluator. The five fields read are still true,
   so no false statement about a, b gets through. But the shape is a premise and not something the program checks. Say so, or add
   `Length(request) = 3` and `Length(certificate) = 5`. PROPOSED, NOT RUN.
3. **A refusal has no price bound in a and b** (line 48 counts loops only for a produced certificate). For (a,b) = (1,1) and d = q_a = 2^k the
   checker makes 2^k additions before it says 0: W = 2,204 at k = 4 and 223,474 at k = 10 (the last on the evaluator). A bad certificate of
   2k digits costs 2^k steps. Repair: first test q_a <= a and q_b <= b. Each true certificate passes that. Then all four loops together make at
   most 2(a+b) additions. PROPOSED, NOT RUN.
4. **For a wrong kind the answer is `none`, not 0** (line 30, "Each rejection ... never produces a positive validity claim"). This is correct, but
   a caller must test "answer = 1". A caller that tests "answer is not 0" would accept nonsense. One sentence is missing.
5. **(0,0) also has many accepted certificates** (line 15 says this only of nonzero inputs). x = 5, y = -7 is accepted, and correctly.
   With d = 0 and q_a = 5 all three equations hold, and the checker refuses by its extra rule. So "accepts exactly when the three equations hold"
   is false at (0,0). The exact rule is: equations, no negative zero, and zero quotients when d = 0. The REPORT has all three parts in different places.

6. **Wrong rule names** (line 32, "INFERENCE using 0265 rules"). It says R7-R10 cover "exact Get" and R13 "terminal observations". In 0265
   R13 *is* Get, R12 is Length and R10 is the case analysis; no rule of that report is about observations. Found in a second look. Repair: R13 for Get.

## Proof check (by hand, then on every state for pairs 0..200, `proof.py`)
- Certificate theorem (line 15): holds. d divides a and b; each common divisor divides ax+by = d. d = 0 forces a = b = 0.
  (a,0): d = a, y free. (0,b): the mirror. (0,0): x, y free.
- Invariants u = aP-bQ, v = bS-aR, PS-QR = 1 (line 18): hold after each update, also for the update with a quotient.
- Inversion (line 19): a = Su+Qv, b = Ru+Pv. At u = 0: (d, Q, P, -R, S). At v = 0: (d, S, R, P, -Q). Signs are right.
- Bounds (line 21): right, and slightly more is true: S+Q <= a/d and R+P <= b/d while u, v > 0. The terminal step keeps the row it returns.
  At a zero input the bound fails (120 of the 121 such pairs in 0..60); line 21 excludes this case correctly.
- Step counts (line 48): at most M = max(a,b) subtractions; M is reached at (M,1). Fibonacci k = 3..25: exactly k-1 subtractions and k-2 divisions.
- Checker loops: exactly min(d,q_a)+min(d,q_b)+min(a,|x|)+min(b,|y|), on all 3,721 pairs.
- O((T+1)L), O(L^3), O(L^2): the proofs hold. The proposed DIVMOD price is 8a(b+1), not the smaller schoolbook count, so L^3 is really reached:
  on Fibonacci pairs of 69, 138, 277, 555 digits W/L^3 = 4.33, 4.10, 3.96, 3.89; C/L^2 = 3.68 to 3.61; proposed checker W/L^2 = 4.75 to 4.08.
  My EXPECTED.md, point 8, guessed that a sum would telescope to L^2. For these prices that guess was wrong.
- T can be as large as the number a, so the subtraction form is exponential in the number of digits. "O((T+1)L)" is honest, since T is named.
- Expression tree against text (lines 27-30, 46): all call, read and price counts in the recurrence are right.

## Attack on the checker (`attack.py`, own interpreter of the resolved tree)
| Set | Certificates | Accepted | Wrong answers |
|---|---:|---:|---:|
| a,b 0..4; d,q_a,q_b 0..5; x,y -3..3 and negative zero, all | 345,600 | 161 | 0 |
| a,b 0..12; nine sets (d,q_a,q_b) near the truth; x,y -8..8 | 390,439 | 1,333 | 0 |
| wrong kinds: tuples, `none`, order, option, nested or empty payloads, also in a or b | 793,016 | 19 | 0 |

- Why wrong kinds never pass: INFERENCE from E3-b and ANALYSIS.md. A wrong kind in Add or Compare gives `none`; an analysis of `none` as order
  gives `none`; each of the five fields enters a Compare on every path to the answer 1. So the answer is 0 or `none`, never 1.
- `zsign.1(0)` is refused with 0. `option.1(1)` or a plain number as x gives `none`. Fewer than five fields give `none`.
- 28 named cases, 200 random certificates and the case 2^10 ran on the reference evaluator. Result, W, C and paid count equal my interpreter every time.

## Recomputed tables (`meter.py`, own meter typed from E3-b, MUL.md, DIVMOD.md)
| Panel | Producer W, C | Checker W, C | Checker cheaper in W | On both axes |
|---|---|---|---:|---:|
| E3, 3,721 pairs | 9,032,027, 718,528 | 11,951,740, 1,105,020 | 1,075 | 1,022 |
| Proposed prices, 3,721 pairs | 6,298,048, 328,758 | 2,642,392, 159,977 | 3,597 | 3,512 |
| Proposed prices, 50 pairs | 81,689,381, 825,541 | 2,596,056, 43,735 | 50 | not in the REPORT |

- All equal the REPORT, lines 56-60. No ties. 1,951 equal and 1,770 different certificates. No row of SMALL-01..05.csv differs from mine.
- MUL and DIVMOD formulas (lines 41, 42) are the formulas of the two pages, including both arms of DIVMOD.
- The 50 pairs follow from the rule in FREEZE.md and seed 2802026. All 50 rows agree. The 148 refusals are all refused at the stated price.
  146 break an equation; 2 hold the equations and break an extra rule (negative zero; q_a = 1 at d = 0).
- Paid events: 3,284,640 + 5,890 (48 producers run again for the refusals) + 2,580 (samples) = 3,293,110, as in line 52.
- Audit numbers (line 62): 3,717 sites, 338 calls, 1,117 written argument positions: equal. The four program files equal the trees in the start documents.
- 36 of 36 output hashes agree. 18 of 19 repository inputs agree with today's files; PROGRAM-INPUT.md has changed since, and agrees at the pinned commit.
  The two dot-delivery inputs are not in this checkout: hashes NOT CHECKED.

## Reference evaluator
- The 12 E3 starts return at exactly the grants in the REPORT and in SAMPLES.json (shared run). For example (48,18): 1147/81 and 1969/150.
- 130 more pairs, producer and checker: results, W, C equal the author's CSV and my meter.

## The future form, made to run (`future.py`, `START-FUTURE-E3.json`, 17,516 bytes)
- Change: profile `a3b-pair`; 12 divmod sites and 24 mul sites become calls (nested tests copy the loop body four times, hence 12 and not 3).
  Four definitions are added: `divide`, `divideloop` (repeated subtraction with a count), and `times`, `timesloop` as in the checker. New grant.
- Result on the evaluator: (6, 8, 3, -1, 3), **W 2188, C 148**, 350 paid events. One unit less on either axis gives a stop.
- Against 1793/79: difference +395 and +69. The run reaches 3 divisions and 6 products. Reads outside them are the same. Per operation:

| Operation | proposed W/C | helper W/C | Operation | proposed W/C | helper W/C |
|---|---|---|---|---|---|
| 48 div 18 | 375/9 | 292/21 | 1 x 1 | 42/1 | 137/8 |
| 18 div 12 | 281/7 | 158/11 | 1 x 2 | 48/2 | 140/9 |
| 12 div 6 | 203/6 | 248/16 | 2 x 1, twice | 48/2 | 140/9 |
| 2 x 0 | 48/1 | 57/4 | 2 x 3 | 56/3 | 232/15 |

- So helper divisions are cheaper in work here (quotients 1 and 2), and helper products are dearer. The nine differences sum exactly to (395, 69).
- On all 3,721 pairs it returns the certificates of the proposed form. Totals: W 11,455,262, C 866,832. It is cheaper than plain subtraction on
  703 pairs only. So division in E3 without a Divmod event does not pay on this panel; the proposed prices make the difference.

## Planted faults, each seen to fail
Compare price +1: 1165 instead of 1147. Checker without the negative-zero test: 21 wrong answers in a small sweep. b|y| read as a|x|: 32. q_b read as
q_a: 90. Unchanged checker: 0. Wrong sign in the inversion: 738 of 900 certificates false. Equality missed in `divideloop`: no result, stop at the
bound. Grant one too small: stop on that axis.

## NOT RUN
The proposed Divmod and Mul as evaluator events (they do not exist there; my meter only). The compiler. The repairs in nits 2 and 3. The author's scripts.
No literature search: from memory, a common divisor with Bezout numbers is the textbook example of a certifying algorithm (survey "Certifying
algorithms", 2011).

## Worth
Yes as a published example: it is short and complete, and it shows honestly that checking can cost more than computing. Best with nits 2 to 5 included.
Yes as a test: the six producer and six checker starts, plus the refusals negative zero, sixth field, wrong kind, and (0,0) with q_a = 5.
No larger E3 run: subtraction is exponential in the digits. When Divmod and Mul exist as events, run the 50 pairs again.
