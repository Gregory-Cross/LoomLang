# 0407 · Seven operations in C: review

**Verdict: RETURN for the compiled programs of the next edition. The arithmetic is right.** I found no wrong answer, no index outside its room, no sum that runs over and no price too low. But the functions join size, room and digits in one call, so a caller can't keep the order of the evaluator. [nat7.patch](nat7.patch) separates them. For the builder: [FOR-THE-BUILDER.md](FOR-THE-BUILDER.md).

SOURCE: `nat7.c` and `nat7.h` of branch dot/0407, `m1_nat.c`, `a1_nat.c` and `arith` in `a1_runtime.c` at f2d9b048. Unless marked, statements are INFERENCE from my reading or my runs; outputs are in [RESULTS.txt](RESULTS.txt). I read PROOF.md after my own reading. a, b are the widths of x, y; a *digit* is binary; a *word* has 32 digits.

## 1. Reading

| Lines | Why it stays in its room, and why nothing runs over |
|---|---|
| `room` 5–12 | w ≥ 1, so (w−1)/32+1 can't run over. The bound PTRDIFF_MAX/4 comes before `calloc` |
| `get`, `set` 17–24 | `get` reads only below the width it is told; the shift is 0..31. Each `set` below has i < reserved width |
| `product` 29–42 | a > SIZE_MAX−b is refused before, so k < a+b fits. lo ≤ i ≤ hi gives i < a and k−i < b. The last column is empty. The carry stays ≤ min(a,b), so the sum is ≤ 2·min(a,b) ≤ a+b |
| `boolean` 51–63 | w starts at min or max of the widths, is ≥ 1 and stops at 1 |
| `amount` 68–77 | v > (SIZE_MAX−d)/2 is exactly the condition that 2v+d doesn't fit |
| `shift` 78–93 | left: n > SIZE_MAX−a is refused; i ≥ n gives i−n < a. Right: i < a−n gives i+n < a. b > bits(a) proves y ≥ 2^(b−1) > a |
| `pass` 97–133 | b = SIZE_MAX is refused, so B = b+1 fits; K = a−b+1 ≤ a. Load: i+K ≤ a−1. The shift goes down, so it reads place i−1 before writing it. s < y before each round, so 2s+1 < 2^B. u+2−v is 0..3 |

**Owner of the result.** The caller, after *true*. Until then everything is in local variables. Without room: product, logic and shifts have taken nothing yet; the division goes to `done`, which frees whichever of Q, R and the buffer exist (`free(NULL)` is allowed). The destinations stay empty and the operands unchanged. This was read, not provoked: no failure of memory was planted.

PROOF.md agrees with my reading. One comment is in the wrong place: line 70 speaks of the remainder of a division, inside `amount`.

## 2. Answers

`answers.py`, against Python: 84,977 calls in each of 8 builds (gcc 13.3 and clang 18.1; O0 to O3; all warnings as errors, also conversion and shadowing). **0 wrong.** Inputs: all pairs below 48; word borders to 161 digits in all pairs; lengths to 2,500 against 1 to 40; equal operands, also one number in both places; divisors with top word 2^31 and full lower words, where an estimate from the top words is too large; amounts 0, 31..33, whole words, a−1..a+1, and 2^64−1 to 2^2000.

INFERENCE. This division has no guess of a quotient digit: it finds one binary digit at a time by comparing. So that classical fault can't occur here.

NOT RUN: a machine with 32-digit `size_t` (only its bounds were read; no 32-bit library here), the pinned Windows compiler, compiled Loom programs, memory checkers.

## 3. Steps against price

A step is one turn of a loop over places. `steps.py` counts all pairs below 128 (amounts of `shl` below 20) and 1,200 longer ones.

| Function | Steps in digits | Price of the steps | Reached |
|---|---|---|---|
| product | 2(ab+a+b) | the same (draft of edition 4) | always |
| division, a ≥ b | 2(B+K(3B+1)+b) − 2B·(digits 0 of q) | the same + 3 for the pair, which the caller forms (0293) | all but these 3 |
| division, a < b | copies words, at most a | 2(a+4); the review of prices says a+4 is enough | no |
| **division by 0** | **copies words, at most a** | **1** | **above, see fault 3** |
| and, or, xor | s+1, s = min or max of the widths | s+1 in the review of prices, 2(max+1) in the draft | always, for s+1 |
| shl | b + width of the result, [+1 if a = 1] | b+1+a+2^b−1 | with [a = 1] |
| shr | b + width of the result; 1 if far | the same with the least amount of width b | yes |

Not in these counts: finding the width of an operand from its top word (up to 32 turns; the header has it), clearing the new words, bits(a).

## 4. Faults, each with its smallest example

1. **Room is taken before anybody can ask for the price of the result.** 1·1 with construction 0: the evaluator refuses after the size pass, `n7_mul` has already taken a word and written 1. With `shl`, 1 shifted by 2^33 takes 1 GiB before the caller knows a width.
2. **One *false* for three different things.** `n7_shl` of 1 by 2^62 (no memory) and by 2^64 (width no machine number) answer the same; so does a destination in use. The runtime needs "stop as host", "limit of the build" and "fault".
3. **n divided by 0 copies n.** 2^40 / 0 costs 1 step and 3 cells, but a new number of 41 digits is made. The edition hands on the operand itself. The author's INTEGRATE.md says so; the function does it nevertheless.
4. **The buffer of a division is invisible.** Its b+1 digits are the B in the price; they are taken and freed inside.
5. **Small.** Each call reads the top words for the widths, before any work is held; the header has them. `shr` of 2 by 1 looks at the digits of 2 (is it zero?) while the size is found; the draft lists only the amount there. 0·2^32: the second pass reads all 33 digits of 2^32, the draft lists one.

## 5. The patch

`nat7.patch` applies with `patch -p1` in a folder with the two delivered files. It keeps the schedules. It has a size function and an emission for each operation, takes widths from the caller and asks for no memory. It passes the same answers and step counts, and 3,968 right and wrong calls. One wrong call can't be recognized without extra reads: too small a width told to `and` with a ≠ b or `xor` with a = b. The header says so. My first version accepted also visible ones; the check found it.

## 6. A better candidate exists already

SOURCE: branch claude/cloud-2026-12-22-bitwise-in-the-evaluator, `text/runtime/a4_nat.c`. It has the separation, the prices, the certificate for long shifts and the ranges for the record, and works by words. INFERENCE: on 18,763 random cases its product, division, and, or, xor equal those of the patched nat7. On this machine:

| | nat7, by digits | a4_nat, by words |
|---|---:|---:|
| product, 4096 × 4096 digits | 68 ms | 0.03 ms |
| division, 8192 by 4096 | 421 ms | 0.06 ms |

Its open fault from the last review is still there: `nat_shl` of 5 with a wrongly told shift (width 1, amount 0) answers *true*. PROPOSED: build a4_nat.c with that repair, and keep the patched nat7 as the independent second computation in its tests.
