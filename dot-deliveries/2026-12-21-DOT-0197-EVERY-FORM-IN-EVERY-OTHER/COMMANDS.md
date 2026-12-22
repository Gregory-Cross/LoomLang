# Replay commands

All 83 public paths in the input manifest were byte-verified locally and extracted from a shallow bare fetch at LoomLang 0513dbd3d908c02b8f9bdc173ecd40b31bcb345c. Prepare inputs/ with those exact bytes and use this delivery copy; all checks are serial under one card lock and 1 GiB of virtual memory. No compiled implementation of any listed document is run.

```sh
# From the scratch directory with inputs/ and delivery/:
(cd delivery; sha256sum -c FROZEN-DESK.sha256; sha256sum -c COVER-SEALED.sha256)
flock check.lock bash -c 'ulimit -v 1048576; cd delivery; python -B replay_bound.py'
flock check.lock bash -c 'ulimit -v 1048576; python -B delivery/cover_replay.py --verify --evaluator-sha256 8799e34a6b31db4d8c04e6f07eb5831c5b85b4294e1fac2584e3595fe51df813'
flock check.lock bash -c 'ulimit -v 1048576; python -B delivery/cover_observed.py --verify'
flock check.lock bash -c 'ulimit -v 1048576; python -B delivery/stops/materialize_stop.py --verify-all'
flock check.lock bash -c 'ulimit -v 1048576; python -B delivery/rank_dependencies.py'
flock check.lock bash -c 'ulimit -v 1048576; python -B delivery/static_inventory.py inputs'
flock check.lock bash -c 'ulimit -v 1048576; python -B delivery/legacy_coverage.py inputs'
```

The stop materializer can reconstruct an individual complete offer from its recorded hash or pair+role and show the logical expected evidence; it does not report observed physical cleanup. The named method notes and cross/ documents specify their independent replay entry points and scope. The offers are compiled-test candidates, not installation, byte-format, or policy decisions.
