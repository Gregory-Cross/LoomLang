# Exact replay commands and bounds

SOURCE · Input card 0363 names E3 at `3208040f034c5e68302cc7f29de4a9c4fd25dd5a`, and the *entire sealed* 0302 workshop (`53f1845667a9658a2554350943732c97b142c5a7`) and 0354 integer matrices (`20d216a95e0e00b9d107ebb5502d238cebceefce`) deliveries. Each listed public blob is bound in `INPUT_BINDINGS.json`. No other repository source loaded as a mathematical checker; 0354's AST bridge idiom used, own source independent. Public 0302 README and evaluator lane describe Linux rebuilding; the shared regular evaluator here was from the hash-verified 0302 source-install/toolchain, OCaml4.14.1/GMP6.3.0/Zarith1.13/m4 1.4.19, regular evaluator source bytes restored unchanged for this base. It is not the current installed Windows compiler or a compiler run. Expected evaluator SHA-256 `c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad`. Exact binary and immutable input packet identity matter; a different binary requires a separate run, not retroactive equivalence. No changes to existing project files.

PROPOSED · Copy complete public delivery to a fresh own writable directory. First verify OUTPUT_BINDINGS.json paths and digests. `archive.py unpack . restored` checks chunks plus exact decompressed digests; restore large artifacts into their named original paths in a fresh working copy. The shipped individual file bytes remain untouched. For a rerun use a fresh empty scratch and read code before executing it. `EVAL` must be exact executable and `LOCK` shared existing writable native mutex; use a separate build/check lock for desk computations. Hold only one native child at a time; wrapper handles lock internally. The 1GiB limit is address space (not an RSS guarantee). Python's `-B` disables caches. Desk runs use `ulimit -v 1048576`. Main model work cap10M pairs, not a physical timeout; scale per probe20s, native each4.8s/128MiB/1GiB. Native reader5s, same bytes/AS. Logs contain exact caps and statuses; physical incomplete never acceptance.

```sh
# In reconstructed scratch with exact source and panel, not repository.
export EVAL=/path/to/verified/evaluator
export LOCK=/path/to/shared/native.lock
sha256sum "$EVAL"
(ulimit -v 1048576; python -B checker.py)
(ulimit -v 1048576; python -B fixtures.py)  # reproduces PANEL.json / CODES.json
# PREDICTIONS.jsonl must not already exist in this scratch
(ulimit -v 1048576; python -B model.py)
(ulimit -v 1048576; python -B native.py "$EVAL" "$LOCK" PREDICTIONS.jsonl replay-main.jsonl replay-main-raw)
(ulimit -v 1048576; python -B extension.py)
(ulimit -v 1048576; python -B extension-panel.py)
# Same for extension predictions; keep original frozen files elsewhere.
(ulimit -v 1048576; python -B extension-model.py)
(ulimit -v 1048576; python -B extension-block-check.py)
(ulimit -v 1048576; python -B extension-native.py "$EVAL" "$LOCK" EXTENSION-PREDICTIONS.jsonl replay-extension.jsonl replay-extension-raw)
# No pre-existing SCALE-PROBES.jsonl in new scratch.
(ulimit -v 1048576; python -B scale.py)
(ulimit -v 1048576; python -B native.py "$EVAL" "$LOCK" SCALE-NATIVE.jsonl replay-scale.jsonl replay-scale-raw)
(ulimit -v 1048576; python -B extra.py)
(ulimit -v 1048576; python -B native.py "$EVAL" "$LOCK" EXTRA-PREDICTIONS.jsonl replay-extra.jsonl replay-extra-raw)
(ulimit -v 1048576; python -B reader/replay.py "$EVAL" "$LOCK")
```

Native records were compared to exact model outputs, W,C, paid-event count, exact supplied input SHA and size, consecutive private-event committed prefix and pair, one returned public projection, no pre-entry failure and empty stderr; not all canonical record fields independently predicted. Stream SHA and size include each captured prefix; caps have no purported paid pair or terminal result. Raw stdout is retained for four named small main starts (`raw/` restored files end `.stdout.gz`), with exact start bytes and raw stderr; all other runs retain digest/size, compact terminal/meter records and reproducible exact start construction. Disclosed raw retention limit: not the >10GB of full native outputs. Reader start files contain full independent actual input documents. `reader/replay.py` is reconstructed portable wrapper for recorded independent reader cases, not a new executed reader run. `schema.py` is actual hand-banked reader constructor. All original native captures used the known binary; new replay timing may differ. Reused lock releases between bounded native batches, across all arms; final slow launch may carry a batch over target4.4s but bounded per child. No simultaneous native builds; no external execution by another reader claimed.
