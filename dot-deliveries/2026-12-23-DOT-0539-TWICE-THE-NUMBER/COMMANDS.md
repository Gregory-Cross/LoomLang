# Reproducibility / budgets

Inputs: exact staged 275 public manifest files from base and 0531 output bindings; verified SHA-256 before use. Commands shown relative to the card scratch; actual toolchain authorized on Dot cloud only. Python/C++ standard library, Lean 4.34 core. No repo or owner PC writes, no evaluator binaries built/runs.

Heavy commands run independently under shared flock, ulimit -v 4194304 (4GiB address cap), and timeout with each lead batch ≤55 seconds, releasing after each invocation. E10 blind reader used a 180s cap for its final complete independent enumeration (actual 115.283334s algorithm). It is retained separately, not a lead batch counted twice. Primary exact search internal deadlines 35s per variant; targeted 5s per number (external 8s); retry two hard Thurber targets 20s each. Exact set-search compile g++ -O3 -std=c++17 search.cpp -o search. Dijkstra controls six ≤45s (one variant each). low_defect.cpp independent DFS compiled similarly, three ≤45s searches D4/H21, D5/H25, D6/H29. offset.cpp direct increasing branch-and-bound compiled similarly, K=128,0,1,2,4,8,16,32,64 with each ≤35s. Endpoint cross-checks no-sub search 4 191 191 20 and search 4 382 382 20. No cap reached for complete prefix or low-defect searches. All explicit UNKNOWN statuses are capped/incomplete.

Lean: lean -j1 -s8192 ARITHMETIC.lean, Lean 4.34.0, 4 GiB/40s, core Init. First failed import missing stripped IR, second failed rewrite, final succeeds; prior code/logs retained. Independent reader commands its own report. See FIRST-FREEZE, LOW-DEFECT-FREEZE, OFFSET-FREEZE and target-plan (all frozen before corresponding experiment).

Examples:
    ./search 0 2047 2047 5
    ./search 4 382 382 20
    ./low_defect 6 29 45
    ./offset 0 382 35
    python -B check.py variant-0.log
    python -B reader_fullclass.py 10 24
    python -B verify_search.py . PRIOR_0531_DELIVERY

Execute each under actual shared slot and resource bounds. Wall UTC start/end in files; machine CPU summed not measured, conservative configured lead search/runtime caps sum below 30 minutes even if all reached, reader additional cap(s) far below 2h total. Stop rather than spend 2h solely to exhaust budget; hard undecided targets preserved as intervals.
