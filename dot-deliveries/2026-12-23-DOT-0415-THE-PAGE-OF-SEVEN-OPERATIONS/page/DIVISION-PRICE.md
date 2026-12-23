# The price of division

SOURCE · The owner decided that division costs the exact count of proposal 0293. This page fixes the schedule behind that count, proves it, and says what changes. It replaces the price and the schedule of the row "a ≥ b" on [DIVMOD.md](../../../../docs/spec/evaluator/DIVMOD.md). Everything else on that page and on [DIVMOD-ZERO.md](../../../../docs/spec/evaluator/DIVMOD-ZERO.md) stays.

Labels: SOURCE is taken from a page or a decision, INFERENCE is proved or computed here, PROPOSED is a choice made here.

**Words.** All numbers are natural numbers.
- The *digits* of x are binary. Place i has weight 2^i. x[i] is the digit of x at place i, and 0 beyond the last place.
- bits(x) is the number of digits: bits(0) = 1, and 2^(bits(x)−1) ≤ x < 2^bits(x) for x > 0. It is also called the *width* of x.
- ones(x) is the number of digits 1 of x.
- A *sweep* visits a stated list of places once each, in a stated order. *Down* means from the highest place to the lowest, *up* the reverse.
- An *action* is the unit that is counted: the work at one place of a sweep, moving on to the next place included.
- The *buffer* is a family of B cells, places B−1 to 0, each holding one digit. Its *value* s is the number with these digits.
- A *field* is a cell that holds a number below 2^p.
- An action is *reserved* if it is paid for, whether or not it is carried out. A reserved action not carried out is *skipped*.
- A *cell formed* is one digit of a result, the head of the pair (q,r), or one of its two slots.
- W and C are the work and the construction that a program has left. An operation asks for w and c. It is *refused* if w > W or c > C, and then pays nothing.

## 1. The price and the schedule

Let n be the dividend and d > 0 the divisor, a = bits(n), b = bits(d).

**The three rows** (SOURCE: the first by the decision, the other two unchanged)

| Case | Price |
|---|---|
| d > 0, a ≥ b | B = b+1, K = a−b+1, p = bits(2(a+b+2)), R = 3+K+b = a+4, T = B+8p, **γ = N = 2B + 2K(3B+1) + 2b + 3 = 6KB + 2K + 4B + 1** |
| | w = a+b+R+T+N = 2(a+b)+5+8p+N, c = 3+bits(q)+bits(r) |
| d > 0, a < b | w = a+b+3(a+4)+8p, c = a+4 |
| d = 0 | w = a+b+4, c = 3 |

PROPOSED · **The schedule for a ≥ b.** There are two passes. The first finds the widths of q and r. The second is carried out only if c ≤ C, and forms the cells. One pass is (i), (ii), (iii) in this order; the second pass then does (iv).

**(i) Load.** One sweep, places B−1 down to 0 of the buffer, B actions.
- Places b and b−1 (the two highest) get 0.
- Place i, for i = b−2 down to 0, gets n[i+K]. These are the digits a−1 down to K of n. For b = 1 there are none.

**(ii) Rounds.** K rounds, for k = K−1 down to 0. Each round is four steps:
1. *Shift.* Sweep down, places B−1 to 0, B actions. Place i > 0 gets the digit of place i−1. Place 0 gets n[k].
2. *Compare.* Sweep down, places B−1 to 0, B actions. Read the buffer's digit and d[i]. At place b nothing is read from d: its digit there is 0. Keep the relation of the first place where the two differ ("equal" if none). The sweep always runs to place 0.
3. *Subtract.* If the relation is "equal" or "greater": sweep up, places 0 to B−1, B actions. Replace the buffer's digit by the digit of (buffer − d), with borrow. At place b nothing is read from d. If the relation is "less", these B actions are skipped.
4. *Quotient.* One action. The quotient digit x of place k is 1 if step 3 was carried out, else 0. In the first pass: if no width of q is noted yet, and x = 1 or k = 0, note k+1. In the second pass: if k is below the noted width, form the cell for digit k of q, with x.

**(iii) Remainder.** One sweep, places b−1 down to 0 of the buffer, b actions. In the first pass: if no width of r is noted yet, and the digit is 1 or the place is 0, note place+1. In the second pass: if the place is below the noted width, form that digit's cell of r.

