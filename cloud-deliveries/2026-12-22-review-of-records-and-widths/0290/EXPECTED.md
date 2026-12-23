# 0290 · what I expect before the author's checks are opened

Read so far: REPORT.md, SHORT-OBSERVATION.md, FREEZE is not read, the first four rows of TOY-RUNS.jsonl in part. Not opened: model.py, checker.py, run.py, wire.py, CONTROLS.jsonl, RUN*.

| No. | Expected | Refuted by |
|---|---|---|
| X1 | A, B and D restore nothing alone; two different records give equal D | a decoder for one of them |
| X2 | Start document + the image of the evaluator + digest is already lossless, because a run is a function of (document, observer). C restores by replay from the start only; its later states add a place to begin and to check, no byte | two runs of one start with different bytes; a byte that only a checkpoint gives |
| X3 | The real evaluator cannot begin at a checkpoint, so "C restores a selected piece" cannot be shown for E3 | a resume entry in the evaluator |
| X4 | The list of state in S3 names most needs in words, but no layout; a second writer cannot make C's checkpoint bytes from the page | my writer from the page alone gives the author's short records byte for byte |
| X5 | The full lines of the evaluator are in the form S1 for the E3 starts in the repository (keys sorted, compact, LF); the page itself says the native wire is not claimed | a line with canon(parse(line)) != line |
| X6 | S1 refuses a name with a control character; the evaluator accepts and prints such a name | the evaluator refuses it |
| X7 | Every number of the report's table recomputes: 45 rows, 19 pieces, 6927 B, 22816 B, ten endings | one that differs |
| X8 | A checkpoint that is wrong but hashed consistently passes a reader who only hashes (B's check), and is refused only by replay | a hash check that refuses it |
| X9 | H is unambiguous for tags without NUL. Joined payloads C(x)||C(y) and C(meta)||bytes are unambiguous since each C ends in the only raw LF | two pairs with the same payload |
| X10 | Without a second execution, many members are functions of others (balances after, repeated stacks), so an encoder that restores every byte gets well below plain gzip of single records | sizes above gzip |

A finding "PASS" needs: X7 holds, no claim in the report beyond what was run, and the format's gaps named. A digest or a table number that does not recompute, or a control that does not refuse as stated, is a RETURN.

Erratum, appended after the source was read: X6 is wrong. The document reader refuses a byte below 0x20 and every backslash in a string (reference/ocaml/src/json_in.ml:66-68), so a name with a control character never enters.
Outcome: X2, X7, X8, X9, X10 confirmed. X1 confirmed. X3 confirmed for the unchanged evaluator, but a small change makes it resumable. X4 confirmed. X5 confirmed for E3; baseline and add-grid differ. X6 refuted, as said above.
