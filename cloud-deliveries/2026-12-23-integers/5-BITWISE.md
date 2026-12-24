# Bitwise operations on negative numbers

**None.** PROPOSED. `shl`, `shr`, `and`, `or`, `xor` keep to naturals, and a negative operand is a wrong kind. We found no program that needs more.

SOURCE: the drafts leave them out too. `docs/spec/GAPS-EVALUATOR.md:102`: "No ordinary none fallback, cap, signed shift, rotation or complement is added."

**What people want them for,** and what does it here:

| Wanted for a negative x | Here |
|---|---|
| the lowest k digits, x mod 2^k | remainder of `idivmod` by 2^k. It is never negative, so it is the one that is wanted |
| shift right, rounding down | quotient of `idivmod` by 2^k. With 0 ≤ r < 2^k the quotient is ⌊x/2^k⌋ |
| shift left | `imul` by 2^k |
| is x odd? | remainder by 2 |
| −1−x, "all digits turned" | `isub` of −1 and x |

2^k itself is `shl` of 1 and k. [programs](programs/README.md) has it as a program that ran: `bits`.

**The price.** A division costs about 6ab steps where a shift needs a. For 2^k that is dear if k is large. If a program ever does this in its inner loop, a shift of negatives rounding down is the one to add first: magnitude, shift, and one more if a digit 1 fell out. Its count would be that of `shr` plus one pass with a carry.

**Why not the usual meaning,** where a negative number has endless ones in front? `and` of two negatives would then be a negative whose digits are not the digits combined, but those of x−1 and y−1 combined, and one more. Each operation would split into four rows by the signs. That is a lot of rules for no program.

NOT RUN: a price or a build for any of these.
