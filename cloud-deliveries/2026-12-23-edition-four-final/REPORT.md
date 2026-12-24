# Edition 4, the last pieces

| What | Verdict |
|---|---|
| **Patch 10** (a run that broke off) | **RETURN**, mended by patch 14. What it says is right, but two kinds of run still got different answers from page, runner and comparers |
| **Patch 11** (limit test) | **PASS WITH NITS.** On Windows it would have taken compiler and environment from the shell; patch 14 takes those of the build |
| **Patch 12** (words) | **PASS WITH NITS.** Three of its five sentences have one reading, one needs a word less doubt, one has two readings; patch 14 mends that one |
| **INSTALL-CHANGES.md** | **PASS WITH NITS.** Taken in |
| **The series** | fourteen patches on main `4f07c55f`, complete on Linux. **Not ready for the freeze until the points below are done** |

**Still open**
1. **Somebody else has to read patches 13 and 14.** I wrote both. 14 is a must, 13 is the five mays.
2. **The owner's word on how a broken-off run is judged** (patches 10, 12, 13, 14, sections E4-e to E4-g). [OWNER.md](OWNER.md) asks for it.
3. **Windows: NOT RUN**, nothing of it. First the four tests of INSTALL 16, then the two images and the source gate's number.
4. Six rows of INSTALL 16 have no whole command, since their plans aren't in the public repository.
5. **The comparer for long runs isn't on main** (last fetched at the end of this work, main still `4f07c55f`). [PLACES.md](PLACES.md) and two scripts are ready for it.
6. The two comparers still judge exit 2 otherwise than the page (part 1). They aren't frozen, so this can wait.

Statements are INFERENCE from my own runs on Linux (OCaml 4.14.1, gcc 13), unless marked. Start with [INSTALL.md](INSTALL.md), then [DAY.md](DAY.md) and [FREEZE.md](FREEZE.md).

## 1. Patch 10: twenty programs, three judges

Each program went through the whole judgement of the runner and of both comparers. For `a1_compare.py` I made the receipt and replaced the tables of expected rows, since no start of this set is in them.

| | With patch 10 | With patch 14 |
|---|---|---|
| all three agree, and with the final page | 16 of 20 | 17 of 20 |
| the runner agrees with the final page | 18 of 20 | **20 of 20** |

A comparer that gives no verdict counts here as "incomplete". The lists are in [results/](results).

**First gap: a compiled program's own stop.** If there is no room for the line of an event, an image writes a stop with the cause "memory guard" and ends with exit 3. That isn't the beginning of the expected record, so page and runner called an honest image wrong, while both comparers say "incomplete". This happens: I let each request for storage fail in turn in a real image, and 34 of the 135 broken-off runs ended so. Over 14 programs it was 148 of 1,200, and with patch 14 the runner calls all of them incomplete. The page now names this stop beside the bound on open calls.

**Second gap: exit 2 without a word.** The page says that it shows no refusal. The runner called it "different", or a match where a refusal was due. Now it is incomplete. An exit 2 with words is a refusal; the runner can't read whether the words say "out of memory", and its README says so.

**What stays:** `a1_compare.py` calls an exit 2 of an image a mismatch, also when the lines are right or no word stands there. `stream_compare.py` calls a refusal in words "incomplete". Neither ever says agreement. PROPOSED: mend them with the next change of the comparers, not on the day of a freeze.

Six rules of the runner were taken out one at a time, and its own tests noticed each.

## 2. Patch 12, by a reader who knew nothing

The reader had only the pages, and got the new sentences of 12, 13 and 14 together.

| Sentence of patch 12 | Reading |
|---|---|
| kinds of row named early | one |
| "an *action* is one step here" | one |
| "again but for a certified stop" | one, and true |
| "says so outside the record" | **two**: a file of its own would do, and it wasn't clear which refusals are meant. Now: "says on standard error that it refuses the document", for every exit 2 by a rule of the page |
| "standard output" | one |

**None changes a price, a result or a byte of a right record.** Only the fourth obliges a build, and to nothing but words on standard error. The reader also found a must in my first text of patch 14: it contradicted three other sentences. That is mended, but nobody has read the mended text blind.

## 3. The five mays, patch 13

| Sentence | Why it is worth it |
|---|---|
| events, time and storage are limits too | else a judge who stops a run after an hour has no rule |
| "A build may ask", not "An image asks" | else it reads as an order to every build |
| exit 0 says that the record is whole | else a short record could be called broken off |
| a build that lacks a row takes neither exit 0 nor 2 | else it looks like a refusal of the document |
| "When this page was frozen, they differed" | the old sentence becomes untrue as soon as those pages change |

Left out: the order among E4's own files (no difference is known), "fragment", the letters, and the rest of the list.

## 4. The series

The sh blocks of INSTALL.md ran from the page in fresh clones, on this main and on one with two small commits more, the last time straight from GitHub: fourteen commits, the trees of the table, "Back" to no difference. Step 15 and the freeze script ran with stand-ins for images and record. New against the earlier texts: the commits by name, a second clone of the old main, `tools/older.py` for the older profiles, an expected answer for each of the first four tests, and the rows without a command named as such. FREEZE.md now lists `checks.json`.

## 5. When main moves

`tools/refit.sh` fits the series and `tools/fit.py` says whether anything but line numbers and context changed. Tried on a main that I made up, with two conflicts. Four planted changes were noticed. **The card's list was too short:** patches 2 and 6 touch those files as well, 9 only their test. No tool sees code that the new commit *copies* into `long_rows.py`; PLACES.md says what to search for.

## 6. On the final tree

| What | Result |
|---|---|
| set of edition 4, evaluator | 1,104 of 1,104; the same renamed, and with the probe build |
| the same, compiled, both modes | 2,208 runs: 1,856 match, 76 only reported, 252 refused as due, 12 no image, 12 incomplete, **0 different** |
| edition 3's set | PASS in all four forms. Compiled: 421 of 434 run, none differs, 13 can't run, as before |
| the 13 suites; the comparers' tests; the limit test | equal; pass; 23 cases, 3 faults noticed |
| 2,000 new drawn starts, blind evaluator against ours | 4,000 runs, **0 different**. With one wrong step in a price, 160 of 400 differ |
| the other 16 long tests of the PC's list | exit 0, nothing failed |
| **`a1_offer`, `a1_rules`, `a1_jumps`** | **exit 0, nothing failed**, with gcc and mingw in place of the pinned compiler. Nobody had seen them end before |
| older profiles, main against the final tree | the same assembly text, but for the two of edition 3, as patch 5 intends |

All of it: [results/tests.txt](results/tests.txt).

## NOT RUN

- Windows, the pinned compiler, the launcher, the source gate, `check_pins.py`. `test_a1_import.py` needs a Windows module and stops at it on Linux, on main as well.
- The drawn starts on compiled programs, and the earlier banks of faults: only pages, the runner and one test changed since the review ran them.
- The changed `a4_limit.py` with a real `build.json`.

Lessons: before a page says what a program may leave behind when it breaks off, let each request for storage of a real image fail once and hold what it wrote against the sentence (checks/norooms.py); here that showed a contradiction that three readings had missed.
New ideas: (1) feed every judge the same small list of broken-off runs in one kept test, so that they can't drift apart (tests of the comparers); (2) use `fit.py` for every series that has to follow a moving main (install cards); (3) let a Linux run borrow mingw for the tests that read assembly text, so that fewer tests wait for the PC (cloud checks); (4) a script that runs the blocks of an install page from the page itself, as was done here (every install card).
