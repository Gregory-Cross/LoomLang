# My own schedules, frozen before 0389 was opened

Read before this page: edition 3 (E3-b), the pages ADD, SUB, COMPARE, MUL, BITWISE, SHIFT, DESIGN §15.6 and §15.12, and the draft of edition 4 with its price table. NOT read: any file of the branch dot/0389.

**The principle that I read out of edition 3** (INFERENCE). Work is w = α + R + T + γ, and only the widths decide it.
- α = a+b always, also where no digit is read (`compare` with different widths, SOURCE COMPARE.md). So α is a fee for the two operands and no count of reads.
- R is a bound on the result that the widths prove.
- T = 4p, four fields of p digits, also where fewer are used (`compare` and `sub` leave some idle).
- γ is what the schedule may need at these widths: for `add` two sweeps over m+1 columns, for `compare` 1+2m or 1.

I keep α and T as they are and look for R and γ: the least numbers that are enough for all digits of the given widths. t = min(a,b), m = max(a,b). One step visits one place.

| Operation | Size pass | Emission | R | γ, exact |
|---|---|---|---|---|
| and | from place t−1 down to the first 1, else to 0 | places 0..c−1 | t | **t+1** |
| or | none, the widths give c = m | m | m | **m** |
| xor, a ≠ b, or a = b = 1 | none, c = m | m | m | **m** |
| xor, a = b ≥ 2 | from place a−2 down (the top digits cancel) | places 0..c−1 | a−1 | **a** |
| shl | b digits of y; if a = 1 also the digit of x | y zeros and a digits, or one 0 | U+a, U = 2^b−1 | **b + [a=1] + R** |
| shr, b ≤ bits(a) | b digits of y | a−y digits, or one 0 | max(1, a−L), L = 2^(b−1), but 0 at b = 1 | **b + R** |
| shr, b > bits(a) | none, the widths prove y > a | one 0 | 1 | **1** |

**Why t+1 and not 2t** (INFERENCE, proof). Let the size pass start at place s−1. If it stops at place i, it has made s−i steps, and c = i+1 digits are written. Together s+1, whatever i is. This covers the zero result, i = 0. So and, or, xor cost the same number of steps for all numbers of the same widths. `add` can't do this: its carry comes from below, so its size pass must go up through all columns.

**Shifts** (INFERENCE). R steps of emission are reached at y = U for shl and y = L for shr. So no price from the widths alone can be lower in γ than the table. A lower price has to know y itself. DESIGN §15.12 has decided that a quote of a new price reads only sizes and recorded fields. So that is excluded, unless reading y is a priced event of its own.

**Fields.** and, or, xor need two (place, width of the result), shl and shr at most four. All fit into p digits.

**A single simple rule that I would accept in place of the exact one**: for and, or, xor γ = R+1, with R = t for and, and R = m for or and xor. It is exact for `and`. It is at most 1 too high for `or` and `xor` in γ, at most 2 in w (at equal widths, where the exact R of xor is a−1).

**Where the draft is higher than needed**: and, or, xor have γ = 2(m+1). For `and` with a mask of width 1 on a number of width m, that is 2m+2 steps for 2. shl has b+1+R, one too many if a ≥ 2. shr is exact.

**Check** (run): `own_schedule.py 8` steps through all numbers of widths up to 8 (shift amounts up to 7). Results are right, no price is too low and each γ is reached for every pair of widths. With γ or R lowered by one the check fails. Output in own_schedule.txt.
