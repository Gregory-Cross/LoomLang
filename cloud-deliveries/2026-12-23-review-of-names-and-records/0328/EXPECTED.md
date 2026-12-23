# Written before opening the author's proof, checks and measurements

Let B = 2^30, D = 10^9; x has k limbs, top limb not zero.

1. Invariant. After the outer loop has consumed the top m limbs (m >= 1), the first `used` cells are the base-D digits,
   low digit first, of V_m = floor(x / B^(k-m)), each in 0..D-1, and the highest one is not zero.
   Step: the inner loop writes V_m*B + limb. If the final carry is 0 the length stays, and V_(m+1) >= V_m keeps the top digit
   nonzero. Otherwise the last digit pushed is a carry in 1..D-1.
2. Largest intermediate. Carry in is at most B-1 at first; v <= (D-1)*B + (B-1) = D*B - 1 = 1073741823999999999, so the
   carry out is at most B-1 again. max_int = 4611686018427387903, so there is room by a factor above 4.
3. Pushes. The carry after the inner loop is below B < 2*D: at most two pushes per limb (two are possible, as B > D).
4. Capacity. `used` = u means D^(u-1) <= V_m < B^m. For m = 1, u <= 2. For m >= 2, u <= 1 + 30 m log10(2) / 9 < 1 + 1.0035 m <= 2m.
   So 2k cells suffice, and nearly half stay unused.
5. Text. First chunk without padding, others with nine digits: no leading zero, zero handled before.
6. A value that breaks the invariant (all limbs zero, five or more of them) gives "" in the new writer and "0" in the old.
   It must be shown that no caller can build one.
7. Four-limb bound: a speed choice, not a correctness one. The new loop should be right for every k >= 1. A 120-bit number takes the old
   branch and a 121-bit number the new one.
8. Speed: both are quadratic with about k^2/2 steps. The gain should be a constant factor (division by a constant, no fresh arrays).
9. No record byte may change, and all suite digests stay. Other pins of nat.ml: scope-rules.json (source gate), five
   edition*.json files and baseline5.txt of the written-order tool hold the old digest. I expect the gate rules to need a new digest,
   and past-edition files to be history.
