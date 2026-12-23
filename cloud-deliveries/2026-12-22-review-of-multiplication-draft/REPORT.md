# Review of the draft for multiplication, division and bitwise operations

**Verdicts**

| Subject | Commit | Verdict |
|---|---|---|
| The draft | 6af04ac0 | **RETURN.** The mathematics, the page prices and the C functions are right. The text is not yet an edition: a later decision makes its naming rule false, and two careful readers would write different records in at least eight places. Repairs in part 2. |
| Dot 0243, multiply and divide | 16507b29 | **PASS WITH NITS**, for what it claims: proofs about values. **It has no C text**, and says so. It can't serve as a runtime. |
| Dot 0293, a fair price for division | 7c72695f | **PASS WITH NITS.** Its price is exact for its method and is the better of the two proposals. |

**Still open**
- The owner's answers, see [OWNER.md](OWNER.md): the digits in a record, the zero in n ÷ 0, the division price, one edition or two.
- After the repairs the draft needs a second reading. This review covers only the commits above.
- **NOT RUN:** the reference evaluator; any compiled Loom program; a 32-bit build; clang's address checker (not installed here); the pinned Windows compiler; the draft's 17 whole programs and 21 interrupted starts; its time measurements. The draft's own scripts and results were not used as evidence.

What I expected before reading is in [EXPECTATIONS.md](EXPECTATIONS.md), committed first.

## 1. What holds

- INFERENCE · **Results and prices.** The table in E4-c agrees with the pages, except for `p` (fault 4). My reading gives the same ending, request, payment, S, D and γ on all 207 uninterrupted starts with one operation (`checks/starts.py`).
- INFERENCE · **C functions of the draft.** 336,642 calls in each of four builds agree with Python: gcc with the address and undefined-behaviour checkers, clang with the undefined-behaviour checker, and both with -O3. So do the prices for all widths below 130 (`shl` amounts below 50) and at the edges of a machine word. The words touched lie in the reported ranges. All 17 faults planted in this file were noticed (`checks/c_test.py`).
- INFERENCE · **The division proof.** I followed it, and a second reader did so separately. The unusual step, one test of the estimate in place of a loop, is right. It was tried on all 1,294,494 steps in nine small settings (`checks/one_test.py`).

## 2. Faults of the draft, with the smallest repair

SOURCE for the first row is the task's statement of the owner's decision. ED is EDITION-DRAFT.md with its line.

| # | Fault | Smallest program | Repair (PROPOSED) |
|---|---|---|---|
| 1 | **Names.** ED 11 gives every zero one fixed name. By the decision a computed zero is value k. E3-c, taken over in silence, counts "only on committed misses" and lets "a hit" keep its old name. That is now false for all operations. `interned` (ED 125) can't be known once dead values are forgotten. Point 8's shared name for equal quotient and remainder falls too. | 8 ÷ 3: quotient 2, remainder 2 | Replace E3-c's counter for all of a4-pair. Every formed value takes the next number. A division numbers quotient, remainder, tuple, in this order. Chosen constants take none. Drop `interned` and `alias_of_staged_child`. Give the spelling of the name. |
| 2 | **The zero test.** ED 52 tests the divisor by its name. With fault 1 repaired this fails, even if the program has a constant 0. | 7 ÷ (5−5) | At width one, read a mark "is zero", recorded when the value was formed or admitted. DESIGN §15.12 allows a quote to use "fields already recorded by paid events". |
| 3 | **Reads of the emission are lost.** ED 125 drops `emission_digit_reads` and puts nothing in its place. SHIFT and BITWISE ask for the reads of each pass by slot, phase and range. A short division has no size pass, so its record shows no digit range at all. | 3 ÷ 4 | `digit_ranges` in Stage too, for all seven. |
| 4 | **`p`.** ED 36 gives one formula for every row, and the record prints `p`. The shifts use other formulas on SHIFT and in the draft's own cases (25 starts). | 0 shifted right by 0: 4 by the text, 3 by the case | Define `p` for the shifts. |
| 5 | **Sweeps of a division.** ED 110 has one range `divisor`. The cases, and the reference, have `compare` downwards and `subtract` upwards (18 starts). | 7 ÷ 3 | Choose one. I propose `compare`, then `subtract` if the quotient is not 0. |
| 6 | **The certified stop.** ED 95 asks for `R`, `T` and `gamma`, which this stop must not compute (ED 75). `deficits` is always `[null,null]`, although construction can be known to suffice. The page's symbolic work deficit has no place. Point 7 writes the end points 2^b out as numbers, while the page keeps them as expressions. | 1 shifted left by 4, W=1, C=100: D={0} | List the members of this quote. Second deficit = the exact one if D has one point. Add the symbolic work deficit. Take point 7's answer (b). |
| 7 | **Right shift without a size pass.** SHIFT demands that the record say so, and that c came from the headers. No spelling is given. | 1 shifted right by 2, C=0 | No SizePass line, and one named member with c, `headers` and `unreached`. |
| 8 | **Members by row.** ED 95 gives `K` and `L` to every division row. The cases and the reference leave them out for the divisor 0. `{1}` may be written as a set or an interval, and nothing says when two pieces of D are joined. | 7 ÷ 0; 1 shifted left by 2, C=2 | A table of members and set kinds for each row; join pieces only if they share a number. |

