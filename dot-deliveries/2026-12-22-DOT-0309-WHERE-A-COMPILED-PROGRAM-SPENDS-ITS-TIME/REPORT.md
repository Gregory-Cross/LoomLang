# SEALED — bounded ordinary performance trial; records dominate these workloads

**SOURCE · Verdict.** All 20 frozen programs gave byte-for-byte the Linux reference evaluator's stdout, including the required first ten before timing. All 100 primary file timings (5 families × 4 sizes × 5 runs), 25 largest-size null-sink repeats and 20 trial byte gates succeeded. The scratch record-string change saves approximately 12–14% of median wall time on the largest chain and two formation panels, with all bytes unchanged. No claim about Windows installation or accepted compiler correctness.

**Limits first.** The 0306 long checker does not compile at this base: the exact emitter rejects its ruled definitions with "rules not supported yet". Compiled 0306 timing is NOT RUN. Gprof's single/aggregated sampled shares are low resolution on these short starts; wide and deep accumulated zero samples, not zero function cost. Supplemental GCC function timing supplies instrumented shares, but it changes execution overhead by 3.5–14.9×. Therefore no precise *uninstrumented* per-function percentages are claimed. The normal images are Linux production-mode sizing-only bundles, not qualified Windows images. All measured executions are ordinary, healthy Linux experiments. No host fault injection, transport weakening, or security testing.

## What actually grows

**SOURCE.** TABLE.md contains the full 20-point measurements (events, W, C, raw bytes, median/range seconds in ms, maximum child peak RSS and wall µs/event); MEASUREMENTS.tsv adds CPU time, time per work and time per byte. TIMES-*.jsonl contains each individual repeat and output comparison, not best-of-five selection. GROWTH.tsv gives every adjacent doubling ratio. All primary captures match reference exactly and every timed file copy was independently compared chunk-by-chunk. No cap or unexpected result in the panel.

| Family (small→large) | Paid events | Work | Output bytes | Median wall ms small→large | Interpretation |
|---|---:|---:|---:|---:|---|
| chain 64→512 | 195→1539 | 195→1539 | 548,178→4,372,879 | 5.77→23.82 | almost linear record bytes; launch/setup dominates smallest |
| wide 256→2048 bits | 4→4 | 1330→10302 | 36,664→233,956 | 3.66→5.42 | width dominates logical price and bytes, not number of events |
| live 16→128 | 35→259 | 133→1413 | 161,059→5,996,548 | 4.10→29.24 | output 37×, repeated completed fields |
| equal 16→128 | 35→259 | 99→771 | 163,428→5,986,204 | 3.83→28.09 | output 36.6× even with repeated equal contents |
| deep 4→32 | 14→126 | 83→839 | 34,331→538,178 | 3.28→6.33 | bytes grow faster than events; physical time too small for exponent claim |

**INFERENCE.** The two formation families' last doubling gives roughly 3.65× output bytes for about twice the events. Largest live/equal CPU medians rise about 2.57× and 2.50× at that last doubling. This is a stronger record-growth signal than a claim from logical work alone. The exact pending_construction values (compact JSON lengths excluding key punctuation) account for 90.6% and 90.3% of live/equal128 stdout, versus about 53% and 52% at size16. Deep pending_primitives values rise from 10.3% at depth4 to 47.0% at depth32. Chain start_context values remain about 29% of stdout. FIELD-BYTES.tsv is direct accounting of all exact captures; not a guessed profile.

Live and equal have the same site shape and held ticket population, but the former's input naturals vary in widths and distinct values. Their results do not isolate all identity-lookup costs. The identical-content case is almost as expensive in wall time as the distinct-content case, in this panel. The wide panel has only four paid events and growth in logical width cost; at these small sizes we cannot observe the much larger decimal-parse quadratic regime reported in the input peer timing. Deep and wide wall times are too close to process startup for strong asymptotic host time claims. Peak RSS stays near 11.6–12.5 MiB in the primary repetitions; Linux wait4 includes the fork/exec inherited-memory peak, so no useful C heap-growth conclusion follows.

## Where the time goes, and what profiling costs

SOURCE. On largest file versus null runs (same image/offer, five each), median wall milliseconds are:

| Family | File | Null | Difference of medians |
|---|---:|---:|---:|
| chain | 23.82 | 20.40 | about 14% |
| wide | 5.42 | 4.98 | about 8% |
| live | 29.24 | 24.99 | about 15% |
| equal | 28.09 | 25.55 | about 9% |
| deep | 6.33 | 6.20 | about 2% |

The null sink receives the same constructed record bytes through the regular output path but does not retain a file; its run is not itself a captured-byte witness. This is an ordinary cached-file sink contrast, not a pure disk-cost estimate. Formatting, exact record preparation, execution, decoding, readiness and flush all remain.

