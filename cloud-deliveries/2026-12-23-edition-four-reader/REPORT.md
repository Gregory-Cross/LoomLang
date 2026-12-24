# Reader of edition 4's last pieces

| What | Verdict |
|---|---|
| **Patch 13** (five mays) | **PASS** |
| **Patch 14** (one answer) | **RETURN**, mended by patch 17. Two of ten broken-off runs got another verdict from two blind readers than from the runner. It also says four things that the owner's five rules don't |
| **The series on main `841eb91f`** | **It didn't fit as it was.** 12 of 14 patches keep their bytes, patches 4 and 5 are new. With three more it has **seventeen**. Complete on Linux |
| **Long rows** | They didn't take edition 4. Patch 15 mends that, **and a fault on main that hits edition 3 too** |
| **The comparers** | Patch 16: they now judge as the page does, for edition 4 alone |
| **INSTALL, DAY, FREEZE** | **RETURN.** INSTALL needed Git Bash, and two commands would have done harm on PowerShell 5.1. Written anew |
| **Freeze** | **Not ready.** The list is in part 7 |

**Still open**

1. **The owner:** will the division, and the product, get other prices? A yes makes much of this void (end of part 7).
2. **The owner:** yes or no to the four points beyond the five rules ([OWNER.md](OWNER.md)).
3. **A reader** for what only I have read: patches 15, 16, 17, one line of patch 5, `tools/fill_freeze.py`, and the three pages.
4. **Windows: NOT RUN**, all of it. Six rows there have no whole command, since nothing public makes a plan.
5. The page's sentence on calls in last place isn't in. As it stands on its branch now (`5-page-on-fourteen`), it applies after patch 17.
6. Six of my twenty faults go unseen by every kept test that I asked.

Statements are INFERENCE from my own runs on Linux (OCaml 4.14.1, gcc 13), unless marked.

## 1. Patches 13 and 14

**The owner's rules (SOURCE: the card).**

| Rule | On the page after patch 14 |
|---|---|
| a crash without a word is no answer | said |
| what was written must be the start of the right record | said, byte for byte |
| at its limit on nested calls a program hasn't answered | said, but not for a stop that is cut off or that ends with exit 0 |
| a refusal must say so, else the run doesn't count | said, on standard error |
| edition 4 wins over an older page | said (E4-a, E4-h) |

**More than the rules say:** a stop for lack of room written into the record; a whole right record with an exit other than 0 is no answer; refusing an admitted document is a difference; a build that lacks a row takes neither exit 0 nor 2 (this one is in patch 13). I find all four right, but nobody asked the owner.

**Blind readers** ([blind/ANSWERS.md](blind/ANSWERS.md)). The first two agreed with each other on all ten runs. On two of them they said "difference", in doubt, where the runner said "incomplete" (7), or the comparers did (9). So the page was at fault. Two new readers of the page after patch 17 gave "incomplete" for both, without doubt, as the runner and the comparers now do. Four smaller doubts remain, with PROPOSED words; none changes a verdict.

## 2. The series

SOURCE: `long_rows.py`, `stream_compare.py`, `a1_emit.py`, `production_profile.py` and `p2_runs.py` moved. Patches 2, 4, 5, 6 and 9 touch files that moved.

| Patch | Bytes | What changed and why |
|---|---|---|
| 1, 2, 3, 6 to 14 | **the same** | nothing. Digests in [patches/SHA256SUMS](patches/SHA256SUMS): twelve lines equal those of the old list |
| 4-gate | new | one conflict, in `p2_runs.py`: main's line with the two long tables of edition 3 stays, the patch's lines for edition 4 follow it. All else is line numbers |
| 5-depth | new | **one line more**: the comparer's test hands `LONG` to the comparer. Without it the patch applies and its own test fails, so the install would have stopped there. `fit.py` can't see this |
| 15-long-rows | added | part 3 |
| 16-comparers | added | part 4 |
| 17-own-stop | added | two sentences of the page and one of the set's README. The runner now holds a program's own stop against its whole line, not five members |

In a fresh clone from GitHub, on main as it is now (`875e89ad`): seventeen commits, the trees of INSTALL's table, and "Back" to no difference.

## 3. Long rows

**What was missing:** the table's name for edition 4; the two numbers of a division; the zero that a dividing program makes before its first event. **And on main, for edition 3 too:** each variable that a matched rule binds takes an owner, and `long_rows.py` doesn't count it. So a right image of such a program would never pass its row.

| Account at the end, against real images | main's | with patch 15 |
|---|---|---|
| edition 3's set, runs with a result | 8 of 89 wrong, all with a rule that binds | 92 of 92 right |
| edition 4's set, runs with a result | – | 204 of 204 right |

(A few images failed to build in the first count only, because several were built at once.)

**Two long starts** ([long/](long)): one divides in each of 2,000 rounds, one never divides. About 145 MB and 53,000 lines each. All eight compiled runs, both modes and observers: agreement, and the row passes. The real parts of `long_rows.py` and `stream_compare.py` ran. The evaluator is the Linux one, and gcc, launcher and gate are stand-ins. With one step too many in the price of a division, all four runs of a short version are a mismatch at the first division.

**On the PC** the rows must be made anew, since they name the evaluator's image. The digests of the streams must be the same.

**Still missing:** the gate lets a long row of edition 4 through only if it stands in the tree under `E4-A4-LONG`, as for every row of edition 4. That is patch 4's rule, and I kept it. For the *short* table of edition 4, when it comes, three places still know only edition 3: `later` in `a1_emit.py`, `silent` in `p2_runs.py`, and the columns of its table. That doesn't touch the freeze.

