Fresh scratch, verify 350 exact named inputs and delivery manifest. The original bound inputs remain adjacent as inputs/ for correct-old.py. Commands from card scratch:
    (ulimit -v 1048576; timeout 60 python -B delivery/predict.py)
    (ulimit -v 1048576; timeout 60 python -B delivery/run-model.py)
    (ulimit -v 1048576; timeout 60 python -B delivery/restore.py restored)
    (ulimit -v 1048576; timeout 60 python -B delivery/stops.py run restored/STOP-PREDICTIONS.jsonl)
    (ulimit -v 1048576; timeout 60 python -B delivery/control.py)
    (ulimit -v 1048576; timeout 60 python -B delivery/correct-old.py)
    (ulimit -v 1048576; timeout 60 python -B delivery/0395/quote-two-widths.py)
Historical exact E3 evaluator only, matching 19/19 historical base source locks, c2712 binary SHA:
    (ulimit -v 1048576; timeout 90 python -B delivery/native-e3.py /path/to/verified/evaluator /path/to/shared.lock)
One child at time, 1GiB,4.8s,64MiB streams. Current source lock mismatch three entries; do not run current as old. New forms only modeled. Restore logs in fresh folder, do not overwrite original.
MODEL-FREEZE.sha256 preserves original freeze paths. Its original definition bytes now DEFINITION-before-reader.md (exact identical hash), and original unified.py bytes now unified-r0.py. R1 adds syntactic validation, frozen in CONTROL-FREEZE; exact result files match original. OLD-CORRECTIONS-FREEZE originally points to correct-old.py now preserved as correct-old-r0.py; R1 removes unused limit in both A and C. Restore compressed stop logs to their original logical names for freeze comparison. MODEL-FREEZE input directory files are unchanged.
