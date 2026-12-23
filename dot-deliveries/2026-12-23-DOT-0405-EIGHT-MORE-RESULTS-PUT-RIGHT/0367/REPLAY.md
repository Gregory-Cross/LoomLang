# Replay instructions, exact sources and limits
SOURCE · Card 0367 bound public E3 base `3208040f034c5e68302cc7f29de4a9c4fd25dd5a`, workshop0302 `53f1845667a9658a2554350943732c97b142c5a7`, sealed 0354 `20d216a95e0e00b9d107ebb5502d238cebceefce`. All 142 expanded source blobs named in INPUT_BINDINGS.json verified by SHA-256 and bytes; no unbound repository source read. In fresh own scratch `inputs/` and `delivery/` siblings, reconstruct each public input from named commit/path of already fetched public bare repository, check exact SHA/size. `checker.py` uses exact bound `inputs/dot-deliveries/2026-12-23-DOT-0354-INTEGER-MATRICES-IN-NORMAL-FORM/PROGRAM-snf.json`, `fixtures.py` uses its bound `snf.py`. No 0332 generator needed. Replay from copy, never edit public repo. On original work the staged bundle's Linux regular evaluator was the restored 0302 official toolchain OCaml4.14.1/GMP6.3.0/Zarith1.13/m4 1.4.19, exact binary SHA `c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad`; unchanged reference source bytes. Bound 0302 README.md and evaluator lane describe rebuild. No actual compiler or Windows acceptance.

Verify every OUTPUT_BINDINGS manifest entry. `python -B archive.py unpack . restored` restores exact original large/binary files from ARCHIVE.json in new directory and verifies SHA/length. Place restored files at their relative names in fresh working copy when reproducing old freeze. Do not overwrite prior evidence. The initial historical R0 freeze names checker.py/PROGRAM.json, stored bytes checker-R0.py/PROGRAM-R0.json; R1 before model correction preserved checker-R1-before-model.py and same final PROGRAM.json. Initial author model stopped before first case, empty partial prediction retained. R2 modifies host model rule matcher only, same program. Redacted local path in initial traceback is explicitly `./`. R0 reader starts/diagnostics and R1 starts independent.

```sh
# In a fresh working copy of delivery, with verified inputs/ sibling.
export EVAL=/path/to/verified/evaluator
export LOCK=/path/to/shared/native.lock
sha256sum "$EVAL"
(ulimit -v 1048576; python -B checker.py)
(ulimit -v 1048576; python -B fixtures.py)
# PREDICTIONS.jsonl must not already exist in scratch; preserve prior record separately.
(ulimit -v 1048576; python -B model.py)
(ulimit -v 1048576; python -B audit.py)
(ulimit -v 1048576; python -B native.py "$EVAL" "$LOCK" PREDICTIONS.jsonl replay-main.jsonl replay-raw)
# New scratch with no SCALE-PROBES.jsonl; reproduce fixed family, no tuning.
(ulimit -v 1048576; python -B scale.py)
(ulimit -v 1048576; python -B native.py "$EVAL" "$LOCK" SCALE-NATIVE.jsonl replay-scale.jsonl replay-scale-raw)
(ulimit -v 1048576; python -B reader/replay.py "$EVAL" "$LOCK")
```

Use separate serial desk/check mutex as well when sharing a machine. Native runner locks one child at a time; launches ≤100/group or4.4s active, final slow child may carry over target but each4.8s; release between groups. Native AS1GiB, stream128MiB each, physical time4.8s/reader5s. Model work10M exact W and large C; scale20s/probe, 1GiB AS. Every actual complete matching record compares exit, no stderr/pre-entry, exact input bytes SHA/length, paid-prefix consistency, W,C, event count, final ordinary result; not every canonical intermediate payload independently predicted. Stream cap retained with prefix hash/length and unknown paid totals/projection. Raw output retained named four main cases as gzipped files with exact starts; no claim full >1.9GB raw bank retained, other cases compact result/stream digests with exact regeneration. Reader four exact byte starts restored from archive, independent actual log. `reader/replay.py` portable replayer assembled after independent run (not a second external run). SVG rendered using installed Inkscape after ImageMagick lacked delegate, PNG visually inspected; original SVG is file for page. No package installed for picture. Record all caps/faults, do not confuse preentry grounds with a certificate refusal or physical unknown. 
