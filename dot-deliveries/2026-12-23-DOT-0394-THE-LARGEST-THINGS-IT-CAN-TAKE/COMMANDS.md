# Replay, Linux by Dot
From delivery directory reconstruct ../inputs and exact regular evaluator in ../../workshop-base356/build/evaluator. Verify binary SHA in report. Existing shared lock ../../loom-workshop-r5/build.lock acquired/released per child.
ulimit -v 1048576
timeout 600s python -B run.py named
timeout 900s python -B run.py coarse
timeout 120s python -B named_extra.py
timeout 120s python -B minimize.py
timeout 180s python -B depth_admit.py
timeout 240s python -B refine.py parameters
timeout 240s python -B refine.py tuple run waiting
timeout 120s python -B refine_names.py
timeout 120s python -B stream.py
Refine reads original coarse.jsonl from parent. All native children60s and1GiB, main cap32MiB+1, streaming supplemental only256MiB. Logs preserve SHA/length/result/stderr rather than huge raw records; regenerate deterministic input and compare output hash. Original raw prefixes not retained. Small exact witness docs included.
