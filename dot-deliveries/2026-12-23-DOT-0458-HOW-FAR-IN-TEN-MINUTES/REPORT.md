# PARTIAL — actual compiled and evaluator evidence, with a discovered stack limit

SOURCE: run on Linux by Dot from the exact public base 93fdc265e41a1e910689d3c11165d84f41b45463 and listed public peers. All eight named starts were compiled and executed; all eight evaluator attempts ran. **Three complete exact matches; one complete mismatch; four evaluator timeouts at the explicit 25-second limit.** Four compiled certificates returned 1; the three large-prime starts and right factor150 instead ended with controlled "stack guard", despite exit 0 and closed live account. Not an equivalence qualification or accepted/installed run. This is stronger evidence than the earlier small-only timing run: the limit is real and reproducible. No repository kept test (expressly out of scope). Larger compiled panel and profiles below; no claimed global size maximum.

## First panel, stream digest and exact terminal

| named positive certificate | compiled seconds (first) | bytes | actual terminal (replay) | reference seconds | digest disposition |
|---|---:|---:|---|---:|---|
| prime50 | 0.238 | 22,914,632 | stack guard | 7.944 | different, completed ref returned1 |
| prime100 | 0.259 | 23,007,543 | stack guard | 25.004 | ref timeout |
| prime200 | 0.237 | 23,045,535 | stack guard | 25.004 | ref timeout |
| matrix8 | 0.328 | 26,421,129 | return1 | 0.833 | exact |
| matrix32 | 3.155 | 380,145,084 | return1 | 16.067 | exact |
| matrix64 | 13.456 | 1,527,839,338 | return1 | 25.005 | ref timeout |
| poly63 (degree63 factors) | 0.271 | 30,150,518 | return1 | 1.377 | exact |
| factor150 | 0.192 | 24,062,546 | stack guard | 25.005 | ref timeout |

Every native full process in this initial table had a closed live account. Eight ordinary streams reproduced identically in terminal-enhanced native repeat; matrix64 12.78s on repeat. Terminal-bearing output digest alone is insufficient to call certificate valid: prime50 record digests differ between the completed ordinary reference and compiled run, and terminal words show why. The independent reader (not author of this card) repeated matrix8, poly63 and prime50, reproducing both positives and the separator; see INDEPENDENT-REPEAT.jsonl. Reader prime50 reference terminal result1, compiled stack guard, both exit0. This is a physical-limit divergence, not asserted violation of allowed outcomes. No estimate of reference completion time from its partial stream is a measured finish.

## Where it stopped

SOURCE: compiler/m2/machine/a1_emit.py:27 sets DEPTH=64. a1_bundle.py injects A1_DEPTH; compiler/m2/runtime/a1_runtime.c:1628-1632 applies non-tail stack guard after work check at level64. Smaller chain prefixes3,5,9,17 digits return1; 33-digit fails with same stack guard, thus smallest tested prime failure is 33 digits, largest success so far17. Larger 300-digit valid Pocklington input again stops; no certificate generation claim. Factorization with right 150/300 inputs stops as well; wrong150 returns0 (product failure), wrong prime50 stops before checking final target. Tail65 returns65 versus non-tail63/64/65 controlled stop. New bracket for 59–62 as separate freeze. No actual grant/4GiB limit reached in initial compiled starts. All evaluator timeout rows are cap stops, not mathematical refutations.

SOURCE: compiler/m2/runtime/a1_records.c:11–12 actually defaults A1_RECORD_BYTES to 4,000,000 (one record), not the requested 64MB; a4_event.h:6 bounds printable result widths at half that. No override in compiled unit. Total stream >1.5GB observed; per-record versus aggregate limits are distinct. No actual per-record wall observed in this first panel. 
INFERENCE: repeated modular powering performs non-tail calls on exponent bits; the bound is reached before the large multiplication throughput question is really tested. PROPOSED: a tail-recursive modular exponentiation accumulator is a more meaningful next compiler-facing experiment than turning off guard or repricing.

## Runtime and record output

See PROFILE.md and PROFILE-matrix32.txt/PROFILE-matrix64.txt. Profiling separately instrumented two largest named original cases, and each reproduced identical stream digest. Record append is 50.0% and 40.8% sampled self CPU respectively. Writing /dev/null (still formatting full records) changes ordinary timings from 3.155s to 1.200s and 13.456s to 4.576s; liveness reports equal byte counts. This is transport/reader hashing difference, not all serialization cost. Linked-exact emits slightly more than ordinary (matrix32 +499,666 bytes, matrix64 +1,960,948 bytes), but single timings do not support reliable observer-related speed ranking. Model W/C/events are earlier model data, not observed wall clock; scaling tracks stream bytes better than price on named matrices, and profile supports the interpretation.

## Exact larger panel

