# Replay
Work in fresh scratch with a copy of the public bound input tree and these files. Regenerate the 210 starts using make-starts.py (writes delivery/starts/); or unpack exact text from STARTS-00..09.jsonl, verifying each SHA first. The scripts take the parent card directory and the verified evaluator and lock paths.

    python -B make-starts.py CARD_DIR
    python -B run.py CARD_DIR EVALUATOR LOCK
    python -B run-linked.py CARD_DIR EVALUATOR LOCK
    python -B parser-cases.py CARD_DIR EVALUATOR LOCK

Execute serially with ulimit -v 1048576. Per-child subprocess cap: 1GiB address space, 8MB output and 5s. The first preliminary caller used a fixed erroneous key instead of batch/start (source correction logged in FREEZE.md); preliminary results are preserved but do not establish intended outcomes. The live launch uses program-stdin with exact byte count and EOF. Results include exact stderr and last stdout JSON, output byte count/digest/lines; full private stdout is not stored. Inventory.py expects card root RESULTS input files and generated starts; output is split into 4 files to preserve manageable chunks. It is a lexical inventory, not an OCaml parser. No code changes to evaluator.
