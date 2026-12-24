Run in a fresh scratch directory; no Git index/branch is used.
1. Verify explicit manifest SHA and size; prepare.sh INPUTS TREE.
2. python -B build.py TREE/reference/lean OLEAN /path/to/lean
   from workspace carrying loom-workshop-r5/build.lock. Initial driver
   build-initial.py also inadvertently scheduled checks/Audit.lean as a
   library module, which failed --root before running. The final driver
   excludes checks/; all 77 actual library/Main modules had built already.
3. LEAN_PATH=OLEAN LEAN_NUM_THREADS=1 flock -w 180 LOCK bash -c
   'ulimit -v 8388608; exec timeout 180 "$@"' _ LEAN -j1 -s65536 Names.lean
   > theorem-names.txt
4. python -B select.py TREE/reference/lean theorem-names.txt old-dump.lean
   > ROOTS.txt
5. bash run-main.sh LEAN OLEAN LOCK ROOTS.txt > KEPT.txt
6. bash run-main.sh LEAN OLEAN LOCK ROOTS.txt reverse > REVERSE-IMPORT.txt
7. python -B compare.py KEPT.txt REVERSE-IMPORT.txt
8. Same cap/lock as step3, run Axioms.lean separately. This checks axiom
   audit, not external JSON correspondence.
9. python -B fixtures.py FIXTURES; bash run-fixtures.sh LEAN FIXTURES LOCK.
   python -B fixture-table.py FIXTURES.
10. Copy FIXTURES/base/*.lean into new directory ORDER; bash run-order.sh
    LEAN ORDER LOCK; compare against FIXTURES/base/pins.txt.
11. Copy FIXTURES/base/*.lean into new directory EXTRA; replace exactly five
    Or.inl rfl⟩ with Or.inl (Eq.trans rfl rfl)⟩ in Fixtures.lean; bash
    run-order.sh LEAN EXTRA LOCK; compare baseline versus EXTRA pins; run
    proof-diagnostic.lean with respective LEAN_PATH and same cap/lock.
All comparisons depend on both producer and consumer exit status; never
promote a partly populated pin table. No full native evaluator builds needed.
