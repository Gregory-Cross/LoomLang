Reproduce with the pinned public inputs and official Lean 4.34.0.
Generate Shelf10.lean using generate_ast.py <shelf program.json>.
Compile bound E3 dependencies (build_ast.py describes the actual dependency traversal and compilation); set LEAN_PATH to the resulting .olean directory. Compile Shelf10.lean to Shelf10.olean.
Run Audit.lean with the exact shelf program.json path via lean --run.
Run Period.lean with -j1 -s131072 and compile to Period.olean; check LoopBridge.lean with the same LEAN_PATH.
Run ShelfRun.lean via lean --run with that LEAN_PATH. It builds the two exact raw values and executes runFor.
ast_probe.py <program.json> reproduces the value-only desk probes (Python, 1 GiB virtual-memory cap).
All Lean calls used ulimit -v 8388608, -j1 -s131072 and 120-second timeout; dependency build/audit 180 seconds total. Heavy Lean builds held the exclusive shared lock.
