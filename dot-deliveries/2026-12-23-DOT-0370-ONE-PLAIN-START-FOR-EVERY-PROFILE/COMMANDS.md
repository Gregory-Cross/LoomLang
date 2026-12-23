Supply verified source directory, regular Linux evaluator built from named base and shared build lock. All runner scripts read before execution. Evaluator SHA256 c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad, OCaml4.14.1 regular staged build with compatibility List additions (prior workshop); Python3.12.16; gcc Debian14.2.0 (not used). From isolated scratch containing delivery:
    (flock -x 9; ulimit -v 1048576; timeout 180 python -B delivery/run_panel.py "$EVALUATOR" raw > runs.jsonl) 9>"$BUILD_LOCK"
    (flock -x 9; ulimit -v 1048576; timeout 180 python -B delivery/run_supplement.py "$EVALUATOR" raw-supp > supp.jsonl) 9>"$BUILD_LOCK"
    (flock -x 9; ulimit -v 1048576; timeout 180 python -B delivery/run_structure.py "$EVALUATOR" raw-structure > structure.jsonl) 9>"$BUILD_LOCK"
    (flock -x 9; ulimit -v 1048576; timeout 180 python -B delivery/run_mode.py "$EVALUATOR" raw-mode > mode.jsonl) 9>"$BUILD_LOCK"
    (flock -x 9; ulimit -v 1048576; timeout 180 python -B delivery/run_guard.py "$EVALUATOR" raw-guard > guard.jsonl) 9>"$BUILD_LOCK"
    (flock -x 9; ulimit -v 1048576; timeout 180 python -B delivery/run_guard_literal.py "$EVALUATOR" raw-guard-literal > guard-literal.jsonl) 9>"$BUILD_LOCK"
    python -B delivery/summarize.py .
    python -B delivery/profile_inventory.py "$SOURCE_DIR"
    python -B delivery/unpack.py
One process at a time, 5 seconds per child,180s outer bound, 1GiB address space per process;8MB each stdout/stderr post-capture threshold; no bound reached. Raw output bytes retained. unpack.py NEW_EMPTY_DIRECTORY optionally writes original captures. Exact program document bytes are compact UTF8 JSON of each frozen start object. Positional graph args in run_panel.py. Synthetic context and fixture labels are not accepted production bindings.
