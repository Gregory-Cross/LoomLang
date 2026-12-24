# B. The proofs of 14, 12, 09 and 11 for edition 4 (0655)

**Take the claim, leave the script.** SOURCE: all it says about the four programs is true, rebuilt here. But it brings the proofs over by reading 10,864 lines of edition 3 a second time. The list of third-reader already holds a theorem that does it for every program of edition 3 at once (`same_runs`, `returned_back`, `Behaves.carry` in `Shelf4/Carry.lean`). 0655 was made on an older base and couldn't know it. With it the four take 208 lines and 8 seconds.

## Is it the same theorem?

SOURCE unless marked.

| Question | 0655 | Patch w |
|---|---|---|
| Statement | that of edition 3, with `LoomE3` replaced by `LoomE4` by machine | written once more in edition 4's own words, also in the audit |
| *Run, value, price* | those of `../E4/LoomE4` | the same |
| Program | the shelf's file, read by edition 4's reader, compared whole | the same; and read by both editions' readers |
| Which allowances and schedules | all | all, those of edition 4 |
| Which inputs | those of the statement on edition 3 | the same: 11, 12 and part of 14 for any input at all; 09, and the price of 14, for inputs of the written form |
| *Walk, irreducible, rotation system* | copies of the definitions | the definitions of edition 3 themselves |
| `read` and `change` of 14 in a program of your own for edition 4 | yes | yes, but not by carrying: such a program may multiply, so it isn't one of edition 3. The text is borrowed with the tool that edition 4 has for this (`borrow`), four lines |

So the carried statements are as strong. INFERENCE: nothing of 0655's TABLE.md is lost. Its script stops on today's base, because one file (`ProofTools.lean`) got two theorems more since; with that one digest renewed all 71 modules build.

**Prices.** 14's formula and 12's two prices hold on edition 4 by proof. Evaluator, profile of edition 4: both inputs of all four programs gave the answer and the exact price of `answers.json`; one unit less, of work or of construction, stopped each (24 runs, 0 wrong). For 09, 11 and 12's other inputs no price is proved here.

## If somebody changes a file of edition 3's folder

| Change | 0655 | Patch w | Should it fail? |
|---|---|---|---|
| a comment | fails | passes | no |
| another proof of the same theorem | fails | passes | no: the kernel reads it again |
| a statement, or a definition under it | fails | fails: the build, or a moved fingerprint | yes |
| the program's file | not looked at by digest, the audit fails | the audit fails | yes |

## Borrow, copy or carry

| | Borrow (0655) | Copy | Carry (patch w) |
|---|---|---|---|
| Lines to keep | 41 of script, 67 digests | about 10,800 | 208, and 125 in the audit |
| A build of the four | the whole run took 5½ minutes, edition 4's text included | about the same (INFERENCE) | 8 s after a build of `E3-shelf` |
| When `E3-shelf` gets a better proof | somebody renews digests | nothing, and the two drift apart | nothing |
| When its folder is fixed for good | nothing | nothing | nothing |
| When edition 5 comes | copy the script | another 10,800 lines | one theorem for the edition, then as here |

**My premise:** `E3` and `E3-shelf` stay in the repository, and edition 4 prices the old operations as edition 3 does. *Tried to break it.* If the folder went away, carrying would fall, and so would eleven files of `E4-shelf` that lean on it today. If the freeze changed one old price, `same_runs` would no longer build (INFERENCE): right, for then 14's formula would be false too. If the folder must not change, that helps: what is carried can't drift. And the case where carrying truly fails, a user's own program for edition 4, is the one that is borrowed. So before the project ever drops edition 3's folder it has to copy; until then a copy buys nothing.

## The patches

- `w-proofs-09-11-12-14`: `Shelf4/Older.lean`, `Shelf4/Table.lean`, 21 names in the guarded list, each statement once more in the audit, the table in the folder's README ([TABLE.md](TABLE.md)). No old fingerprint moved. No question for the owner.
- `w-2-pages`: the pages of 09 and 12 say "of edition 3 and of edition 4". Owner's question: *May the pages of programs 09 and 12 say that their proof holds for both editions?* My lean: yes.

**Planted faults**, all noticed: the four program files with two operands exchanged; 09 no longer the cheapest, 11 without Euler's count, 12's second yes left out, 14's price no formula, each with the proofs mended, so that Lean builds it and only the guard sees it; two older faults, fitted. The first form of 14's fault didn't build and was mended.

**What it costs.** SOURCE, Linux, four processors, other work beside it, so times are rough.

| Check of `E4-shelf` | before | after |
|---|---|---|
| after a build | 194 s, 3.82 GiB | 196 s, 3.88 GiB |
| `--fresh`, from nothing | 635 s, 3.83 GiB, 131 files | 870 s, 3.89 GiB, 133 files |

The four minutes more from nothing are not the new files (8 s). They are edition 3's proofs of 09, 11, 12 and 14, which this check didn't need to build until now. Whoever has just checked `E3-shelf` in the same clone has them.

**In public:** "What is proved of programs 01 to 14 by the rules of edition 3 holds by those of edition 4 too, at the same prices: one theorem carries every program of edition 3 over." *Not:* that 11's graph can be drawn; that a compiled program or the evaluator was proved.

**Open.** 06 and 07 aren't written out for edition 4, though the same two theorems give them. NOT RUN: Windows; the whole old list of planted faults with the patch in; `check_pages.py` after `w-2-pages`.
