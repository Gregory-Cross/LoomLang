# A tiny discovery workflow without a new language

This is a rediscovery of the classical two-square multiplication identity, not mathematical novelty. The interest is whether the entire chain can be completed with existing tools, where the trust boundary lies, and what is left to improve. The candidate space was frozen before running. The answer was predicted but the enumeration and proof actually ran.

## Idea → search → find → check → prove → record

Idea: fix q1=x*u+y*v, and seek a bilinear q2 such that
    (x*x+y*y)*(u*u+v*v)=q1*q1+q2*q2.
Restrict q2=a*x*u+b*x*v+c*y*u+d*y*v, with four coefficients in {-1,0,1}. Quotient the redundant global negation by keeping first nonzero positive, including all-zero. Train on every integer quadruple in {-1,0,1}^4. This is a deliberately narrow candidate language, not an unconstrained AI discovery test.

Search: Python 3.12.16, exact arbitrary integers, enumerated 41 normalized codes and 81 points each (3321 evaluations). Stored each tuple, number of matching points, and first mathematically unequal tuple in SQLite 3.55.0. Full score rows, ordered by coefficient code, are in SCORES.json and reconstructible SQL in SCORES.sql; database itself is not necessary and not shipped. No hidden remote service, no new package installed.

Find: unique normalized surviving code (0,1,-1,0). Formula q2=x*v-y*u. Actual fresh holdout check: 544 quadruples in [-2,2]^4 outside training; all agree. Holdout uses a separate directly spelled candidate expression, not the search dot-product function. No statistical inference needed; finite exhaustive coverage is only of the declared domain.

Check: installed SymPy 1.14.0 factors target-minus-q1² as (-u*y+v*x)^2 and independently expands the difference between target and q2² into a zero multivariate polynomial. It actually ran; CAS alone can discover the answer here, so enumeration is unnecessary for this particular target. SymPy is not proof authority. [SymPy exact polynomial representation documentation](https://docs.sympy.org/latest/modules/polys/basics.html).

Proof: Identity707.lean, Lean core 4.34.0, actual checked theorem over every x,y,u,v:Int, not just the finite pool. A six-line file invokes grind to construct a proof subsequently checked by Lean's kernel. Axiom audit [propext, Classical.choice, Quot.sound] only. Proof statement explicitly multiplies integer expressions, q2=x*v-y*u, matching the CAS factor and code (0,1,-1,0); that correspondence was inspected manually in 6 lines, not machine-proved as a general Python↔Lean translator. No reliance on the search, CAS, database or history for theorem truth. It proves the identity; it does not prove the search's finite candidate uniqueness, toolchain correctness, priority or novelty.

Record: freeze, full source, versions, cap/exit statuses, ordered score rows and SHA-256, theorem source and audit. An unchanged replay into a new directory reproduced all 41 rows, winner, counts, factor and zero-polynomial status. Timings naturally differ. Canonical score export SHA 5347121c3cdbe30cfdb2433262ff6fa8e9fd815ca150d200dbe34d06d505e239. Original local SQLite database 8192 bytes, SHA 4bc378773b38e2855b648cec554babd8029ec4455bf9234379b5b6109452d5e5; SQL is portable reconstruction, not a claim that database binary bytes remain invariant. Original and replay RESULTS include time and distinct hashes as recorded.

## What the broader existing stack can do
Python is adequate orchestration and exact small integer enumeration; SQL supports retained observations, queryable candidate families and lineage. SageMath already joins mature algebra packages through Python. CAS can propose factorization/normal forms; Lean with Mathlib supplies and checks structural lemmas to turn candidates into general theorems; for supported logical theories a solver such as cvc5 can return proof objects in checkable formats, and a reconstruction path in an independent prover can discharge the corresponding goal. These are existing documented capabilities, not claims that all proofs can be imported automatically. References: [SageMath](https://www.sagemath.org/library-press.html), [Lean mathematical library](https://lean-lang.org/use-cases/mathlib/), [cvc5 proof production](https://cvc5.github.io/docs/cvc5-1.3.1/proofs/proofs.html), [Isabelle reconstruction](https://isabelle.in.tum.de/website-Isabelle2025-1/dist/library/Doc/Prog_Prove/Logic.html).

Here the small finite coefficient problem was solved by exhaustive enumeration, not a separate SMT solver. Neither Z3 nor cvc5 found in PATH, no z3 module, Sage unavailable; no Mathlib project was staged or used. External solver proof production/reconstruction and Mathlib library comparison are NOT RUN. No package install. Lean core's actual grind proof is independently kernel-checked, not an external certificate replay. Do not confuse finite enumeration with a general solver benchmark.

## Measured cost
Rows below are machine wall-time in seconds and minutes (seconds/60), not claimed human labour. Original wrapper attempted /usr/bin/time but unavailable (exit127 before execution), corrected to shell time. R1 completed exit0, no cap hits.

| stage | seconds | minutes |
|---|---:|---:|
| exact candidate search, SQL insertion/commit | 0.002191705 | 0.0000365284 |
| holdout checks | 0.000192188 | 0.0000032031 |
| CAS import, factor, polynomial check | 0.5534991 | 0.009224985 |
| whole Python process | 0.683 | 0.0113833 |
| Lean actual proof build/check | 2.558 | 0.0426333 |
| fresh Python replay, whole process | 0.622 | 0.0103667 |

Python timed substeps nested in the process time; don't add twice. All machine processes sequentially ran under the shared slot. Measured freeze-start timestamp 05:40:18 UTC to observation after Lean proof 05:41:12 UTC =54s=0.9 minute of elapsed session cadence, including writing, waiting and intervening research; not a stopwatch measurement of active author effort. It understates full report writing time and cannot support productivity ranking. Source physical lines: Python 83, of which 77 nonblank; Lean 6, all nonblank; 89 total physical (83 nonblank). Actual discovery-specific logic is smaller than the full recording script; no two-language case where translation required extensive handwritten proof here. Common glue (score database, export, stage checking) is included in the 83 lines.

Most elapsed compute was Lean proof setup/check (2.558s), and for Python process it was CAS startup+calculation (0.5535s); enumeration+DB insertion was roughly 2.2ms. The most interesting *trust* burden is the manually matched six-line proposition: if we proved the wrong integer expression, neither a correct CAS zero nor a correct kernel proof would validate the intended claim. This tiny example has no unsolved theorem or material bottleneck. The glue and semantic matching would grow for genuinely different representations. This is a challenge to justify a new language, not evidence that a sophisticated discovery problem will remain this cheap.

## Trust ledger
- Search/SQL and its finite coverage trusted only for the candidate census, backed by frozen generator, all scores and fresh replay. No proof of finite uniqueness beyond enumeration.
- CAS untrusted as proof authority, useful as independently implemented symbolic check and factor proposer.
- Lean elaboration/tactic finds proof; kernel and standard axioms establish the stated integer theorem; Lean runtime and hardware are the normal trusted implementation assumptions. No external kernel validation.
- Actual proposition equals intended polynomial is manual correspondence (six lines). Wording and intended problem remain human responsibility; no general translator theorem.
- Record and hashes bind artifacts; they establish identity, not mathematical meaning or novelty. No Loom evaluator or compiler executed here, no claim about performance relative to it.
