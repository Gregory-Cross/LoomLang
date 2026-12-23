# 0294 · Expected before opening the author's records and scripts

Read so far: the brief, EDITION.md, REFERENCE.md, BYTE-CASES.md, QUESTIONS.md, PROGRAM-INPUT.md, OBSERVATION.md, the author's REPORT.md and DOCUMENTS.jsonl. Not yet read: RECORD-*, RECORD-CENSUS.md, MEMBER-TRACE.md, all of the author's scripts. No run yet.

INFERENCE, by hand from the price table (paid W,C):
A01 191,19. A03 27,7. A04 3,0 unmatched, held []. A05 3,0 work cut at d.call with an unreached line. A06 1,0 cut at d.x, subject-cut lines first d.i then d.a.
A07 stop at d.r, work request 28 against 27, deficit 1, S={2,3}, D={0,1}, no digit read. A08 request 27 work, result width 2, deficit (0,1), after (37,1).
A09 request (6,3) against (1,1), deficits (5,2). A10 deficit (0,1). A11 deficit (0,1), no digit read. A12 one pre-entry report, exit 0. A02 not worked by hand: the evaluator decides.
All twelve documents should run with exit 0 in both observers.

Refutes the result: any of these numbers wrong in the author's records; a document that is refused; A12 not byte-equal after its LF; an order of events or structural lines other than the evaluator's.

Expected about silences: the pages give the pre-entry report, the schedule stop members and the three E3 differences of layout (FullHold, construction_affordable, no builtin_none) in words, but the layout of private-event, private-structure and the projection accesses only by pointing to evaluator lines (REF 74, 3534, 3655, 3812, 3838, 4968, 5091, 5221, 5275). I expect those pointers to have moved, since program.ml has grown. If a page outside the author's 22 files gives a member table, that silence falls away.
Refutes my claim of a silence: a page sentence that fixes name, value, absence and place.
Proof planned: a writer built from the pages and my sentences alone reproduces whole streams byte for byte on at least three starts; a planted wrong sentence must make the comparison fail.
