# 0301 · Paid width against finished width: review

Proposed verdict: **RETURN**, for one exact fault with a small repair. The comparison itself is right and I found no healthy run that it changes. But the line as delivered breaks 16 rows of the repository's own frozen controls, and the packet does not say so. With the repair below (`arith-width-R1.patch`, PROPOSED) it would be PASS WITH NITS as a partial guard.

R = compiler/m2/runtime/a1_runtime.c at 724fd4f. N = a1_nat.c beside it. All runs: Linux, gcc, the shim headers, the emitter of the repository; they are not runs of the pinned Windows build. "run" names the log in this folder.

## The fault

**F1 (SOURCE, run controls.log).** Five plants that live in the same file need a wrong paid record, and the check stops the run before that record: `A1_PLANT_A1`, `A2`, `A3` (N:85, 104, 96) and `A1_PLANT_A16_ROUND`, `A16_COUNT` (R:1244, 1247). Their rows in `compiler/m2/frozen/A1/batch-A/CONTROLS.json` say "required mismatch against healthy stream", and `a1_compare.py:38–51, 67–92` and `detector` (line 93) look for the wrong record itself.

| Control / start | Before | With the check |
|---|---|---|
| A1/AW01, A1/AW03, A2/AW05, A3/AG14 | exit 0, 6 records, detected as planned | exit 2, 3 records, `digit width`, detector raises "missing event" |
| A16/SZ2, A16/SZ4, A16/MIX4, A16/AW14 | the same | the same |

Eight variants, two observers each: 16 of 174 planted rows. The other 158 do not change. (Two of them, IX0Lx, are outside what my judge can name; their runs are equal.) A3/AW11 stays (the wrong digits have the right width); A16/SZ1 and SZ3 stay (they stop at the construction test); A4, A5, A6, A13, A14, A17, A18, IX0*, IN1, PH1, NM1x, the call twins and the growth plants stay.

**Smallest repair (PROPOSED, run controls-repaired.log).** Switch the line off under these five plants. `arith-width-R1.patch` does that: 174 of 174 rows as before. It applies at both bases. The production image and every healthy image keep the check. The other way, new frozen expectations for 8 variants, costs more and loses the test that the *stream comparison* finds these faults. The check itself then needs one new planted row of its own, with an expected `digit width`; none exists.

## What holds

1. **Healthy runs (run healthy.log).** 5,242 pairs of runs, without and with the check: equal exit, stdout, stderr and live line in all. 5,232 of them also equal the evaluator byte for byte. The other 10 (depth controls DC-ordinary, DC3, DC7, SJ4, and MR-schedule) differ from the evaluator equally with and without the check. Sets: editions 1, 2 and 3 with the frozen A-1 and E2 starts; 3,550 runs of my panel (0, 1, 2, 3 and 2^k−1, 2^k, 2^k+1 for k = 31, 32, 33, 63, 64, 65, 96, 128; equal operands as two reads and as one shared child; hits; chains; wrong kinds; exact, one less, no construction); 402 runs with a scheduled stop before-quote, at hold or at commit.
2. **Patch.** `git apply` is clean at 7bae139e and at 724fd4f (offset 34 lines, now R:1280). N did not change between the bases.
3. **Warnings, pins.** clang: none with -std=c11 -Wall -Wextra. gcc: the same single `-Wunused-result` before and after, so gcc -Werror fails with both here and is no evidence. No SHA-256 or blob name of the runtime file or of its generated units occurs in the repository. `compiler/check_pins.py` does not finish on Linux (it asks for the pinned gcc.exe), equally before and after: NOT RUN in effect. No text that the twins of `development/` replace in the runtime loses its place.
4. **When it fires (run stop_place.log).** Exit 2, stderr `m1 child: digit width`, live status `invalid`. Every published record is a true prefix of the evaluator's stream, no record of the failed event, no projection. Allocated = freed, acquired = released. Address, leak and undefined sanitizers clean; valgrind clean. It is the same path as the older `digit fill`. This closes the author's premise A4 for the emitted root: `calls.py:1158`, `if(r->fault) return`, stands before the terminal projection.
5. **No write outside the buffer.** Too wide by 64 bits: spare zero words are trimmed. Too narrow by a word: `digit fill` (or `digit width` if it still fits). Width 0: `stage size`. All sanitizer-clean.
6. **Cost.** 1,954 of 1,727,285,726 instructions for a run of 400 sums and differences: 4.9 for each event, 0.0001 %.
7. **The author's numbers.** 44 values, 1,936 pairs, 1,564 / 288 / 84 recomputed by my own code: equal. The proofs of the scan and of the fill are right under their premises; A1 to A3 hold on reading m1_nat.c:7–94.
8. **Line references** agree with 7bae139e; every R line from 1140 on moved by about 34. Two are loose: R:1301–1304 ends on the allocation, and the scan is N:54–68, not 49–71. The 0236 report is bound to a commit that this clone lacks: NOT CHECKED.

## What the check does not notice (run faults.log, silent.log)

Thirteen faults of the measure or of the price, each on 78 runs of edition 3 starts and 224 runs of my own (enough, exactly enough, one less, held stop):

