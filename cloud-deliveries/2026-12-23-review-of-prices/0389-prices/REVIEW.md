# 0389 · A price for the digits really read: review

**Verdict: RETURN for the two price lists. The counting under them is right and can be relied on.** No price is too low for any pair of numbers, neither in the draft nor in 0389. What fails is the new rule for the operands.

My own schedules were written, checked and pushed (commit e0a51e7) before the branch was opened: [OWN-SCHEDULE.md](OWN-SCHEDULE.md).

## 1. The fault

SOURCE. In edition 3 every operation on two numbers pays a+b for its operands, whether it reads digits or not. `compare` of different widths "reads no digits" (E3-b) and pays a+b+3+4p+1. DESIGN §15.6 says: "A natural's argument part is its bit length". The same holds in the draft for `mul`, for all three rows of `divmod` and for every wrong kind.

0389 pays instead for the different digits that are read, and only in `and` and `shr`: α = 2t, b+max(0,a−L), and 0 for the far shift. The exact list also has its own narrower p for all five. A reader then finds two principles side by side.

INFERENCE, by `check_prices.py`:

- **Doing the work costs less than refusing it.** Smallest example: 1 shifted right by 2 costs 2. The same shift with ⟨⟩ in place of the 1 costs 1+2+1 = 4. The exact list has 1,515 such pairs of widths up to 40 (`shl`: amount up to 7), the simple list 722. The draft has none, and neither has the list I propose.
- **A trick for writers.** `shr(1,y)` is 1 if y = 0 and else 0. For y of 1024 digits, `compare(y,0)` costs 1077. `shr(1,y)`, a literal 0 and `compare` of the small result cost 27 with the exact list and 39 with the simple one. Everybody would learn to write the zero test this way. With a+b kept it costs 1064, so the trick brings nothing worth having.

The author says openly that α is a decision for the owner and names a version that keeps a+b. So the fault is in what is recommended, not in what is claimed.

## 2. Where we differ, and who is right

| | Mine, before opening | Author, exact | Who is right |
|---|---|---|---|
| `and`, steps | t+1 | t+1 | same, found independently |
| `or`, steps | m | m+1 | author. I left the size pass out. `add` makes it also where the widths fix the result |
| `xor`, steps | m, or a if a = b ≥ 2 | m+1 | author, for the same reason |
| `xor`, room at a = b ≥ 2 | a−1 | a−1 | same. I would still keep m, for one rule and at a price of 1 |
| `shl`, `shr`, steps | b+[a=1]+R, b+R, 1 | the same | same |
| operands | a+b | 2t, b+max(0,a−L), 0 | a+b, see 1 |
| working space | four fields of p = bits(2(a+b+2)) | narrower p; 0 for the far shift | the wide p, as in `add`, `sub` and `compare` |

**Too low anywhere?** No.
- *Complete search.* All numbers of widths 1 to 8, 65,536 pairs for each operation (`shl` 32,768, amounts up to 7), five lists. Carried out digit by digit: result, room, steps, different digits read, size of the fields. Even if each single reading and each writing is counted as one step, no list is too low.
- *Proof for all widths.* and, or, xor: with s = R in the draft's sense (t or m), the size pass from place s−1 to the first 1 at place i takes s−i steps and the emission i+1, together s+1. No digit of the result lies above s. shl: b amount digits, one zero test only if a = 1, at most a+U digits written. shr near: b ≤ bits(a), so L ≤ a, the amount is at least L, and at most max(1,a−L) digits are written. shr far: y ≥ 2^(b−1) ≥ 2^bits(a) > a, so the result is 0. Fields hold at most max(U, R, t), which is below 2^p in each list.
- *Reached.* The exact R, steps and digits are each reached at every pair of widths searched. So no price made from the widths alone could count fewer steps for these schedules.

## 3. The author's numbers

Repeated with my own code: all 2,880 rows of the grid; the largest ratios draft/exact; the order draft ≥ simple ≥ exact (all widths to 400); the savings in each of the 2,040 runs, 16.59 % and 7.60 %. SOURCE for the runs: the author's totals; I recomputed only the events with the five operations, the rest of a run does not change.

