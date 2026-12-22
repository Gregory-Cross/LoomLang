# Reproduction

Only the public inputs in INPUT_BINDINGS.json were opened for technical work. They were SHA-256-verified on acer1 and separately after shallow pinned public fetch, with no Windows writes and no use of unlisted paths. Set inputs/ to the verified blobs and delivery/ to a copy of this delivery.

```sh
cd delivery
sha256sum -c WRITER-FREEZE.sha256
sha256sum -c ERRATUM-FREEZE.sha256
flock ../check.lock bash -c 'ulimit -v 1048576; python -B freeze_writer.py ../inputs --verify'
flock ../check.lock bash -c 'ulimit -v 1048576; python -B bound_inventory.py ../inputs'
flock ../check.lock bash -c 'ulimit -v 1048576; python -B check_scope.py proposed'
flock ../check.lock bash -c 'ulimit -v 1048576; python -B check_scope.py erratum/proposed'
flock ../check.lock bash -c 'ulimit -v 1048576; python -B check_frontiers.py'
flock ../check.lock bash -c 'ulimit -v 1048576; python -B cross/check_hand.py ../inputs'
```

The model uses Python 3.12 and only its standard library, finite source and step caps, and serial execution under one 1 GiB limit. The old repository source was read only and no compiled evaluator, probe writer, selected native image, or actual stdout/stderr capture was used. Writer/model counts do not measure compiled buffer sizes, I/O or runtime.

The one-edit mutation replay is separate from the pre-mutation writer freeze:

```sh
A=$(sha256sum BASELINE.json | cut -d' ' -f1)
B=$(sha256sum writer.py | cut -d' ' -f1)
C=$(sha256sum ERRATUM-INDEX.json | cut -d' ' -f1)
flock ../check.lock bash -c 'ulimit -v 1048576; python -B tests/mutation_audit.py --baseline-sha256 "$1" --writer-sha256 "$2" --erratum-sha256 "$3" --check' _ "$A" "$B" "$C"
flock ../check.lock bash -c 'ulimit -v 1048576; python -B writer_consistency.py --erratum'
flock ../check.lock bash -c 'ulimit -v 1048576; python -B cross/check_rankings.py'
```

Reading calculated hashes in the replay command does not replace verification against the separately sealed manifests above. The replay modifies neither freeze nor the rank ledger.

The serial test wrapper also verifies both manifests before checking mutation artifacts: `bash tests/replay.sh --check`.
