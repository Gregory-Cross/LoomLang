# Where two records part
Use Python 3, standard library only (no compiler needed).
Place the start document and both LF-delimited record files locally.
Run: python -B record-diff.py start.json reference.jsonl other.jsonl
The first physical difference is numbered from one in line and byte.
Byte position is global from the common prefix.
For a structured difference the member path uses dotted keys and zero-based array indices.
The diagnostic gives event/site/visit/activation when recorded.
It reports both member values; very long values are shortened with a digest.
The values are local diagnostics, not publication material.
Read the cited E3 section before judging a variant.
For monetary differences a price summary is conditional on observed headers.
An unobserved operand or size is not guessed.
Transport errors identify broken or unterminated JSON.
Encoding errors identify equal parsed values with different wire spelling.
A one-line exact lookahead diagnoses a missing or extra record.
The tool stops there rather than accusing later lines.
Example 1: selector 1, a-tuple-dies-with-the-get-or-length-that-takes-it.
Replay found line 6, attempted_debit.1; consult E3-b and E3-h.
The underlying faulty add makes a different sized result.
Example 2: selector 2, cut-of-construction-in-sub.
Replay found line 4, deficits.1; consult E3-b and E3-h.
The deficit needs actual measured natural construction size.
Repeated identical rows can make the dropped position ambiguous.
The page decides; equal records are what the test set checks.