**(iv) The pair.** Three actions: form the head, the slot for q, the slot for r.

**Digits of the operands that are read, in each pass** (INFERENCE, from the schedule)

| Sweeps | Operand | Places in order | How often in one pass |
|---|---|---|---|
| load and shift together | dividend | a−1 down to 0 | once |
| compare | divisor | b−1 down to 0 | K times |
| subtract | divisor | 0 up to b−1 | ones(q) times, so not at all exactly when q = 0 |

As ranges: dividend a−1..0; divisor b−1..0 in `compare`; divisor 0..b−1 in `subtract` if and only if q ≠ 0. Load reads a−1..K of n, the K shifts read K−1..0.

## 2. The theorem

**Theorem** (INFERENCE). For all n ≥ 0 and d > 0 with a ≥ b:
1. There is exactly one pair (q,r) with n = dq+r and 0 ≤ r < d. The schedule forms this pair.
2. The buffer of B places is always long enough. After the load, and after each round, its value is below d.
3. 1 ≤ bits(q) ≤ K and 1 ≤ bits(r) ≤ b. The first pass notes bits(q) and bits(r). So c = 3+bits(q)+bits(r) ≤ R.
4. The two passes reserve exactly N actions, for every pair with these widths. Exactly 2B(K − ones(q)) of them are skipped. So N − 2B(K − ones(q)) are carried out, and the price w covers them.
5. Eight fields below 2^p and the buffer hold everything that the passes need, so T = B+8p is enough.

**Proof.**

*Uniqueness.* If dq+r = dq'+r' with 0 ≤ r,r' < d, then d·|q−q'| = |r'−r| < d, so q = q' and r = r'. Existence follows from the schedule, below.

*Load.* The value after the load is u = floor(n/2^K). As n < 2^a and a−K = b−1, u < 2^(b−1) ≤ d. The last step holds because d > 0 has b digits; for b = 1 it reads u = 0 < 1 = d.

*Rounds.* Let v be the number formed by the digits of n at places ≥ k+1. Claim before the round for k: v = dQ+s with 0 ≤ s < d, where Q is the number formed by the quotient digits so far. It holds after the load, with v = s = u and Q = 0. Let x = n[k].
- Shift: s < d < 2^b, so place b of the buffer holds 0 and losing it loses nothing. The sweep goes down, so place i−1 is read before it is overwritten. The new value is 2s+x ≤ 2(d−1)+1 < 2d < 2^(b+1) = 2^B. It fits.
- Compare: for two numbers with the same number of places, the first difference from the top decides. So step 3 is carried out exactly when 2s+x ≥ d.
- Subtract: the new value is s' = 2s+x−d ≥ 0. No borrow is left, and s' < 2d−d = d. If the sweep is skipped, s' = 2s+x < d.
- With the quotient digit y: 2v+x = d(2Q)+(2s+x) = d(2Q+y)+s', and 0 ≤ s' < d. This is the claim for k−1.

After the last round v = n. So q = Q and r = s. This gives existence, 1 and 2.

*Widths.* Q has K digit places, so q < 2^K and bits(q) ≤ K. As r < d < 2^b, bits(r) ≤ b, and places 0..b−1 of the buffer hold all of r. Going down, the first digit 1 at place k gives the width k+1. If there is none, the last place notes 1 = bits(0). So c ≤ 3+K+b = a+4 = R. The second pass makes the same steps on the same digits, so it forms digits bits(q)−1..0 of q, digits bits(r)−1..0 of r, and three cells of the pair: c cells, one in one action.

*Count.* One pass reserves B + K(B+B+B+1) + b actions. Two passes and step (iv) give
2B + 2K(3B+1) + 2b + 3 = 6KB + 2K + 2B + 2(B−1) + 3 = 6KB + 2K + 4B + 1 = N.
No number other than a and b enters. In each pass, step 3 is skipped in exactly the rounds with quotient digit 0. These are K − ones(q) rounds of B actions. The other summands a+b, R, T of w are not negative, so w ≥ N.

*Fields.* Let P = 2(a+b+2). Then p = bits(P) gives P < 2^p. As a,b ≥ 1, P ≥ 8, so p ≥ 4 and 2^p ≥ 16.

