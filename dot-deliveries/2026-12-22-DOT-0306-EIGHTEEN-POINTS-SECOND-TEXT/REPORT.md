# SEALED — 17-point witness returns 1 on the Linux reference evaluator; all frozen controls replayed

**SOURCE · Standing.** Run on the reference evaluator, not compiled, not checked by a proof assistant. Run on Linux by Dot from public LoomLang at 724fd4f12a90571677c37e7b324894c4d02a4260. Both ordinary and linked-exact returned the natural 1 on the exact authored selfcheck start, with 128,637 paid events, W=667,607 and C=44,718. No run claims the upper bound, which is proved by hand. Author evidence; no installed/accepted run, compiler qualification, or new Ramsey result.

**Limits first.** Every frozen native control completed and matched answer and exact paper-model paid totals. All output digests/counts and terminal records are from streaming runs. Full raw private streams are too large to deliver; the ledger supports exact reproduction but is not itself independently checked byte correspondence or a proof certificate. No actual compiler/native emitted program, proof assistant, or accepted descriptor receipt was tested.

## Result and proof
**INFERENCE.** TEXT.md is the short mathematician-facing text: the definition of R(4,4), the independent modular-17 construction, a proof that normal result 1 from the single-table checker establishes the witness, and restriction to all smaller positive integers. It includes the elementary K6/K9/K18 upper-bound proof, marked hand proof NOT RUN. The original 1955 publisher PDF, §3 pp.3–4, was opened on 2026-12-23 UTC: R. E. Greenwood and A. M. Gleason, Canadian Journal of Mathematics 7, 1–7, DOI https://doi.org/10.4153/CJM-1955-001-4. No novelty claim.

The required complete checker is SELFCHECK-start.json. The generator encodes all 17×17 shape, binary entries, symmetry and zero diagonal checks, after a cheap necessary degree-8 screen derived from R(3,4)≤9. It checks both colours using increasing-clique search; a returned 1 can neither come from missing vertices nor from comparing two inconsistent tables. PROOF-OF-CHECKER.md states the invariant and termination proof. A normal 0 is distinct from a work/construction cut, document error or resource failure.

## Exact native comparison
**SOURCE · Run results.**

| Observer / implementation | Return | Paid events | W | C | Output bytes | Seconds |
|---|---:|---:|---:|---:|---:|---:|
| Own ordinary | 1 | 128637 | 667607 | 44718 | 425899807 | 12.6788 |
| Own linked-exact | 1 | 128637 | 667607 | 44718 | 426527040 | 13.3285 |
| Reviewer's sealed start | 1 | 27455 | 105562 | 6816 | 110046625 | 2.9713 |

The linked sample of top entry is debit [1,0], available [9999999,1000000]. Both own results matched the frozen paper interpreter. The reviewer start's input digest exactly matched the sealed review and returned the review's reported numbers, without running its scripts. Our more conservative degree/shape and ordered-prefix algorithm costs more than the review's filtered-list search on this positive instance; no speed claim.

## Control results
**SOURCE / INFERENCE.** The independent direct combinatorial oracle and the paper interpreter of the exact frozen tree each covered all 5,487 control starts. All negative starts returned FALSE or natural 0 respectively, and the relabelled positive passed. All 4,760 planted four-sets (2,380 per colour), all 289 individual bit flips, all 289 representative invalid-natural replacements, every 136 symmetric pair recolourings, seven malformed shapes/kinds and six supplemental controls are accounted for. Distinct start IDs may have the same table; counts are not distinct graphs. Cell-family count 290 includes the malformed tuple cell as well as 289 flips.

| Control family | Model/oracle checks | Native attempted | Native matching answer | Native meter match | Native NOT RUN |
|---|---:|---:|---:|---:|---:|
| badbit | 289 | 289 | 289 | 289 | 0 |
| cell | 290 | 290 | 290 | 290 | 0 |
| input | 1 | 1 | 1 | 1 | 0 |
| lone | 2 | 2 | 2 | 2 | 0 |
| pair | 136 | 136 | 136 | 136 | 0 |
| plant | 4760 | 4760 | 4760 | 4760 | 0 |
| renamed | 1 | 1 | 1 | 1 | 0 |
| row | 3 | 3 | 3 | 3 | 0 |
| shape | 2 | 2 | 2 | 2 | 0 |
| switch | 3 | 3 | 3 | 3 | 0 |
| Total | 5487 | 5487 | 5487 | 5487 | 0 |

**INFERENCE.** All data mutations of a good table involving a single changed entry, one symmetric edge recolouring, or a monochromatic planted quartet necessarily change a row sum or violate the well-formed-value preconditions, so the degree filter detects them. That proof covers arbitrary unequal natural replacements, not merely the tested natural 2. The direct oracle does not use this shortcut. The three degree-preserving switches and a nonidentical renamed positive execute the graph search beyond the degree screen: they returned 0,0,0 and 1 respectively, also on Linux. This prevents treating an early-rejection-only test as complete coverage of the graph search. The lone planted K4 controls return 0 early; this is a valid rejection, not evidence of the clique search's reach.

Native ledger anomaly count: 0. Native unattempted control count: 0. Total own native purchases: 5,489 (5,487 controls plus the two observer baselines); the reviewer's replay is a further separate purchase. The own native streams total 11,964,523,845 bytes; sum of active evaluator times is 406.730 seconds. Primary control series completed within its 900-second active budget; no cap was reached. No never-started or incomplete case is a native pass. See NATIVE-SUMMARY.txt and per-case ledgers; each carries exact input SHA, streamed output SHA, exit and paid counts. No uploaded raw gigabyte records.

## Source binding, review and reproducibility
**SOURCE.** Exact public Git blobs were materialized from the card's base and full prior-dot and claude/cloud draft commits, including the independently authorized amendment 0308 source list. All 116 SHA-256 values matched before reliance (review bytes were hashed, not opened as content until the independent author start had been frozen). INPUT_BINDINGS.json is the exact public input list. The original 0268 reports and both earlier starts, workshop 0302 and peer review are distinguished from new runs. No unlisted code source was used. The historical publisher PDF citation is the sole external literature source.

The first independently written checker and one static B14 correction were sealed before reading the review; INITIAL-* preserves the first candidate and SELF-FREEZE the corrected candidate. REVIEW-COMPARISON explains the different algorithms and peer nits; DESK-AUDIT records the independent Max agent's conditional PASS. The static inspection confirmed all 378 sites, every written form's syntax and all 289 entries, not full executable correctness.

The parent rebuilt OCaml 4.14.1, GMP 6.3.0, Zarith 1.13 and GNU m4 1.4.19 from the earlier sealed official packages; GCC 14.2 and Python 3.12.16. The exact evaluator ELF SHA is c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad. BUILD-STANDING.md binds the public source tree and Linux shim status. Each evaluator run was capped at 1GiB VM, 30 seconds, 2GiB streamed stdout and 16MiB line size. Stderr was capped at 16MiB. Only one native check ran at a time. Bounded groups were introduced after the initial eight completed records to amortize lock wait; no completed record was discarded or treated as a new result. The two earlier driver schedules were interrupted and resumed by logged IDs, so any unlogged interrupted attempt contributes no assertion.

**PROPOSED.** COMMANDS.md gives exact replay commands. TEXT.md supplies four ordinary replay commands and explains logical pricing. REPLAY.sha256 uses basename-relative paths. Initial freeze, corrected pre-review freeze, added controls, native stream caps and grouped-run amendment are kept separately. Outputs are UTF-8 hash-sealed last. No project state, rules, compiler or branch except the assigned Dot delivery is changed by this worker.
