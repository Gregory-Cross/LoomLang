# 0308 · The starts that were not bound: review

**PASS WITH NITS.** The runs are right and can be repeated to the byte. The advice on which tests to keep is applied as stated, but it keeps what is
labelled differently, not what finds faults, and must not be adopted as "the tests of edition 3".
Reviewed: commit 54afde6908f950a3e04bb71f67ac324bbdac1ee3. Labels: SOURCE is read or run here; INFERENCE and PROPOSED as marked.

**Usable for.** Evidence that the reference evaluator (sources as at 724fd4f and feefe95) gives, for 1,315 starts of `a3b-pair`, the ending, result,
work, construction and number of events that two older deliveries predicted. The ledger's 2,630 hashes are good regression anchors.
Not usable as a measure of how well edition 3 is tested, nor (as it stands) for the private lines of the record.

## a) What is claimed, and do the counts agree
SOURCE. 1,215 starts of 0281 and 100 of 0282, each under both observers: 2,630 runs. "Not bound" means that the card of the workshop (0302) had bound
only the reports of those two deliveries, not their documents, so nobody could run them there. Compared: exit, ending, projection (result, failure or
axis), work, construction, number of paid events, and under linked-exact the sample. Per observer 513 returns, 458 work stops, 299 construction stops,
35 failures, 10 refusals. Recounted from RUNS-*: all counts, sums and the 36,734,282 bytes agree; 57 bound output files have their hashes (`ledger.out`).

## b) Repeating
SOURCE. All starts are in the public repository (branches dot/0281-every-pair-of-forms, dot/0282-starts-for-rules); none is missing.
- The 200 drawn runs (seed in EXPECTED.md) agree in every field of the ledger, the hash of stdout included. So do all 2,630. (`ledger.out`)
- My own evaluator, written from the pages with none of its code (but I had read parts of the reference evaluator before), agrees for all 1,315, not only in the author's fields but line by line in 8,546 lines (events with
  request, debit, balance, names, payments of arguments; let, analysis, cut and matcher lines). It also agrees on 883 own starts. (`model.out`)
- The five answers worked out by hand in EXPECTED.md agree. Planted faults were seen: 4 of 4 in the ledger check, 303, 64 and 77 starts for three wrong
  rules in my evaluator, 2 of 2 in the trace check (`*-plant.out`).

## Findings
1. **The comparison marked NOT RUN can be done and closes the open part** (`traces.py`, `traces.out`). The older answers predict 7,399 lines (6,734 events,
   665 lines of rules). Against the records all agree except in 34 starts, for two reasons, both silences of the pages at 724fd4f that feefe95 has filled:
   28 work refusals of sub write null where only one width is possible and the record writes that width (P010-W …); 6 starts S025 to S030 put
   the failure of a non-empty payload at the constructor's depth, the record one below it. Three words for reasons are also spelled otherwise.
   So REPORT.md:73 "no difference to assign as … source-page silence" holds for the compared fields only.
2. **The linked-exact half adds one sentence of evidence.** All 1,315 select main, entry, visit 1. The entry always costs (1,0), so the sample is always (W−1, C).
   A sample wrongly taken at the last visit (fault O1) is shown by none of the 1,315, and by 100 own starts.
3. **The numbers are nearly all 0 and 2.** The bank misses a lost carry (V1), lost high digits (V11), a wrong length price (P6), a wrong field order in get
   (V10), the choice of the axis when both are short (M1), a rule head that ignores the choice (R1), reversed failure arguments (R6). Own files show all of these.
4. **Fault trial** (`faults.py`, `tables.out`). 64 planted faults; P9 changed nothing in edition 3; the other 63 are real changes. Shown in the record:

   | by | starts | faults | visibly, as 0308 compares |
   |---|---:|---:|---:|
   | own files | 1,005 | 60 | 43 |
   | all of 0281 and 0282 | 1,315 | 44 | 28 |
   | kept | 1,122 | 44 | 28 |
   | quick suite | 138 | 41 | 27 |
   | dropped | 193 | 36 | 20 |

   No fault is found only by dropped tests. The quick suite misses three that the kept find (P2, V2, A6). 138 starts drawn at random find 31 to 41,
   mostly 37. Only R2 (a head tests only its outermost constructor) and X5 are found by the bank and by no own file: both are about rules.
   In the record 16 faults more are seen than in the compared fields: a regression test must compare the hash.
5. **A gap in everything we have.** No start, own or here, has a head that fails at position 3. Fault R5 (positions from 3 on are not tested) is shown by none.
   `probe.py` has a start that shows it: result 5; (11, 2); 7 events; head 0 fails at position 3.

