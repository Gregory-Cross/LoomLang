# 0305 · Expected, written before opening the author's scripts and data

Read so far: the card's task, EDITION.md (E3), PROGRAM-INPUT.md, REPORT.md of the delivery. Not yet read: analyze_normal.py, SUMMARY.json, logs, the 0299 generator.

## What must hold
1. The logs decode to the lengths and SHA-256 of INDEX.json. 4,969 build rows, 19,849 run rows, 1 duplicate, 19,020 agreements = 11,270 returns + 7,750 stops, 820 refusals of the tool, 4 depth stops, 4 stream caps.
2. Each agreement: both sides exit 0, the last record is a `public-projection`, equal lengths and digests. A pair where both sides exit 2, or both write nothing, is no agreement.
3. 4 observations per program (2 observers x funded and one variation), so 19,020 pairs rest on at most 4,759 programs. The number of distinct documents may be lower still.
4. Repeating a drawn pair on another machine gives the recorded digest, since the record has no time, path or build name in it.

## What could be wrong, and what would show it
| Doubt | Sign |
|---|---|
| counts by hand | own reading script gives other numbers |
| agreement is a comparison of digests of the same stream, or both ends refused | equal digests for different programs, or very short streams, exit codes not 0 |
| programs are nearly alike | few distinct shapes (sites with names, numbers and grant taken away) |
| "written form" is not "reached form" | a drawn program writes a form in an arm that no run enters |
| the run's end hides a failure | the last rows stand just before a hard case; the missing numbers aren't a plain tail |
| paper model checks nothing | it predicts only the final result or is made from the evaluator's own record |

## Predictions
- P1 The counts agree with the logs. P2 No drawn pair differs. P3 The digests can be reproduced only with generator and numbering; if numbering or the variant rule is missing, that must be said.
- P4 Frequently reached: literal, local, tuple, case, add/sub/compare on naturals, analysis with a chosen arm.
- P5 Rare or never reached (to be measured on run records): offered compound input; naturals over 64 bits as results; `builtin_pool` with other members than empty and none, or empty; labels without a root; repeated positions of one `prim` (one child twice); `undetermined` construction deficit; visits over 1 outside the special loops; recursion that isn't a tail call; self jump with nested binders; none as call argument with its structural origin; stops inside a subject with 2 or more open analyses; stop of the entry event; a zero grant; selection of an occurrence that is never reached, or visit 2 and more; pre-entry reports; `else` by unmapped ordinal; declared choices with count 0 or 1; a choice with an unusual name (UTF-8, empty).
- P6 Never reached by construction: rules (the compiled subset excludes them), direct analysis as an operand (B14).
- P7 A planted change of a price, of a record field and of a stop in the C text is seen by a byte comparison in every run that reaches it.
- P8 The report itself admits that it can't be replayed from the delivery; if the generator of 0299 fills this, the claim gets stronger. If not, the 19,020 are author evidence only.

## Form list measured (fixed now, before the measurement)
Price rows of E3-b split by variant; let; analysis: branch, else, outside with and without else, binding read or unread; empty tuple; repeated field; interned hit; choice used: option, order, truth, declared; let as operand, argument, field, payload, subject, body; nested calls; self tail call; other recursion; visit > 1; offered compound; widths > 32, > 64, > 128 as operand and as result; builtin_pool members; unrooted label; bare none as argument, field, payload, subject, operand and result; stop at each phase and each row; refusal axis work, construction, both; undetermined deficit; open analyses at a stop 0, 1, 2+; linked selection: committed, never reached, visit > 1; entry event stopped; rules; pre-entry reports.
