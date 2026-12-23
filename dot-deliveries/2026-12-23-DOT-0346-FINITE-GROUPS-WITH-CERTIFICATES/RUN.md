# Reproduce
SOURCE: 167 exact public files checked against card and expanded seals. Inputs at card base 3240bc189346a71dad3962dae1191fb6033a4ff8, own 0302 and 0330 pinned commits, see exact manifest. Fresh regular Linux reference evaluator built by root from regular source tree unchanged at pinned base, 245 dependencies and 18 stage locks verified; SHA c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad, OCaml4.14.1/GMP6.3.0/Zarith1.13/m4 1.4.19 and Linux shell/linker, compat.ml for unavailable List.find_index/filter_mapi. Run on Linux by Dot, not installed or accepted. 
In fresh scratch copy, retain frozen code; do not append to delivered MODEL.jsonl or ACTUAL.jsonl (move existing ledgers to separate folder; new run recreates). Stdlib Python. Use exact matching evaluator path and shared workshop build.lock:
```sh
ulimit -v 1048576
(cd .. && sha256sum -c delivery/FREEZE.sha256)
sha256sum -c CODE-FREEZE.sha256
python -B panel.py
sha256sum -c ACTUAL-FREEZE.sha256
python -B actual.py /path/to/build/evaluator /path/to/build.lock
```
Each child gets 1GiB address-space, 64MiB per stream, four seconds, shared exclusive lock. Models 10m W/C grant and 300k-event cap. No caps reached. Actual records parsed LF-by-LF, summed each private debit and compared committed pair; required exactly one recorded public projection with expected tag, price and paid event count. Full outputs not retained (even compressed selected trial exceeded 110KB); ACTUAL.jsonl preserves exact stdout/stderr SHA and bytes, final projection and ledger totals; starts reconstruct from GROUPS/DATA via panel.payload/group_checker.document and compact json + LF. Two supplied starts re-encoded after run and exact SHA matches verified. No actual output is claimed retained. 
