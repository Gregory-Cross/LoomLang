# What the blind readers said

Four fresh readers, each with only the pages (EDITION.md of edition 4 and 3, MEMBERS, DIVISION-PRICE) and [RUNS.md](RUNS.md). `mk.py` makes the ten outputs. B: incomplete, D: difference. My own answers were written down first (`my-answers.txt`).

| Run | Mine | Page after patch 14, readers 1 and 2 | Runner after patch 14 | Page after patch 17, readers 3 and 4 |
|---|---|---|---|---|
| 1 crash, cut line | B | B B | B | B B |
| 2 one wrong digit | D | D D | D | D D |
| 3 exit 2 without a word | B | B B | B | B (doubt) B |
| 4 refused document, exit 2, "out of memory" | B | B B | match (its README says so) | B B |
| 5 own stop, no room for a line | B | B B | B | B B |
| 6 own stop after a wrong line | D | D D | D | D D |
| **7** own stop at the bound, exit 0, nothing after it | B | **D D, both in doubt** | **B** | B B |
| 8 whole record, exit 1 | B | B B | B | B B |
| **9** own stop, cut off in its line | B | **D D, both in doubt** | D, the comparers B | B B |
| 10 one line too few, exit 0 | D | D D | D | D D |

What all readers still name after patch 17, none of which changes one of the ten verdicts (PROPOSED words, not in the series):

1. "**Exit:** 0 for every run that has a projection" stands against the exception. Add: "but for the exception below".
2. "such a refusal is a difference" (E4-f): with or without words on standard error? Say "a refusal with such words".
3. "An incomplete run ... that is a difference": which word wins? Say "then the run counts as a difference and no longer as incomplete".
4. "its bound on open calls": does the entry count? E3-g speaks of frames, so yes. Say "open calls, the entry included".