| # | Field | Largest value | Why below 2^p |
|---|---|---|---|
| 1 | round k, also the place of the quotient digit | K−1 ≤ a−1 | < P |
| 2 | place in the buffer, also in d; the cell of the pair in (iv) | max(b, 2) | < P |
| 3 | place in n | a−1 | < P |
| 4 | width noted for q (0: none yet) | K ≤ a | < P |
| 5 | width noted for r (0: none yet) | b | < P |
| 6 | number of cells formed | R = a+4 | a+4 < 2a+2b+4 = P |
| 7 | position in the schedule: 2 passes, 7 kinds of step (load, shift, compare, subtract, quotient, remainder, pair) | 13 | < 16 |
| 8 | small state inside a sweep (below) | 11 | < 16 |

Field 8 holds what one step passes on:
- in `compare`: the relation (3 values) with the two digits being compared (4 values), 12 values;
- in `subtract`: the borrow (2 values) with the two digits (4 values), 8 values;
- otherwise: one digit, or the relation left for step 4.

The relation and the borrow are never needed together: when subtract starts, the relation has done its work and is known to be "equal" or "greater". Step 4 needs only "carried out or not"; field 8 holds this again after the sweep. Each cursor's start value (B−1, K−1, a−1, b−1) is found from a and b, which stay with the operands. ∎

SOURCE · As on DIVMOD.md, these are outside T, each with its own bounded account: the operands with their widths, the numbers of the price itself, W and C, and the record. An implementation that needs more must account for it separately.

INFERENCE · N is reached: n = 2^a−1, d = 2^(b−1) gives q = 2^K−1, so nothing is skipped. The least number carried out is N−2KB = 4KB+2K+4B+1, reached exactly when q = 0. For a ≥ b this needs K = 1, since n ≥ 2^(a−1) ≥ 2^b > d for a > b.

## 3. Compared with the other prices

Throughout: 1 ≤ b ≤ a, so B ≥ 2, K ≥ 1, a = K+B−2, b = B−1.

**Today's price** (SOURCE, DIVMOD.md): γ_old = 8a(b+1)+2R, with the same a+b, R and T.
INFERENCE · **γ_old − N = 2KB + 8B² − 18B + 3, always > 0.** So the new w is lower for all widths a ≥ b.
- γ_old = 8(K+B−2)B + 2(K+B+2) = 8KB + 8B² − 14B + 2K + 4. Subtract 6KB+2K+4B+1.
- For B = 2 this is 4K−1 ≥ 3. For B ≥ 3, 8B²−18B = 2B(4B−9) ≥ 18. The least value is 3, only at a = b = 1.

**The draft's price** (SOURCE, first draft of this edition): γ_draft = 8KB+2b+2R.
INFERENCE · **γ_draft − N = 2KB + 1, always > 0**, since 2b+2R = 2(B−1)+2(K+B+2) = 2K+4B+2. The least value is 5, at a = b = 1.

| Widths a, b | K | p | γ_old | w old | N | w new |
|---|---:|---:|---:|---:|---:|---:|
| 1, 1 | 1 | 4 | 26 | 67 | 23 | 64 |
| 100, 100 | 1 | 9 | 81,008 | 81,485 | 1,013 | 1,490 |
| 100, 50 | 51 | 9 | 41,008 | 41,385 | 15,913 | 16,290 |
| 100, 1 | 100 | 8 | 1,808 | 2,079 | 1,409 | 1,680 |
| 1000, 999 | 2 | 12 | 8,002,008 | 8,006,107 | 16,005 | 20,104 |

### How much more than its actions is paid

INFERENCE · Two sharp bounds. Both compare the whole price w, with its parts a+b, R and T, with actions of the schedule of section 1. They hold for all pairs with a ≥ b.
- **w / N ≤ 64/23** (about 2.78). N is all reserved actions. Equality exactly at a = b = 1, that is n ∈ {0,1}, d = 1.
- **w / A ≤ 64/19** (about 3.37). A is the actions carried out. Equality exactly at n = 0, d = 1.

*Proof.* Put s = a+b = K+2B−3 ≥ 2 and Q = w−N = 2s+5+8p.

