# The guard's last lines, and a drawer of ten small definitions

- **B: GO, with one mend first.** All its unread lines are right but for one hole in the search for axioms: two files that each take the other's theorem as an axiom prove `False`, and the whole check passes. [Patch 1](patches/1-guard-E3.patch), five lines, closes it.
- **A: right, but nothing of it goes in.** All ten theorems hold in any program, at any place, under any name. The drawer saves nothing: a program with three of the ten has 98 sites instead of 37, costs 23 to 28 % more work, and its proof is as long (14 lines).
- In place of A: one passage for the page on writing a program, two comparisons to copy.

Order and commands: [INSTALL.md](INSTALL.md). Written 2026-12-24T15:33:47Z. SOURCE, run here on Linux, unless marked.

## B, by group. [B-READING.md](B-READING.md)

| Lines | Verdict |
|---|---|
| `Fingerprint.lean`, the search for axioms | **GO with patch 1.** My five ways, planned before reading, are stopped. A sixth, found while reading, passed |
| `check.py`: `check`, and `faults` from `pins` on | GO |
| the false example, the last three paragraphs of the README | GO |
| L5, L10, L15, L17 of the layout page | GO: two programs planned by hand, 0 of 309 answers differ from the emitter's text |
| the writer: `find_tables`, `find_groups`, `Tree.choice` | GO: 0 of 1,067 texts differ, 20 of 20 slips noticed |

With the mend both folders pass, no fingerprint moves, and the planted files do as they should: [69 of 69](guard/faults-E3.txt) in edition 3 and [37 of 37](guard/faults-E4.txt) in edition 4, one honest file in each. The new fault passes B's guard in both.

## A, by question. [A-READING.md](A-READING.md)

- **Statements:** right. All ten follow with every definition written out. About the price they say nothing; four more theorems give it for `bit` and `mask`. The formula on the page for the other eight isn't proved, but agrees with the evaluator on 400 of 400 calls of all ten.
- **The option:** it carries nothing. An operation on a wrong value already gives none. No program on the shelf would get shorter or cheaper: 09, 11 and 13 would pay 39 to 62 % more work.
- **A plain drawer** would be better and needs no condition. But the shelf has `eq`, `lt` and `le` that way already, each with its value in one line. Not worth a folder.
- **The script** keeps the meaning, with one bad case: it puts `mul`, `quotient`, `remainder`, `bit` or `mask` into a program of edition 3 without a word, and the evaluator then refuses the whole program. The record can change in the name of ⟨⟩.

## Still open

1. **Another reader** for my lines: five in `Fingerprint.lean`, one fault in each `check.py`, the passage in `WRITE.md` and its 10 lines in `check_pages.py`.
2. **For the team:** the audits of `reference/lean/E3` and `E4` use Lean's `collectAxioms`, which should have the same blind spot (INFERENCE). Edition 3 is covered by patch 1, since its fingerprints use the same file. Edition 4's own folder has no fingerprints; there only the search for the word `axiom` stands in the way. I changed nothing there before the freeze.
3. **For the team:** a false theorem put past the kernel in a new file of `../E3` passes the check of `E3-shelf`; edition 3's own check stops it. Run both after a change there.
4. **Owner:** patch 3 changes a page for visitors.
5. NOT RUN: Windows; both checks with `--fresh` (I built from nothing once, before the patches, which change no proof); the pinned compiler and `check_pins.py`; any compiled C.

Before the plans I had read B's own pages and A's page on the bit and the mask, so those two weren't among the three that I judged unseen.

Lessons: what holds file by file need not hold for the files together; ask of every check which of the two it reads, and plant a fault that needs two files.
New ideas: PROPOSED (1) tell the makers of Lean that `collectAxioms` and `leanchecker` together miss two files that prove each other's axiom, if the owner agrees (outside) · (2) a kept count of what a proposed definition saves, in sites, price and lines of proof, before theorems are written for it (cards for authors) · (3) let every tool that writes into a program run the evaluator once on the result (tools for users)
