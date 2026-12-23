# 0393 independent mutation reader — 0363 only

Internal simulated reader, had no role writing the corrected 0363. I
selected three guards from 0363's added suite, read R1-ADDED-MUTATIONS.json,
ADDED-TESTS.json, checker.py, PROGRAM.json, R1-NATIVE-PLAN.jsonl, then
copied these exact files to this separate scratch folder. I did not use
the author's replay script. I made the mutations directly in deep copies
of resolved program data, replacing one exact predicate node by
["literal","true"] and deleting only sites rendered unreachable by that
replacement (reachable tree equal to all remaining sites). No original
file changed. For each of the three tests below I ran original and
individual mutant on the supplied host Meter, with a 100000 W cap and
sequential single Python process inherited 1 GiB address-space limit and
12s timeout. No limit reached; exit 0, stderr empty, frozen hashes all
match. See run-reader.py, FREEZE.md, actual.jsonl and three mutant input
documents. Full suite, native/OCaml comparison and actual E3 admission/
record validity NOT RUN.

| Added input | Removed check | Healthy W,C,E | Mutant W,C,E | Result changed? |
|---|---|---|---|---|
| added-0 | vecScan:s5, le(bit,1), vector binary scan | 3736,247,873 | 12064,748,2780 | truth.0 → code.2 |
| added-1 | orthRow:s5, equality of dot result and zero | 8681,539,1860 | 8181,517,1811 | truth.0 → code.2 |
| added-2 | sequence:s5, equality in sequence constraint | 6746,424,1593 | 7361,463,1742 | truth.0 → code.2 |

All six model runs returned (payload empty tuple in all six). The intended
negative checks therefore reject each isolated mutant: 3/3 killed, each
was a specific wrong acceptance rather than merely changed costs.
Each mutant's W/C/E and returned value also matched the author's
R1-ADDED-MUTATIONS.json report, as separately recorded in actual.jsonl.
The result is a test-sensitivity finding for the model and these fixtures;
not proof of mathematical completeness, independent interpreter agreement,
or all possible omitted guards. The same model and added inputs are shared;
only mutation construction and rerun are independent.
