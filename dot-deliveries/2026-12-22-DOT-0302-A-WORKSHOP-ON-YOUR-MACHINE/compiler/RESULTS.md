# PASS: compiler print, Linux build, ordinary G28 execution, empty-folder replay and byte-identical evaluator comparison.
INFERENCE: this one frozen ordinary E3 start agrees exactly with Dot’s independently built OCaml evaluator.

SOURCE: run on Linux by Dot. GCC Debian 14.2.0-19, Python 3.12.16, unaltered E3 bundle source from exact public base. Header stand-ins and ready-pipe driver described in README.md. The repository's existing script emits and specializes seven translation units; no changed repository source, no plants. All 28 fetched dependency and start bytes verified and logged in source-sha256.txt. The G28 fixture hash also matches the bound checks.json row.
First print attempted profiling with /usr/bin/time, which is absent here (127). Replaced that optional profiler with standard-library measure.py; no compiler code was run in that failed attempt.

| Operation | Exit | elapsed s | max child RSS KiB | 1 GiB cap reached |
|---|---:|---:|---:|---|
| a1_bundle.py print | 0 | 0.114 | 17,520 | No |
| GCC compile/link | 0 | 2.123 | 44,588 | No |
| Linux image child | 0 | 0.065 | 8,832 | No |
| Empty-folder replay print | 0 | 0.114 | 17,636 | No |
| Empty-folder replay GCC | 0 | 2.120 | 44,976 | No |
| Empty-folder replay child | 0 | 0.032 | 8,832 | No |
| Evaluator G28 ordinary | 0 | 0.008 | 8,832 | No |

SOURCE: run.out, native.jsonl, the measurements, and replay.log. Readiness byte R, child exit 0, no stderr. Native stdout 8,715 bytes across five JSONL records, SHA-256 3b2d954b56fe883e5561fb46c61350623285b01ee3a7a74198f557395b79a3f1. The paid events, in order: d.entry (1,0); d.n2 (1,0); d.n1 (4,2); d.n0 (3,2). Result a.0(a.1(2)); total committed (9,4) and settled (11,6), four paid events. Independent frozen-prediction check confirms precisely these finite obligations (frozen-check.log). No discrepancy with G28's desk prediction. Empty-folder replay was executed and verified by direct cmp; generated program, manifest, export record, offer, binary and stdout all repeat their digests. The Linux reference evaluator binary (SHA-256 c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad) received exactly the unchanged 618-byte start. Its exit was 0, stderr empty, stdout 8,715 bytes and final LF present. Actual compiler and evaluator byte streams agree: identical SHA-256 3b2d954b56fe883e5561fb46c61350623285b01ee3a7a74198f557395b79a3f1; compare_records.py reports byte_identical=true, first_differing_offset=null, exit 0. Both pass the independent freeze check. No byte or semantic differences on this start.

Limit: production is the repository emitter's guard mode, not an acceptance designation; manifest.sizing_only is true. This uses a Linux-only auxiliary build of the printed C without a Windows guarded launcher, measured final recipe, Windows live channel or installed compiler. The observed agreement with the desk prediction is one ordinary successful start, not a universal conformance claim. Step 4 is complete within this one-start Linux smoke scope; no broader Windows or accepted-run claim.
