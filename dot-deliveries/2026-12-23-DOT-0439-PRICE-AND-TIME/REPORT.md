# 0439 · Price and time
**Verdict PARTIAL. New attempted panel: 56/148 child measurements, 54 COMPLETE. Remaining 92 NOT RUN; other outcomes below. No complete worst-case proof.** SOURCE/INFERENCE: exact semantic price is not a bound on physical elapsed time. Even under ideal scheduling, the required current record can expand an alias DAG exponentially at linear work/construction cost. A pre-entry catalogue walk and numeric conversion are separate implementation concerns. Do not call either an observed wall-clock law without execution. No edition change proposed here, no installation, acceptance, patch, or native compiler target claim.

## New panel execution status
SOURCE: 132 primary and 16 reader starts (=148 combined) frozen before any current measurement. First and R1 attempts have zero child-result rows; no evidence an evaluator launch occurred in those attempts, lock wait in bounding measured windows. R2 attempt started 16:55:28 UTC with identical combined order, no changed input bytes or price model, zero rows at normal 180s lock-wait expiry. One final R3 attempt used the separately frozen highest-value 56-case subset in FINAL-INDEX.json, no new inputs or model changes; recorded launch/end/exit in R3-START.utc, R3-END.utc, R3-EXIT.txt. At final tally 2026-12-23T17:01:01.027555+00:00: 56 child-result rows; 92 NOT RUN; statuses {'COMPLETE': 54, 'TIMEOUT': 2}. NOT RUN means no recorded completed child measurement, not normal evaluation refusal; caps and errors are separately named. Whole-panel lock time excluded from per-child measured time. These data cannot establish a universal worst case or timing model. Four-size comparisons are covered only where all four entries completed. RESULTS.tsv lists every frozen start (including NOT RUN), exact raw SHA in RETRY-INDEX.json, individual wall and CPU, W,C and bytes etc. Ratios left blank when W=0 or incomplete. First byte is a startup/admission+serialization proxy, not isolated admission. Full native ledger success not independently expected for every generated start; COMPLETE only verifies process exit0 and parse/terminal record, not semantic equivalence. No native correctness or safety claim based on this timing harness. Conditional W/C arithmetic matched 54 of 54 complete ledger parses; any difference is retained, not tuned.

