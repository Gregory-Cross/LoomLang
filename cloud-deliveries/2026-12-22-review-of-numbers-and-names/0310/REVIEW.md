Wed Dec 23 05:38:32 UTC 2026

# REVIEW 0310 — fractions as an exact E3 library (commit 4152aa339e7b883517df1702ce2631219f8de61e)

(Revised 2026-12-23T05:51:37Z; the first version's section d and the heading of section b were wrong and are replaced.)

**Verdict: PASS WITH NITS.** No fault found in the proofs, the program, the answers or the prices. The measured statement "this checker costs more on these 98 claims" is true, but it must not be read as "checking costs more than computing". It depends on the certificate and on which factor the product helper climbs (d).
Usable for: canonical fractions in E3 with an exact price model; the harmonic study (all 50 starts now run: 43 by the author, 7 here); the linear examples. Not usable as a reason to drop certificates.

## Corrections to the author's text
1. REPORT.md l.3, after "a universal lower bound on all possible checkers." add: "The result belongs to this certificate with this product helper. nmul climbs along its second operand. If every product climbs along the smaller factor, the same certificate beats the calculator when the common factor is much wider than the result. A checker given the quotients of Euclid's algorithm costs less work than the calculator on random operands from 32 bits up."
2. REPORT.md l.119, replace "no price win assumed" by: "an independent review measured it: it wins on both axes when g is much wider than the result, and loses on wide random operands."
3. HANDOFF, Lessons, replace "Witness checking can be costlier than recomputing when normalizing is already cheap." by: "Our Bézout witness cost more than recomputing on all 98 small claims; the choice of witness and of the factor a product climbs can reverse this."
4. REPORT.md l.43, replace "top command shape is supplied by the documented dispatch contract" by: "main does not check the command's shape: extra fields are ignored, missing fields count as none, and an input that is no qcmd case returns option.0(⟨⟩)." (SOURCE: dispatch.out)
The author's PARTIAL and NOT RUN statements were true of the author's runs and need no change.

## a) Proofs, step by step (SOURCE: read REPORT §2–4 and the program)
Existence: E1 sign moved to numerator, D=|b|>0 ✓. E2 g=gcd(|a|,D)>0 ✓. E3 n=a/g, d=D/g are integers, d≥1 ✓. E4 gcd(|n|,d)=1, since otherwise a larger common divisor exists ✓. E5 value kept ✓. E6 n=0 forces d=1 ✓.
Uniqueness: U1 n/d=m/e ⇒ ne=md ✓. U2 n=0 ⇒ md=0 ⇒ m=0, and both d and e equal 1 ✓. U3 Bézout p·n+q·d=1 also holds for negative n (flip p) ✓. U4 e=pne+qde=pmd+qde, so d|e ✓. U5 e|d by symmetry; this needs m≠0, which follows from n≠0. The text leaves that unsaid, but it is immediate ✓. U6 d=e ⇒ n=m ✓. U7 zrow: P(u)=u, N(u)=−u−1 is a bijection ℕ→ℤ with no negative zero ✓. U8 equal content gives an equal tuple ✓.
Operations: red (gcd(N/g,D/g)=1, sign kept by magpack/packneg) ✓; recipval (sgn(n)·d,|n|) canonical, N(d−1) safe since d≥1 ✓; q_rem induction and depth ⌊log₂(n/d)⌋+2 ✓; Euclid termination and gcd(0,0)=0 convention ✓; Bézout checker soundness (Bézout ⇒ reduced; cross-equality with positive denominators ⇒ value) ✓.
Exactly one shape per fraction: yes. 0 is only ⟨zrow.0(0),1⟩, integers have d=1, zrow.1(0) is −1. q_status returns 0 exactly on that carrier (program text; 2,400 random calls in c).
Wrong shapes, my classes: W1 not a tuple; W2 length ≠2; W3 numerator not zrow; W4 zrow payload not natural; W5 denominator not natural; W6 d=0; W7 unreduced, including ⟨0,d>1⟩. The author's §3 and FREEZE describe all seven and their answers: W6 gives qout.1 only when numerator and denominator are well kinded, otherwise qout.2; q_read normalises W7. Not described: the command-shape cases of nit 1.

## b) Prices: which by hand, which by meter
- **By hand, blind (9).** Seven in HAND-7.md, whose SHA-256 was written to HAND-7.sha256 before any run: neg −5/3 (1088,80); inv −3/5 (1238,89); read 0/2 (306,25); read with d=0 (286,22); cmp with a one-field second operand (788,56); mul 3·0 (1451,109); checkmul refused at an unreduced first operand (559,36). Two in EXPECTED.md: fromint 0 (74,9); read ⟨zsign.1(0),1⟩ (164,14). All nine agree with the evaluator in W, C, events and value. A planted wrong number gives 6 of 7 (hand7.out). None of the seven has an author's number.
- **By hand, but not blind (1).** gcd(6,4) (712,44): my meter had printed the total before I worked it.
- **By meter (9).** read −12/18, gcd(144,89), add 0+0, div −1/2÷1/3, div 1/2÷0, add ⟨2,4⟩+1/3, checkadd 0,0,0, harmeach 2, harmfinal 2. All agree with the evaluator (calls10.out). Five were already known: add, checkadd and both harmonic calls from the REPORT, read −12/18 from a grant.
- The author's prices: my meter matches all 631 frozen predictions in W, C, events and result (author_vs_meter.out). With a planted meter fault only 182 match. fromint of a wrong shape was left out of the hand set: only 36 and 47 are possible, and both had been seen.

## c) Random differential test on the evaluator (rand_diff.py, seed 310; results in rand_diff.jsonl)
2,400 calls over all 15 commands; 1,139 (47%) carry a wrong shape: W1 195, W2 154, W3 226, W4 125, W5 162, W6 112, W7 130, plus 205 bad checker claims or witnesses. Oracle: Python Fraction and the promise table read from REPORT §3, not from the program. **0 value mismatches and 0 price mismatches** (meter vs evaluator) (SOURCE: rand_diff.out).
Promises kept: every public fraction operation gives qout.2 on W1–W5 and W7, and qout.1 on a well-kinded W6. q_read gives qout.1 on W6 and qout.2 on W1–W5, and normalises W7 (6 calls, e.g. ⟨zrow.1(29),24⟩ → −5/4), which it promises. Checkers give 0 on any wrong shape. gcd and harmonic give qout.2 on non-naturals.
Silent plausible answers on a wrong shape: none from any fraction function (rescore.out lists every qout.0 on an argument marked wrong; all are q_read W7, or labelling artefacts where the argument was valid for that command). One silent acceptance exists at the entry: qcmd.3(⟨1/2,1/3,99⟩) → qout.0(5/6), and the solve and checkadd commands also take extra fields (dispatch.out). This is outside the fraction functions' claim (nit 1).
Planted oracle faults on the stored evaluator results: read rejects W7 → 6 mismatches; status ignores gcd → 70; checker skips Bézout → 51 (rescore.out).

## d) "Checking costs more than computing"
The author's exact claim (l.3, §6), strictly more W and C on 98 small valid claims, holds. The author states no general bound. In my sweeps the unchanged checker never won either (cost_d_sweep*.out).

Three things were varied; every checker has the same operand checks as q_add/q_mul. "_m" means every product climbs along the smaller factor. Wins on W/C/both out of 8 samples (fib: 1); meter; cost_d3_sweep.out has widths 8 to 256.
| family, bits | (i) author's certificate_m : calculator | (ii) same : calculator_m | (iii) q_cg_m : calculator_m | quotients_m : calculator_m |
|---|---|---|---|---|
| sum bigg 8 / 32 / 256 | 7/2/2, 8/8/8, 8/8/8 | 8/0/0, 8/8/8, 8/8/8 | 8/0/0, 8/7/7, 8/8/8 | 8/0/0, 8/8/8, 8/8/8 |
| product biggm 8 / 32 / 256 | 8/8/8, 8/8/8, 8/8/8 | 3/0/0, 8/8/8, 8/8/8 | 1/0/0, 8/8/8, 8/8/8 | 3/0/0, 8/8/8, 8/8/8 |
| sum samed 8 / 32 / 256 | 1/0/0, 0, 0 | 1/0/0, 0, 0 | 1/0/0, 3/0/0, 2/0/0 | 8/7/7, 8/8/8, 8/8/8 |
| sum rand 8 / 32 / 256 | 0, 0, 0 | 0, 0, 0 | 1/0/0, 1/0/0, 0 | 1/1/1, 8/2/2, 8/5/5 |
| product rand 8 / 32 / 256 | 0, 0, 0 | 0, 0, 0 | 5/3/3, 3/0/0, 0 | 5/5/5, 8/3/3, 8/2/2 |
| fib, sum and product | 0 | 0 | 0 | 1/1/1 at every width |

- **Helper or certificate? Both.** (i), (ii): with the better product order the author's certificate, with no g, does win on both axes when g is much wider than the result (bigg, biggm), also against the improved calculator. So my first explanation, that g made the win, was wrong for those families: the product order did. g helps elsewhere: on random sums at 256 bits the median W ratio is 1.09 with g and 1.81 without.
- **(iii) survives.** q_cg_m beats the improved calculator on both axes on bigg and biggm from 32 bits (7 or 8 of 8). My original q_cg does not: on biggm it wins 0 of 8 at every width against the improved calculator, because its raw product still climbs the wrong factor.
- **Small widths.** My earlier "random operands: every checker loses" was false. In cost_d_sweep.out q_cg wins on W/C/both: product rand 8 bits 2/2/2, sum rand 8 bits 1/1/1, sum samed 6/1/1 at 8 bits, 7/2/2 at 16, then W only (6 of 8 at 32, 5 of 8 at 64). On random operands it won nothing from 128 to 1024 bits.
- **Smallest wins of q_cg on both axes** (all operands with |n|,d ≤ 9 searched, ordered by the largest entry; both sides run on the evaluator; smallest.out): sum −5/4 + −5/6 with g=2, checker (7920,632), calculator (8114,644). Product −6 · −5/2 with g=2, checker (5125,390), calculator (5183,400).
- **Quotients of Euclid's algorithm: yes, they beat the calculator.** q_cq (variants.py) rebuilds (|N|,D) from (1,0) by (x,y)→(q·x+y,x), which proves lowest terms with additions and small products only, then checks raw=g·c. On random operands it costs less W in every sample from 32 bits, at a ratio of 0.85 to 0.93 from 64 to 1024 bits when g=1. There C is 1 to 7% higher, so with g=1 it never won both axes. With g>1 it wins both in all 64 samples, at about half the price (split_g.out). It also wins both on samed sums, bigg, biggm and fib from 32 bits.
- SOURCE: 320 starts at 8, 32 and 128 bits equal the meter exactly, and all 200 wrong claims among them are refused: wrong g, unreduced claim, wrong value, wrong witness, malformed quotient list (cost_d3_confirm.out).

Classification: "checking costs more" is **false in general** under E3's prices. It is true of the author's checker as written on everything tried, not proved. Limits: "checker" here means the ones I built. The calculator is the author's; a better one (for example, taking gcd(d,e) first when adding) was not tried and could take wins back. Above 128 bits: meter only.

## e) Harmonic and linear examples (harm_e.out, streamed stdout, evaluator)
The seven sizes the author capped or skipped (each 24, 28, 32, 40; final 28, 32, 40) and final 24 all complete with exit 0. Each value equals Fraction H_n, and each W, C and event count equals the author's model and my meter (e.g. each 40: 2,658,793 / 283,686 / 99,107 events, 23 s). The random test also ran harmeach 34 and harmfinal 29 and 16 correctly. The caps were a harness limit (128 MiB per stream), not a language one. The author's crossing claims (final-only cheaper in W for most n≤18; repeated reduction cheaper on both axes at n=19, 20, 24, 28, 32, 40) now rest on evaluator runs for every listed n. Linear systems: 7/17, 1/17 and −1/6, 1 with the author's prices; singular and noncanonical systems were covered by random solve calls (129 valid, 65 wrong, all agree).

## Open and NOT RUN
- NOT RUN: the author's scripts (read only, per the brief); compiled programs; linked-exact observer and one-short grants; the 30+15 native controls.
- My meter is my reading of E3-b. It agrees with the evaluator on every start compared, about 3,000.
- Not proved: any lower or upper bound for all operands in (d). Samples: 8 per point, 24 in split_g.
