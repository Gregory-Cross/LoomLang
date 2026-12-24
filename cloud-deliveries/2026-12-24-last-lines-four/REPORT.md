# Edition 4, the last unread lines

**Take the series and the pages of this folder, not those of `edition-four-final`.** By its INSTALL.md the PC would most likely have stopped at the first or second patch.

## My own lines, for somebody else to read

| Where | What | In patch |
|---|---|---|
| `EDITION.md` | three sentences, below | 2 |
| `tests/README.md` | one sentence, and half a one in the row *incomplete* | 2 |
| `tests/SET.tsv` | the section of the 82 `row-*` documents, by one rule: a stop from outside is `E4-e, Interruptions`, the rest `E3-b, Charges and timing` | 2 |
| `run_test.py`, `writer_refusal.py`, `broken_off_test.py`, `a1_frames.py` | test rows, and one test of eight lines | 2, 3, 4, 5 |
| INSTALL.md, DAY.md, FREEZE.md (half a sentence), `read/README.md` | see `checks/pages.py`: it has each change as an old and a new text | – |

[mend](mend) has the changes against the tree after patch 8, one file for each patch of the series. [series](series) has them folded in. All of them are in `checks/mend.py`, 60 lines.

The three sentences of the page (its SHA-256 is now `a34917ad720f6a7dc2c28fc35ec180ebc576fbc53275b8f19bf990c962f4e02d`):
1. Words: "The first gives exit 2 and no line **of a record**." Since E4-e now asks for a line on standard error, "no line" could mislead.
2. E4-e: "A line begins at the start of the stream or after an LF, **and its bytes are compared: with a capital letter, with a blank or a byte order mark before the word, or in UTF-16 it doesn't count.**"
3. E4-f: "**Nor does any exit other than 0 and 2, also where a refusal is due.**"

**No price, no answer and no record changes**, and no verdict of a judge.

## Verdicts

| | Part | Verdict |
|---|---|---|
| 1 | The whole difference | **PASS.** 45 files, 3,211 lines more and 587 less, each file with a verdict ([DIFFERENCE.md](DIFFERENCE.md)). The list comes from Git, and the script stops at a file without a verdict. The records, digests, counts and tables were made again and come out byte for byte |
| 2 | The rule on refusals | **PASS, with the three sentences.** All judges do just this in 37 edge cases and 7 mixed endings. All programs of edition 4 keep it. The evaluator in Rust doesn't, and the set's README said that it does ([REFUSALS.md](REFUSALS.md)) |
| 3 | The three evaluator repairs | **PASS.** 13 of 13 older suites, after patch 1 and at the end. For each repair I planted its fault, and a kept test sees it |
| 4 | The 278 new documents | **PASS, with the sections mended.** 40 answered from the page before anybody saw a record: 40 of 40 agree in exit, end, price paid and count of lines. All 843 names are distinct, also without regard to capitals, and sensible. 74 of the new rows named table E4-b for a price that stands in E3-b |
| 5 | The page as a stranger | **PASS.** No wrong price, reference or digest; all example prices recomputed. Ten remarks ([stranger.md](stranger.md)); three are mended |
| 6 | INSTALL, DAY, FREEZE | **STOP as they were; go as they are here.** Below |
| 7 | My faults | 14 that count: **9 weren't seen by any test**, all nine are now ([FAULTS.md](FAULTS.md)). No program of ours has one |

## What would have gone wrong on the PC

1. **Git with `core.autocrlf=true`, the default on Windows.** Patch 1 changes `.gitattributes` itself, so Git writes seven files with CR LF. The step says STOP although its commit exists, and the way back on the page then fails. SEEN on Linux with that setting.
2. **`call_shapes.py` prints Arabic digits.** Its output goes to a file, and there Python takes the code page of Windows: it crashes in steps 2, 3 and 5. SEEN with that code page; that Windows does so is INFERENCE, but sure up to Python 3.14.
3. **A step pasted after a STOP** put two patches into one commit, and the names looked right. SEEN.
4. **If main moves**, "Back" and a new start can't lead to a push. DAY says now: a fresh clone.
5. **The check that editions 1 to 3 are untouched** said "nothing" also when it had compared nothing. SEEN with a planted change.
6. Smaller: `$IMAGES` was never set; the commit of patch 8 had to be known by heart; nothing on a second attempt; a right "PASS" with frightening lines before it; no commands for the row on `L`.

