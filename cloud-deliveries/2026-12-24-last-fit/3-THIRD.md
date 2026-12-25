# 3. Is there a third kind of text?

**None was found.** In 80,992 runs of 2,738 texts that the compiler never wrote and the checker accepts, no supposition was false of the real runtime. The script finds both known kinds by itself, if the two clauses are taken away. But the search found **one place where the words promised more than the theorem says**; mended in step 67.

SOURCE unless marked: Linux, gcc 13, production form. A subagent wrote and ran the script within 67 minutes; I read its page, repeated both findings below and judged them. The long form with every number: [third/NOTES.md](third/NOTES.md), raw: [third/gen.txt](third/gen.txt).

| | |
|---|---|
| texts | ten: sum, turns, three, count, two, ways, branch, shared, zero, entry |
| changes | each number and each name, alone, at two places or everywhere; lines doubled, exchanged; also a changed *program* laid out anew |
| judged | 158,413 changed texts, by "is it the text of SOME program?", not only of its own |
| accepted | 17,150 other texts; 2,738 of them, with the kept ones, built and run |
| runs | 80,992, of which 8,292 with the address and undefined-behaviour checks. Own offer, less work, less construction, other inputs, ordered stops, starts with a ground |
| ended with exit 0 | 60,759. **60,734 compared with what the suppositions leave possible: 0 differences.** For 25 Lean gave no answer in 120 s |
| records equal to the evaluator's | 22,431, and 72 more up to the order of members. **24 differ: the first finding** |
| the instrument | with the clauses taken away it found the choice declared twice, both ways round, and the array of 2^64 + n cells |

## The two findings

**1. Names (a fault of the words, mended).** In the kept text `count`, one variable name of a rule's head is changed so that it stands there twice. `accepts` and `belongs` say yes, Lean's `admitted` and `screened` hold, and the image ends with exit 0 and a run. The evaluator gives a **report**, `duplicate-pattern-variable`. So a reader of "for programs that the language admits" expects what the theorem doesn't give: its program has numbers in place of names, and no premise asks about names.

- No supposition is false: the image does what the text says. `textcheck4` refuses the document, and the compiler writes another text for it. About 190 generated texts are of this class.
- Step 67 says it in README and THEOREMS. PROPOSED, NOT RUN: a clause on names in `belongs`, so that the theorem itself asks.
- Again: `python3 -B third/names.py CLONE NEW_FOLDER EVALUATOR`.

**2. A driver's array may be far too large (no fault).** The check takes any room from the needed one up to 2^63 - 1. From 2^20 cells on the run ends with signal 11 before any last line; with more stack it is right. `a1_carry` writes every cell, so it can't end with exit 0 and a wrong record (INFERENCE). A full stack is a limit here as for any deep recursion, which the compiler's own texts meet too. That is why I don't count it as a third kind.

- PROPOSED, NOT RUN: some way of the driver has exactly `room` arguments. It would move 48 fingerprints for no gain in truth, so it isn't in the series.
- Again: `python3 -B third/room.py CLONE NEW_FOLDER EVALUATOR`.

## What this doesn't show

- It is a search, no proof. For 18 of 20 lists of changes a bound was reached, and 14,182 accepted texts were not run; [gen.txt](third/gen.txt) says how many for each text.
- NOT RUN: Windows and its compiler, other options of gcc, the development form, texts of more than 400 rows, storage that is refused.
- The lines before `#include "a1.h"` are no part of the text that is checked. The theorem says nothing about them.