**Nits**
- `TEXT.patch` leaves the sentence "All rows but `divmod.funded` have the price of their page". With the patch it is false. Repair: [patches/4](patches/4-after-TEXT-patch-of-0389.patch).
- It also writes α into the column of R. A column of its own would be read rightly.
- The title says "digits really read", yet α counts *different* digits. `and` reads 2(t+1) digits, not 2t. The report says so, the title misleads.

## 4. One principle: what I propose

PROPOSED. Leave the draft as it is and change one thing: **the steps of `and`, `or`, `xor` are R+1 instead of 2(m+1).** Then for every operation on two numbers

> work = both widths + room for the result + working space + the steps that suffice for these widths.

| widths a, b | draft | author exact | author simple | one principle |
|---|---:|---:|---:|---:|
| and 1024, 1 | 3124 | 13 | 19 | 1076 |
| and 1024, 512 | 4146 | 2089 | 2606 | 2609 |
| or 1024, 1024 | 5174 | 4141 | 5170 | 4149 |
| xor 8, 8 | 66 | 48 | 62 | 57 |
| shr 1024, 1024 | 2098 | 2 | 50 | 2098 |
| shr 1024, 4 | 3112 | 3100 | 3104 | 3112 |
| shl 64, 4 | 263 | 258 | 263 | 263 |
| six programs of 0381 | 3,450,424 | 2,877,906 | 3,188,233 | 3,129,004 |
| | | −16.59 % | −7.60 % | −9.32 % |

INFERENCE. The proposal is cheaper than the author's simple list on these programs and needs no new meaning of α. Its weak side is a small mask on a long number: 1076 against 13. That is the price of `compare` for the same widths, 1078, and has the same reason.

*Honesty about edition 3* (SOURCE and INFERENCE). Its steps are not all exact: `sub` pays 2(m+1) where 2m would do, and `compare` pays 2 for each pair of digits where `add` pays 1. What it has in common is the four parts, from the widths alone, never too low. That is the principle meant here.

**Run.** The change is one line in the draft's evaluator ([patches/3](patches/3-evaluator-bitwise-steps.patch)). Both builds pass suite b14 with the bound capture. On the draft's own starts, 78 quotes of the three operations agree in every member but gamma, which goes from 2(m+1) to R+1. With the draft's build in both places the check fails, as it must. NOT RUN: compiled programs, new expected records, the refusals at the new prices.

## 5. Product and division

`check_products.py`, all numbers of widths to 7, every step carried out.

| Row | Both widths, room, fields | Steps | Result |
|---|---|---|---|
| `mul` | yes, 8 fields | 2(ab+R) | exact for a, b ≥ 2; 1 too many if a factor has width 1. Leave it |
| `divmod`, a ≥ b | yes, 8 fields and the buffer | N | exact, reached at every pair of widths |
| `divmod`, a < b | yes, 8 fields | 2R | **double.** It has no size pass, and R = a+4 steps suffice. Smallest: 1 ÷ 2 needs 5 and pays 10 |
| `divmod`, y = 0 | both widths, 3 cells, no fields | 1 | fine; the only row without working space |

None is too low, and none is cheaper than its wrong kind. The short division is the one row that departs from the principle: it pays for a pass that the draft itself says does not exist. At widths 1024 and 1025 it pays 5237 instead of 4209. Repair, text only: [patches/2](patches/2-draft-division-short.patch). NOT RUN in the evaluator.

## 6. A question that also closes with the adoption

PROPOSED, no part of my lean. In the draft 0 shifted left by a number of 64 digits asks for more than 2^64 work, and the result is 0. The draft's header has a zero mark, and `divmod` already uses it to choose its row. A row `shl.zero` could do the same. The owner chose the quote from the widths before the zero mark was there. Smallest example: 0 shifted left by 2 pays 30.

## 7. How to repeat

`own_schedule.py 8`; `check_prices.py REPLAY.jsonl GRID.jsonl` with the two files unpacked from the author's LOGS; `check_products.py`; `run_both.py DRAFT_REF ONE_REF STARTS`. Planted faults, each caught: a step too few, R too small, one operand digit too few, the order of the lists, half the steps of the short division. Outputs are beside the scripts. Patches 1 and 2 apply in this order to the draft at 6ff70a23, patch 3 to `program.ml` after the draft's four patches (then `move_pins.py`), patch 4 after the author's.
