# Eight wrong guesses — each evidence is about one stated claim

## Fermat's primes: the world's smaller answer
Write one question and its separate evidence; the tool checks, it does not find factors.
Fermat believed every number formed by repeatedly doubling the exponent of two, then adding one, was prime: 3,5,17,257,65537. For m=5 Euler found the two factors 641 and 6700417. Their product is 4294967297.
Question and evidence (FERMAT-EVIDENCE.json):
    {"question":{"m":5},"evidence":{"factors":[641,6700417]}}
Use the matching Linux workshop 0302 evaluator and shared native lock. From this delivery folder:
    EVALUATOR=/path/to/build/evaluator
    LOCK=/path/to/shared/build.lock
    python -B visit.py FERMAT-EVIDENCE.json --evaluator "$EVALUATOR" --lock "$LOCK"
Tested on Linux by Dot: SHOWN, W13196 C1484. Model if multiplication built in: W9605 C1000 (draft tariff, not an accepted run).
Try changing 6700417 to 6700416; exact product no longer equals the number. Try factor1: trivial factorization isn't evidence of compositeness. --work 0 yields UNKNOWN, not not-prime or a counterexample. SHOWN means refutation; NOT_SHOWN means these submitted factors don't prove it; NOT_A_QUESTION means invalid schema/domain; UNKNOWN means incomplete run, missing binding or tool failure. No outside source search or factor search by tool.

## Seven other exhibits (five lines each)
**Mersenne list.** Asked which exponents give primes of form 2^p−1.
Evidence: 67, 193707721, 761838257287.
Check exponent on 1644 claimed-prime list, product proper and exact.
Try p=11 (not on list): not a counterexample to this particular list.
Compact actual E3 historic SHOWN; model W49105 C6624, builtin W26034 C3191.

**Euler fifth powers.** Wanted at least five positive fifth powers.
Evidence: 27,84,110,133,144.
Check positivity and four fifth powers equal the fifth power of 144.
Try zero or switch one base by one; do not accept.
Actual E3 SHOWN; W59032 C6651, builtin W8870 C557.

**Goldbach's other conjecture.** Every odd positive n is prime (or historical 1) plus twice a square.
Evidence n5777 and one proper factor pair for every positive residual incl k0.
Check the entire list until residual no longer positive, refuse 1 and gaps.
Try deleting a pair or changing a factor; one bad row is not a proof.
Actual E3 SHOWN; W139799 C12371, builtin W97910 C7840.

**de Polignac's other conjecture.** Every odd n>3 is an odd prime + positive power of two.
Evidence 127 and proper factor pairs for 125,123,119,111,95,63.
Check every residual; no hidden larger candidate; 1 is not prime.
Try n even or one bogus factor; refuse.
Actual E3 SHOWN; W13039 C1009, builtin W9205 C634.

**Euler's Latin squares.** No two orthogonal Latin squares of order 4t+2.
Evidence Parker order10 squares and five inverse maps in the graph/START file.
Check all row, column, pair symbols through 500 inverse locations; every requirement counted.
Try changing one cell or inverse index; proof fails.
Actual inverse E3 SHOWN under separately frozen 256MiB stream; W460983 C40563, no multiplication difference.

**Erdős–Graham–Spencer.** Reciprocal sum < n−1/30 should fit in n bins of capacity1.
Evidence ten denominators [2,3,3,4,11,11,11,11,11,11], n2, D132 and exact quotients.
Check all hypotheses, then enumerate all possible grouped subset sums (no t in127..132).
Try replace one11 by12: now a partition exists; don't claim refutation.
Grouped E3 SHOWN W65397 C4616, builtin W53682 C3456.

**Pólya.** Liouville summatory L(n)≤0 for all n≥2.
Evidence n906180359, host exact L(n)=1 (independently recomputed).
Direct E3 can count prime factor parity exactly on a finite run; huge witness cannot finish given cap.
Try n1 (outside hypothesis), n2 or 586 (zero not positive).
Historic E3 UNKNOWN/incomplete; never substitute host grouped recurrence result for Loom return.

Source histories in HISTORIES.md, proof obligations in PROOFS.md, actual tests and near misses in PANEL/metrics. Only Fermat gallery CLI is human-wrapped in this delivery; other machine graph files have explicit input format and model/native command generator, not a polished common gallery integration. 
