# 0403 · Are two values equal: findings

**Verdict: PASS WITH NITS** as a study with nothing adopted. Its numbers are right. Its preferred form C shouldn't be adopted as written. The page for the owner is [OWNER.md](OWNER.md).

INFERENCE, by `python3 -B equal.py FOLDER-OF-0403` (outputs in RESULTS.txt). The model is separate code, written from PRICE.md after its author, a subagent, had also seen the study's code; so it isn't blind. I reran it and read its core.
- The archived prices and answers are repeated: 110 controls, 169 orders, 6 separators, 22 comparisons of 12 programs.
- Answers right on 30,625 pairs of small values; order laws on all triples of 175 values.
- 6,400 settings of sharing: result, price and refusal never differ.
- Steps carried out are at most 1.125 times the work paid. Each price is known from the heads just read, so no search for sizes goes unpaid.
- Planted faults seen: "same cell, so equal" (88 of 110 controls, 2,307 settings differ), one step too cheap (11 of 110).

| | Finding | Smallest example |
|---|---|---|
| 1 | "Equal" is `none`, as is a read out of range (CANDIDATES.md, C1) | an analysis that falls through gives `none`, and a checker accepts it |
| 2 | The price uses the rank of a choice's name among all declared choices (PRICE.md, second paragraph) | `none` = `none`: 20, with two unused choices 22 |
| 3 | Cheaper than E3's `compare.same-width` for the same question; the working space 4p is missing | width 1: 10 against 24 |
| 4 | `same` (DESIGN §15.2, decided) is no candidate | – |
| 5 | Each record line repeats the whole path, so a record grows with the square of the work | a chain of depth 400: work 2,813, 240,600 path entries |
| 6 | SEPARATORS.jsonl gives wrong sizes; no price uses them | (2,2) with T = 1, height 1; right is 3 and 2 |
| 7 | "Independent recurrence" is a second program of the same author | – |

SOURCE for 4: `docs/design/DESIGN.md` line 1867. The author names the limits: no edition 3 records, no native run. INFERENCE for "no demand": the study's own count finds uses of equality of fractions, (1,2) = (2,4), which is another relation.

NOT RUN: the study's scripts, a replay of its 7,016 library rows, the evaluator, times, the "distinct parts" price that OWNER.md suggests (PROPOSED, no schedule or proof yet).
