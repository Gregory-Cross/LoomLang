# Review of the prices of the binary operations, and of four results on the language

## Verdicts

| Result | Verdict | In one sentence |
|---|---|---|
| 0389, prices | **RETURN** for the two price lists. The step counts pass | Nothing is too low, but the new operand rule brings a second principle. Smallest example: 1 shifted right by 2 costs 2, and the same shift refused for a wrong kind costs 4 |
| 0381, uses | **PASS WITH NITS** | The numbers are right. The large gains compare with a slow way without the operations: packing gains ×4.5 and not ×117 |
| 0387, price and time | **PASS WITH NITS** | 7d+2 is exact for a one-bit input. The strongest case is missing: a shared tree in the input prints 14.7 MB for [2,0] |
| 0377, where names end | **RETURN**, small repair attached | The rule, the proof's equations and the text marks hold. The JSON marks lose some. Smallest example: `main(p) = let l = 0 in l` has no end for p |
| 0365, detours | **PASS WITH NITS** | The ledger is true and the saving follows by arithmetic. But 28.5 % falls to 13.7 % against a better multiplication in edition 3, and to 0.6 % without one program |
| Draft: product and division | **PASS WITH NITS** | Same principle. Only the short division (a < b) pays its steps twice: 1 ÷ 2 needs 5 and pays 10 |

**For the owner:** [OWNER.md](OWNER.md), one page.

## Still open

1. *Owner:* which price list. My lean: the draft with one change, the steps of `and`, `or`, `xor` become R+1 instead of 2(m+1).
2. *Owner:* halve the steps of the short division? My lean: yes.
3. *Owner, less urgent:* a row of its own for 0 shifted left. Today 0 shifted by a number of 64 digits asks for more than 2^64 work.
4. *Owner of DESIGN §15.13:* the last record can grow exponentially with the work paid, or with the size of the start. Either it is streamed, or the memory bound needs a term for it (INFERENCE, 0387-price-and-time/REVIEW.md, F5).
5. *Whoever takes a price change:* new expected records, refusals at the new prices, the compiled side. All NOT RUN here.

## 0389, the prices

[Review](0389-prices/REVIEW.md) · [my schedules, pushed before I opened the proposal](0389-prices/OWN-SCHEDULE.md)

- **Same count, found twice.** For `and`, `or`, `xor` the size pass comes down to the first 1 and the emission goes up from place 0. Together they make R+1 steps, whatever the digits. For the shifts we agree too. Where we differ by one (`or`, `xor`), the author is right, since `add` also makes a size pass where the widths fix the result.
- **Too low anywhere? No.** All numbers of widths 1 to 8 (`shl`: amounts to width 7), five lists, every step carried out; the rest is proved. All 2,880 rows of the author's grid and the savings of all 2,040 runs agree with my own code.
- **The fault.** Edition 3 and the draft pay for both widths in every operation on two numbers, also where nothing is read. 0389 stops that for `and` and `shr` only. Then `shr(1,y)` becomes a zero test for 27 where `compare` costs 1077 (y of 1024 digits). The author does name the point as a decision for the owner.
- **Three lists and a fourth.** On the six programs of 0381 the exact list saves 16.6 %, the simple one 7.6 %, the draft with one change 9.3 %, without a second principle.

| Judged by | Draft | Exact | Simple | Draft with one change |
|---|---|---|---|---|
| Truth of the steps | twice too many for `and`, `or`, `xor` | exact | twice too many | exact or 1 more |
| Easy to remember | yes | no: own operand rule and own p | no: own operand rule | yes |
| What writers will do | avoid masks without a reason | use a shift as zero test | the same | nothing odd found |

## The four results: what can be relied on

**0381** ([review](0381-uses/REVIEW.md)). Reliable: every count and price, 4,080 of 4,080 runs rebuilt. Not reliable: a ratio as the worth of an operation, and the order "AND/OR, shifts, XOR". Is each operation worth having? (PROPOSED, factors without it at widths 8, 64, 512.)
- `shr` ×5.8, ×40, ×367 and `shl` ×2.5, ×13, ×101 (by half the width): yes, the loss grows with the width.
- `and`: yes. While `or` or `xor` stays, it costs ×3 to do without it. Without all three the loss grows.
- `or`: ×3 at every width. Keep it for clearness.
- `xor`: ×3 at every width, and nothing where `or` and `and` are formed anyway. The first to leave out.

**0387** ([review](0387-price-and-time/REVIEW.md)). Reliable: prices, sizes and contents of the records; they follow from edition 3. Not reliable: the ranking of three worst cases, which mostly measures the start of the process, and every time as a statement about the language. Three measurements repeated, and all 15 completed records are equal to the byte. Places the author missed: the tree in the input, the arguments of an unmatched call printed in full, one fixed program that pays [986,114] and prints 8.3 MB, the start repeated in every line, nested subjects at a stop. SOURCE: the doubling itself was already in the last review of multiplication.

**0377** ([review](0377-names/REVIEW.md)). Reliable: both rules, the table of 3,000 programs, the example of the rewrite, the annotated text apart from marks at an `else` that isn't there. Not reliable: the JSON marks, the marked model for every program, and the mark counts of section 5. Ten programs by hand: the draft's rule agrees on 10, the text marks on 9, the JSON marks on 7. One of the ten had to be replaced, and its replacement was not blind. I ran the author's `mark.py` on the smallest cases, before and after the patch.

**0365** ([review](0365-detours/REVIEW.md)). Reliable: all totals; all 40 starts replay at every site in two evaluators. Not reliable: 28.5 % as an expected gain, and the ranks as an order of benefit. Two detours are missing that edition 3 can already avoid: equal arms written several times (35 % of the written sites, `else` cures it) and 0/1 answers compared with 1 again (6.1 % of the work, `truth` cures it).

## Corrections, as patches

| Patch | Applies to |
|---|---|
| 0389-prices/patches/1 and 2 | the draft's EDITION.md at 6ff70a23, in this order: steps of the bitwise operations; short division |
| 0389-prices/patches/3 | `program.ml` after the draft's four patches: one line, then `move_pins.py` |
| 0389-prices/patches/4 | the draft's text after the author's TEXT.patch: a sentence which that patch makes false |
| 0381-uses/*.patch, 0387-price-and-time, 0377-names and 0365-detours/corrections.patch | the authors' folders. Their output hashes must then be made anew |

All apply cleanly in scratch copies.

## How it was done

One reader for each of the four other results, apart from the others. I did 0389, product and division and the owner's page myself. I repeated one decisive point of 0387, 0377 and 0365 with a script of my own (`lead_check.py`, `run_mark.py`); of 0381 I read the review and tried its patches. Each check was seen to fail with a planted fault. Three were not: `memory.py` in 0387, and my own `lead_check.py` in 0387 and in 0365. They count as observations.
The one-line change was built into the draft's evaluator. 78 quotes on the draft's own starts change in gamma alone, and suite b14 keeps its bound capture.

**NOT RUN:** compiled programs; patch 2 in an evaluator; new records and refusals at new prices; `mul` in the replay of 0365 (its price is computed); the changed evaluator of 0387, which is not in its branch. What each reader left out stands in the reviews.

Lessons: count your own steps before opening a proposal, and then compare the price of an operation done with the price of the same operation refused; that finds a second principle at once.
New ideas: (1) a check for every edition that no row costs less than its wrong kind (editions); (2) a gain from a new operation should be measured against a rebuilt best way without it, by someone else (cards for Dot); (3) a check of clones that names public branches not yet fetched before a source is called missing (team tools); (4) an adviser that points out equal arms and 0/1 answers compared again (playground, SkeinLab).
