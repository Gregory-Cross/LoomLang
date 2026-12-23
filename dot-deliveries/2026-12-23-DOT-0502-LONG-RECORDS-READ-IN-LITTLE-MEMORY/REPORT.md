# PARTIAL — bounded streaming checks, not an E3 evaluator
Limits first: no full live-value semantic reconstruction, no independent program-to-byte prediction for ten loops, and no proof that all E3 duties are checked. All claims limited to named ledger checks and separately scored observed runs. No installed/accepted evidence.
SOURCE: verified all 708 input hashes from the card's pinned public branch and named public prior Dot deliveries, located in public-inputs.json. Staged the 18 regular evaluator files through the bound reference staging script and built using bound workshop Compat, OCaml 4.14.1; run on Linux by Dot. No private inputs used.

SOURCE: 404/404 frozen successful/report record files pass listed checks before and after both optimizations; these are stored exact records, not freshly certified runs. Pre-entry is shape-only. Exit-2 no-record refusals are not record files to pass. Analysis failure legitimately ends with open analysis, so the stack check distinguishes failure projections.
SOURCE: independent reader, separate agent families497, synthetic ledger test at position 19,991 of 20,000 events: healthy pass, 5/5 claimed checked faults refused, 5/5 unsupported faults accepted (unknown event, missing Quote, wrong phase order, wrong projection, internally consistent arithmetic tariff). See independent/ for original test freeze and summaries, no real raw records. It is not a semantic E3 generator.

INFERENCE: persistent memory is fixed identity/context and ledger counters (their bits grow logarithmically), plus stack of open analysis identities, one line, decoder temporary objects; not whole history. No live value store beyond analysis stack. Size and depth of lines may grow with program/data and E3 expanded projection; 16 MiB line cap is a refusal by this diagnostic, not by E3. It cannot verify complete execution, freshness or actual semantic prices. DUTIES.md classifies grouped obligations from the edition and marks explicitly which are not implemented. Full path-level obligation audit NOT RUN.
SOURCE: exact recursive wire-length identity matches ten frozen records (0 discrepancy; FORMULA.log). Not an independent prediction from program/input, which requires semantic evaluation; ten independent loop predictions NOT RUN.
SOURCE: optimized duplicate-key parser hook also rejects interned, removing separate traversal of already parsed records; pair checks inlined. Direct feed still tests interned. 1,200 fixed record observations /8,080 lines each, baseline and optimized verdict counts agree, 0.754s→0.662s on this bounded panel (one timing, contended). Not a profile-confirmed identification of two globally slowest places. Actual long runs used pre-optimization reader; separate 300k post-opt speed comparison NOT RUN.

## Actual wrong evaluators
SOURCE: 44 distinct prior variants recompiled, with exact bound image hashes, one prior distinguishing start each. 44 actually different, 15 refused by partial reader. Remaining tested variants passed listed checks; not evidence of correctness. Unreplayed variants NOT RUN. Status counts: {'PASS LISTED CHECKS': 29, 'REFUSED attempted-debit': 6, 'REFUSED zero-work-commit': 3, 'REFUSED paid-request': 4, 'REFUSED KeyError': 1, 'REFUSED full-hold': 1}. By mutation kind and refused flag: {('semantic', False): 4, ('record-evidence replacement', False): 25, ('record-evidence replacement', True): 12, ('semantic', True): 3}. One distinguishing start per variant, not the full cross-product; no mutation class proven undetectable everywhere.

## Actual tail-call streams
SOURCE: three generated variants of sealed a-jump-that-swaps-its-arguments, arities 1,2,3, recursive call in last place, unit-work grant target. Every completed record includes an unpaid final event; paid event counts are grant, total events grant+1. Pipe to reader, no raw record storage.

| arity | paid events | total events | bytes | reader sec | wall sec incl lock | RSS KiB reader | result |
|---:|---:|---:|---:|---:|---:|---:|---|
|1|1000|1001|1855176|0.095|0.361|17260|PASS LISTED CHECKS; exit 0|
|1|30000|30001|56566701|2.821|3.094|17260|PASS LISTED CHECKS; exit 0|
|1|300000|300001|571801719|30.056|30.321|17260|PASS LISTED CHECKS; exit 0|
|2|1000|1001|1957011|0.134|25.444|17260|PASS LISTED CHECKS; exit 0|
|2|30000|30001|59638305|4.236|5.304|17260|PASS LISTED CHECKS; exit 0|
|2|300000|300001|603068331|33.859|34.147|17260|PASS LISTED CHECKS; exit 0|
|3|1000|1001|2043149|0.115|45.089|17260|PASS LISTED CHECKS; exit 0|
|3|30000|30001|62322930|3.504|13.351|17260|PASS LISTED CHECKS; exit 0|
|3|300000|300001|630415461|35.038|35.356|17260|PASS LISTED CHECKS; exit 0|

INFERENCE: stable observed reader RSS in these fixed-shape loops does not prove bounded producer memory or all E3 shapes. Producer peak RSS not measured. Remaining grid cells if absent were NOT RUN within shared-lock time budget.

Commands: python -B delivery/stage.py .; bound 0302 evaluator/build.sh prepared prefix build shared-lock; timeout 240 python -B delivery/mutants.py .; timeout 600 python -B delivery/loops.py .; python -B delivery/frozen.py <sealed gzip>; python -B delivery/formula.py <sealed gzip>; python -B delivery/bench.py <sealed gzip> delivery/reader-baseline.py delivery/reader.py. All reader runs bounded at 4 GiB address space; per mutation compile 30s and producer 100s per loop; mutation outer 180s selection guard, 240s outer timeout; no raw private output published.
