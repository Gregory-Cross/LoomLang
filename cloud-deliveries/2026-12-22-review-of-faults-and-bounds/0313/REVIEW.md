**PASS WITH NITS.** No false certificate was accepted, and no true one in the stated form was refused. The nits concern wording and range: the flat-against-nested choice turns round for larger products, and the author's 110 wrong certificates test little.

Card 0313, reviewed against PROGRAM.json of the delivery. Labels: SOURCE = read or run here, INFERENCE, PROPOSED.

**Use it for** checking a supplied identity f = Σ wᵢgᵢ² (wᵢ > 0) or Σ hᵢfᵢ = 1 in Q[X,Y,Z]. Answer 1 is the exact identity of coefficients. Also for exact add, sub, mul, scale, eval, eq on canonical polynomials.

**Correct first**
1. "Choose flat": give the range. Nested is cheaper from dense products of 27 × 27 terms on (table below).
2. REPORT.md should say that a weight 0 is refused even when the identity is true. PROOFS.md does; the report only says "exactly-shaped".
3. Say that 108 of the 110 wrong certificates vary two tiny propositions (x² = 1·x², and x + (1−x) = 1), and that 18 of the 36 weight changes are negative, so refused by sign before any algebra. No planted fault is recorded.
4. PROOFS.md lacks one lemma: *each checker returns 0 or 1 on every closed payload; never `none`, never a failure*. It's true (below), and "0 = refused" needs it.

**Still open:** a machine-checked proof; compiled run; literature passages that could not be opened here; divide-and-conquer multiplication.

## 1 What the checkers guarantee
SOURCE: PROGRAM.json decoded with `decode.py` and read whole for everything `main` reaches (including the borrowed integer and fraction functions). It does what PROOFS.md says. INFERENCE from that reading, for all inputs:

| Statement | Status |
|---|---|
| Answer 1 ⇒ exact identity, all parts canonical, all weights > 0 | proof sound: the residual is f − (sum so far); 1 comes only from the comparison of the last residual with the empty list, behind every check |
| Exact identity, canonical, weights > 0 ⇒ 1 (given enough grant) | proof sound |
| Always 0 or 1 | holds. Each test compares with `one`; a wrong-kind comparison gives `none`, which the last rule of `q_order_eq` turns into 0 before any case analysis sees it. The evaluator's manifest lists no possible unmatched call |
| Σ wᵢgᵢ² ≥ 0 on R³; Σ hᵢfᵢ = 1 excludes a common zero in **every** extension field of Q, so in C | right; the converse is rightly not claimed |
| 0 proves nothing about f or the system | said clearly, and right |

A payload under a tag other than the program's commands returns `option.0(⟨⟩)`: neither 0 nor 1, as PROOFS.md says (seen on the evaluator). A short grant is a stop, not an answer.

## 2 One shape for each polynomial: yes
Checked at each entry (proposition, every gᵢ, fᵢ, hᵢ, both operands), before use:

| Condition | Where |
|---|---|
| list cell has exactly 2 fields, end mark exactly the empty tuple | `p_valid` by `length` |
| term exactly 2, exponent exactly 3 fields, each a natural | `p_termvalid`, `p_expvalid` |
| strictly increasing exponents (equal refused) | `p_valid`, only `order.0` accepted |
| coefficient ≠ 0 | `p_termvalid` |
| fraction: 2 fields, signed numerator, denominator ≥ 1, gcd 1, so zero only as 0/1 | `q_rawstatus`, `q_status` |
| no −0: `zrow.1(u)` means −u−1 | encoding |
| certificate cell and item exactly 2 fields | `p_soswalk`, `p_nswalk` |

Unused coordinates must be written 0; arity 2 or 4 is refused. No non-canonical value was accepted and no canonical one refused.
Truncated subtraction: each `sub` is guarded by a comparison or acts on a number ≥ 1 (`mixed`, `neg`, `packneg`, `mulmix`, `p_pow`, `q_rem`, `ladder`, depth − 1). No negative number can be cut to 0.

## 3 Attacks (`attack.py`, log `attack.log`; own interpreter `e3.py`, own judge with exact fractions)
The interpreter was written from E3-b. It gives the author's answer, W, C and E in 203/203 ledger rows, and agrees with the reference evaluator in answer, W, C and E on 124 further documents.

| Judge's verdict | SOS answer | no-zero answer |
|---|---|---|
| true, canonical | 1 : 2424 | 1 : 2115 |
| false | 0 : 679 | 0 : 1142 |
| malformed | 0 : 1055 | 0 : 915 |
| true, but a negative weight | 0 : 122 | – |
| true, but a zero weight | 0 : 2 | – |

8454 certificates, 0 disagreements, no failure, no `none`. Among them 64 hand-made: compensating pairs of errors, permuted and negated squares (accepted, rightly), split squares, empty list with f = 0 (1) and f ≠ 0 (0), empty system (0), sum −1, 2 and 0, weights −0, 2/2, 1/0, 0/0, a sign from another choice with the same number, naturals for tuples, 1 to 3 fields, missing or extra multipliers, multipliers alone exchanged, exponents near 2⁷⁰.
Library: 72,000 runs (values and canonical shape; 10,578 of them correctly answered `pout.1`), 0 wrong; 6,000 damaged pairs of nested values, 0 wrong (`extras.log`).

