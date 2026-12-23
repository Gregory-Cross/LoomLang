# Reproduce
Use fresh Linux scratch with exact named public pinned inputs in INPUT_BINDINGS. Reuse exact 0439 binary from 0426 (SHA-256 d5311621ce357ab00906952e09e0c74a45af2f622b37c701302774ba687881f9) and compare 18 regular-stage preimages with bound STAGED.json. OCaml4.14.1, GCC14.2; no rebuild/change. Prior build described in bound 0439 COMMANDS. Binary bytes checked before launch.
    python -B q0445/delivery/prepare.py
    sha256sum -c q0445/delivery/FREEZE.sha256
    (ulimit -v 4194304; timeout 630 python -B q0445/delivery/measure.py q0426/build/evaluator loom-workshop-r5/build.lock q0445/starts q0445/delivery/RUNS.jsonl)
    python -B q0445/delivery/summarize.py
Empty RUNS.jsonl needed for new trial; otherwise harness skips captured (name,rep). prepare unpacks verified original starts from prior sealed archive and never edits them. Measure derived from bound 0439 measure.py, read before running. Original labels preserved, 3 repeats, shared lock whole panel, frozen 88 entries. Child RLIMIT_AS4GiB, stream cap32MiB,8s deadline;600s panel includes lock wait. Nonzero/capped child not success. Consumer CPU separate from child; scheduling/pipe backpressure influence wall.
