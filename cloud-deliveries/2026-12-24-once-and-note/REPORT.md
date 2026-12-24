# The faster record and the note, read by somebody else

| | Verdict |
|---|---|
| **Patch 2, each line formatted once** ([2-format-once](patches/2-format-once.patch)) | **GO**, after the freeze, once the PC has run [INSTALL.md](INSTALL.md). Not a byte of its runtime text is changed by me; it has a kept test now |
| **Patch 1, a run without its record** ([1-run-note](patches/1-run-note.patch)) | **GO on Linux in the mended form, if the owner says yes to the note.** The C part is as it was; the command had five gaps in what it checks, and one exit that contradicted its own design |

**Patch 2: I found no wrong byte.** 6,188 starts run before and after, among them ten long ones with 38 GB on each side, 29,468 with a refused request for storage, 5,180 with a broken write, and every record length for two starts: always the same bytes, exit and words. It saves 16 to 46 % of the time here (the author: 13 to 45 %); memory stays the same. It works because it keeps the ready line of the stop, whole and before the hold, and only *copies* from it ([01](01-promises.md), [02](02-once.md)).

**Patch 1: no claimed line was ever wrong, and none that was changed got past the settling.** 1,069 programs, both observers, by a comparer of my own. But the settling said "holds" to a false limit, a second maker, no maker at all; and the command ended with **0**, which a script reads as success. It ends with **5** now, like the program ([03](03-note.md)).

## Still open

1. **Windows, all of it: NOT RUN.** The pinned compiler, launcher, gate, `check_pins.py`, `test_a1_import.py`, the rows with a plan, PowerShell 5.1. The page's `both` blocks passed here with PowerShell 7.4, "Back" too.
2. **Patch 2 makes every image of editions 3 and 4 new, and either patch makes the receipts of all editions new**, since the units' text is bound. No digest inside the repository changes. If both are wanted, install them on one day. My guess is about an hour on the PC without the rows with a plan; nobody has measured it.
3. **The owner's yes or no to the note.** Patch 2 doesn't wait for it.
4. **Nobody but me has read** my two kept tests, the mends in `run-note.py` and `tools/same_text.py`.
5. One end can differ with patch 2 (INFERENCE, never met): storage that can't grow *and* a line that is too long, inside one copied part, is now told as `record bytes`, before as `memory guard`. Both incomplete, exit 3, and the page fixes no order.
6. Words of the note that a reader still stumbled on: "32 missing" (32 what?), and "HOLDS", which sounds like the whole note.
7. The proofs about the C text don't rest on patch 2. The *trial* of their suppositions does; I repeated a part of it on the patched runtime, 564,436 checks, no violation. Its planted faults and clang: NOT RUN.

## Where things are

| Task | File |
|---|---|
| 1, pushed before I opened a patch | [01-promises.md](01-promises.md) |
| 2 to 6 | [02-once.md](02-once.md) |
| 7, 8 | [03-note.md](03-note.md) |
| 9 | [04-tests.md](04-tests.md) |
| 10 | [INSTALL.md](INSTALL.md), [tools](tools) |
| scripts, raw results | [checks](checks), [results](results). They need a scratch folder in the variable `S`, laid out as their first lines say |

Both patches fit the ten patches with and without the page's mends, and the later series of `after-the-freeze`; in either order they give the same tree. Two subagents were used, both as readers of a note; the rest I did and judged myself. In 01 I had expected the patch to put off the stop line; it doesn't.

SOURCE, run or read here on Linux, unless marked. Written 2026-12-24T23:30:51Z.

Lessons: a limit tried two bytes to each side of every line's end missed a planted fault that trying every length found; where a trial costs a millisecond, try all, and let the limit be a number that the run reads (checks/ask.h, results/planted-2.txt).
New ideas: PROPOSED · keep checks/ask.c and turn.py as a standing trial of every change to the runtime: each request refused, each write broken, ends compared by place and not by number, 15 seconds for thirty starts (compiler/m2/development) · `start_context` is still spelled anew once for each event; its text could be kept for the whole run (a1_records.c) · any tool of ours that claims without showing should never end with 0 (compiler, SkeinLab)