| Fault | E3 starts: stream wrong without / check fires / still silent | own runs: the same (older fault fires) |
|---|---|---|
| 1 add loses the last carry | 8 / 8 / 0 | 42 / 27 / 15 (18) |
| 2 add always one bit more | 4 / 0 / 4 | 52 / 13 / 39 |
| 3 sub without floor | 2 / 0 / 2 | 4 / 1 / 3 |
| 4 sub one bit short | 4 / 4 / 0 | 38 / 27 / 11 (6) |
| 5 sub takes the left width | 4 / 0 / 4 | 72 / 18 / 54 |
| 6 whole words | 21 / 0 / 21 | 180 / 45 / 135 |
| 7 scan stops after 32 bits | 0 / 0 / 0 | 101 / 9 / 92 (27) |
| 8 carry lost from 64 bits | 0 / 0 / 0 | 12 / 6 / 6 (12) |
| 9 price is the upper bound | 6 / 0 / 6 | 128 / 32 / 96 |
| 10 price is the lower bound | 9 / 9 / 0 | 52 / 39 / 13 |
| 11 a word too much | 21 / 0 / 21 | 224 / 56 / 168 |
| 12 price is the left width | 15 / 9 / 6 | 136 / 64 / 72 |
| 13 borrow stops at a word | 0 / 0 / 0 | 32 / 8 / 24 |
| sum | 94 / 30 / 64 | 1,073 / 345 / 728 (63) |

**N1. The line comes after two exits that already publish the width.** (a) A too high width with exactly enough construction is refused at R:1251: exit 0 and a wrong refusal. The E3 price starts grant exactly enough, so faults 2, 3, 5, 6, 9 and 11 never reach the check there. (b) The held stop (R:1258) publishes the unchecked width: SizePass 4 for 3, exit 0. The packet names (a) and not (b). By reading, the memory guard's ready line has the same gap (INFERENCE). (c) A too low width that is still refused gives a wrong deficit (1 for 2).

**N2. It found nothing that the whole-stream comparison misses.** The count of runs where only the check fires is 0. Its gain is for runs without a reference stream.

**N3. The starts of E3 do not see faults 7, 8 and 13 at all** (no operand past one word reaches them). Editions 1 and 2 do: 7 runs change for fault 7 by stream and 5 by the older fault, 1 for fault 8, 5 for fault 13. PROPOSED: two E3 price starts with 64 and 65 bits.

**N4. Other silent faults, each run:** helper and scan wrong in the same way (33 bits counted as 34: paid 34 for 33); the lower bound q.lo in a work refusal; a digit read written wrongly; wrong digits of the right width; one more work in the price; Length one bit too wide (no check there); the block's width changed after the check. LET adds none: it copies no numeral and measures nothing.

## Ideas (PROPOSED, for a separate card)

- **I1. An early guard.** Before the construction test (R:1250), compare the width with [q.lo, q.hi] and with a second measure by whole words, read-only under the WorkHold. It needs no allocation and no record (15 lines, `SECOND` in faults.py). Run on the same faults: 0 of 94 silent on the E3 starts, 80 of 1,073 on my runs. All 80 are fault 7, where the width is right and digit reads are missing. It also finds the shared-helper fault in 32 of 40 runs. Healthy: 302 runs equal. It does not replace the delivered line, which also sees wrong digits of another width. It would change more plants (A16 at SZ1 and SZ3 by reading). Its control rows and cost are NOT RUN.
- **I2. Length.** After the fill, take `m1_nat_width` of the digits and compare with `e->request.c`. With one bit too much it fires in 6 of 6 own runs with enough construction; the 9 E3 starts stay silent (exactly enough).
- **I3. Digit reads.** One counter: the pass must have written a+b digits. It would see the 80 runs that I1 leaves. NOT RUN.
- **I4. A checker outside the runtime** can compare SizePass, FullHold, Stage.width, the debit and the printed natural in every record. That needs no change of the image and also covers refusals if it recomputes from the operands.

## Corrections to the packet

1. Name the five plants and switch the line off under them, or give new expectations (F1). "No special development-build conditional" (REPORT section 2) cannot stand as it is.
2. Name the held stop and the memory guard's line beside the construction refusal (N1b).
3. REPORT section 3, "any incorrect first-pass width which would alter construction debit necessarily disagrees": true only if the finished width comes from a helper with no shared fault. The premise is stated there; the limit should stand in the first paragraph too.

## Can be used for

After the repair: a last guard in production and development that a *paid* Add or Sub has the width of its digits. Not as evidence that a refusal, a held stop, a Length, a digit read or a value is right.

NOT RUN: the pinned Windows build, check_pins.py to its end, the development scripts themselves (a1_order, e3_stops and others need Windows; I checked their anchors and read their edits), allocation failure at the ready line, plants under E2 and E3 (no such rows exist).

## Run again

`python3 -B controls.py REPOSITORY TOOLS SHIM SCRATCH [repaired]` · `python3 -B silent.py REPOSITORY EVALUATOR TOOLS SHIM SCRATCH` · `python3 -B healthy.py REPOSITORY EVALUATOR TOOLS SHIM SCRATCH PATCH E3` (also E1, E2, panel, stops) · `python3 -B faults.py REPOSITORY EVALUATOR TOOLS SHIM SCRATCH [guard|length|earlier]` (4 to 6 minutes; length 30 seconds). The tests were seen to fail: every fault row above is a plant, and the row "no fault" is 0.
