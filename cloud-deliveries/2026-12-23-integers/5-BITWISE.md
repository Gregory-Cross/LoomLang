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

2^k itself is `shl` of 1 and k. The program `bits` in [programs](programs/README.md) does the first, second and fourth of these.

**When the numbers are long** a division is dear, since its price goes with the product of the lengths. Then the program goes by u = −1 − z. For z < 0 this is a natural, and its digits are those of z turned round:

- low k digits: `ones xor (u and ones)` with ones = 2^k − 1
- shift right by k, rounding down: −1 − (u `shr` k)

Both use only `isub` and operations of edition 4 on naturals.

| Input, k | By division | By u | Without integers at all |
|---|---|---|---|
| −13, 2 | 351 work | 315 | 295 |
| −3^40, 20 | 7,929 | 1,494 | 1,398 |
| −3^160, 100 | 102,068 | 5,085 | 4,791 |

SOURCE: measured, [programs/answers.json](programs/answers.json). So nobody needs a shift of negatives, neither for what it can do nor for its price.

**Why not the usual meaning,** where a negative number has endless ones in front? `and` of two negatives would then be a negative whose digits are not the digits combined, but those of x−1 and y−1 combined, and one more. Each operation would split into four rows by the signs. That is a lot of rules for no program.

NOT RUN: `and`, `or`, `xor` of two negatives by way of u, and a build of any signed bitwise operation.
