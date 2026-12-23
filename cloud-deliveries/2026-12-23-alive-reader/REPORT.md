# Second reader of the page on what is alive

**Verdicts**

- **PAGE.md: right in its numbers, accept after small repairs.** Twelve programs worked out by me, by a reader who saw only the page, and by the evaluator: every check agrees. The repairs are words ([PAGE-FIXES.md](PAGE-FIXES.md)). One is more: the list of parts replaces a DECIDED paragraph of edition 3, and the page doesn't say so.
- **Patch 1 (the limit): right.** Patch 2 (the list): right. No difference on 80 drawn programs with them alone, and both are in the merge below.
- **The merge with the seven operations is built, and right as far as tested.** 2,000 drawn programs, 30,164 runs, 254,231 checks against a second counting: no difference. Both silent places in the division are right now, and a planted fault in each is seen ([MERGE.md](MERGE.md)).
- **The rule for an open call holds.** One sentence about shared operands is too narrow. What the *running* call holds never shows: 200 names fit in L = 1 ([CALL-RULE.md](CALL-RULE.md)).
- **BOUND.md: the claim can be saved, the text needs repair.** Step 2 has an error with an easy repair. **And today's evaluator breaks the bound:** a loop with a constant amount alive grows from 8 to 68 MB in 20,000 turns, in edition 3 too. The cause is a list of all payments in `core.ml`. One line ends it, and no byte of a record changes ([BOUND-READ.md](BOUND-READ.md)).
- **For the programs on the shelf the bound is worth nothing in bytes** (3 to 185 cells against 5 MB for the bare process). It begins to matter at some thousand cells.

**Still open**

1. **Owner:** the three questions, in [OWNER.md](OWNER.md). It is new because question 3 touches a decision, and question 2 has numbers from real programs.
2. `3-ledger.patch` concerns edition 3's evaluator as well. It has no pins, and whether a frozen edition's evaluator may take it isn't mine to decide.
3. The merge needs a reader who hasn't written it. I wrote both the merge and the second counting, and I had read the patches before I wrote the counting.
4. A third way for names (a call in last place lets go of all) is an idea, tried only in my counter ([NAMES.md](NAMES.md)).
5. The tools that read `result` don't know the list yet.

**The parts**

| Task | File |
|---|---|
| 1, 2 | [twelve/](twelve/COMPARED.md): programs, my answers (committed first), the comparison |
| 3 | [CALL-RULE.md](CALL-RULE.md), runs in `attack.txt` |
| 4 | [BOUND-READ.md](BOUND-READ.md), runs in `leak.txt`, `memory.txt`, `shelf.txt` |
| 5 | [NAMES.md](NAMES.md), runs in `names.txt`, `rules.txt` |
| 6 | [PRINTED-LIST.md](PRINTED-LIST.md), `tools/parts.py` |
| 7 | [MERGE.md](MERGE.md), `patches/`, runs in `drawn.txt`, `planted.txt`, `older.txt` |
| 8 | this page, [PAGE-FIXES.md](PAGE-FIXES.md), [OWNER.md](OWNER.md) |

**To run again.** `tools/build.py` (from the branch seven-in-todays-evaluator) makes an image. Each script in `tools/` says at its top what it needs. Everything here is INFERENCE from my own runs on Linux with OCaml 4.14.1, unless marked.

**NOT RUN:** Windows, the source gate, `compiler/check_pins.py`, failures of storage or delivery, compiled programs (the author's numbers for them are neither confirmed nor doubted), Lean, the older evaluator patch for the last read. A search for faults in drawn programs proves nothing about programs that the draw doesn't make.

Lessons: a measurement with a floor (13 MB here) can hide the very thing it looks for. Measure the process alone, and let the run grow until a leak would show (`tools/leak.py`, `tools/rss.c`).
New ideas: PROPOSED · a kept check that a long loop needs no more memory than a short one (evaluator suites); draw programs whose names begin with n for numbers, since a blind draw mostly tests wrong kinds (all drawn tests, `tools/draw.py`); use the shelf beside drawn programs for each question about cost, since the two gave opposite pictures of question 2 (cards); keep only the last payment in the evaluator (`3-ledger.patch`).
