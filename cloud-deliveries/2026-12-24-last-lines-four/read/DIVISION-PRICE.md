# The steps and the price of a division

This file belongs to [E4](EDITION.md), which says which of its bytes count and what standing it has. Section 1 is part of the rules: it fixes the step schedules that the rows `divmod.funded` and `divmod.short` pay for. Section 2 proves that they are right and that the prices cover them, and adds no rule. The owner has decided that γ of a division by a positive number is the exact count of the steps of its schedule.

**Words.** All numbers are natural numbers.
- The *digits* of x are binary. Place i has weight 2^i. x[i] is the digit of x at place i, and 0 beyond the last place.
- bits(x) is the number of digits: bits(0) = 1, and 2^(bits(x)−1) ≤ x < 2^bits(x) for x > 0. It is also called the *width* of x.
- A *sweep* visits a stated list of places once each, in a stated order. *Down* means from the highest place to the lowest, *up* the reverse.
- An *action* is the unit that is counted: the work at one place of a sweep, moving on to the next place included.
- The *buffer* is a family of B cells, places B−1 to 0, each holding one digit. Its *value* is the number with these digits.
- A *field* is a cell that holds a number below 2^p.
- The *sign* is the digit at the highest place of the buffer. With sign 0 the buffer stands for its value, with sign 1 for its value − 2^B, a number below 0. The number that it stands for is called the *signed value*.
- A *cell formed* is one digit of a result, the head of the pair (q,r), or one of its two slots.
- Letters: a, b, w, c, W, C, R, T and p are those of E4-b. An event that is refused for work does none of these actions, a funded one that is refused for construction has done the size pass, and a short one none.

## 1. The price and the schedule

Let n be the dividend and d > 0 the divisor, a = bits(n), b = bits(d).

**The three rows,** as in table E4-b, with the sums written out

| Case | Price |
|---|---|
| d > 0, a ≥ b | B = b+1, K = a−b+1, p = bits(2(a+b+2)), R = 3+K+b = a+4, T = B+K+8p, **γ = N = B + K(B+1) + b + R = KB + 2K + 3B + 1** |
| | w = a+b+R+T+N = 3a+b+6+8p+N, since R+T = a+4+a+2+8p; c = 3+bits(q)+bits(r) |
| d > 0, a < b | p = bits(2(a+b+2)), R = a+4, T = 8p, **γ = R**; w = a+b+2(a+4)+8p; c = a+4 |
| d = 0 | w = a+b+4, c = 3 |

**The schedule for a ≥ b.** The *size pass* is (i), (ii), (iii) in this order. It finds q and r with their widths and keeps their digits: those of q in a *store* of K places, those of r in the buffer. The *emission* is (iv). It is carried out only if c ≤ C. It computes nothing and forms the cells from the kept digits. So no digit is computed twice. The kept digits are workspace that T pays for. They are no cells of a value, and an event that is refused shows none of them.

**(i) Load.** One sweep, places B−1 down to 0 of the buffer, B actions.
- Places b and b−1 (the two highest) get 0.
- Place i, for i = b−2 down to 0, gets n[i+K]. These are the digits a−1 down to K of n. For b = 1 there are none.

**(ii) Rounds.** K rounds, for k = K−1 down to 0. Each round is two steps:
1. *Shift, and subtract or add.* One sweep up, places 0 to B−1, B actions. If the sign is 0 when the round begins, d is subtracted, else it is added. The action at place i takes three digits: the digit that place i−1 had when the round began (at place 0 the digit n[k]); the digit d[i], turned over (1 for 0, 0 for 1) if d is subtracted; and the carry, which at place 0 is 1 if d is subtracted and 0 if it is added. At place b nothing is read from d. Its digit there is 0, so 1 is added there if d is subtracted, and 0 if d is added. The low digit of their sum becomes the digit of place i, the high one is the carry for place i+1. The digit that place i had is kept for place i+1. The carry out of place B−1 is dropped.
2. *Quotient.* One action. The quotient digit x of place k is 1 if the sign is now 0, else 0. If no width of q is noted yet, and x = 1 or k = 0, note k+1. Put x at place k of the store.

**(iii) Remainder.** One sweep up, places 0 to b−1 of the buffer, b actions. If the sign is 1, d is added: the digit of place i becomes the low digit of the sum of itself, d[i] and the carry, which begins as 0; the carry out of place b−1 is dropped. If the sign is 0, the digits stay as they are and nothing is read from d. The digit that place i then has is digit i of r. If it is 1 or the place is 0, note place+1, in place of an earlier note.

**(iv) Emission.** K actions, places K−1 down to 0 of the store: if the place is below the noted width of q, form that digit's cell of q. Then b actions, places b−1 down to 0 of the buffer: if the place is below the noted width of r, form that digit's cell of r. Then three actions for the pair: form the head, the slot for q, the slot for r. Together these are K+b+3 = R actions.

