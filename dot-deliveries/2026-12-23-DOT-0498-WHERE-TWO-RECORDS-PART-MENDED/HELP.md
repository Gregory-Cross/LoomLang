# Find the first difference
Use Python 3; no installation or network needed.
Supply the start (JSON envelope only, not evaluated) and two LF-delimited record files.
Run:
`python record-diff.py start.json left.jsonl right.jsonl`
The tool is diagnostic, not an evaluator or a checker.
First byte refers to the common prefix of raw bytes.
Byte numbers and line numbers start at one.
First member uses the edition's sorted member order.
Array indexes in paths start at zero.
An absent index is a missing place, not a length field.
Numbers retain their exact written spelling.
Strings are escaped for display.
Long values are abbreviated with a display digest.
One-line lookahead gives possibilities, not proof.
It cannot distinguish omissions from changes of order.
Later lines are not checked.
EOF is not evidence of completion.
Each side's amounts are independent.
Read means the number is reported by that record.
Derived means the listed formula used reached evidence.
Missing evidence never supplies zero.
Consult the edition at the suggested rule and phase.
Do the derivation yourself from the common prefix.
Equal bytes alone say neither that a run is complete nor right.
