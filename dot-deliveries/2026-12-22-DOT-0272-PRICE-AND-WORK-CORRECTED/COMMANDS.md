# Reproduction

Run from this delivery directory with the pinned files available in adjacent inputs/ and manifest in ../public-inputs.json. This describes the author scratch layout, not a requirement on reviewer host paths. Python standard library only, one check at a time, 1,048,576 KiB virtual-memory ceiling; acquire a shared serial check lock or equivalent before running each.
```sh
# Under shared serial lock
ulimit -v 1048576
python -B --version
python -B check.py
python -B second.py
```
Author Python version 3.12.16 (actual standard output in CHECK.log). Inputs acquired by exact public commit:path, verified from actual bytes. No imports of repository code, native builds, installed compiler or runtime, host-fault, workload stress, network actions or repository changes in this worker. Numeric panel limited to widths 0..40, endpoint values only and small dimension substitutions. No bound hit. Files generated under this delivery only; outputs from the two checks are CHECK.log and SECOND.log, plus tiny normalized candidate starts and lexical census. FREEZE.md records a pre-run correction to a hand transcription (27/28, not 23/24); no empirical predictions were tuned.