GPROF-TABLE.md reports first/aggregated gprof results with exact file captures; raw text under profiles/ gives all called/sampled C functions in each requested sink. Baseline GCC O0 compared to -pg gave roughly 1.2–2.3× whole-process median overhead. Only 4–10 valid 10ms sample ticks accrued in chain/live/equal aggregate runs; wide and deep had zero. Percentages from four samples are especially coarse. Do not rank unsampled functions by apparent 0%.

FUNCTION-TABLE.md and function-file/null.json under profiles/ supply a separate wall profiler with all function symbols, invocation counts and inclusive/exclusive times. Every instrumented run completed, the five file captures compare exactly. It heavily perturbs small functions: overhead ranges 3.5–14.9×, and the reported denominator excludes startup and profile-dump time. Append, put and string together account for roughly 65–73% of instrumented exclusive time in the three record-heavy examples and deep, about 52% in wide; this is directional evidence, not those percentages of uninstrumented CPU. The chains have ~1.43M append calls for 4.37MB external record bytes; live128 has ~1.89M append calls and 24,896 completed-position renders (including private possible-stop record reconstruction). Combined with exact byte growth and the actual scratch speedup, the strongest finding is record assembly, not natural arithmetic or tuple content lookup, on this panel.

## Trial change: one patch, exact same records

PROPOSED before run: TRIAL.patch fast-paths a clean string by writing its contiguous unescaped bytes once rather than one append per character. Original escaping remains the fallback, and record fields and flushes are unchanged. Scope is healthy ordinary execution; no proof of unchanged storage-failure timing, no weakening of guard checks, no production edit.

SOURCE. All 20 trial gates reproduce reference bytes; 100 trial file timings and an additional 50 alternating largest-size paired file captures (25 unmodified, 25 trial) all match. TRIAL-TABLE.md gives every size's medians and spread, and the largest-size pairwise saving medians/ranges.

| Largest | Original ms → trial ms | Primary saving | Median of 5 paired savings |
|---|---:|---:|---:|
| chain-512 | 23.820 → 20.475 | 14.0% | 14.3% |
| live-128 | 29.242 → 25.753 | 11.9% | 14.4% |
| equal-128 | 28.090 → 24.538 | 12.6% | 12.9% |
| wide-2048 | 5.415 → 5.439 | −0.4% | 15.1% |
| deep-32 | 6.332 → 6.755 | −6.7% | 8.3% |

The last two disagree across phases, and short cases are noisy (including slowdowns in small live/equal). The first three are repeatably positive descriptive results on larger output-heavy starts; not a universal latency guarantee. The record format and logical W/C are identical because the complete bytes match. No output cap or runtime limit reached.

## Source locations and next three changes

HOTSPOTS.md identifies exact source lines and separating shapes, distinguishes required byte expansion from avoidable work, and proposes three changes with estimates. MINIMA-TABLE.md supplies ten additional small independently reference-matched starts (the small mechanisms are not globally minimal syntax proofs). The highest priority is the measured clean-string batching. Next cache stable completed-position evidence and avoid repeatedly discovering the pending spine (estimate 10–30% on larger formation examples), then cache immutable context after admission (estimate 5–15% on chains, smaller elsewhere). These latter estimates are hypotheses with byte-equivalence and failure-policy review obligations, not measured improvements. The natural-name linear search, ticket scan and digit-by-digit decimal conversion warrant new stress axes; their larger-regime costs cannot be inferred from this particular small panel. Never remove required record fields or skip flush.

## Scope and provenance

SOURCE. All 183 listed hashes matched. Public compiler/m2 and reference source files actually archived/read at the card's full commit are inventoried with SHA-256 in SOURCE-SHA256.txt and REFERENCE-SOURCES.sha256; the latter binds raw and regular-stage identities separately. The 0302 and 0306 output bindings and exact peer scripts/headers were read from their full authorized commits, not installed files. Peer scripts were read critically; only normal public bundle/prepare and the sealed Linux header substitutions were used. The precise prior workshop evaluator was rebuilt in this cloud, not the owner's PC. See BUILD-STANDING.md for tools (GCC14.2, OCaml4.14.1, Zarith1.13, GMP6.3.0, Python3.12.16), ELF digest and ordinary Linux changes. The reference build's normal staging strips probe-only fragments according to its pinned regular stage locks; raw input and staged expected hashes match their separate authorities.

Each execution/build held the shared native lock, no more than 5s active short groups with release after a slow child. Memory cap 1GiB virtual address space, 30s run timeout, 128MiB file stream cap; compile 90s per unit. No bound reached in successful panel, trial, profile or minima. Logs separate build and measured time. Large record streams were compared in scratch; provide their hashes/counts, two small exact witness streams and fully reproducible starts, rather than uploading redundant large files. No raw process addresses are exposed; supplementary profiling output gives symbol names and generated source locations.

The compiled results are run on Linux by Dot, not accepted Windows images. Actual 0306 compiled program NOT RUN, because the sealed start's rules are refused at emission; see 0306-COMPILE-CHECK.txt. No gates on the repository were changed, no installation/qualification claims, no host faults or external security tests. All timings are descriptive of these inputs on this machine and will vary on another machine.
