Reproduction profile: official Lean 4.34.0 (core and bundled Std); 8 GiB virtual memory limit; one Lean thread, -j1 -s131072; all heavy operations held one shared lock. Per Lean run up to 120 seconds, official check script entries 180 seconds, direct whole-library check 180 seconds, composite 480-second envelope; targeted mutations 300 seconds. Disk check: at least 35 MiB remaining before each direct module compilation. No checkout or repository was written. Logs preserve individual process exit codes; SUITE_EXIT=0 means the shell reached its end, not all child checks passed.

Use bound input tree as immutable source, copy reference/lean/E3 and compiler/m2/editions/E3/EDITION.md into new scratch with the same relative paths. The 187 input bindings do not include required shelf09, descriptor or quoted pages. From scratch/reference/lean/E3 run the exact official commands with PATH containing the toolchain and LEAN_NUM_THREADS=1:
    python -B checks/quotes.py
    python -B checks/pins.py
    python -B checks/build.py
    python -B checks/compare.py
    python -B checks/faults.py 'a proof is missing' 'an axiom is added' 'the audit counts no theorem'
The faults selection is the three requested kinds rather than the entire 15-minute suite. The stock copy step fails before mutation for missing pages. Before and after, this is reported as blocked, never a noticed fault.

The direct.py supplementary build follows the bound import dependency graph, produces Lean .oleans with explicit -j1, runs the exact Audit.lean, and attempts leanchecker on all library modules. Its path conventions are q0504/scratch/reference/lean/E3 relative to the temporary work root, with toolchain path q0327/toolchain/lean-4.34.0-linux/bin. Adjust these paths to the equivalent local directories. The first direct baseline and after-direct run use the same source modules (plus the new Pell module/import after the patch). The executable model comparison uses the exact Main.lean via a shim:
    export LEAN_PATH=<direct .olean directory>
    lean -j1 -s131072 --run <scratch E3>/Main.lean "$@"
Save that two-line command as an executable script and run:
    python -B checks/compare.py --lean <script>
This does not build a linked native e3run; it runs the same Lean reference program through its interpreter. Its observed compare results are specifically labelled model comparison.

Use patch --dry-run -p1 -d <pristine bound input tree> < PELL.patch, then apply in disposable scratch. Verify PATCH-FILES.json before and after. The patch contains only the five intended source/doc/audit files. The standalone Pell.lean in this delivery is its exact new file. statement_check.py <bound0495/Pell.lean> <postimage Pell.lean> checks the unchanged definitions and signatures. axioms.lean is a separate check, not installed in the module.

mutate.py carries three targeted faults patterned on the stock script; it uses the same scratch/project path conventions as direct.py. It runs the stock build lexical checks for the first two, and for the third explicitly builds the renamed theorem and root import then runs the real Audit.lean. On completion it restores exact old bytes and rechecks the source. Initial mutation run was interrupted by missing artifacts after failed lake build; direct restoration retries the third rather than counting that blocker as detection.
