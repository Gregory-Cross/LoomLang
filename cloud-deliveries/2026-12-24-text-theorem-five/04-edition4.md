# Edition 4: carried over, with everything proved

Written 2026-12-24T22:01:47Z. PROPOSED. [e4/lean](e4/lean) is the folder `reference/lean/E4-text` without its sample texts; [e4/E4-text.patch](e4/E4-text.patch) adds the whole folder to 8ba9ad83 with the eight patches of `series/` (guard-exit, b4e0831f). It needs `reference/lean/E4` and `E3`.

> `text_right`: if `accepts text p` computes to true, then for every computer with the 26 properties of `Assumed`, and every start that edition 4 admits, that has p's literals and that the computer takes: **if the exit is 0**, the payments, balances and end in the record are those of p's run in `LoomE4`; and unless a limit is met, the exit is 0.

p has any number of definitions, without rules, with all operations of edition 4, calls anywhere, jumps, **and last calls that are handed over**. No word about frames. **The exception is gone from the theorem too:** `guard`, `r_guard` and `Whole` don't exist any more; the stop "stack guard" is a limit like any other, and `r_exit` says that exit 0 excludes them all.

I had meant to begin with programs that use only old operations. It wasn't needed: a text of such a program differs from that of edition 3 in two columns of the image, and the new operations come with the table of `LoomE4`.

## What stays, what changes, what is new

| | Word for word | Changed | New |
|---|---|---|---|
| **Meaning** | the runs, `Op.event`, `pay`, `plan` | `LoomE4` for `LoomE3` | |
| **Reader** `CText` | all lines of a function but two; the rows; messages | image column 4 for 3; the one profile `a4-pair` | seven words in the column `op`; the function `group_G`; `a1_hand`; a block that calls `group_G` |
| **Layout** `Source` | numbers of rows and cells, arrays, names, choices, jumps | a last call of another definition: `a1_tail`, all but the arguments emptied, `a1_hand`, `return true`. Not in `root` | the ways of the drivers, **checked and not recomputed**: `driven` |
| **Tables** (L15) | | not compared with a number of frames: nothing rests on it | sizes below 2^63 |
| **C's meaning** `line`, `At` | every line | a return through a driver looks at `r->handed` | the rule `over`: the driver goes on |
| **Memory** | the rest | `guard` is gone | `next`, that is `r->handed` |
| **Suppositions** | 20, but for the driver in a block that calls and `guard` | `c_enter` (with `a1_carry`), `r_receive` (the first argument takes the call that was handed over), `r_exit`; `r_guard` is gone; `r_step` for new prices only through the table | `c_follow`, `r_hand` |
| **Exit** | 0 for a result, a refusal, a planned stop | 3 at the limit of nested calls | |
| **Proof** | `Beside` but for last calls | `rounds` has a third outcome | `Over`, `hand_beside`, `flight` (the driver's loop: induction over the work that is left), `Driven` |

| Size | Lines |
|---|---|
| `Text/` for edition 3, now | 4,474 |
| of these gone / new for edition 4, in the files that carry the proof | 440 / 855 |
| the last road's estimate for edition 4 | 900 to 1,200 |

**Two places where the old road was wrong.** The hand-over needs no groups in the layout: it is enough to ask that whatever a driver can call has its own hand-overs among that driver's ways. How the emitter finds its groups (L7) doesn't matter. And a driver is no frame: the called functions have the same frame below them, so `c_follow` says little.

**One reading to know:** a left shift that is hopeless is refused by a line that names no price (E4-b). `Stopped` says the end with its price; the line's operands fix it. This stands in the comment of `r_step`.

## Tried

- **Suppositions**, own harness ([trial/RESULT.md](trial/RESULT.md)): 9,366 runs, 2,482,254 checks, no difference; 34 of 34 planted faults seen, gcc and clang. `a1_hand` 12,151 times, the driver's next turn as often, `a1_carry` 8,288. **The value of a call that was handed over goes to the row `f->origin.site`, not `f->call`**: 3,660 of 6,879 returns differ, and `r_return` with `below` says the right one. I repeated plans at 4 frames (103,797 checks) and planted just this fault: seen.
- **Exit 0 with a "stack guard" that no plan ordered: never** in 10,368 runs at 1, 2 and 3 frames; 3,382 ended there with exit 3.
- **Images against frozen records, without Lean** ([runs/ends.txt](runs/ends.txt)): the starts of edition 4's own set whose text is accepted, both observers, gcc. **All 1,223 runs with exit 0 have the frozen bytes**; 39 are refusals of a document, as due; 6 (left shifts to more than 2^64 digits) end with exit 3, where the frozen record has an answer. That is a limit of the build, and it is what the theorem lets happen. 21 of the 1,223 are mere reports.
- **The example machine that meets no limit beside `LoomE4`**: 95 programs, 13 runs each with other allowances and plans, among them two with drivers: no difference ([runs/machine.txt](runs/machine.txt) has six of them). Texts with `shl` are left out: `LoomE4` computes a shift's value also where it is refused, and a large one breaks Lean's arithmetic off.
- **`textcheck4` and 2,019 random changes in one place** of three texts, two of them with drivers: 2 accepted, both a way of a driver printed twice, which does no harm ([runs/mut.txt](runs/mut.txt)).
- **Lean's kernel**: 16 texts: the fourteen of before in edition 4's form, one with all seven operations, and **program 15 of the shelf** (divisible by three), whose definitions hand their calls over.
- Example machines: one that meets no limit and ends each accepted text with exit 0 (proved for all of them), and ten kinds that meet one, none with exit 0.

## Covered

Compiled `textcheck4`; different texts of starts that have a run, every document put under the profile `a4-pair`.

| Set | accepted | with rules | other |
|---|---|---|---|
| **the shelf, 15 programs** | **10** (five of them hand calls over) | 3 | 2 have no text: the emitter doesn't take rules that may match nothing |
| **edition 4's own set** | **398** of 415 (654 documents) | 17 | 0 |
| edition 3's documents | 300 of 323 | 18 | 3 names in octal, 1 number above 2^63, 1 definition without a parameter |

The shelf's: 01, 02, 03, 04, 06, 08, 09, 11, 13, 15. With rules: 05, 10, 12; without a text: 07, 14. Reports and starts that the screen refuses aren't counted. **So every program without rules that has a run is covered in edition 4's own set and on the shelf.** ([runs/sum.txt](runs/sum.txt))

## The next step: rules

One new line, `b=a1_match(r,&f,i)`, before a chain that is there already; the arrays `tags_` and `heads_`; several variables bound at once. By what this step took (some 415 lines more for a new way out of a function, a driver and seven operations) and by what choices took (1,065), INFERENCE: **600 to 800 lines, 1 supposition more (`r_match`)**, 17 texts of the set and three of the shelf. The hard part is `firstMatch` against the arrays; paths, lets of variables and hand-over in last place are there. A rule's variables lie in several cells, so `Stays.holding` must take a list.

After it, in this order: from the document to the program with a proof (some 400 lines, as the old road says), since only then the sentence can say "the text of this document"; then the digest.