| Family | size | status | W | C | wall ms | first byte ms | bytes | RSS KiB |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| reader-success-0-7 | 128 | COMPLETE | 2 | 0 | 3.565 | 3.311559000167108 | 3672 | 8084 |
| reader-success-1-7 | 128 | COMPLETE | 2 | 0 | 4.359 | 4.022368000050847 | 3672 | 7992 |
| reader-success-0-9 | 512 | COMPLETE | 2 | 0 | 3.781 | 2.991192000081355 | 3672 | 8000 |
| reader-success-1-9 | 512 | COMPLETE | 2 | 0 | 4.833 | 4.469908000146461 | 3672 | 8000 |
| reader-success-0-11 | 2048 | COMPLETE | 2 | 0 | 3.388 | 3.1107429999792657 | 3675 | 8008 |
| reader-success-1-11 | 2048 | COMPLETE | 2 | 0 | 3.371 | 3.196460000026491 | 3680 | 8008 |
| reader-success-0-13 | 8192 | COMPLETE | 2 | 0 | 4.948 | 4.6047580001413735 | 3675 | 8012 |
| reader-success-1-13 | 8192 | COMPLETE | 2 | 0 | 6.300 | 5.657845999849087 | 3680 | 8012 |
| reader-0-7 | 128 | COMPLETE | 0 | 0 | 3.338 | 3.1873039999936736 | 1571 | 8016 |
| reader-1-7 | 128 | COMPLETE | 0 | 0 | 3.051 | 2.9263520000313292 | 1571 | 8024 |
| reader-0-9 | 512 | COMPLETE | 0 | 0 | 2.955 | 2.8304190000199014 | 1571 | 8024 |
| reader-1-9 | 512 | COMPLETE | 0 | 0 | 3.330 | 3.1335570001829183 | 1571 | 8024 |
| reader-0-11 | 2048 | COMPLETE | 0 | 0 | 2.818 | 2.654732000110016 | 1573 | 8024 |
| reader-1-11 | 2048 | COMPLETE | 0 | 0 | 3.575 | 3.316372999961459 | 1575 | 8024 |
| reader-0-13 | 8192 | COMPLETE | 0 | 0 | 2.505 | 2.3708179999175627 | 1573 | 8024 |
| reader-1-13 | 8192 | COMPLETE | 0 | 0 | 5.332 | 5.002840000088327 | 1575 | 8024 |
| doubled-0-4 | 16 | COMPLETE | 30 | 12 | 6.906 | 2.7511069999945903 | 35002 | 8024 |
| doubled-1-4 | 16 | COMPLETE | 30 | 12 | 4.610 | 2.4251069999081665 | 42490 | 8080 |
| doubled-0-5 | 32 | COMPLETE | 37 | 15 | 4.978 | 2.6474240000879945 | 42955 | 8108 |
| doubled-1-5 | 32 | COMPLETE | 37 | 15 | 6.747 | 4.533010999921316 | 58187 | 8140 |
| doubled-0-6 | 64 | COMPLETE | 44 | 18 | 5.791 | 3.794796999954997 | 50908 | 8192 |
| doubled-1-6 | 64 | COMPLETE | 44 | 18 | 8.579 | 2.606014999855688 | 81628 | 8240 |
| doubled-0-7 | 128 | COMPLETE | 51 | 21 | 8.255 | 4.928411000037158 | 58861 | 8384 |
| doubled-1-7 | 128 | COMPLETE | 51 | 21 | 7.377 | 2.9164059999402525 | 120557 | 8392 |
| pre-pad-12500 | 12500 | COMPLETE | 0 | 0 | 4.391 | 4.252090999898428 | 1579 | 8776 |
| pre-decimal-12500 | 12500 | COMPLETE | 0 | 0 | 1231.596 | 1231.0170809998908 | 1587 | 12300 |
| pre-many-pool-12500 | 12500 | COMPLETE | 0 | 0 | 4.139 | 3.9826899999297893 | 1589 | 8776 |
| pre-dead-defs-12500 | 12500 | COMPLETE | 0 | 0 | 8.297 | 8.142388000123901 | 1591 | 8776 |
| pre-pad-25000 | 25000 | COMPLETE | 0 | 0 | 3.563 | 3.3873590000439435 | 1579 | 8776 |
| pre-decimal-25000 | 25000 | COMPLETE | 0 | 0 | 4392.271 | 4391.166895999959 | 1587 | 16024 |
| pre-many-pool-25000 | 25000 | COMPLETE | 0 | 0 | 6.503 | 6.2053730000570795 | 1589 | 8776 |
| pre-dead-defs-25000 | 25000 | COMPLETE | 0 | 0 | 5.019 | 4.8812560000897065 | 1591 | 8776 |
| pre-pad-50000 | 50000 | COMPLETE | 0 | 0 | 3.029 | 2.8925960000378836 | 1579 | 8776 |
| pre-decimal-50000 | 50000 | TIMEOUT | 0 | 0 | 8003.223 | — | 0 | 17000 |
| pre-many-pool-50000 | 50000 | COMPLETE | 0 | 0 | 8.542 | 8.262097999931939 | 1589 | 8776 |
| pre-dead-defs-50000 | 50000 | COMPLETE | 0 | 0 | 8.099 | 7.9145889999381325 | 1591 | 8776 |
| pre-pad-100000 | 100000 | COMPLETE | 0 | 0 | 3.296 | 3.1594950000908284 | 1581 | 8776 |
| pre-decimal-100000 | 100000 | TIMEOUT | 0 | 0 | 8002.723 | — | 0 | 18980 |
| pre-many-pool-100000 | 100000 | COMPLETE | 0 | 0 | 14.251 | 13.98732999996355 | 1591 | 8876 |
| pre-dead-defs-100000 | 100000 | COMPLETE | 0 | 0 | 20.098 | 19.765757999721245 | 1593 | 8876 |
| get-first-32 | 32 | COMPLETE | 6 | 0 | 3.813 | 3.2399839997196977 | 9091 | 8876 |
| get-last-32 | 32 | COMPLETE | 10 | 0 | 3.446 | 2.9396289996839187 | 8936 | 8876 |
| get-first-64 | 64 | COMPLETE | 6 | 0 | 3.554 | 3.1567629998789926 | 9091 | 8876 |
| get-last-64 | 64 | COMPLETE | 11 | 0 | 4.053 | 2.8163799997855676 | 8936 | 8876 |
| get-first-128 | 128 | COMPLETE | 6 | 0 | 3.392 | 2.994579000187514 | 9097 | 8876 |
| get-last-128 | 128 | COMPLETE | 12 | 0 | 3.289 | 2.845320000233187 | 8945 | 8876 |
| get-first-256 | 256 | COMPLETE | 6 | 0 | 4.589 | 4.196695000246109 | 9097 | 8876 |
| get-last-256 | 256 | COMPLETE | 13 | 0 | 3.643 | 2.9029790002823574 | 8954 | 8876 |
| literal-128 | 128 | COMPLETE | 2 | 0 | 2.997 | 2.787303999866708 | 3789 | 8876 |
| literal-256 | 256 | COMPLETE | 2 | 0 | 3.274 | 3.064602999984345 | 3827 | 8876 |
| literal-512 | 512 | COMPLETE | 2 | 0 | 6.754 | 6.466126000304939 | 3904 | 8876 |
| literal-1024 | 1024 | COMPLETE | 2 | 0 | 4.546 | 4.345725999883143 | 4061 | 8876 |
| context-128 | 128 | COMPLETE | 2 | 0 | 6.157 | 5.972561999897152 | 4045 | 8876 |
| context-256 | 256 | COMPLETE | 2 | 0 | 3.041 | 2.7462930002002395 | 4301 | 8876 |
| context-512 | 512 | COMPLETE | 2 | 0 | 4.510 | 4.2973390000042855 | 4813 | 8876 |
| context-1024 | 1024 | COMPLETE | 2 | 0 | 3.301 | 3.111961999820778 | 5840 | 8876 |