**Smaller points**
- ED 7 changes only E3-a. It should say that a4-pair is read as a3b-pair in E3-b to E3-e. For example, `meaning_manifest` is "only for a3b-pair".
- ED 133, "about 2^60": the C text has other, exact limits for each operation. Name those, or say plainly that the limit is the build's choice.
- **Owner page: "is v in S? about 244" is the cheapest case**, v = 99. For 100 vertices the price runs from 244 to 673, with mean 456. "Put a vertex into S, about 845" is near the dearest: 462 to 849.
- `nat_divmod` takes a missing scratch as "short row". 5 by 2 without scratch returns *true* with quotient 0 and remainder 5 (`checks/trap.c`). Pass the row, so that a failed allocation can't become a wrong number.
- Two comments are too strong. In `a4_price`, far more than "a few" products that would fit are refused. In `a4_nat.h`, "the widths that the result can have" is false for 5..R of a division: at widths (3,2), 7 never occurs.

## 3. Prices

INFERENCE, from `checks/prices.py`: each method carried out digit by digit on all pairs of numbers below 2^7 (shift amounts up to 40), with every action counted. "Covered" means that γ is at least the actions, with the reserved but unused subtractions included. The ratio in the last column is the whole price over the actions really done, except where it says "scheduled".

| Row | Is the work covered? | Price over actions done, at worst |
|---|---|---|
| mul | always, and γ is met exactly for every pair | 7 at 0·0; tends to 1 for long numbers |
| divmod, today's price, today's method | always | 3.53 at 0 ÷ 1 |
| divmod, today's price, short method | always | no bound: 205 times the scheduled actions at 256 by 256 digits |
| and, or, xor | always | no bound for `and`, since the length of the longer number is paid and not read; at most 11.5 seen for `or`, `xor` |
| shl | always | no bound for 0 shifted, since zero is seen only after payment |
| shr | always, γ met exactly for most pairs | no bound for large amounts of small width: 36 at 64 shifted by 64 |

INFERENCE · Every price is a function of the two widths alone, except the zero test and, for `shl`, the certificate, which also uses W. No machine word enters. A build enters only through the limits of ED 133.

