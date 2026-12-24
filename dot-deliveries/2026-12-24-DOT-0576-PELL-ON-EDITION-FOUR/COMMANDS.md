# Reproduction

Verify each INPUT_BINDINGS file SHA/length. Stage base reference/lean/E3; apply named three-installs patches in order omitting04 and eight final E4 series. For E3 Pell use 07 and09; add prime-proof package01–03 plus exact Trial.lean/TrialWhole.lean to Shelf/. Scoped stage omits unrelated aggregates/doc changes; missing Shelf aggregate hunk logged. Standard E4 Borrow tool requires matching E3 sources in relative tree. Lean4.34.0 core, LEAN_PATH local olean directory with exact E3/E4 closures and 0572 Shelf4.Meaning/Reading/Prim. Cache table shows exact source matched. Compile modules:
- LoomE3.Programs.Pell, Shelf.Pell.Period (07)
- Shelf.Pell.Shelf10, Shelf.Pell.LoopBridge, Shelf.Trial and Shelf.TrialWhole (plus bound 01–03 dependencies).
- new E3 Shelf.Pell.Input576, Invariant576, Main576, Adapters576, Acceptance576.
- Shelf4.Shared576, Shelf4.Pell.Program, Helpers, Input, Main, Shape, Loop, Invariant, Acceptance, Bridge, Controls, Prices, Contract.
- Shelf4.Prime.Program (bound0572), Shelf4.Pell.Reuse.

Each compile invocation: flock -w180 build.lock bash -c 'ulimit -v 8388608; time timeout 120s "$@"' _ "$LEAN" -j1 -s65536 source.lean -o local-olean/Module.olean

One heavy lock, 8GiB virtual max,120s/module. Zero errors/standard axioms only in final logs. Warning-only invariant dependency rebuilt. No native build or installed run. Exact 0572 closure reused only after matching source bytes. Failures retained; timeout isn't success.

Generator: python -B Generated/generate.py <bound-0568-programs/10.json> P10.lean; python -B Generated/read_json.py <bound-0568-programs/10.json> > expected.txt. Run Lean --run P10.lean with LEAN_PATH set; remove exactly first8 #print axioms lines (tail -n +9), cmp printed.txt expected.txt; sha256sum both. Source-model controls: python -B graph-controls.py <bound-0568-programs/10.json>, 4GiB/time30s/one lock. No private traces retained. Printed price probe reports only result and total pair; exact price theorems stronger. Logs replace only private scratch prefix with <scratch>.