## Direct matched four-size findings (run on Linux by Dot, single process per size)
SOURCE: R3 completed all 56 prioritized attempts; 54 COMPLETE, 2 TIMEOUT, 92 of original 148 NOT RUN. All 54 complete paid pairs agree with the conditional price arithmetic. All eight successful reader-pair projections return 1; the eight W0 entries have a work-stop projection. No independent execution oracle was used. Each case has measured CPU/RSS/bytes in RESULTS.tsv; timings below are wall milliseconds, not exclusive event costs.

| Four sizes | W/C | control wall ms | treatment wall ms | interpretation |
|---|---|---|---|---|
| 12.5/25/50/100 kB, whitespace vs unused decimal | 0/0 | 4.39, 3.56, 3.03, 3.30 | 1,232; 4,392; >8,000 cap; >8,000 cap | A 100kB document with no positive grant can consume >8s without emitting any record. The 12.5→25kB ratio 3.57 is consistent with the repeated-division source growth, not a proof of measured exponent; 50/100kB killed -9, zero output, no semantic refusal observed. |
| k4–7 alias return scalar vs expanded | 30/12,37/15,44/18,51/21 | 6.91,4.98,5.79,8.25 | 4.61,6.75,8.58,7.38 | Actual size growth, not a monotonic timing win/loss at tiny depths; output bytes 35,002/42,490;42,955/58,187;50,908/81,628;58,861/120,557. Expanded result/access counts 61,125,253,509 vs constant 1. |
| k7,9,11,13 reader offered p0 vs pk, both pay W2 | 2/0 each | 3.57,3.78,3.39,4.95 | 4.36,4.83,3.37,6.30 | all return 1 with one projection access; source path-walk count predicts larger admission work, measured latency is noisy and only k13 gives clear modest difference. |
| same reader, unpaid | 0/0 each | 3.34,2.95,2.82,2.50 | 3.05,3.33,3.58,5.33 | source traversal growth supported by k13 contrast, not a proof of fit or asymptotic timing. |
| tuple arity 32/64/128/256, first vs last index | first 6/0; last10/0,11/0,12/0,13/0 | 3.81,3.55,3.39,4.59 | 3.45,4.05,3.29,3.64 | no observed monotonic last-slot overhead at these widths; whole-process startup/admission dominates. Source List.nth complexity remains a hypothesis at larger widths. |
| fixed W2; literal value width128/256/512/1024 vs context label length128/256/512/1024 | 2/0 all | 3.00,3.27,6.75,4.55 | 6.16,3.04,4.51,3.30 | record bytes rise 3,789→4,061 and 4,045→5,840 respectively; timing noisy, no claimed time exponent. |

SOURCE/INFERENCE: 100kB many-pool and dead-definition controls completed unpaid in 14.25 and 20.10 ms, respectively, compared with 3.30 ms whitespace. All had W=C=0. Worst observed on this frozen panel is the unused decimal; no claim of exhaustive worst legal 100kB input. Its first-output lower bound is a cap condition, not a measured full admission duration. Paid code families without R3 rows (including actual Add/Sub/Compare, nested/flat calls, all-heads matching and flat tuple construction scaling) remain NOT RUN here: their source-derived mechanisms and conditional prices are given, prior native results separate. Per-row execution time is not identified from combined process time; no claim to have done all card points 1/2/4/6 in full. The strongest established separation is semantic alias expansion (byte lower bound), plus actual unpaid long numeric input. Reader contrast and index lookup are smaller at these safe sizes.