**The two cheaper divisions.** Write B = b+1 and K = a−b+1, for a ≥ b.
- **Same method.** Both load the first b−1 digits at once and then make K rounds. This is right because a prefix of b−1 digits is below 2^(b−1) ≤ d, so its quotient digits are 0.
- **Not the same price.** The draft has γ = 8KB+2b+2R. Dot has N = 2B+2K(3B+1)+2b+3 = 6KB+2K+4B+1.
- With R = K+b+3 the draft's γ is 8KB+2K+4b+6 = 8KB+2K+4B+2. So **draft − Dot = 2KB+1 > 0, always.**
- **Dot covers the work.** One pass loads B places, makes K rounds of 3B+1 actions and visits b places of the remainder. Two passes and three tuple cells give exactly N. On all 10,796 pairs the counter met N exactly.
- **Dot is never dearer than today.** Today's γ minus N is 2KB+8B²−18B+3. For B = 2 it is 4K−1 > 0. For B ≥ 3, 8B²−18B > 0.
- **The draft's is dearer than today for the divisor 1.** Its γ minus today's is 2b−8(b−1)B, which is 2 at b = 1.
- **Dot is at most 64/23 ≈ 2.78 times its scheduled actions**, reached at a = b = 1. I followed the proof and it held for all widths up to 256. For long numbers the draft's price tends to 4/3 of Dot's.

PROPOSED · **Take Dot's price.** Change the page's schedule with it: at Dot's price today's method would not be covered (first at 2 ÷ 2: 53 actions for 33).

## 4. Dot 0243

- SOURCE · Its REPORT.md lists as missing: "No target C postimage", and any proof of the usual long division with estimated digits. So there was no C text to compile. I wrote its pseudocode as C (`checks/dot0243.c`) and tested that, and I tested the draft's C as the text that a runtime could use.
- INFERENCE · Every proof is right: the row invariant, the bound B²−1, uniqueness, the binary prefix, the one-word divisor and the width sets. The transcription passed 85,858 calls in each of the four builds, and its four planted faults were noticed.
- **Nits.** (1) Its product needs m+n words of storage, also for sizing; the page's column method, which the draft uses, does not. (2) The proof covers exact, fresh arrays only, as it says. *Smallest repair:* none for the proofs; rename the delivery, since its title promises a runtime.

## 5. Dot 0293

- INFERENCE · Formula, coverage and both ratios (64/23 and 64/19) are confirmed by my own count.
- **Nits.** (1) The "thirty cases" were not read. On CASES-DIVMOD-COMPARE.md only the pairs with a ≥ b and a positive divisor change: 7 ÷ 1 from 107 to 96, 7 ÷ 3 from 133 to 100, 7 ÷ 7 from 167 to 100, and the 81-digit number ÷ 8 from 3,649 to 2,756. (2) Its last section offers a price by words with a constant H that is never given; leave it out. (3) "Fair" is about counted actions, not time, as it says.

## 6. What the decision does to the four questions

- **Digits read:** not settled. The draft's limit of 167 digits is its own measurement, NOT RUN here. It is plausible: 2·167² = 55,778 entries of about 70 characters fill the 4,000,000 bytes that `a1_records.c` allows. The decision helps: a range can name its number as value k without doubt, and must be complete when written, since a dead value can't be asked later.
- **One name for zero:** settled against the draft for every computed zero. Left is the 0 in n ÷ 0, which nobody computes.
- **Division price:** not touched.
- **One edition or two:** changed. The bitwise operations no longer depend on the zero question, and the draft's reason for two profiles is weaker.

## Run again

`python3 -B prices.py`; `python3 -B one_test.py`; `python3 -B owner_numbers.py`; `python3 -B c_test.py PATH/a4_nat.c SCRATCH`; `python3 -B starts.py DRAFT_FOLDER`. The last two need the draft's branch unpacked outside the repository. Results are in `checks/RESULTS-*.txt`. Two subagents read the text and the proofs; I checked each finding used here against the sources.

Lessons: compare a specification's text with its own expected answers field by field; three of the eight faults (4, 5, 8) show up that way without running anything.

New ideas: write the record's members as one table for each row that a script can read, and make both the edition's text and its expected answers from it (editions); let the counting program for a price be part of the page, so that a new price comes with its method (evaluator pages).
