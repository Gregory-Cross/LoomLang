# Differential classifications before corrections
Stored Other-labels-before-E3 (both observers): legacy a2-pair, not in this evaluator's two-profile domain. E3-d explicitly says dispatch other names on original routes. Blind model declines all such routes, reference accepts. Small separating input: the same unary entry/local program as adversarial base with a2-pair and the legacy labels. Not a defect of E3 nor a new obligation to implement a2-pair. Keep mismatch; no correction here.

Adversarial malformed inputs: six one-field modifications, both observers, incorrectly accepted by frozen blind evaluator:
- extra-tuple-field: ["tuple",[],0] instead of ["tuple",[]].
- extra-primitive-field: ["prim","add",["x","x"],0] instead of three fields, x is local d.p.
- extra-case-field: ["case","a",0,"x",0], a declared with count 1, x reads d.p.
- nonstring-batch: batch=4 rather than a string.
- nonstring-context: build=8 rather than a string.
- nonstring-interrupt-cause: scheduled r visit 1 after commit cause=4, rather than a supplied string.
The smallest constructed cases are retained verbatim in ADVERSARIAL-ACTUAL.jsonl including both exits. E3-a "So is a value of another form or kind than the one that this edition names or keeps"; the node-list spellings fix lengths, PI's table fixes batch/context strings and E3-e fixes cause string. INFERENCE: each is a blind validator defect, not page ambiguity or reference defect. Correction will add exact shape checks for these paths. This is not an exhaustive malformed-document census.