## Binding and reproducibility
SOURCE: verified all 470 card-bound input paths against exact bytes and SHA-256, including base 93fdc265, earlier 0413/0426/0427/0302 nested manifest files. INPUT_BINDINGS.json contains exact path, commit and hashes. Current regular-stage 18 files produced with bound 0426 stage.py equal the bound previous STAGED.json byte for byte. Reused 0426 regular binary whose SHA-256 equals bound BUILD.log (OCaml 4.14.1, GCC14.2); no source changes or rebuild. Measurements, when complete, are "run on Linux by Dot", author evidence only. One case at a time on shared flock, per-process 4GiB/8s/32MiB, panel 180s incl wait, outer 200s. The earlier 0426 data are not new executions of card 0439. COMMANDS.md and frozen scripts/starts reproduce this bounded experiment.

## What the source proves
SOURCE/INFERENCE: SOURCE-ANALYSIS.md maps every listed E3 row or operation to the exact source loops and explains time growth by three distinct sources: contract-paid primitive work; implementation (lookup and conversion overhead before or after quote); canonical record generation. W and C are spent/cumulative semantic units, not process time or resident bytes. All paid Commits are bounded by W; output isn't. In the alias family let v0=1 and form vi=(v(i−1),v(i−1)) k times by two paid local reads and the tuple quote (5,3), then return vk. W=7k+2,C=3k,3k+2 paid events; canonical display has 2^k leaves, each access path required. The control returns v0 at exactly the same semantic tariff. This proves no fixed polynomial bound in W,C alone for the emitted byte length on the ideal unbounded family. Current finite implementation limits could cut it short. No claim of infinite actual execution or unbounded current machine ratio. No implementation-only repair can remove the mandated bytes. A host policy for admitted n and grant g can cap memory allocation, host wall time and output with explicit incomplete outcomes. A genuine evaluator total-step/size refinement of all source paths is still needed for a stronger successful-run time bound.

The 148 conditional price pairs are supplied in CONDITIONAL-PRICES.tsv. They are independent arithmetic from E3 rows 26–51 under the named expected route; not claims that the generated programs admit or complete. In the four alias sizes k=4,5,6,7, expected W=30,37,44,51 and C=12,15,18,21 for both arms; display leaves=16,32,64,128 vs 1. Fixed first-slot get W=6 vs last-slot 10,11,12,13 at j=32,64,128,256 with C0; source traversal grows with j while last-slot price grows by one at each doubling, plus admission/output cost on both arms.

## Earlier native measurements, not new samples
SOURCE: 107 completed MATCH runs in 0426 RUNS/LARGER-RUNS, 30,214,739,868 output bytes hashed. PRIOR-0426.tsv lists each W,C,E, CPU, wall, peak RSS, input/output bytes/ratios independently derived from these bound logs. Wall μs/W range 7.2321 (larger-square41) to 3,054.0556 (0419-W4-not_tuple), median 41.3273. Record bytes/W range 212.0783 to 1,560.0, median 625.1588. Child CPU μs/W range 7.189 to 3,045.7778, median 41.0642. Peak RSS 76,428–729,024 KiB, median 80,432. Short low-W ratio includes process start overhead; cannot use it as a tariff coefficient. 0426 instrumentation estimates about 58% of Petersen instrumented CPU in serialization; Nat categories overlap, not additive exclusive per-event timings. Schur481 wrote about 3.489 GB prefix unsuccessfully and is excluded from complete ratios. 0427 older native image had only 24/135 completions, its 10,044 price model rows and 2,000 model sequences are not native timings; neither mixed into these ratios.

## Reader's stronger family
SOURCE: independent fresh reader proposed after original panel freeze, from program.ml 2466–2512, compact DAG catalogue p0=1 and pj=(p(j−1),p(j−1)). Offered root pk vs p0 with same reserved pk, no runtime projection (unpaid entry), k=7,9,11,13. Offered traversal visits 255,1,023,4,095,16,383; reserved count memoized. A second separately frozen successful variant literal p0 with W=2,C=0 produces 1 in both; visits 256,1,024,4,096,16,384 vs 2. Source-derived prediction only unless native results below complete. This is worse than a flat list of equal encoded size for admission work. Not a universal lower bound: multiplicity DP can count the same paths and reproduce the first offending path in written order. Reader had no role in panel design or execution. Its review is independent desk analysis only, not a new independent native verification.

## Small repairs, no record change
PROPOSED: immutable resolved indices/checked live holder tokens plus path multiplicity DP; validated faster natural conversion and per-record canonical memoization; persistent frame representation with exactly ordered transactional streaming. PROPOSALS.md gives expected complexity gains, equality/refusal controls and why the prescribed expanded projection cannot be compacted without a new observation contract. No implementation or adoption.
