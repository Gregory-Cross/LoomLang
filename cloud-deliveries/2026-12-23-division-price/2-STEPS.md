# 2 · The two schedules, their proof and their count

All numbers are naturals. Words as in the draft's DIVISION-PRICE.md: a *place* i has weight 2^i, a *sweep* visits places in order, an *action* is one step. n is the dividend, d > 0 the divisor, a = bits(n) ≥ b = bits(d), B = b+1, K = a−b+1. PROPOSED schedules, INFERENCE proofs.

**Verdict on the crux: a sweep that shifts and adds in one action is one step for each place. No second one is hidden.** It is the step that edition 3 already sells in a column of `add`. The reader's count is right. One sweep in it isn't needed, so a better count is as simple:

| | γ of a funded division | 200 by 100 digits |
|---|---|---:|
| draft | 2B + 2K(**3B**+1) + 2b + 3 | 61,813 |
| the reader's change 1 | 4B + 2K(B+1) + 2b + 3 | 21,211 |
| **ours** | 2B + 2K(**B**+1) + 2b + 3 | 21,009 |

## The schedule

The buffer has B places and holds s in two's complement: place b counts −2^b. The *sign* is the digit at place b. One pass:

**(i) Load.** As in the draft: places B−1 down to 0. Places b and b−1 get 0, place i ≤ b−2 gets n[i+K]. B actions.

**(ii) Rounds,** k = K−1 down to 0, two steps each:
1. *Shift and add or subtract.* One sweep up, places 0 to B−1, B actions. If the sign was 0 at the start of the round, subtract d, else add d. The action at place i forms one column: the old digit of place i−1 (at place 0 the digit n[k]), the digit d[i] (0 at place b), turned over if we subtract, and the carry, which starts as 1 if we subtract and as 0 if we add. It writes the low digit of this sum at place i, after noting the old digit there for the next column, and hands on the carry.
2. *Quotient.* One action. The digit of place k is 1 if the sign is now 0, else 0. Size pass: if no width of q is noted and the digit is 1 or k = 0, note k+1. Emission: if k is below the noted width, form the cell.

**(iii) Remainder.** One sweep up, places 0 to b−1, b actions. If the sign is 1, the action adds d[i] and the carry to the place; if it is 0, it leaves the digit. The digit that then stands there is the digit i of r. Size pass: if it is 1 or i = 0, note i+1 (the last note counts). Emission: if i is below the noted width, form the cell.

**(iv) Pair.** As in the draft, 3 actions at the end of the second pass.

The reader has instead of (iii) a sweep of B actions that corrects, and then a sweep of b that reads the remainder.

## Proof

*Range.* Before each round −d ≤ s < d. After the load 0 ≤ s = ⌊n/2^K⌋ < 2^(b−1) ≤ d. In a round let x = n[k].
- s ≥ 0: s' = 2s+x−d. From 0 ≤ s ≤ d−1: −d ≤ s' ≤ 2d−2+1−d = d−1.
- s < 0: s' = 2s+x+d. From −d ≤ s ≤ −1: −d ≤ s' ≤ −2+1+d = d−1.

*Room.* d < 2^b, so every s lies in −2^b < s < 2^b. The B places give the number modulo 2^B, and two numbers of this range never agree modulo 2^B = 2·2^b. So the columns, which work modulo 2^B, give s' exactly, though 2s+x alone may not fit. The sign is place b.

*Quotient.* Let v be the number of the digits of n at places ≥ k+1, and Q that of the quotient digits so far. Claim: v = dQ + s if s ≥ 0, and v = dQ + s + d if s < 0. That is: Q is the true quotient ⌊v/d⌋, and s is the true remainder or that minus d. After the load Q = 0, v = s. A round:
- s ≥ 0: 2v+x = 2dQ + 2s+x = 2dQ + s' + d. If s' ≥ 0 the new digit is 1: d(2Q+1) + s'. If s' < 0 it is 0: d(2Q) + s' + d.
- s < 0: 2v+x = 2dQ + 2s+x + 2d = 2dQ + s' + d. The same two cases.