## c) How the tests were picked
SOURCE, the criterion as the script applies it. One class for each: full-grant start of 0281 = its label (outer form, place, inner form) or its own name;
refusal = its own name; stop of 0281 = axis, row, request, deficit, rows before it, and place of the last site; start of 0282 = family and whole predicted
trace with every natural in it replaced by the word "natural". From a class the shortest line stays, then the first name.
Quick suite: 204 labels, greedy, then removal of what has no label of its own.
- Applied as stated: 1,122 classes, 1,315 members, the shortest kept in all. Rebuilt from the records I get 627 stop classes against 628; the one more
  splits get inside from get of a wrong kind (P436-W), which my key, made from the route, does not tell apart at a refusal. (`keep.out`)
- Judgement (INFERENCE). For 463 of the 1,122 the criterion is true by definition, since the label is the name of the cell. It never asks whether anything
  would notice. 35 starts reach every point of the evaluator that the 1,315 reach, and 16 show every fault that they show. At least 42 kept starts have
  the same record as another kept one but for names and labels.
- Nothing is lost by the 193 as far as 64 faults can tell. Little is won either: all 2,630 runs take some ten seconds.

## d) What do the kept tests add to the edition's own files
SOURCE, measured by 2,701 counted points of `program.ml` (`cover.py`), features of document and record, and the faults. Own files: 954 documents of edition 3
that stand whole in `compiler/m2` and `reference/ocaml`, and the 51 of B8. The bank reaches 1,225 points, own files 1,386; only the bank: 7, all in the
walk through the body of a rule before entry (call, let, length, tuple, analysis there).

| Class of kept tests | kept | exercises | already in | advice |
|---|---:|---|---|---|
| 0281 matrix, returns | 420 | one form in one place | 254 of 420 pairs, all paid rows: `E3/prices`, `E3/gaps`, `a1_*.json`. 166 pairs are new, but only P227 to P232 and P236 reach new points | keep P127-F, P227-F, P435-F, P454-F; drop the rest for the evaluator |
| 0281 triples | 9 | three forms nested | `a1_analysis.json`, `a1_case.json` | drop |
| 0281 same site twice, open | 24 | second visit, recursion | `a1_jumps.json`, `derived/DC` | drop |
| 0281 refusals | 10 | the screen for analyses | `mixed/Direct`, `ThroughLet`, `a1_analysis.json` (faults B1 to B3) | drop |
| 0281 stops, work and construction | 628 | one unit short | `E3/prices/*-W`, `-C`, `-WC` | keep P230-C, P236-C; drop the rest |
| 0282 rules | 31 | heads, unmatched calls | thin: 25 matcher lines in all own files against 356 here | keep F006, F021, F031, S007, S013, S049; the other families once each if cheap |

These 12 and P159-C (dropped by the author, chosen by my tie rule; fault X5 is shown by 12 kept starts too) have everything that the bank adds, except
pairs and stop places as such; with those it is 172 starts. Lists and reasons: end of `tables.out`.
What this can't see: values and orders within a point; the reader, `core.ml`; faults I did not think of; and the compiler. A compiled program has code for
each form in its place, so the 166 new pairs may matter there. PROPOSED: decide on them with compiled runs once rules compile, not by this table.

## e) May "closes the historical gap" stand
REPORT.md:114 names its limits (ending, result, debits, count, sample) and as worded is true. Without that list it would be false. The first lines are fair too.

## To correct
1. REPORT.md:73, after "Zero differences": add "in the compared fields; in the predicted traces 34 starts differ, at two silences of the pages" (finding 1).
2. REPORT.md:48 and the first lines: add "every start selects the entry, so each sample is (W−1, C)".
3. REPORT.md:5 "distinct representatives … duplicate classes": say "differently labelled; not measured by faults", and don't call the 1,122 or 138 the tests of edition 3.
4. PROPOSED, for us: take the 13 starts with the hashes of their records, and `probe.py`'s start; keep the 1,315 as an occasional census.

## Open and NOT RUN
Compiled programs; the 14 own starts with a schedule and the 57 reported or refused before entry in my own evaluator (the faults do use them); three own
starts with records above 20 MB; own starts that are generated or stand only as digests (such as `replay` in `a1_analysis.json`); profiles before edition 3
except B8; the author's build. A bound on work or time was reached nowhere. 0304 (a set of 52 starts picked by faults) was read in part, not reviewed;
its report offers a better method for the same question.
Deviation: X1 to X7 and P9b were chosen after the first tables. My expectation that the 138 find what the 1,122 find was wrong (three faults).
