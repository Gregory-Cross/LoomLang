# 0659 · PARTIAL — aggregate historical evidence only, no bare attribution

**No direct bare-build profiling or runtime patch test was performed.** The SHA-bound compiler-hour report supports the historical difference in whole-run time, not the seven requested exclusive per-function percentages. No claim that half the time buys nothing, no ranking of measured bare-time components, and no runtime edit. The exact earlier compiler-hour build chain, Linux compiler runner and raw timing/profile logs are not sealed in this card; the later base and source series are a different build. The useful bounded result is a rederived historical comparison table, a falsifiable predeclared estimate, concrete provenance gaps and requirements that any future ordinary semantics-preserving improvement must satisfy. No new computation from a modified or reduced-observation runtime, no installation, no claim of preserving full records after a change.

## What is actually known

SOURCE: checked 1,266 named SHA-256 files and 97 explicit output-manifest members (1,363 rows) from the specified public commits, base `9100b7f13a1c826e3015a754669834c2f6ff6947`. See INPUT_BINDINGS index/shards and INPUT-AUDIT. Compiler-hour MEASURED.md reports GCC13.3/OCaml4.14.1/Python3.13 on Linux, five runs' medians including process startup. Its earlier build uses main `8ba9ad83`, E4 patches, after-the-freeze packages and patch 1 of many-compilers. The computation-only twin measurements and Loom trial startup subtraction are not equivalent complete computations: twins omit the accounting and record work, and the Loom subtraction is an inference from separate medians. One tested size per program, not two. They are not reported function profiles. Source report's historical byte-comparison and coverage totals remain its author's evidence, not rerun by me. In particular five earlier trial times are historical comparison rows, not approved alternative runtime behavior or a proof that all required records can be omitted.

| Program & historical input | Recorded median ms | Historical trial ms | Loom residual estimate µs | Python computing µs | Ratio estimate | Record vs trial difference share |
|---|---:|---:|---:|---:|---:|---:|
|08 prime certificate 100003|1208|20.7|19600|274|71.53×|98.29%|
|12 irreducible degree4 polynomial|217|6.2|5100|30|170.00×|97.14%|
|16 100-digit prime|138|4.8|3700|146|25.34×|96.52%|
|18 sorting network 8 wires|186|5.8|4700|29|162.07×|96.88%|
|19 primes below5000|135|4.4|3300|41|80.49×|96.74%|

INFERENCE: these calculations reproduce the historical rounded Python-computation ratio (25–170×) and full-record trial time gap (approximately 29–58×). The normalized difference 96.52–98.29% is computed as `(recorded median − trial median)/recorded median`; it is not time in a specific function and not a paired subtraction of identical executions. The historical report's larger rounded statement about whole recorded-run record cost is consistent with this rough contrast; it does not identify shares inside the residual. Historical trial with -O2 sizes reports 1.29–1.63× process-inclusive difference versus its lower optimization row, but that is not a tested patch or endorsement on this card. At most one size per historical program is available. Raw five-run minima/maxima not supplied; no new intervals, variance or significance inferred. A 2× faster residual, in the simplistic additive historic whole-run model with unchanged remainder, would reduce full-record elapsed time by only about 0.86–1.74%. That sensitivity is not a measured effect and assumes the residual can be improved while keeping all semantics/records. It explains why small normal arithmetic improvements cannot be selected from full-record whole-run timing alone.

Actual work in this card: parsed the two aggregate tables from their checked SHA-bound source, recomputed ratios and saved HISTORICAL.json, replayed the calculation using the delivered input manifest (identical bytes). Python3.12.16 on Linux by Dot, 1 GiB/30 s limit, <1 s, no cap. No new native/evaluator or profiler result. See COMMANDS and REPLAY.log.

## Frozen estimate, and what it cannot establish

PROPOSED guesses, frozen before reading measured numbers; sum 100%. Column “actual share in bare run” is unknown for *every* row.