**Digits of the operands that are read, all in the size pass,** as they follow from the schedule

| Sweeps | Operand | Places in order | How often |
|---|---|---|---|
| load and shift together | dividend | a−1 down to 0 | once |
| shift and subtract or add; remainder | divisor | 0 up to b−1 | K times, and once more if the sign is 1 at the end |

Load reads the digits a−1..K of n, the K shifts read K−1..0. The record writes each of the two rows once, as a range (table E4-b, digits read): `dividend` and `divisor`.

**The schedule for a < b.** Then n < d, so q = 0 and r = n, and the headers alone give c = 3+1+a = R. There is one pass and no buffer:
1. *Remainder.* One sweep, places a−1 down to 0 of n, a actions. Each reads the digit and forms that digit's cell of r.
2. *Quotient.* One action: form the one cell of q, the digit 0.
3. *The pair.* Three actions, as at the end of (iv).

These are a+4 = R actions. All are carried out, and each forms one cell. No digit of d is read.

## 2. The theorem

**Theorem.** For all n ≥ 0 and d > 0 with a ≥ b:
1. There is exactly one pair (q,r) with n = dq+r and 0 ≤ r < d. The schedule forms this pair.
2. The buffer of B places is always long enough. After the load, and after each round, its signed value is at least −d and below d.
3. 1 ≤ bits(q) ≤ K and 1 ≤ bits(r) ≤ b. The size pass notes bits(q) and bits(r). So c = 3+bits(q)+bits(r) ≤ R.
4. Size pass and emission have exactly N actions, for every pair with these widths. All of them are carried out, whatever the digits are; one of (iv) forms no cell if its place isn't below the noted width. So the price w covers them.
5. Eight fields below 2^p, the buffer and the store hold everything that the schedule needs, so T = B+K+8p is enough.

**Proof.**

*Uniqueness.* If dq+r = dq'+r' with 0 ≤ r,r' < d, then d·|q−q'| = |r'−r| < d, so q = q' and r = r'. Existence follows from the schedule, below.

*Load.* The signed value after the load is u = floor(n/2^K), and the sign is 0. As n < 2^a and a−K = b−1, u < 2^(b−1) ≤ d. The last step holds because d > 0 has b digits; for b = 1 it reads u = 0 < 1 = d.

*Rounds.* Let v be the number formed by the digits of n at places ≥ k+1, Q the number formed by the quotient digits so far, and s the signed value of the buffer. Claim before the round for k: −d ≤ s < d, and v = dQ+s if s ≥ 0, v = dQ+s+d if s < 0. It holds after the load, with v = s = u and Q = 0. Let x = n[k], and s' = 2s+x−d if s ≥ 0, s' = 2s+x+d if s < 0.
- Range: for s ≥ 0, −d ≤ s' ≤ 2(d−1)+1−d = d−1. For s < 0, −d = −2d+d ≤ s' ≤ −2+1+d = d−1. So −d ≤ s' < d.
- Room: as d < 2^b, both s and s' are above −2^b and below 2^b. The sign is 1 exactly for the numbers below 0 among these, and two of them that agree modulo 2^B are equal.
- Sweep: it adds, column by column and modulo 2^B, the shifted digits with x at place 0, and d, or the digits of d turned over and 1, which is −d modulo 2^B. The digit lost by the shift at the top counts for 2^B, so it doesn't matter. Each digit is kept before it is overwritten. So the buffer holds s' modulo 2^B, and by "Room" its signed value is s'.
- Quotient: in both cases 2v+x = d(2Q)+s'+d. For s ≥ 0 that is 2dQ+2s+x, for s < 0 it is 2dQ+2s+x+2d. If s' ≥ 0, the digit is 1 and 2v+x = d(2Q+1)+s'. If s' < 0, it is 0 and 2v+x = d(2Q)+s'+d. This is the claim for k−1.

After the last round v = n. If s ≥ 0, then q = Q and r = s; if s < 0, then q = Q and r = s+d, and 0 ≤ r < d in both cases. As r < 2^b, the b columns of (iii) form r: what they drop counts for 2^b. This gives existence, 1 and 2.

*Widths.* Q has K digit places, so q < 2^K and bits(q) ≤ K. As r < d < 2^b, bits(r) ≤ b, and places 0..b−1 of the buffer hold all of r. Going down, the first digit 1 at place k gives the width k+1 of q; if there is none, the last place notes 1 = bits(0). Going up, the last digit 1 gives the width of r; if there is none, the note of place 0 stays, 1 = bits(0). So c ≤ 3+K+b = a+4 = R. The store then holds the digits of q and the places b−1..0 of the buffer those of r. The emission goes over all of these places and forms digits bits(q)−1..0 of q, digits bits(r)−1..0 of r, and three cells of the pair: c cells, at most one in one action.