A first version of the dividing start, with two definitions that call each other, stopped at its limit on open calls. The sentence on calls in last place is for such programs.

## 4. The two comparers

| Run | Before | Now, as the page |
|---|---|---|
| `a1_compare`: exit 2 without a word, or after right lines | mismatch | incomplete |
| `a1_compare`: stop at the bound on open calls, exit 0 | mismatch | incomplete |
| `a1_compare`: a result after the program's own stop | incomplete | mismatch |
| `stream_compare`: refuses in words what the reference ran | incomplete | mismatch |

The last two rows of `a1_compare` weren't on the card. A new kept test, `broken_off_test.py`, gives **one list of runs to all three judges**. Eleven rules taken out one at a time were each noticed. Editions 1 to 3 are judged as before, and the test holds that for edition 3.

## 5. Tests on the final tree

All in [results/tests.txt](results/tests.txt), in groups that ran side by side (`checks/all.sh`).

| What | Result |
|---|---|
| edition 4's set, evaluator, plain and renamed | 1,104 of 1,104, twice |
| the same, compiled | 1,856 match, 76 only reported, 252 refused as due, 12 no image, 12 incomplete, **0 different** |
| **edition 3's set** | PASS and PASS, renamed; compiled 421 of 434, none differs, 13 can't run, as before. **The same bytes** |
| the 13 suites; 20 tests with images; tests of comparers, gate, runner, edition 3's runner (168 cases) | nothing failed |
| `test_a1_import.py` | fails for lack of a Windows module, on main as well |

**Twenty faults of my own** ([results/twenty-faults.txt](results/twenty-faults.txt)): **14 noticed, 6 not.** Unseen:

- a price in the table of the page (19). **No kept test holds the page's table against the descriptor**, and the page is what gets frozen
- every program makes the standing zero, also one that doesn't divide (9)
- the length of a line isn't looked at (10)
- two purchases of a long row that differ (17)
- the runner calls "too slow" a difference (18). Only the set's digest notices, and not after it is sealed anew
- `a1_compare` doesn't know the words "division buffer" (20)

## 6. The three pages

What went wrong when I had only the pages:

1. INSTALL was for Git Bash. The new one is for PowerShell 5.1.
2. DAY row 15 wrote the record of the freeze with `>`. PowerShell 5.1 makes UTF-16 of that. The script now writes the file itself.
3. In my own first text, **a Python that isn't found left the old exit 0, so seventeen steps "passed" without a test.** Now 99 stands there, and the steps stop.
4. FREEZE named only the five decisions on the operations, `sha256sum`, and old digests for edition 3's steps.

The blocks marked `both` ran from the page with PowerShell 7.4 on Linux. The others were parsed, and I looked at how their words reach Python. **Nothing ran on 5.1.** What only a PC can show, the order, and what can run at the same time stand at the end of [INSTALL.md](INSTALL.md): about a quarter of an hour of machine time on Linux, without the builds and the rows with a plan. Windows times: nobody has any.

## 7. What stands between this and a freeze

| | What | Who |
|---|---|---|
| 1 | other prices for division and product, yes or no. First of all | owner |
| 2 | the four points beyond the five rules | owner |
| 3 | patches 15, 16, 17, the line in patch 5, `fill_freeze.py`, INSTALL, DAY, FREEZE | reader |
| 4 | the page's sentence on calls in last place: delivered, read, put in | its session, then a reader |
| 5 | one hand check of the page's price table against `descriptor.json`, since no test does it | reader |
| 6 | INSTALL 0 to 3: seventeen patches, two images, their tests | PC |
| 7 | the source gate's new number, yes or no | PC, then owner |
| 8 | INSTALL 4: 21 tests, two older checks, two long rows | PC |
| 9 | the six rows with a plan | PC, by whoever has the maker of plans |
| 10 | decisions entered, all commits pushed at once, bytes compared in a fresh clone | PC, then a reader |
| 11 | the yes to the freeze, with the page's digest | owner |
| 12 | FREEZE.md filled, checked, pushed | PC, then a reader |

**If the prices change,** this becomes void: the rows and digests of `divides`, and with the product also those of `never-divides`; every count of edition 4's set, evaluator and compiled; the tests `a4_*`; faults 1 and 19; the page's digest and the table of trees; and patches 1 to 4 and 9, which must be made anew. **This stands:** the verdicts on 13 and 14, what patches 15 to 17 say (they must be fitted again), edition 3's results, the PowerShell pages but for their numbers.

## NOT RUN

Windows, PowerShell 5.1, the pinned compiler, the real launcher and gate on a plan, the source gate, `check_pins.py`, and the **probe build** (its sources have the same bytes as in the last report). Drawn starts and the earlier banks of faults: not repeated. `older.py`: not repeated, no patch after 14 changes what a compiled program is made of.

Lessons: a patch that applies cleanly on a moved main can still fail its own test, so after a fit run the tests of every step, not only at the end; and in PowerShell set the exit code to a wrong value before each program, since one that isn't found leaves the old 0.
New ideas: (1) a kept test that reads the price table out of an edition's page and holds it against the descriptor (editions 3 and 4, before the freeze); (2) hold `long_rows.py` against real images of a whole set, as checks/account.py does (tests of the comparers); (3) after each mend of a page, give the same runs to fresh readers, and count only those (every page that judges); (4) play each install page once with a program that is missing (install cards).
