From scratch card directory:
```
(cd delivery && sha256sum -c FREEZE.sha256 && sha256sum -c CODE-FREEZE.sha256)
timeout 110 flock -w 60 ../loom-workshop-r5/build.lock timeout 100 python -B delivery/panel.py
(cd delivery && sha256sum -c SUPPLEMENT-FREEZE.sha256)
timeout 80 flock -w 60 ../loom-workshop-r5/build.lock timeout 15 python -B delivery/supplement.py
python -B delivery/archive.py new-recovered-dir
```
panel.py checks input bindings before imports; both scripts set RLIMIT_AS 4GiB via panel import. Run primary replay in a fresh copied delivery because the provided manifest is closed; it generates raw RUNS and records, not a new manifest. Reconstruct original archive into a new folder, exact validation of compressed, raw, and per-member hashes before extraction. Archive packing was run only after the raw measurements and exact comparison. Primary and supplemental stderr empty and exit0. No actual Loom native/compiled run.
