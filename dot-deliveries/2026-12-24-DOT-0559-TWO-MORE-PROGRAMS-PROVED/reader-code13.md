# 0559 shelf13 statement-only independent review

SOURCE q0559/code/delivery/STATEMENT13.md SHA30385f621d3945533e7642fe4b320efdce9b2aa48604ee7f9f468bb231b9a425. Read statement only, no proofs, AST, author tests or outputs.

Verdict: intended weight criterion correctly implies exact minimum Hamming pair distance of the binary linear row span. No counterexample to precise mathematical conclusion. All-input implication remains conditional on proving exact Runs extraction, not this hand proof. The stated theorem does not certify other tags or the code's dimension/cardinality, completeness or lower-certificate validity as standalone evidence.

## Independent derivation

Let S0=[0^n]. For each binary row r_j of length n, S_j enumerates S_(j-1) followed by [w xor r_j for w in S_(j-1)], including repeats. By induction the set of enumerated words equals {xor_j (epsilon_j r_j): epsilon_j∈{0,1}}. Concatenation is equivalent to choosing coefficient 0 or1 for the new row. First row changes fastest. Dependent rows may give duplicate words; no independence assumption. Empty generator list gives singleton zero, n=0 yields every word zero. Closure: xor of two coefficient combinations equals coefficientwise xor combination, rowwise xor associative/commutative and self-inverse. For w≠z, xor(w,z) nonzero, distance(w,z)=weight(w xor z) by positionwise binary equality. Universal lower bound implies distance≥d for every distinct pair. Existence of enumerated weight-d word v, with d>0, gives nonzero v distinct from zero∈S; distance(v,0)=d. Therefore exact minimum among distinct *contents* is d. Duplicated enumeration positions are not distinct codewords, and comparing unequal indices could incorrectly give zero.

## Small controls

- n3, G=[111]: words 000,111, weights0,3. d3 exact; d2 fails witness existence, d4 fails universal lower.
- n3, G=[111,111]: words 000,111,111,000. Distance3 among distinct contents, despite two equal pairs of coefficient indices. Removing duplicates does not change theorem. Dependent rows are admitted by statement.
- n3, G=[110,101]: words 000,110,101,011; all nonzero weigh2. Valid exact d2.
- n3, G=[111,110]: words 000,111,110,001. Individual rows weigh≥2, but span min1. A proof that only checks rows falsely accepts d2; lower witness must cover all combinations, including coefficient 11.
- n3, G=[000] or G=[]: span singleton zero, no positive weight witness, so code.0 impossible. n0 any rows empty, likewise.
- Non-binary row [2] or wrong length [1,0] at n1: excludes by explicit input shape, not reliance on xor convention beyond binary vectors.

## Theorem boundary and proof obligations

1. From exact out.result returned code.0 empty invert complete positive branch under arbitrary input shape. No “caller already typed” premise; mode exactly natural0; n,d naturals, exact witness and lower input Values, matrix rows encoded exactly with length n and binary entries. Confirm empty/n0 cases can't yield code.0 by d>0 and actual witness. No presumption of independence or unique row combinations.
2. Establish existence of *actual* enumerated weight-d word from witness branch's check, not mere row membership. Show lower branch covers every coefficient combination even nonunique paths and every nonzero contents, not merely submitted subset. If proof uses a certificate with premises not in theorem, derive them from positive execution. A generic abstract rowSpan equals program's order/encoding only via explicit induction; order itself irrelevant to set property but required for exact program check.
3. Output equality is extensional code.0 empty; uniqueness of a particular positive code literal occurrence alone wouldn't prove no forwarding of same-content input, pool or other constructed value. Need full control-return inversion. Same concern as shelf11.
4. All schedules/grants quantified in implication. No totality, grant adequacy, negative tag soundness or converse completeness claimed. Nonvacuity n3 case requires actual witness+lower and Runs for exact program, not merely mathematical vector enumeration; statement supplies no concrete certificate Values to inspect.
5. “exact submitted witness/lower Values” are existentially recovered as actual components of v, but conclusion need not record which witness was accepted or standalone correctness of certificate encodings, since final mathematical certificate is existence+universal weight. This is enough for minimum distance soundness, not stronger provenance/replay theorem. Pair-distance equivalence is an elementary separate lemma as above (kernel claim only if formalized).

NOT RUN: no actual Lean or evaluator, no source AST or author proof files. First open point is exact code.0 Runs extraction and coverage, not the mathematical row-span lemma.