| Task category | Forecast | Actual bare share |
|---|---:|---|
|Calculate exact paired prices|22%|NOT MEASURED|
|Balance checking|12%|NOT MEASURED|
|Holding/releasing values|20%|NOT MEASURED|
|Ordinary storage allocation/reclamation|10%|NOT MEASURED|
|Arithmetic|12%|NOT MEASURED|
|Moving arguments|9%|NOT MEASURED|
|Remaining control/setup/dispatch|15%|NOT MEASURED|

There is no meaningful forecast accuracy score or ranked largest three from these aggregate observations. A number assigned to one row by subtracting total time would be fabricated; work performed within nested functions also requires exclusive/inclusive attribution definitions. A function can do several required things and a costly operation can be essential. The result does **not** show that accounting, checking, ownership or any other requirement buys nothing. Excluded decimal-number I/O and allocation-failure cases were not measured or modified by this card.

## Future improvement questions (not implementation patches)

PROPOSED, before selecting any concrete improvement: gather an independently auditable normal whole-run profile on exact trusted mathematical workloads at two small sizes, keeping all required rules and full observations in place. Confirm source/evaluator/compiler binding, same graph, schedule, grant and observer, complete output and measurement tool capability. Report setup separately, exclusive and inclusive sampling clearly; compare repeated normal runs with a separate minimal-program control to estimate process overhead without claiming exact subtraction. If more direct function attribution is impossible, retain the unknown rather than infer it from whole-run differences.

Since no top three are measured, these are *hypotheses*, not selected fixes or advice to remove or relocate checks:

- Exact number/price calculation: ask whether an equivalent arithmetic representation can be proved to produce the same paired charge on every actual admitted operand/state. Preserve arithmetic domain, order, charge, each boundary and result; a mathematical equality of two exact natural expressions alone is not a runtime equivalence proof. The small algebraic example on READER-PAGE makes this distinction.
- Storage/lifetime processing: investigate ordinary locality and routine data representation, only under an explicit invariant retaining all required live references, identity/order, structural value meaning, paid cells, ownership operations and all ordinary observation behavior. Costly bookkeeping is not automatically redundant. No change to release/holding conditions or resource refusal behavior proposed.
- Argument/control representation: ask whether data layout/control representation can change with identical checked staging semantics, preserving evaluation order, caller/activation relation, quote occurrence and observation. Retain all required admission, execution and verification mechanisms; do not infer from physical equality of contents that semantic identities can be merged.

Any candidate would require a separate source-bound proof of the whole behavior, not simply equal values or final prices; it needs exact full records and endings in every relevant admitted state and observer, independent review, and normal paired observation closure on trusted benign examples before carrying an optimization claim. These are design-level obligations only. No measured effect or patch is asserted. A later author could use one ordinary recorded reference-vs-compiled pair at small scale as a positive control after establishing the actual approved build and exact runner source; it would still not answer this historical bare profiling question by itself.

## Things to leave alone

Admission and eligibility conditions; evaluation order; value identities and the lifetime/reference invariant; exact paired tariff derivation and balance/settlement rules; call binding and return links; required record content and observation boundaries, and their independent validation; the distinction between normal mathematical rejection and an interrupted/incomplete run. The proof of an ordinary run and the ability to audit its price both rest on these. No shortcut through disabled checks, changed observations, altered guards, resource-failure behavior or reduced evidence. Never interpret a long-run timing difference as a reason to weaken those requirements.

## Deliverable limits

Requested ten actual compiled profiles (five programs at two sizes), true function-time classification and forecast comparison, three isolated runtime patches and five-run before/after timings, total shelf plus 200 frozen start byte comparisons after each patch: **NOT RUN**. Exact missing historical runner and evidence paths listed in INPUT-AUDIT. The supplied later source pins do not authorize substituting some other version, or claiming a partial/no-record artifact is a full ordinary result. No altered compiler or runtime built. No changes to any main branch. Reader separate: statement/aggregate arithmetic and preservation obligation only, no proof of an actual patch. The card is partial, not a completed performance experiment.

Independent reader PASS on the frozen reader page alone (`reader/READER.md`). Confirmed the historical contrast is not function attribution, the unlike startup-subtracted computations and one-size-per-program scope, and that pair associativity is insufficient to preserve all event semantics. No source/implementation review or execution was performed by the reader.