**Planted faults:** each literal answer of the 12 checking functions was turned round, one at a time. 42 of 42 reached ones were noticed. The other 79 literals can't be reached: they stand in copies for "a 0/1 answer is greater than 1", "less than 0", or gcd 0 (`unreached.log`). In a first, smaller bank 6 faults went unnoticed; it had no `eq` cases. On the evaluator, with the positivity check removed, −x² = (−1)·x² changes from 0 to 1.

## 4 The six examples (`examples.py`, `examples.log`)
All six documents hold the stated polynomials and the identities are true. On the evaluator each returns 1 at the exact grant, and stops on the right axis at W−1 and at C−1. W/C/E equal the report's table.
- **Lagrange:** vectors (x,y,z), (1,1,0) give 2(x²+y²+z²) − (x+y)² = (x−y)² + 2z². Right.
- **AM–GM:** x⁴+y⁴−2x²y² = (x²−y²)². Right; it's the two-term case.
- **Motzkin:** (1+x²)M = (1−x²y²)² + (xy−x³y)² + (x−xy²)². Right, also in the homogeneous form with x²+z². The checker proves (1+x²)M ≥ 0. M ≥ 0 needs the hand step 1+x² > 0, which the text states.
- **Not a sum of squares:** the triangle argument is right over R, so over Q too: the only lattice points are (0,0), (1,1), (2,1), (1,2), and (2,2) arises only as (1,1)+(1,1), which would force −3 ≥ 0. MATHEMATICIAN.md is right.
- **No common zero:** both sums are 1. Good contrast: x²+1 has no real zero and still no certificate.

**Citations.** The five cited pages could not be opened (network limits). By search only:

| Source | Confirmed | Not confirmed |
|---|---|---|
| Kaltofen, Li, Yang, Zhi | title, J. Symbolic Comput. 47(1), 1–15, 2012 | the quoted §1.2 with X²+Z² (the algebra itself is checked) |
| Kollár 1999 | title, JEMS 1(3), 313–337, subject of the abstract | word-for-word quotation |
| Parrilo 2003 | title, Math. Program. 96, 293–320, subject | number "Theorem 3.3" |
| Blekherman, Kozhasov, Reznick | title, authors, arXiv 2407.21779; the cited Cambridge page exists | volume, e65, Lemma 3.14, Theorem 3.17 |
| Srinivasan | an excerpt shows the 2×2 minor identity | equation number |

PROPOSED: cite Motzkin (1967) itself for M.

## 5 Prices (`growth.py`, `growth.log`)
The author's 12 comparisons have at most 2 terms per operand. There flat wins, as stated. Dense cubes {0..k}³ of exponents:

| Case | terms | flat W / C / E | nested W / C / E |
|---|---|---|---|
| cube × cube | 8 | **88242 / 7672 / 20444** | 105624 / 8972 / 22399 |
| cube × cube | 27 | 986362 / 88636 / 232541 | **947383 / 82239 / 204478** |
| cube × cube | 64 | 5835643 / 527802 / 1367141 | **4967432 / 433815 / 1072963** |
| cube + cube | 125 | **388450 / 29272** / 82237 | 402082 / 30472 / **79322** |

So the author's prediction (shared prefixes favour nested) does hold, only later. Flat is still a fair choice for small or scattered supports, and is simpler.

Growth of the SOS check, one square of t terms:

| | t = 8 | 16 | 32 | 64 |
|---|---|---|---|---|
| dense, W | 119887 | 389704 | 1368770 | 5089789 |
| all sums different, W | 193599 | 925275 | 5478043 | not run |

- Merging and validation are linear in the number of terms. Dense squares grow about like t², scattered ones tend to t³, since the shifted lists are merged one after another. 64 separate one-term squares cost W 379926: linear.
- Size of exponents hardly matters to the checkers. Denominators do: 128 bits cost W 4914827 for a single term; growth is about quadratic in the bits. Evaluation multiplies once per unit of the exponent, on growing fractions, so it is steeper than linear: at 1/2, X³² costs W 356201 and X¹²⁸ costs W 11364639.
- INFERENCE, use in SkeinLab: comfortable up to about 20 terms per factor and small fractions. The limit in practice is the record: about 4.3 KB per event, 42 MB for Motzkin, so roughly 0.8 GB for all 20 monomials of degree ≤ 3. Three variables and exponents ≥ 0 exclude skein identities in q⁻¹ unless a power of q is multiplied through, and leave no room for the auxiliary variable of the Rabinowitsch trick if all three are in use.

## 6 Are the general claims honest?
Mostly yes. Proved on paper for all inputs: soundness, completeness for the stated form, uniqueness, operations (resting on the integer and fraction contracts, which I also read). Tested only: prices and the choice of representation. The failed first run (203/203 refused before entry, B14) is reported openly. 71/71 output hashes agree.

**NOT RUN:** compiled program, Windows, full record comparison with a second evaluator, the author's scripts, linked-exact observer (author's samples only read), halved merging, formal proof.

**Commands:** `attack.py PROGRAM.json REF 8000 60` (about 6 min) · `examples.py DELIVERY REF` · `growth.py PROGRAM.json` · `extras.py PROGRAM.json REF` · `decode.py PROGRAM.json`
