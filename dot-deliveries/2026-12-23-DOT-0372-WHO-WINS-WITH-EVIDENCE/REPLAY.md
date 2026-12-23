# Replay of exact bound public inputs and finite graph starts
SOURCE · Card 0372 E3 base `3208040f034c5e68302cc7f29de4a9c4fd25dd5a`, 0302 workshop `53f1845667a9658a2554350943732c97b142c5a7`, 0359 graph checker `2f8006d2cb1169e3a7845f3ef6d747999d444eb6`. All 226 expanded public named blobs verified exact SHA and bytes; INPUT_BINDINGS.json pins every path/commit. In fresh writable scratch sibling directories `inputs/` and `delivery/`, extract exact named blobs (public bare Git checkout with named commits already fetched), verify every hash before loading. `checker.py` loads the exact bound 0359 `checker.py` (utility/compiler/metermodel only), and `native.py` loads exact `native.py` capture helper; both hash-checked before import. New graph/certificate verification entirely written here; no added repository code or unlisted dependency. Existing 0359 checker functions compile but not run as graph game; own D replaces graph-specific definitions with only shared exact eq/le/lt/natok plus new game definitions. No general solver or external action. Exact evaluator was restored by 0302 bound official toolchain OCaml4.14.1/GMP6.3.0/Zarith1.13/m4 1.4.19, unchanged public regular evaluator source bytes, Linux Dot binary SHA `c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad`; public 0302 README/evaluator lane describes rebuilding. No compiler or Windows installed acceptance.

First verify OUTPUT_BINDINGS.json. `python -B archive.py unpack . restored` restores chunked large/binary artifacts in fresh folder and verifies SHA/length; put files at their relative original names in working copy for comparison. Do not edit repository or overwrite old evidence, new output names. Native R0 wrapper failed during raw sample Path conversion on dead-end after launched child; no terminal evidence retained for that attempt. Native R0 first completed preterminal JSONL retained. R1 wrapper sets `cap.Path=Path` in exact imported module; unchanged candidate/input/meter; skip previously completed preterminal, separately frozen R1 prediction bank. To replicate final completed observations without reintroducing old wrapper defect one may use entire PREDICTIONS bank with final wrapper. Initial redacted-path traceback separately preserved; this is not a rerun already made.

```sh
# Fresh reconstructed delivery scratch, with verified adjacent inputs/.
export EVAL=/path/to/verified/evaluator
export LOCK=/path/to/shared/native.lock
sha256sum "$EVAL"
(ulimit -v 1048576; python -B checker.py)
(ulimit -v 1048576; python -B fixtures.py)
# No pre-existing predictions in this scratch.
(ulimit -v 1048576; python -B model.py)
(ulimit -v 1048576; python -B native.py "$EVAL" "$LOCK" PREDICTIONS.jsonl replay-main.jsonl replay-raw)
# Frozen TTT proper subgames/fixed path frontier; no pre-existing scale files.
(ulimit -v 1048576; python -B scale.py)
(ulimit -v 1048576; python -B native.py "$EVAL" "$LOCK" TTT-PREDICTIONS.jsonl replay-ttt.jsonl replay-ttt-raw)
(ulimit -v 1048576; python -B native.py "$EVAL" "$LOCK" SCALE-NATIVE.jsonl replay-scale.jsonl replay-scale-raw)
(ulimit -v 1048576; python -B reader/replay.py "$EVAL" "$LOCK")
```

Check script processes sequentially under shared desk/check mutex if shared machine. Native runner holds shared slot for one child once at time, groups ≤100 or4.4s launch target, last slow child may carry over group target, per-child bound4.8s/128MiB stdout and stderr/1GiB AS; reader5s same. Model work10M/C1B, admission walk check, scale20s/probe; compare exact input identity, result, cumulative private event paid pair/counter, exit0 and empty stderr; not an independent oracle for every intermediate record field. STREAM CAP/timeout/fatal or wrapper incomplete means unknown. Native physical result bytes are recorded hashes/lengths and compact terminal/meter summaries; selected five main raw exact start/stdout.gz/stderr.gz records saved, not whole >1.8GB output bank. All other starts exactly regenerable from frozen inputs/byte hash and graph. The reader six exact byte starts and observed summaries remain separately; portable `reader/replay.py` reconstructed after actual independent reader execution, no claim another machine ran it. Full model TTT empty-board was work-capped, native NOT RUN; no count as pass or refusal. Scale model maximum not physical throughput. 
