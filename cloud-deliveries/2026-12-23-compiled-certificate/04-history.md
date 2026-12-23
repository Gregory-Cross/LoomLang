# Does the checker depend on how the writer writes?

(Made by a subagent; the reviewer repeated two commits, 505 documents each. Its scripts are in `history/`.)

Yes. It rebuilds the whole text of the base's writer and compares it (SOURCE: checker.py required_lines, check). Only the length of blank runs is free.

## 1 and 2. The writer's history, 505 documents, checker 0449 (0438 gives the same counts)
Production text; development text equal on all 505 for every commit. "Runs" = 9 starts (6 documents, one again with three small grants) x 2 modes x 2 observers.

| commit | date (2026) | compiled | accepted | refused | why | record right? (runs equal) |
|---|---|---|---|---|---|---|
| 1b02327 | 12-22 | 505 | 0 | 505 | node rows end 4 columns early (16 of 20), image 6 early (25 of 31) | yes, 36/36, evaluator of that commit |
| 8d7c138 | 12-22 | 505 | 0 | 505 | same text as 1b02327 | yes, 36/36, evaluator source as 1b02327 |
| d46a5fe | 12-22 | 505 | 0 | 505 | rows 18 of 20 (tag added), image 25 of 31 | yes, 36/36, same evaluator |
| 7bae139 | 12-22 | 505 | 0 | 505 | rows 19 of 20 (arms added), image 28 of 31 (subjects, count, screened) | yes, 36/36, same evaluator |
| 724fd4f | 12-22 | 505 | 0 | 505 | rows 19 of 20, image 29 of 31 (first put in the middle) | yes, 36/36, evaluator of that commit |
| b7d035d | 12-22 | 505 | 0 | 505 | same text as 724fd4f | yes, 36/36, evaluator source as 724fd4f |
| cb15f11 | 12-23 | 505 | 0 | 505 | same text as 724fd4f | yes, 36/36, same evaluator |
| 3240bc1 (not the six files) | 12-23 | 505 | 0 | 505 | same text as 724fd4f | yes, 36/36, same evaluator |
| 49c09dd | 12-23 | 505 | 505 | 0 | text equal to the base's (heads, ruled, count added) | yes, 36/36, same evaluator; 16/36 with the base's |
| ab2a488 | 12-23 | 505 | 505 | 0 | same | yes, 36/36, same evaluator; 16/36 with the base's |
| 01d6b42 | 12-23 | 505 | 505 | 0 | same | yes, 36/36, base's evaluator |
| 7a16a95 | 12-23 | 505 | 505 | 0 | same | yes, 36/36, base's evaluator |
| 93fdc26 (base) | 12-23 | 505 | 505 | 0 | same | yes, 36/36 |

1ed6404, before E3: the writer refuses all 505. dcb7e11 (runtime only, no writer file): 36/36 with the base's evaluator.

Findings
- SOURCE: no refused text was wrong. All refused texts differ from the base only in node rows and the image row, by constant columns (NULL or 0) for features that these programs lack. Body, args, headers and diagnostics are equal in all 505.
- SOURCE: after 1b02327 ten commits changed the six files. Four changed the text of these programs (d46a5fe, 7bae139, 724fd4f, 49c09dd), six did not. Each of the four would have broken a checker with the earlier template.
- SOURCE: gcc -O1 makes the same object from the old and the base's text in the base's runtime: 20 of 20 documents for each of the four distinct old texts. gcc warns about missing initializers (the rig's -Werror would refuse). For 7bae139 the equality is by luck of zeros: its last columns stand at other members.
- SOURCE: with the base's evaluator the runs of 1b02327 to ab2a488 are 16/36 equal. In the three commits looked at (1b02327, 49c09dd, ab2a488) every difference is the member "interned" or the number of a formed value: the change of edition 3 in dcb7e11.
- SOURCE: so the same accepted text gives other records under the runtime of ab2a488 than under the base's. INFERENCE: an accept speaks of the text only; the runtime's version must be bound beside it.

## 3. Share of the repository's programs that the checker takes
All starts (program, context, profile) in tracked .json/.jsonl of 93fdc26: 2726, of them 2124 distinct.

| | starts | writer refuses | compiled | with a body | accepted |
|---|---|---|---|---|---|
| E3 | 1297 | 65 | 1232 | 1174 | 0 |
| E2 | 346 | 47 | 299 | 299 | 0 |
| E1 and unknown profiles | 481 | 233 | 248 | 248 | 0 |

E3, the checker's first reason (1232): profile 691, declarations 398, one unary entry 48, primitive (all compare) 47, natural pool 40, site names 8. E2 and E1: profile, all.
- SOURCE: every reason counted by itself, E3: declared choices 1018, pool value not a number 886, a3b-pair 689, case_of 505, several definitions 452, call 412, compare 392, case 360, let 336, rules 216.
- SOURCE: 185 of the 1174 have one plain unary definition with only the seven forms; the pool, the declarations, the profile or names stop them. 22 fail only by profile or names, 2 only by names of sites.
- NOT RUN: starts that test scripts draw at run time, starts inside other file kinds, and cloud deliveries' scripts.

## 4. PROPOSED changes of the writer, 20 documents each
| change | writer's own checks | runs equal | checker |
|---|---|---|---|
| ticket table one larger | pass | 80/80 | refuses 20 |
| visits declared before tickets | pass | 80/80 | refuses 20 |
| one comment line | pass | 80/80 | refuses 20 |
| diagnostic functions before the body | pass | 80/80 | refuses 20 |
| one unused cell below the temporaries, resolver and arms.places both changed | pass | 80/80 | refuses 20 |
| same, resolver only | refuse 20, "Form destination" | none | none |
| cells numbered backwards | refuse 16, "Lower order of filling"; 4 with one site are unchanged | 16/16 of the 4 | accepts the 4 |
| a blank after each comma of a node row | refuse 20, "Print heads" | none | none |

- SOURCE: five harmless changes, five times 20 of 20 refused.
- SOURCE: the backward numbering is no mere style: a stop empties cells from the last to the first (comment at calls.py `rises`).
- INFERENCE: a checker that reads the text into rows, cells and steps, takes missing last columns as zero, and states bounds (tickets at least so many, cells rising) would take all of these texts. Not built, NOT RUN.
