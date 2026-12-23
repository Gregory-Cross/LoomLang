# The steps and the price of a division

This file belongs to [E4](EDITION.md), which says which of its bytes count and what standing it has. Section 1 is part of the rules: it fixes the step schedule that the row `divmod.funded` pays for. Section 2 proves that the schedule is right and that the price covers it, and adds no rule. The owner has decided that a division costs the exact count of these steps.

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
- Letters: a, b, w, c, W, C, R, T and p are those of E4-b. An event that is refused for work does none of these actions, one that is refused for construction has done the first pass.

## 1. The price and the schedule

Let n be the dividend and d > 0 the divisor, a = bits(n), b = bits(d).

**The three rows,** as in table E4-b, with the sums written out

| Case | Price |
|---|---|
| d > 0, a ≥ b | B = b+1, K = a−b+1, p = bits(2(a+b+2)), R = 3+K+b = a+4, T = B+8p, **γ = N = 2B + 2K(3B+1) + 2b + 3 = 6KB + 2K + 4B + 1** |
| | w = a+b+R+T+N = 2(a+b)+5+8p+N, since R+T = a+4+b+1+8p; c = 3+bits(q)+bits(r) |
| d > 0, a < b | w = a+b+3(a+4)+8p, c = a+4 |
| d = 0 | w = a+b+4, c = 3 |

**The schedule for a ≥ b.** There are two passes. The first finds the widths of q and r. The second is carried out only if c ≤ C, and forms the cells. One pass is (i), (ii), (iii) in this order; the second pass then does (iv).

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

**Digits of the operands that are read, in each pass,** as they follow from the schedule

| Sweeps | Operand | Places in order | How often in one pass |
|---|---|---|---|
| load and shift together | dividend | a−1 down to 0 | once |
| compare | divisor | b−1 down to 0 | K times |
| subtract | divisor | 0 up to b−1 | ones(q) times, so not at all exactly when q = 0 |

Load reads the digits a−1..K of n, the K shifts read K−1..0. The record writes each of the three rows once, as a range (table E4-b, digits read): `dividend`, `compare`, and `subtract` if q ≠ 0.

## 2. The theorem

**Theorem.** For all n ≥ 0 and d > 0 with a ≥ b:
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

Outside T, each with its own bounded account, are the operands with their widths, the numbers of the price itself, W and C, and the record.

N is reached: n = 2^a−1, d = 2^(b−1) gives q = 2^K−1, so nothing is skipped. The least number carried out is N−2KB = 4KB+2K+4B+1, reached exactly when q = 0. For a ≥ b this needs K = 1, since n ≥ 2^(a−1) ≥ 2^b > d for a > b.

## 3. What is not claimed

- **No time.** An action is a unit of the step schedule, not an instruction or a second.
- **No machine words.** The schedule works on binary digits. A build may divide by words, but the request, the payment and the recorded ranges must be those of E4.
- **The unit is an assumption.** One action takes in reading at most one digit of n or d, the changes of buffer and fields at one place, and at most one cell formed.
- **Nothing on the other two rows.** For a < b and for d = 0 the price is more than the steps need.
