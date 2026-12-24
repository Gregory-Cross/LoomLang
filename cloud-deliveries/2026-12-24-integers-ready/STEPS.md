# The steps that the prices count

**PROPOSED.** Part of the rules, beside [PAGE.md](PAGE.md), whose words and letters it uses. For numbers ≥ 0 these are the steps of edition 4 (SOURCE: `E4/DIVISION-PRICE.md`). A *step* is the work at one place: it reads at most one digit of x and one of y, changes the working cells of one place, forms at most one digit, and moves on. x′ and y′ are the places of x and y; x[i] is digit i of x′, and 0 beyond its width. ⊕ turns a digit over if the bit beside it is 1.

**The one fact behind everything.** Turning over all digits of n, the endless zeros in front too, gives −1−n. So a number with mark s has the digits x[i]⊕s, and a step can turn a digit over while it reads it. This costs no step.

**Why the marks cost nothing extra to know.** They stand in the headers, like the zero mark of E4.

## Sum and difference: γ = 2(m+1)

Let t* = t for `add`, 1−t for `minus` and `sub`. The carry begins as 0 for `add`, 1 for the others.
1. *Size pass,* places 0 to m, m+1 steps. Step i adds x[i]⊕s, y[i]⊕t* and the carry; the low digit is digit i of the result, the high one the next carry. If the digit differs from the one before, note i.
   The result's mark is s if s = t*, else the digit of place m. Its width is the note, or m+1 if the digit of place m isn't the mark, but at least 1.
2. *Emission,* places 0 to m again, m+1 steps: the same digits, each turned over by the mark, are formed while the place is below the width.

`sub` with a result below 0: the emission forms the one digit 0.
*Right:* with s = t* the two numbers lie on the same side, so the sum has their mark (the 1 of a difference doesn't lead across: x ≤ −1 and −1−y ≤ −1 give x−y ≤ −1). With s ≠ t* it lies between −2^m and 2^m − 1, so place m already shows the mark. ∎

## Comparison: γ = 1, or 1+2m

Marks that differ decide, and so do widths; both stand in the headers. Else the digits are compared from the highest down, as in E3. Below 0 every answer by width or digit is reversed, since a greater place means a smaller number.

## Product: γ = ab + sb + ta + 2R

|x| = x′+s and |y| = y′+t, so |x|·|y| = x′y′ + s·y′ + t·x′ + st. The result's mark v is 1 if s ≠ t, but 0 if a factor is 0, which its header shows. The place of the result is |x|·|y| − v.
1. *Size pass,* columns 0 to R−1. The carry begins as st − v, so 1, 0 or −1. Column k adds the products x[i]·y[k−i] (ab steps in all), y[k] if s = 1 (b steps in all), x[k] if t = 1 (a steps in all). Then one step closes the column: it keeps the low digit, notes the place if it is 1, and hands on the rest as carry (R steps in all).
2. *Emission,* R steps: the kept digits are formed.

*Room:* |x|·|y| ≤ 2^a·2^b, and only two factors below 0 can reach it; so R = a+b+st places are enough. A column's sum with its carry is never below −1 and stays below 2(a+b+2) < 2^p. ∎

## Division

y ≠ 0, d = |y| = y′+t.

**a < b, x ≥ 0** (`divmod.short`): E4's a+4 steps. q = 0, r = x.

**a < b, x < 0** (`divmod.short-integer`): γ = b + R. Then |x| ≤ d, q = −1 for y > 0 and 1 for y < 0, r = d − |x| = d − 1 − x′.
1. b steps, places 0 to b−1: add y[i], x[i] turned over and the carry, which begins as t. Keep the digit; note the place if it is 1. The carry out of the last place is dropped.
2. R = b+4 steps: the b digits of r, the one digit of q, three cells of the pair.

**a ≥ b** (`divmod.funded`, `divmod.integer`): γ = B + K(B+1) + b + tK′ + R. B = b+1 cells of the buffer, K = a−b+1 rounds. x′ is divided by d without restoring, one digit of the quotient a round.
1. *Load,* B steps: the b−1 highest digits of x′ go into the buffer, 0 into its two highest places.
2. *K rounds* of B+1 steps, as in E4. A round shifts the next digit of x′ in and subtracts d if the buffer isn't below 0, else adds it. Adding d is adding y′ with first carry t; subtracting it is adding y′ turned over with first carry 1−t. The last step of a round notes the quotient's digit.
3. *Remainder,* b steps, one sweep up. Let z be the number in the buffer, −d ≤ z < d, and r′ the remainder of x′, so z or z+d. For x ≥ 0, r = r′: copy, or add d. For x < 0, r = d−1−r′: that is −1−z if z < 0, so turn over; else d−1−z, so add d and z turned over. The width of r is noted.
4. *Quotient,* only if y < 0: one sweep up over the K′ places kept. x′ = d·q′ + r′ gives q = q′ if x, y ≥ 0; −1−q′ if only x < 0, which is place q′ in the other row and needs no step; −q′ if only y < 0, so subtract 1 for its place, or leave 0; q′+1 if both are below 0, so add 1. The width is noted.
5. *Emission,* R = K′+b+3 steps: the digits of q and r and three cells of the pair.

*Right:* for x < 0, x = −1 − dq′ − r′ = d(−1−q′) + (d−1−r′), and 0 ≤ d−1−r′ < d. With y = −d the quotient changes its sign: that is step 4. *Room:* d ≤ 2^b, so −2^b ≤ z < 2^b fits into B places. After the load z < 2^(b−1) ≤ d. q′ < 2^K, so q′+1 needs at most K+1 places, and it is needed only if both are below 0: K′ = K+st. The fields are those of E4; the number of cells formed, at most a+5, is below 2(a+b+2). ∎

**Division by 0:** E4's price, γ = 1.

## Digit operations: γ = R+1

The mark v of the result is the operation on the marks s and t. Digit i of its place is the operation on x[i]⊕s and y[i]⊕t, turned over by v. The size pass goes down from place R−1 to the highest digit 1 of the place, the emission up from 0 to it: R+1 steps.
*Room:* beyond R every such digit is 0. `and` with x ≥ 0: x[i] = 0 from place a on. `and` with both below 0 is `or` of the places turned over; the rest likewise. ∎

## Shifts: γ = b+R+t

1. b steps read the amount y′ from the highest digit down. If y < 0, one step more adds 1.
2. R steps for at most R digits of the result. To the left: k digits s, then the digits of x′. For x = −1 only the k ones, since −2^k has place 2^k − 1, or one digit 0 if k = 0; no digit of x is read. To the right: the digits of x′ from place k on; if there are none, one digit 0.

*Right:* x·2^k with x = −1−x′ is −1 − (x′·2^k + 2^k − 1), and ⌊(−1−x′)/2^k⌋ = −1 − ⌊x′/2^k⌋. ∎

## What was run

SOURCE: [steps.py](model/steps.py) carries out these steps for all pairs from −64 to 63 and longer random ones, up to 130 digits: result, count of steps, digits read and room agree with the page in every case ([steps.txt](model/steps.txt)). With a planted change it reports a difference ([faults.txt](model/faults.txt)). That a step is one unit is an assumption, as in E4. It is no claim about time.
