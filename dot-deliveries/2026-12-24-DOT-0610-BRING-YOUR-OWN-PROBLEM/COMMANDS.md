Run on Linux by Dot: regular OCaml4.14.1+Zarith evaluator from earlier source-matched build; exact executable SHA256 72af4fbb6f2ed4f521e5a60a287808e2afaed76c025f78dae0e595f4613c1bd8. Copy bound base reference/ocaml/src; apply exact final last-lines-four series patch1 restricted to reference/ocaml/src/**. Byte compare all22 final source files to previous bound 0605 build; SOURCE-MATCH.log. No fresh evaluator build. In this folder with named evaluator and shared lock:
python -B cases.py
python -B test_panel.py EVALUATOR SHARED_LOCK
python -B faults.py
python -B transport.py
python -B matrix.py
Runs own memory cap4GiB, 180s shared lock wait, 60s wall+2s kill, 2GiB output and 8MiB line. Hash stream, no raw retained. Compare public projection only, not semantic whole-record checking. Independent reader used the initial frozen page/converter, not matrix supplement. Patch check applies only nine new files in empty scratch, no Git writes, no integration.