*Count.* The size pass has B + K(B+1) + b actions, the emission R. With b = B−1 and R = K+b+3 that is
B + K(B+1) + b + R = KB + 2K + B + 2(B−1) + 3 = KB + 2K + 3B + 1 = N.
No number other than a and b enters, and no action depends on a digit for being carried out. The other summands a+b, R, T of w are not negative, so w ≥ N.

*Fields.* Let P = 2(a+b+2). Then p = bits(P) gives P < 2^p. As a,b ≥ 1, P ≥ 8, so p ≥ 4 and 2^p ≥ 16.

| # | Field | Largest value | Why below 2^p |
|---|---|---|---|
| 1 | round k, also the place in the store | K−1 ≤ a−1 | < P |
| 2 | place in the buffer, also in d; the cell of the pair in (iv) | max(b, 2) | < P |
| 3 | place in n | a−1 | < P |
| 4 | width noted for q (0: none yet) | K ≤ a | < P |
| 5 | width noted for r (0: none yet) | b | < P |
| 6 | number of cells formed | R = a+4 | a+4 < 2a+2b+4 = P |
| 7 | position in the schedule: 7 kinds of step (load, shift with subtract or add, quotient, remainder, copy of q, copy of r, pair) | 6 | < 16 |
| 8 | small state inside a sweep (below) | 15 | < 16 |

Field 8 holds what one step passes on, and what it has read:
- in a round: whether d is subtracted or added (2 values), the sum of the three digits (4 values), which stands for them once they are read, and the digit that the place had (2 values): 16 values. The next place gets of these the first, the carry and the kept digit;
- in the remainder: the sign (2 values) and the sum of the digit, d[i] and the carry (4 values);
- otherwise: one digit.

The sign stands in the buffer when a round or the remainder begins, and field 8 keeps it during the sweep. Each cursor's start value (B−1, K−1, a−1, b−1) is found from a and b, which stay with the operands. ∎

Outside T, each with its own bounded account, are the operands with their widths, the numbers of the price itself, W and C, and the record.

**Which constructions occur** for a ≥ b. If b = 1, then d = 1, q = n and r = 0, so c = a+4. If b ≥ 2, then c is never below max(5, a−b+4): c ≥ 3+1+1, and for a > b the quotient has at least a−b digits, since n ≥ 2^(a−1) and d < 2^b give n/d > 2^(a−b−1). Every number from max(5, a−b+4) to R occurs, but 7 for a = 3, b = 2. Write s = 2^(K−1) and t = 2^(b−1).
- K = 1. 5: n = d. 4+j for 2 ≤ j < b: d = t and r = 2^(j−1). b+4: n = t, d = t+1.
- K ≥ 2. K+3: d = 2t−1 with q = 1, r = 1 for K = 2, and with q = s−1, r = 0 for K ≥ 3; n has a digits, since for K ≥ 3 st−s−2t+1 = (s−2)(t−1)−1 ≥ 1. K+3+j for 1 ≤ j < b: d = t, q = s and r = 2^(j−1), so n = st+r. R = K+b+3 needs q ≥ s, r ≥ t and so d ≥ t+1: the least such n is s(t+1)+t, and it has a digits exactly if s+t < st. That fails only for s = t = 2, which is a = 3, b = 2. ∎

**The short division.** a < b gives n < 2^a ≤ 2^(b−1) ≤ d. So q = 0 and r = n are the one pair with n = dq+r and 0 ≤ r < d, and c = 3+bits(0)+bits(n) = a+4 = R. The schedule has a+1+3 = R actions for every such n and d, and γ = R, so w ≥ R covers them. The pass needs a place in n below a, the number of cells formed, at most R, and one digit. With P as above all are below P < 2^p, so three of the eight fields of T are enough. T stays 8p. ∎

The smallest case: 1 ÷ 2 has a = 1, b = 2, p = bits(10) = 4, R = 5, T = 32 and γ = 5, so w = 1+2+5+32+5 = 45 and c = 5.

## 3. What is not claimed

- **No time.** An action is a unit of the step schedule, not an instruction or a second.
- **No machine words.** The schedule works on binary digits. A build may divide by words, but the request, the payment and the recorded ranges must be those of E4.
- **The unit is an assumption.** One action takes in reading at most one digit of n and at most one of d, the changes of buffer, store and fields at one place, and at most one cell formed. Both operands are read in one action only at place 0 of a round, as a column of `add` reads both of its operands. If n[k] were fetched beforehand, by the quotient action of the round before, the schedule would need one action more, for its first round.
- **Nothing on the row for d = 0.** Its γ is 1 and doesn't count the three cells of the tuple, which R pays for.