(1) *Q ≤ 4s+33.* By the meaning of bits, 2^(p−1) ≤ 2(s+2), so s ≥ 2^(p−2)−2. Put t = p−4 ≥ 0. As 2^t ≥ t+1, s ≥ 4·2^t−2 ≥ 4t+2. So p ≤ 4+(s−2)/4, 8p ≤ 2s+28, and Q ≤ 4s+33.

(2) *N ≥ 5s+13.* 5s+13 = 5K+10B−2, and N−(5s+13) = 6KB−3K−6B+3 = 3(2B−1)(K−1) ≥ 0.

(3) So w/N = 1+Q/N ≤ 1+(4s+33)/(5s+13). This fraction falls strictly as s grows, because 4·13−5·33 < 0. Its value at s = 2 is 41/23. So w/N ≤ 64/23, and s > 2 gives strictly less. At s = 2: a = b = 1, p = 4, Q = 41, N = 23, w = 64.

(4) For the second bound let D = N−2KB = 4KB+2K+4B+1. By part 4 of the theorem A ≥ D, with equality exactly for q = 0. Then w/A ≤ w/D = 1+(Q+2KB)/D. With (1),
45D − 19(Q+2KB) ≥ 45D − 19(4s+33+2KB) = 142KB + 14K + 28B − 354.
This grows with K and with B and is 284+14+56−354 = 0 at K = 1, B = 2. So w/D ≤ 1+45/19 = 64/19, with equality only at a = b = 1. There A = D needs q = 0, so n = 0, d = 1: w = 64, A = 19. ∎

INFERENCE · For long numbers w/N tends to 8/7 for b = 1, to 7/5 for a = b, and to 1 if both K and b grow without bound. No constant bounds w_old/N: at a = b, γ_old grows like 8B² and N = 10B+3.

### The schedule must change with the price

INFERENCE · **The new price does not cover today's schedule.** Today's page clears the buffer and makes a rounds, not K. It reserves
2(B + a(3B+1) + b) + 3 = N + 2(b−1)(3b+4) actions.
- For b = 1 this is N. For every b ≥ 2 it is more than N.
- **The smallest pair is 2 ÷ 2:** 53 reserved (47 carried out), and N = 33. Every other uncovered pair has n ≥ 2 and d ≥ 2.
- Even the whole price w is not enough in general: at the widths 4 and 4 (8 ÷ 8) the schedule needs 96 actions more than N, while w−N = 61. This is the least such case.

So whoever takes this price must also take the schedule of section 1. The record changes too: `compare` reads the divisor K times in each pass, not a times.

## 4. What the review left open

**The starts of the page.** SOURCE · The proposal had not read [CASES-DIVMOD-COMPARE.md](../../../../docs/spec/evaluator/CASES-DIVMOD-COMPARE.md). INFERENCE · I computed all its 34 starts with a division, G01–G34, for both observers. **Five change, and only in the work.** Endings, reached phases and construction stay. W is 3 less at the division than at the start, for the three reads before it.

| Start | Division | Grant W, C | Request (w,c), old → new | Paid, old → new | Pair left, old → new | Ending and phase, unchanged |
|---|---|---|---|---|---|---|
| G23 | 7 ÷ 1 | 4096, 7 | (107,7) → (96,7) | (107,7) → (96,7) | (3986,0) → (3997,0) | returns ⟨7,0⟩, Commit |
| G24 | 7 ÷ 3 | 4096, 5 | (133,6) → (100,6) | (0,0) → (0,0) | (4093,5) → (4093,5) | stops, construction, ConstructionCheck |
| G25 | 7 ÷ 3 | 4096, 6 | (133,6) → (100,6) | (133,6) → (100,6) | (3960,0) → (3993,0) | returns ⟨2,1⟩, Commit |
| G26 | 7 ÷ 7 | 4096, 5 | (167,5) → (100,5) | (167,5) → (100,5) | (3926,0) → (3993,0) | returns ⟨1,0⟩, Commit |
| G27 | v7 ÷ 8 | 8192, 83 | (3649,83) → (2756,83) | (3649,83) → (2756,83) | (4540,0) → (5433,0) | returns ⟨151115727451828646838272,3⟩, Commit |

v7 = 1208925819614629174706179, which has 81 digits.

