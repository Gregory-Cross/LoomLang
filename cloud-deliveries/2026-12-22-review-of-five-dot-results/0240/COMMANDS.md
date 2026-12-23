# Commands (R = delivery folder, D = this folder, S = scratch; run in S)
- python3 D/check_start.py R/starts/H4-fold.json --out 4-fold.txt (six starts; H8 with --t 10 for the next size, which adds v10 to the pool); planted: --fault scope, cover, b14, member
- g++ -O2 -w -o meter D/meter.cpp; ulimit -s unlimited; ./meter 4-fold.txt 1 > 4-fold.out (t=10: third argument 0); planted: fourth argument get, case, tail, add, order, hold
- python3 D/compare.py R S > compare.out (272 comparisons)
- python3 D/t10_matrix_paid.py (reads 10-fold.out)
- Reference: stage the regular sources with stage_sources of reference/ocaml/run.py, compile by hand with OCaml 4.14.1 and zarith 1.13, `-open Compat` (reference-compat.ml), link order as MODULES in run.py; reference-a3b.diff is a scratch patch that adds a3b-pair. Then: evaluator DOT0178/matchings-rank-clock ordinary program-stdin BYTES < START | python3 D/refrows.py
