# The blind test: can a reader write the record from the pages?

A fresh reader got a folder with the pages (EDITION, REFERENCE, BYTE-CASES, byte-cases.json, descriptor, PROGRAM-INPUT, the E2 edition, docs/spec/evaluator) and the first form of the proposed section E3-h (`E3-h-as-first-given.md`), told to open nothing else: no evaluator, no source, no record. The separation rests on that instruction and on the reader's word, not on a locked machine. The reader wrote `writer.py` and `QUESTIONS.md`, 42 places where the pages leave a guess.

SOURCE (run), commit 724fd4f, both observers:

| Step | Text | Result |
|---|---|---|
| 1 | pages + first E3-h, 22 documents (`documents.jsonl`: A01-A11, seven starts of the repository, four scheduled stops) | 2 of 44 streams equal (both without a record), 172 of 452 lines. **Only three wordings are the cause** (COMPARE.log): `operand_headers` on entry and reads; `choice` as a pair; three members that are site objects |
| 2 | those three sentences made clear, S-7 and S-9 | 44 of 44 streams, 452 of 452 lines byte for byte |
| 3 | the same writer on more starts | 14 streams differ, one cause: who supplies a bare none that a call returns. `/contract/68` says "Retain the body's actual origin in its evidence"; EDITION 65 and `/contract/52` say the call supplies it. The evaluator and the compiled program follow the latter |
| 4 | one sentence more in S-4 | **7,850 streams with a record equal, 56 without one equal, none differs** (WIDE.log). 24 not compared: over 4 MB, or the evaluator over 20 s or an argument refused by the test |

A further 1,260 starts of `../0299/wider.py` with seeds of the main reader (770000 and 880000 with `--rules`: recursion, jumps, rules, widths over a word, late stops and samples): 2,510 streams equal, none differs, 10 over 4 MB not compared (WIDER.log).

The 7,850 are all E3 starts of the repository, byte-cases.json with its reports, the `a3b` suite, development starts, the eight extra starts of review 0237 and 3,000 programs of 0299. An evaluator whose `compare` answers equal for a wider left operand is seen (PLANT.log). One that reads only the low 32 digits in `compare` isn't seen by the small set used there, since no start of that set has such digits.

INFERENCE. So a reader can write the whole record from the pages plus E3-h in its present form (`../0294/SILENCES.md`), and cannot from the pages alone. Limits: one reader, a language model like its examiner; the reader does not check every document error; diagnostics on stderr are no part of this.

`writer-first.py` and `writer-second.py` are the earlier states; the differences are six changed lines in all. Run: `python3 -B writer.py START.json OBSERVER` for each document into OUT/NUMBER-OBSERVER.jsonl, then `python3 -B compare_blind.py EVALUATOR documents.jsonl OUT`, `python3 -B wide.py EVALUATOR FILE...`.