- *What each observer sees.* `ordinary` sees only the ending, so its projection changes in none of the five. `linked-exact` also sees what was paid and what is left, so it changes in G23, G25, G26 and G27. In G24 only the private record changes.
- *Unchanged:* G01–G11 and G14 (divisor 0), G12 and G13 (never start), G15 (not a number), G16–G22 and G28–G34 (7 ÷ 8, a < b).
- *Grants near the edge.* No start of the page lies between the old and the new price. A program that does would now be paid, not refused: 7 ÷ 3 with W = 103, C = 6 was refused and now returns.

INFERENCE · **Checked by running.** Three builds of the reference evaluator's sources ran all 34 starts under both observers:
- *old*: the division unchanged;
- *price*: one expression changed, the funded γ, to 6KB+2K+4B+1;
- *both*: also the digit reads changed to section 1 (load b−1 digits, then K rounds).

58 of the 68 outputs are the same byte for byte in all three. The other 10 are the five starts above, with the numbers above. In *both*, the digits read in the size pass are the ones of section 1, in that order. The eight edge starts (one unit below the new price, and at it) stop and return as they should.
**This is a changed scratch copy, not the project's evaluator.** It was built with OCaml 4.14, with small additions for library functions missing there. Its recorded `K`, `R`, `T` and `p` did not need a change.

**Left out: a price by machine-like words.** The proposal's section on it is dropped, because its price contains a constant that the proposal never gives.

**"Fair".** The proposal calls its price fairer. This means: closer to the number of counted actions. It says nothing about time.

**Gaps in the proposal's text, closed here.** None changes its result.
- It leaves open the order of the load and of the remainder sweep. Section 1 fixes both.
- It says that eight fields are enough but does not name them. If one field held position, relation and digits together, it would need more than the 16 values of p = 4. Two fields (7 and 8) are needed, and there is room for them.
- For N ≥ 5s+13 it argues with a slope; (2) above gives the exact difference.

**One remark in the review holds only in part.** It says that the draft's price tends to 4/3 of this one for long numbers. That is so if K and b both grow. For b = 1 the limit is 5/4, for a = b it is 8/7.

## 5. What is not claimed

- **No time.** An action is a unit of the reference schedule, not an instruction or a second. The ratios say nothing about a compiled program.
- **No machine words.** The schedule works on binary digits. A compiled runtime may divide by words, but the request, the payment and the recorded digit ranges must be those of this page.
- **The unit is an assumption.** One action takes in reading at most one digit of n or d, the buffer and field changes at one place, and at most one cell formed. SOURCE · DIVMOD.md asks for separate evidence that an implementation can do this within its bounds; this page does not give it.
- **No bound for the other two rows.** For a < b and for d = 0, w grows with b or a while the actions need not. Those prices are unchanged.
- **A refusal on work** does none of these actions, so the ratios do not speak about it.
- **NOT RUN:** the project's own evaluator with this price, any compiled Loom program.

## 6. The checks

| File | What it does | Domain |
|---|---|---|
| `count_division.py` | Carries section 1 out action by action, without the formula. Then checks value, widths, count, skipped actions, order of every sweep, digits read, all eight fields, both ratios. | All 43,436 pairs with n < 2^8, d ≥ 1, bits(d) ≤ bits(n). End points of all 2,080 width pairs up to 64 and 4,000 random pairs with 9 ≤ a ≤ 64. Formulas alone: all 45,150 width pairs up to 300. |
| `plant_faults.py` | Plants 26 faults, one at a time (17 in the schedule, 9 in formulas and bounds), and sees each noticed. Seven of the 9 are tried twice, also against the formulas alone, so its output counts 33. | All pairs with n < 2^5; all width pairs up to 12. |
| `reference_cases.py` | Compares the three builds of section 4 and writes `changed-cases.json`. | G01–G34, both observers, and eight edge starts. |

Real output is in `RESULTS-count.txt`, `RESULTS-planted-faults.txt` and `RESULTS-reference-cases.txt`. The proof holds for all widths; the checks hold for the domains in the table.
Run: `python3 -B count_division.py` (under half a minute on four processors); `python3 -B plant_faults.py`; `python3 -B reference_cases.py OLD PRICE BOTH STARTS changed-cases.json`, where the first three are the builds.