See separate pre-run freezes, independently verified generated input manifest and TABLE.tsv. Valid graph color cases are constructed complete tripartite graphs (known upper bound certificate); polynomial inputs restricted to nonnegative 7-bit (degree127) or 6-bit (degree255) coefficients so no packing carries, matrix96/128 tighten input row bound to7 bits for same radix. Larger prime chain generated by bound Pocklington method; factor is known product, not solving factoring. Root and constants inputs exact; actual printed floor compared to independent rational bounds or integer-root identity. Larger compiler-only results cannot establish equivalent reference records; exactness of output here means checking math result, not independent evaluator execution. 

### Observed larger returns (not global maxima)

- Matrix96: 27.02s, 3,530,238,573 bytes, return1, live closed. Matrix128: 51.681s, 6,381,766,042 bytes, return1, live closed; peak RSS 31,896 KiB. These verify matrices in the explicitly 7-bit input design; not general 8-bit matrix128 (would violate fixed packed coefficient bound). No new instrumentation of matrix96/128; original profiles matrix32/64 were retained to avoid a second 80s heavy lane. Neither 60s nor 600s size ceiling found.
- Color480: .72s, 78,773,466 bytes, return1; constructed tripartite only. Degree255 polynomial: 1.13s, 139,283,716 bytes, return1; degree127 .67s. No bound reached. The degree255 positive used 6-bit coefficients and known product.
- Factor34: .37s, 44,816,415 bytes, return1 for repeated 17-digit proven prime; factor50 (17×33-digit chain primes) .47s controlled stack guard. No general factor-or-primality-search benchmark.
- Supplied bracket certificates for sqrt2 and phi at 2,000 digits both returned flag1, exact integer-root floor independently verified. About .01/.02s and .62/.81MB respectively; supplied certificate verification is not root discovery.

- Non-tail boundary now exact for this simple recursion: n=62 returns62; n=63 stops; n64/65 stop; tail65 returns65. This is an observed source-level boundary, not necessarily universal max chain length.
- Computed constants (not supplied brackets) 1,000 decimal digits: e .445s; log2 1.118s; pi 1.542s; sqrt2 4.313s; phi 4.650s. Each returned flag1 with both floor values independently verified against exact rational bounds (see FLOOR-CHECKS.log); all six supplied-root cases 500/1000/2000 also verified independently. Model based scale 2^(4(d+12)); digits not encoded as benchmark answer.
 
| only largest tested success in stated budget | ≤1 second | ≤1 minute | ≤10 minutes |
|---|---|---|---|
| Pocklington chain prime | 17 digits | 17 | 17 (33+ stopped) |
| known factor product | 34 digits | 34 | 34 (50+ stopped) |
| packed matrix (8-bit entries through64; 7-bit beyond) | 8×8 | 128×128 | 128×128 |
| packed coefficient multiplication | degree127 | degree255 | degree255 |
| color certificate | 480 vertices | 480 | 480 |
| supplied sqrt2/phi bracket | 2,000 digits | 2,000 | 2,000 |
| computed e | 1,000 digits | 1,000 | 1,000 |
| computed log2/pi | 500 digits | 1,000 | 1,000 |
| computed sqrt2/phi | 200 digits | 1,000 | 1,000 |

Times exclude compiler build (separate per-row build_seconds, cache reuse noted) and input generation; elapsed starts at process launch through complete stdout digest and wait4. Table is largest observed on tested grid by threshold; no untried in-between/larger sizes inferred. 10-minute sizes equal 1-minute ones because all completed compiled cases under 60s and no larger matrix/poly/graph/constant attempted. Prime/factor actual limiting stack guard precedes timer. No 10-minute time-limit wall was discovered; claim only finite lower bounds on successful tested sizes and concrete stops in this grid. Independent evaluator record comparability applies only to the first panel; additional compiled-only mathematics checked via construction/oracle and terminal results. New largest two matrix cases were not profiled; no full record-free benchmark; four reference rows never completed within 25s. All these points stay NOT RUN beyond stated scopes.

## Source and reproduction bindings

SOURCE: 817 exact hash+length-verified public input entries, staged via coordinator's public GitHub object fetch including explicitly listed files and verified manifests' bound members (INPUT_BINDINGS.json). Source staged only from pinned base paths, with all 8 correct named patches applied by git apply --check then apply in the frozen order; POSTIMAGE-BINDINGS records each. Existing official workshop OCaml4.14.1 and GCC14.2.0; locked evaluator helper confirms 18 source pins, executable digest retained. Exact peer Linux shim and build harness from named public review and author. Compatibility-only Python input-layout adaptation used for older fixture constructors; no unbound source. All execution under 4GiB RLIMIT_AS, each case serialized with shared build lock, finite timers. CPU and RSS per child, no raw giant output stored. SHA and LF counts computed during streaming. Frozen expectations and exact generated start bindings retained, commands replayable. 
INFERENCE: evidence supports a useful demonstration for valid packed certificates and exact large-number bounds on this Linux scratch, not arbitrary certified native compiler behavior. Most informative failure is the precise source-program stack boundary, not simply a slow runtime. Future tail-recursive primality checker is a meaningful follow-up requiring new evidence. 
