Recreate in an isolated Linux scratch directory with Python 3.12.16, sqlite3 3.55.0, SymPy 1.14.0 already installed, Lean 4.34.0 core. No added package or external solver used. Copy discover.py and Identity707.lean, create empty first-run and replay output directories. Use one blocking shared slot per process (wait ≤180s), with native system limits, release after each. Python:
    (ulimit -v 4194304; timeout 30s python -B discover.py first-run)
    (ulimit -v 4194304; timeout 30s python -B discover.py replay)
Record shell elapsed time per process. Both independently produce RESULTS.json and scores.sqlite. Compare training, candidate count, evaluations, winners, held_out, scores, CAS factor/zero polynomial/version; do not demand timings match. Canonical score export is JSON compact separators comma/colon plus LF (ordered rows). Reconstruct SQLite using SCORES.sql into an empty local database if desired. First attempted timing wrapper /usr/bin/time absent (exit127); shell time substituted; no file written before corrected run.
Lean under shared exclusive slot:
    (ulimit -v 8388608; timeout 150s lean -j1 -s65536 -o Identity707.olean Identity707.lean)
Actual theorem and standard-axiom audit should appear. No installed Loom run. No proof-producing external solver/Mathlib installation or use. All artifact identities bound by enclosing publication manifest.