All six are mended. The list with every step is in [PAGES-FINDINGS.md](PAGES-FINDINGS.md); where its proposal and the pages differ, the pages count.

**Rehearsed after the mends** (SOURCE, [results/rehearsal.txt](results/rehearsal.txt)): the blocks marked `both`, from the page here and from the pushed branch, in PowerShell 7.4 with the arguments of 5.1, `core.autocrlf=true` and no UTF-8: eight times `committed`, all tests of the steps pass, every name as in the table, 5 minutes. After it the links to DRIVERS.md in the page were changed, and nothing else. The page of `edition-four-final` under such settings: STOP or a failed patch in seven steps of eight.

## Still open

1. **The owner:** sentence 3 goes beyond the five rules on judging, like those that point 6 of FREEZE.md names. I put it there. It needs the owner's yes by name. Without it, take the sentence out of the page.
2. **Windows: NOT RUN**, all of it, and PowerShell 5.1 too. Two things that I left out of the page, since I can't see them from here (INFERENCE): under the execution policy *Restricted* `Expand-Archive` may refuse; and `older.py` and the compiled tests need `mingw64\bin` in the PATH, else GCC may end without a word.
3. **The evaluator in Rust** needs `refused:` before `grounds:`, `operand:` and `walk:` as soon as it learns edition 4. Not mended: it does edition 3 alone.
4. **An image says `refused:` for an offer that was cut or has another format**, where the document isn't at fault. The comparers bind the offer, so no verdict is wrong.
5. **Left as they are on the page:** that a walk above 100,000 entries is a document error stands in E3-d alone (our evaluator refuses it so); "what stands after the colon is its own", although E4-a fixes the byte for a wrong text; and E4-f speaks of the two comparers in the present tense.
6. `set/add.py` of the delivery before would write the old sections again. Whoever makes the set anew runs `checks/mend.py` after it.
7. What stood open there and isn't about these lines stands as it did: the number of the source gate, the row on `L`, the rows with a plan.

## NOT RUN

Windows, PowerShell 5.1, the pinned compiler, the launcher, the source gate, `check_pins.py` to its end, the probe image, the rows with a plan, the long starts, the Lean build (only its checks of quotations and digests), the 2,183 drawn starts of the delivery, the 28 and 76 faults that its authors planted.

RUN here, all on Linux with OCaml 4.14.1 and GCC 13: the 23 kept tests that build images, on the final tree before my mends ([results/kept.txt](results/kept.txt)); 21 without images ([results/quick.txt](results/quick.txt)); `plan_runs.py` whole; edition 4's set plain and renamed, 1,686 of 1,686 each; edition 3's gaps, 470 cases. After my mends: the tests that they touch, and all tests of the eight steps in the rehearsal.

**The word:** go

With the series and the pages of this folder, after somebody has read my lines and the owner has said yes to sentence 3. Why: nothing that I found touches a price, an answer or a record, and what would have stopped the PC is mended and rehearsed.

Lessons: rehearse a page for Windows on Linux under Windows' settings (`core.autocrlf=true`, a code page that isn't UTF-8), not under those of Linux: both stops came out within minutes, and no rehearsal before had them. And a claim that "all programs keep the rule" needs each ending of each program, not each document of one set.
New ideas: PROPOSED (1) `rehearse.py` sets those two by itself (install pages); (2) a rule that several programs share, such as the four words, gets one list of cases that every judge's test runs, so no copy of it stays untested (tests of judges); (3) a check that compares with "nothing" prints first what it compared (all pages).