At the end v = n. If the sign is 1, r = s+d, else r = s. In both cases 0 ≤ r < d < 2^b, so b columns are enough for (iii), and the carry out of place b−1 is dropped rightly. Uniqueness is as in the draft. Widths: going down, the first 1 fixes the width of q; going up, the last 1 fixes that of r. ∎

*Count.* One pass has B + K(B+1) + b actions, two and the pair make **N = 2B + 2K(B+1) + 2b + 3**. No number but a and b enters. **All N are carried out, always:** the draft needs the word *reserved*, because it skips subtractions; here nothing is skipped. So the price is the exact work, not an upper bound of it.

*Change 2.* Size pass as above, but step 2 also writes its digit at place k of a store of K places. Emission: K places of the store down, b places of the buffer down, 3 for the pair: K+b+3 = a+4 = R actions. In all **B + K(B+1) + b + R**, with T = B+K+8p. (With the draft's rounds: B + K(3B+1) + b + R.)

*Product, change 2.* Columns k = 0 to R−1, R = a+b. An action adds one product of a digit of x and one of y to the column's sum: ab in all. Closing a column splits off its digit, notes the place if the digit is 1, and stores it: R actions. After column R−1 the carry is 0, since xy < 2^R. Emission: R places of the store. **ab + 2R**, T = R+8p.

*Fields.* The draft's eight fields stay enough. Kinds of step in the two passes: 11 ≤ 15. The small state in step (ii)1 is the direction, the sum of the three digits (0 to 3) and the old digit: 2·4·2 = 16 values, which fits, since p ≥ 4. The machine below found 15 as the largest code.

## The crux

*Is one action of (ii)1 one step?* Three ways to ask, one answer.

1. **By the unit of this card** (at most one digit of each operand, the buffer changed at one place): yes. The action reads d[i], and at place 0 also n[k]; it reads and writes place i only. The shift costs nothing, because the digit of place i−1 was already in hand from the action before.
2. **By edition 3.** A column of `add` reads a digit of x, a digit of y and a carry, and forms one digit. The owner froze that at one step a pass. (ii)1 is such a column, with the noted digit for x[i]. A column that reads one product into a sum of p digits, as `mul` has it, asks more of one step than ours does.
3. **By the draft's own words,** section 3 of DIVISION-PRICE.md: "reading at most one digit of n **or** d". There, and only there, place 0 breaks the rule: it reads n[k] and d[0]. Two ways out: say "at most one digit of n and one of d", as the frozen `add` needs too; or let the quotient action of the round before fetch n[k], which costs **one action more in a pass, N+2**. The machine ran both. So even the strictest reading changes the count by 2, not by a sweep.

*Does finer counting take the gain away?* No. Count every single read and write of a buffer place and every operand digit: a round of the draft needs 7 for each place (shift 2, compare 2, subtract 3), ours 3 (old digit, digit of d, new digit). The same holds the other way: the draft's own shift takes the digit of place i−1 and changes place i in one action, so it already lets one action touch two places. Ours never does.

## The machine

SOURCE: [checks/steps.c](checks/steps.c) takes the steps one at a time and stops if an action reads two digits of one operand, touches two buffer or store places, forms two cells or needs more than 16 small states. Only the draft's shift is let through. [results/steps.txt](results/steps.txt):

| Run | Result |
|---|---|
| all n, d below 2^9 | 174,252 funded divisions under ten schedules (draft, reader, ours; two passes or digits kept; both readings of the unit), 1,742,520 runs; the product both ways for all 262,144 pairs. Every answer and count right |
| 3,000 drawn pairs to 300 digits | 30,000 runs, answers checked by Python's integers, every count right |
| twelve planted faults and a formula with 1 too much | all noticed |

**What it doesn't show:** nothing about time. The unit is a choice.
