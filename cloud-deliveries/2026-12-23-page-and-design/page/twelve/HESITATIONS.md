# Twelve starts from the page alone

SOURCE · `starts.jsonl`, `derive.py` and `predicted.jsonl` were committed and hashed (`FROZEN.sha256`) before I opened a patch, an evaluator or a record of one. I had read dot/0430's REPORT.md first. It names the requests and results of the contributor's ten starts, so mine are others.

**Result.** INFERENCE · 22 of 24 records are equal to the evaluator's, byte for byte, at the first comparison. The other two belong to start 09, which was wrong itself: its pool holds the number 7 under two labels, and E3-a wants unique content. The evaluator refuses it with exit 2. Repaired as `09-R1`: 2 of 2 equal.

| Start | What it asks of the page |
|---|---|
| 01 | 0 · 5: ranges of the emission when a factor is zero |
| 02 | 3 · 6 without room for its fifth cell, inside an open tuple |
| 03 | 7 divided by 5 − 5: a computed zero, one child written twice, no zero in the pool |
| 04 | 200 divided by 9, refused for work: S from 5 to R |
| 05 | 6 divided by itself, stopped at `hold` |
| 06 | 0 shifted left: zero test, no digit copied |
| 07 | 1 shifted left by 9 with a certificate, where point and lower end both become 0 |
| 08 | far shift to the right without construction |
| 09 | 8 and 7 have no digit in common |
| 10 | 13 xor 13 through a let, refused for work |
| 11 | a comparison as the subject of an analysis, stopped after its Commit |
| 12 | a shift of a wrong kind gives none, and no rule fits it |

## Where I hesitated

1. **The digits in `["natural",w,s]`.** Text or list? I took a list, which is wrong. My twelve starts don't use this form, so the comparison didn't show it; the larger sets did. E3-a doesn't say it plainly either ("Binary s"). `sets.py` puts it right. The patch says "a text".
2. **"then has the number of S" (E:97).** Only for a refused WorkCheck, or always? MEMBERS settles it.
3. **Two member lists.** E3-h and MEMBERS both claim to be complete. E:5 decides: E4 holds.
4. **The far shift.** Four places speak about it: the table, E:74, MEMBERS "SizePass", `header_size`. They agree. One would do.
5. **`requested` of a certified stop** has `null` twice, and `deficits` keeps its second number if D has only one. Clear after E:77 and E:101 together, not after either alone.
6. **`primitive` before the quote.** Absent (MEMBERS), "unreached" at a refusal. Clear only from the table.
7. **Unique content in the pool** stands only in E3-a. My start 09 broke it.

Where I didn't hesitate: prices, sets S and D, ranges, names, phases.

## To run again

`python3 -I derive.py starts.jsonl > p.jsonl; python3 compare.py EVALUATOR starts.jsonl p.jsonl`, and `python3 sets.py EVALUATOR SET.jsonl ...`. The evaluator is built by `checks/build.py` of the delivery `seven-in-todays-evaluator`.
