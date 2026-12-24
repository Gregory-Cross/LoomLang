Run on Linux by Dot. Verified 816/816 explicit SHA/length inputs; full card expanded manifests handled by lead. Stage only reference/ocaml/src from pinned base into separate scratch, then apply exact last-lines-four/series/1-evaluator.patch scoped to reference/ocaml/src (git apply --include='reference/ocaml/src/**', no git writes). All22 final source files compared byte-for-byte to prior regular Linux OCaml4.14.1 + Zarith evaluator build. SOURCE-MATCH.log reports hashes; same executable SHA72af4fbb6f2ed4f521e5a60a287808e2afaed76c025f78dae0e595f4613c1bd8. No fresh native build, install or compiled image run.

python -B generate.py program.json trial.json
python -B tariff.py > FORECAST.tsv
python -B measure.py EVALUATOR SHARED_LOCK packed 0 1 2 3 30
python -B measure.py EVALUATOR SHARED_LOCK packed 100 256 1000 1024
python -B measure.py EVALUATOR SHARED_LOCK packed 4096 10000
# further natural frontiers and trial batches see result file IDs
python -B faults.py EVALUATOR SHARED_LOCK

Every evaluator child runs separately under exclusive shared build lock, 4GiB virtual memory,60s timeout +2s kill; streaming 2GiB cap,8MiB line. Selected numeric debit and cumulative counters exactly checked; giant unused integers (>100 decimal characters) are retained as strings to avoid host JSON digit cap, raw bytes still hashed unmodified. Every event's actual record prefix is checked only for selected accounting fields; no full semantic record audit. Incomplete run time/stream cap not a pass. Literal source is not changed. No raw record body stored. Wall seconds exclude lock wait; including_lock includes lock wait. Standard-library host oracle pi() uses a simple bytearray prime sieve and matches published source counts. No native comparison to external compiler, no installed/accepted claim.
Additional exact batches: packed 16384; trial 0 1 2 3 30 100 256; trial1000; trial1024; trial4096. Each frontier child individually launched after previous, with same cap. No larger launches after first cap per arm. New-file source patches in patches/ applied with git apply in empty scratch then cmp to exact original JSON; no Git index/repo changes. 
