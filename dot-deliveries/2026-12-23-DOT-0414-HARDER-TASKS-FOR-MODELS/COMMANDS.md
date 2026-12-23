From fresh card scratch, verify input and output binding manifest and historical evaluator hash. Use historical reference binary only (source lock19/19 matches at49c; current f2d9 has three mismatches). Native not new installed code.
    (ulimit -v 1048576; timeout 180 python -B delivery/grade.py delivery/full1 notation "$EVAL" "$LOCK")
    (ulimit -v 1048576; timeout 180 python -B delivery/grade.py delivery/full2 notation "$EVAL" "$LOCK")
    (ulimit -v 1048576; timeout 180 python -B delivery/grade.py delivery/full3 notation "$EVAL" "$LOCK")
    (ulimit -v 1048576; timeout 180 python -B delivery/grade.py delivery/short notation "$EVAL" "$LOCK")
    (ulimit -v 1048576; timeout 180 python -B delivery/grade.py delivery/pilot notation "$EVAL" "$LOCK")
    (ulimit -v 1048576; timeout 180 python -B delivery/grade.py delivery/plants notation "$EVAL" "$LOCK")
EVAL exact c2712... historical Linux reference, LOCK shared native slot. Serial one child per slot; per-child 1GiB AS,4.8s,64MiB per stream; whole runner ≤180s. Do not run learner local writer scripts; actual notation files only. 74 hidden tests loaded; exact test/result price/bytes in grade logs. Original pilot prior source and first grade retained pilot-r0; after exact frozen failed BST budget, one three-way compare substituted; no test change. Plants on assigned task numbers only; missing others deliberate and raw generic grader's missing-file diagnostics excluded. For required single-task reader, run grade.py on that folder and filter task1 only if submitted. No evaluator execution for reading three programs. 
Single-task short review source copied verbatim task01.loom to 01.loom for grader:
    (ulimit -v 1048576; timeout 180 python -B delivery/grade.py delivery/short-review notation "$EVAL" "$LOCK")
Filter task1; 11 missing programs deliberately unassigned, not refusals. Readability phase no evaluator, hand only.
