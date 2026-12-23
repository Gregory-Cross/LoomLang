# The seven operations in compiled programs

**Done, PROPOSED for review: all seven, bitwise first.** Compiled programs of the new profile a4-pair give the evaluator's records byte for byte, in every compared run that no limit of a build ended. The images of editions 1 to 3 stay as they were.

**Still open**
- **Owner: a division that finds no room for its buffer.** Built: the run ends incomplete, exit 3, without a line for the event. My lean is to keep that now and to give the edition a line of its own when its text is next opened. The five ways are in [DIVISION.md](DIVISION.md).
- **Owner: the price of `and`, `or`, `xor`.** Set to R+1 steps, in one line: `A4_BIT_STEPS`, line 23 of `a4_nat.c`. I also ran the 265 stored starts with 2(max+1) on both sides: equal. With that choice the descriptor's text and digest in `editions/E4` change too.
- **Review.** Nobody but me has read the patches: [FOR-THE-REVIEWER.md](FOR-THE-REVIEWER.md).
- **The gate** doesn't know a4-pair and refuses it. `plan_runs.py` leaves the profile out. Both need their own work.
- **Order.** The evaluator's patches (claude/cloud-2026-12-23-seven-in-todays-evaluator) must land before patch 3, because `profile_names.py` compares the two lists of names.
- **NOT RUN:** the pinned Windows compiler and the checks of its images; any failure of memory; a `size_t` of 32 digits.

Results are INFERENCE from my own runs unless marked.

## What is here

| | |
|---|---|
| `functions/` | `a4_nat.c` and `.h` with the repaired shifts, and their tests |
| `patches/` | 1 bitwise and shifts, 2 product and division, 3 two of the repository's tests. Together they give the tree that I tested |
| `checks/`, `results/` | the programs of the comparison and what they printed ([checks/README.md](checks/README.md)) |
| [MEMORY.md](MEMORY.md) | what is reserved, when, who gives it back |

`editions/E4` in patch 1 is a place holder: a descriptor with its digest and a page that points to the draft.

## 1. The functions

- The shifts refuse a shift that belongs to another number. This is the repair that the reviews asked for.
- **Two more differences found and put right.** The sole width of `and`, `or` and `xor` was called an interval, where the text has a set. And `nat_bits` accepted a destination that is too long if the caller told a wrong width; the runtime never does.
- Compared with Python, and at -O2 with the patched nat7: some 72,000 operations in each of three builds, 0 wrong. The two corrections of a guessed quotient digit were reached thousands of times, also with the adding back. 47 planted faults, 46 seen; the last changes nothing.

## 2. The comparison

| Population | Runs | Different |
|---|---:|---:|
| 2,197 drawn programs, ordinary, cut and stopped, both observers | 72,060 | 0 |
| the draft's 267 stored starts, both build modes, both observers | 1,060 | 0 (two starts not taken) |
| the 580 starts of the evaluator's own session, against its stored digests | 2,312 | 0 |
| edges of the certificate, corrected digits, long grants | about 7,700 | 0 |

- **Names.** On today's main no name differs, so nothing was translated. I began with an evaluator made from the older patches, and changed to the other session's when it appeared.
- **Not taken:** programs with rules that may not match. The writer has refused these before. In the campaign 1,403 draws fell away for it.
- **Stops:** before the quote, under the hold and after the commit, for every row.
- **Refusals:** an older image refuses each a4-pair offer without a line, also with its own digest put in (192 runs). An image of a4-pair refuses older and changed offers (512).
- 27 faults planted in images, all seen. At first two were not, both about a certified stop against the construction left. Neither the draft's starts nor the drawn programs saw them, so `edges.py` was written.

**Where image and evaluator end differently.** The image names a limit and ends with exit 3 where the evaluator goes on or has a limit of its own:
- the price of a left shift by an amount of 63 digits or more, with 2^61 or more work left;
- a result of more than 2,000,000 digits, since the record shows the digits twice and has 4,000,000 bytes. The evaluator allows 8,000,000.

## 3. The older editions

For all 2,540 stored starts of older profiles, both build modes, the C compiler gets the same text as before once the parts behind the new flag are gone. Offers and words of refusal are the same as well. A changed shared line was noticed. The streams of the older images were compared by the repository's own tests, not by me start by start. 26 of these tests pass before and after ([results/repository-tests.txt](results/repository-tests.txt)). Two failed at first through my patch, and I mended that.

## 4. Memory

By reading, every buffer has one owner on each path. By counting, 3,180 runs gave back every block: results, refusals, stops, reports and refused offers. I planted no fault in the freeing, as asked, so the counter itself has not been seen to fail.

Lessons: at a new price an old stored start can stop testing what its name says, so choose the grant from the record of a first run (`checks/campaign.py`); and before changing a shared file, look for every text in it that a test plants its fault in (`checks/anchors.py`).

New ideas: (1) take the starts of `checks/edges.py` near both ends of a certified stop into the edition's kept starts, since the draft's 267 have none that sees those two faults (editions); (2) run `anchors.py` before each install, it takes two seconds (tools); (3) let the writer set a grant one unit below each event's price in a stored start, so that a change of price can't empty the test (editions); (4) `m1_nat_decimal` takes time with the square of the length and is now reached by a cheap shift, so a faster one is worth its card (runtime).
