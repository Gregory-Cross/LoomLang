# The third reader's report

**One list installs everything: GO, after the freeze of edition 4.** Twenty patches in the series and fifteen questions for the owner: [LIST.md](LIST.md). How: [INSTALL.md](INSTALL.md). It takes the place of `after-the-freeze`, `last-reader`, `second-lines` and `four-new-programs`; install none of these beside it.

| Part | Verdict |
|---|---|
| **A**, second-lines | **GO, mended.** The engine in the browser is right. Three sentences were not, and five borders of its limits were untested |
| **B**, four new programs | **GO, mended.** Both proofs say what the pages say, about the program on the shelf. Page 22 promised too much, and the check guarded five theorems too thinly |
| **C**, the written form | **GO as a trial tool.** Before it is called fixed, five things must be settled: [the verdict](04-C-WRITTEN-FORM.md) |
| last-reader, whose report came while I worked | **GO, mended**; the list stands on its series ([each finding](05-LAST-READER.md)) |

**Is a published theorem in doubt? No.** But the check that guards the proofs still had a hole after last-reader's cure: **1 = 2 passed, in edition 3 and in edition 4.** Two false theorems in four files can hide behind each other. I planted it, saw it pass, and it is closed (`series/17`). Nothing in the repository uses it: all four folders pass with the new check.

## Still open

1. **For the owner: yes or no to a … o**, one question each in LIST.md. New are n (may the page in the browser run edition 4 too?) and o (begin with edition 4?). Every allowed choice works: all 8,320 were applied. My lean: yes to all, a on the day of the freeze and not before.
2. **Letters have changed.** last-reader and four-new-programs had both used j. The j, k, l of four-new-programs are now **k, l, m**.
3. **main moved while I worked.** Twelve of the older base patches are on it now, and one new sentence on the front page would have stopped patch a. The list is fitted to main at `9100b7f1`. If main moves again in a file that a patch touches, `apply.py` stops and names it.
4. The question *before* the freeze, on unexpected exit numbers (after-the-freeze, REPORT.md), still waits for the owner's yes.
5. For C, somebody has to decide: does a variable of one rule forbid the same name in *another* rule? The tool says yes, the page's reader no.
6. The freeze was played by a stand-in. If it changes a price or an operation, stop: prices stand in proofs and on pages.

## What was found that mattered most

| | Where | Mended in |
|---|---|---|
| 1 = 2 passes the check of the proofs | both editions | `series/17` |
| with b and without h the shelf's own `run.py all` broke off after 40 lines | last-reader's b | `owner/b` |
| B could not be installed together with A, nor 22 without 21, nor either without the new order of the shelf | both | `owner/kl-…`, one patch for each case |
| "`run.py` answers up to 13 lines": two circuits of 20 gates each can already be too long. And the allowance named there is refused without h | page 22 | `owner/l-1` |
| `raw_returns` of 22 could be weakened to say nothing, unseen | audit of `E4-shelf` | `series/19` |
| a huge number of seconds switched the time limit off without a word | `stream-loop.py` | `owner/m` |
| the install script could print another address than the one that a push makes public | last-reader's `apply.py` | `apply.py` |

All else: [A and B](02-A-AND-B.md), with the place of each clash. What I expected before I opened them: [01-EXPECTED.md](01-EXPECTED.md).

## What was run

SOURCE, Linux, four processors. The tree with every yes is `f978fc01dc946b303a99acef1c4c4e1ddb9e7c4f`. The Lean runs, the writer, the compile script and the browser's tests had a tree that differs from it in two sentences, on the pages of 18 and 22. Logs: [logs](logs).

| | Result |
|---|---|
| from nothing | `E3` 35 files, `E4` 48, `E3-shelf` 69, `E4-shelf` 131: all passed |
| planted faults, whole sets | `E3-shelf` 85 of 85, `E4-shelf` 85 of 85 |
| the hole, planted in `E3` and `E4` | old check: 0 noticed of 1, in each. New: 1 of 1, in each |
| shelf; pages; page on proofs | 52 of 52 `MATCH`; 520 as printed, 0 not; as they say. With every no: 30, and 291 with 0 not |
| writer, its slips, kept starts, compile script | 0 wrong; 20 of 20; 12 of 12; all passed |
| the playground against the evaluator | nine parts, 0 differ; `all as worked out by hand` |
| faults of our own for each part | A: eight in the engine, three seen before, all eight with the new cases; the theorem on what enters, noticed. B: statements and programs of 21 and 22, all noticed now |
| `apply.py` on new clones from GitHub | twice with every yes, twice with every no: the same tree each time, about 20 s. Wrong patch, message, letter, plan or page: it stops |

## What nobody has read even now

- **The last small changes, seen only by me:** the clause on page 22 about circuits of 20 gates, one sentence on page 18, patch a's fit to today's main (its result is the same page as before), and INSTALL.md and LIST.md in their last form.
- **The guard in `series/17`** was read by a second subagent but built only by me. It is five lines, and the next thing worth attacking.
- The older sentences of the owner's a to i, which last-reader and after-the-freeze read. Here only what had changed since was read.
- The inner steps of program 20's proof: read by Lean's kernel, not by us.
- C: sections 5 to 7 of EXACT.md, but in passing. No person has yet written with the form.

All readers here, I too, are language models. **No person has read these lines.**

**NOT RUN:** Windows, macOS, Firefox, Safari, a telephone; the whole fault sets of `E3` and `E4` with the new guard (only the new fault in each); the pinned compiler and `check_pins.py`; edition 4 as it will really be frozen.

Lessons: ask of each guard not only what a file *has* but what it *uses*, and plant the neighbour of every fault that was just cured; and a reader's own mend needs a reader too: one proposed fingerprint was wrong, and only the run from nothing showed it.
New ideas: PROPOSED (1) keep lists that every new program changes (the shelf's page, its catalogue, the digest in `run.py`) in patches of their own, one for each case, or let a script write them (all deliveries) · (2) test a list of patches by the state of the files that each touches: all 8,320 choices then take ten seconds in place of hours (`checks/joining/plan3.py`) · (3) `run.py all` once for each of the owner's letters alone, for a break like that of b without h shows only there (examples)
