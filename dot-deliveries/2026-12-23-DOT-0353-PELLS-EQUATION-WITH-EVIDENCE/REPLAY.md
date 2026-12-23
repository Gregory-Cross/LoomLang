# Reproduce (Linux only)

SOURCE inputs are the public LoomLang base 3240bc189346a71dad3962dae1191fb6033a4ff8 and earlier dot branches at full commits in INPUT_BINDINGS.json. The coordinator staged these Git blobs; the author separately verified every listed SHA-256 and byte length. No other repository source read. Use the workshop packet 0302 at commit 53f1845667a9658a2554350943732c97b142c5a7 for exact source/tools; its README.md, evaluator/EVALUATOR.md, evaluator/REPLAY.sh and hash-bound install-tools.sh describe the build. The tested reference executable from that exact restored regular evaluator source tree is c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad. OCaml 4.14.1, GMP 6.3.0, Zarith 1.13, m4 1.4.19, Linux workshop only. No changed runtime source; no current E3-name migration claimed. The exact binary hash binds the actual environment, not all future rebuilds.

Make a new writable scratch copy of this whole delivery folder from dot/0353-pells-equation-with-evidence. Keep originals intact. Use Bash with Python3, standard library and flock. Set absolute paths EVAL to the verified Linux evaluator, LOCK to your shared one-native-check lock file, DESK to the shared desk lock file (or a new dedicated lock for a single isolated run). These files are ordinary coordination locks, not credentials.

```sh
sha256sum "$EVAL"   # must match the digest above
sha256sum -c MODEL-FREEZE.sha256
sha256sum -c ADDITIONAL-MATH.sha256
python3 -B archive.py unpack restored
# Verify original frozen input and prediction hashes:
cp restored/PREDICTIONS.jsonl .
sha256sum -c NATIVE-FREEZE.sha256
flock "$DESK" bash -c 'ulimit -v 1048576; python3 -B panel.py'
sha256sum -c NATIVE-FREEZE.sha256
sha256sum -c SCALE-FREEZE-REPLAY.sha256  # original freeze price proof retained under FROZEN name
sha256sum -c SCALE-R1-FREEZE.sha256
# scale.py is the preserved initial failed event-count comparison; use corrected R1:
flock "$DESK" bash -c 'ulimit -v 1048576; python3 -B scale-r1.py'
sha256sum -c SCALE-NATIVE-POLICY.sha256
flock "$DESK" bash -c 'ulimit -v 1048576; python3 -B scale-native-select.py'
# Native full primary panel (one child at a time, bounded groups):
ulimit -v 1048576
python3 -B native.py "$EVAL" "$LOCK" PREDICTIONS.jsonl replay-main.jsonl
# Scale rows only complete within ten million model work (separate cap results):
sha256sum -c SCALE-NATIVE-FREEZE.sha256
python3 -B native.py "$EVAL" "$LOCK" SCALE-NATIVE.jsonl replay-scale.jsonl
python3 -B reader/replay.py "$EVAL" "$LOCK"
```

Main native output is JSONL per start, comparison exact result, event sums, committed cumulative pair and count, exit and stderr. The four original teaching raw inputs/stdout/stderr files, per-start stream hashes, and reader exact input documents are in this delivery (archive manifests for large bytes). The whole multi-gigabyte trace bank was not retained; frozen starts and hashes permit replay of it. SCALE-ALL.jsonl gives full analytical/model prices even beyond 10M. SCALE-FRONTIER.jsonl has regular full graph model boundary/selected record-like cases, including caps. The SCALE-NATIVE panel is a separately frozen selection, not another model search.

An incomplete native run (timeout, signal, memory/storage, byte cap) has no accepted result or counted paid prefix in this report. The 1 GiB address-space and 128 MiB per stream caps are fixed; a physical cap says nothing about mathematical truth or price availability. The evaluator was not built or run on Windows and not installed/accepted on another user's computer. Replay may give different wall time; raw capture hashes are version-specific. Independently refrozen reader four starts use a larger grant (1M each) but the same checker and binary. Its hand calculations were fixed before reading the candidate; reader/replay.py is a portable adaptation of the runner, not claimed as the original exact script.
