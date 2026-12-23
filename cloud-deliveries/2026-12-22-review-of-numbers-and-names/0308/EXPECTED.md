Wed Dec 23 04:54:22 UTC 2026

# 0308 · What I expect, written before the author's scripts, ledgers and lists are opened

Reviewed commit: 54afde6908f950a3e04bb71f67ac324bbdac1ee3.
Read so far: REPORT.md, FREEZE.md, HANDOFF.md, QUICK-SUITE-PROPOSAL.md, the names in HASHES.txt, the card, the REPORT.md files of 0281 and 0282,
their start documents and the first line of their answers, EDITION.md, reference/ocaml/README.md and parts of the evaluator's source.
Not opened: replay.py, retention.py, quick.py, summarize.py, RUNS-*, KEEP-*, QUICK-SUITE.json, REVIEW-100.json, RETENTION.json.

## Draw of the 200 runs
All 1,315 documents in the order of the files (0281 DOCUMENTS-01..05, then 0282 STARTS.jsonl), each with ordinary first and linked-exact second, make
runs 0..2629. The draw is `sorted(random.Random(308).sample(range(2630), 200))` in Python 3. No redraw. Compared: every field that the ledger states.
Beside it I shall run all 2,630, since a run costs milliseconds; the 200 are reported apart.

## Expected true
- 2,630 rows, 1,315 distinct starts, two observers; per observer 513 returns, 458 work stops, 299 construction stops, 35 failures, 10 refusals.
- The ledger agrees with the evaluator in all 200, hashes of stdout included (a record has no time and no path in it).
- My own evaluator, written from the pages, agrees on ending, result, work, construction, number of events and sample for all 1,315.
- Worked out by hand from the documents alone (result; W, C; events; pair after the entry):
  P148-F 0; 5, 0; 5; [4,0] · P069-F 0; 9, 0; 7; [8,0] · P282-F 0; 3, 0; 3; [2,0] · P130-F 0; 8, 0; 8; [7,0]
  S055 ⟨1,c.1(21)⟩; 20, 5; 10; [127,32]

## Expected weak or false
- W1. All 1,315 documents select main, entry, visit 1. The first event always costs (1,0), so the linked-exact sample is (W-1, C) always.
  1,305 agreeing samples then test one sentence of the edition, not 1,305 things.
- W2. All use a3b-pair, both grants, no schedule, no several or single ground before entry. So nothing here tests a3a-pair, host stops, pre-entry
  reports, missing grants, structural selections, stops where both axes are short (W-1 or C-1 only).
- W3. The numbers offered are nearly all 0 and 2 in 0281, and 0282 has no arithmetic. So faults in carries, borrows, digit order, the equal-width
  scan and wide operands go unseen by all 1,315, and the own files (checks.json) find them.
- W4. "Closes the historical gap" is true only of ending, result, debits, count and sample. The record's lines (matcher, analysis, let, origins,
  names) are where 0282's answers say most, and they are not compared, though the predicted traces stand in the answers. I expect that a comparison
  of those traces with the records is possible and passes; if it is easy, the PARTIAL could have been closed.
- W5. The retention criterion keeps what is labelled differently (pair of roles), not what a fault separates. Many F documents of one outer place
  that differ only in the inner form will reach the same evaluator points as others. I expect that a few dozen documents reach every evaluator point
  that the 1,315 reach, and that the 138 kill as many planted faults as the 1,122.
- W6. Dropping the W and C cuts by class will lose nothing that my faults show. Dropping 69 of the 100 rule starts "which differ only in unpriced
  payloads" may lose a fault that depends on a value.

## Planted faults, fixed now (scratch copies of the evaluator, one fault each)
Visible = differs in what the author compared (exit, projection, debits, number of events). Record = differs in stdout only.
Prices: P1 add without the carry place · P2 sub reserves the wider operand · P3 p from a+b+1 · P4 equal-width compare without its scan price ·
P5 wrong-kind and outside get ignore the index width · P6 length pays one · P7 tuple constructs j · P8 case works h+1 · P9 a none contributes zero ·
P10 a ruled call pays two.
Values: V1 carry lost at place 2 · V2 sub drops right digits past the left width · V3 sub with operands exchanged · V4 unequal widths ordered the
wrong way · V5 equal widths ordered the wrong way · V6 compare never reads place zero · V7 equal gives order.0 · V8 the last field is outside ·
V9 an index as wide as the arity is outside · V10 fields counted from the end · V11 digits from place 4 on lost in add.
Analysis: A1 an outside subject of the same count is taken as the choice · A2 analysis visits stay 1 · A3 origin left out at a call's quote ·
A4 let's bound_at_prefix one too high · A5 branch's bound_at_prefix one too high · A6 cuts of nested subjects in the outer-first order ·
A7 a failure writes subject cuts.
Rules: R1 a head compares the number of the case and not its choice · R2 a head tests only the outermost constructor's number · R3 any tuple is an
empty payload · R4 any payload is empty · R5 heads look at positions 1 and 2 only · R6 failure names its arguments in reverse · R7 failure names
the caller · R8 rejected heads listed in reverse · R9 no line for an unreached head choice · R10 all heads of a rule but the first are skipped when
the first fails (the call is unmatched).
Money: M1 both axes short reports construction · M2 exact funding refused for construction · M3 the class of a deficit from its least member ·
M4 widths of an equal-width sub up to a · M5 widths of an equal-width add start at width 1.
Names: N1 a computed number never finds an equal one · N2 a formation never finds an equal one · N3 a measured length never finds an equal one.
Observer: O1 sample at the last visit · O2 sample taken before the debit · O3 no comma between fields.
Before entry: B1 the screen does not look through lets · B2 the screen looks at the first operand only · B3 the screen also refuses call arguments ·
B4 an incomplete coverage is not counted · B5 a3a-pair is not known · B6 a stop after commit is reported as before · B7 a shared operand is refused.
Expected of these: the 1,315 miss V1, V11, M1, O1, B4 to B7 (and V5, V6, P3 are doubtful); the own files find all or nearly all;
the 138 find what the 1,122 find.

## How I shall try to break the result
Recount the ledger from the raw files; compare the row's own observed and expected; rerun; plant a changed document, a changed ledger row and a
changed price in my own evaluator, and see each check fail; compare the predicted traces with the full records; measure points reached by
instrumented bytecode, per document, for the 1,315 and for the edition's own files.

Wed Dec 23 05:35:05 UTC 2026
Added after the first tables (nothing above is changed). P9 as planted changes nothing in edition 3 and counts as no fault; P9b replaces it. X1 to X7
were chosen after the first tables were seen. R5 is shown by no document at all, so a start of my own: f(a,b,c) has the heads (x, y, c.0(z)) -> z and
(x, y, z) -> x; main calls f(input, input, c.1(input)) with input 5. By hand: head 0 fails at position 3, depth 0, different-tag, names x and y dropped;
head 1 gives 5. W = entry 1 + four reads 4... that is reads of input 3, case h(5)+2 = 5, call 1, body read 1: 1+3+5+1+1 = 11; C = 2; 7 events.
With fault R5 head 0 would match and return 5 too, but with rule 0 chosen: so the third argument carries 6 instead (a literal): result 5 against 6,
W = 1 + 2 reads + 1 literal + 5 + 1 + 1 = 11, C = 2, 7 events.
