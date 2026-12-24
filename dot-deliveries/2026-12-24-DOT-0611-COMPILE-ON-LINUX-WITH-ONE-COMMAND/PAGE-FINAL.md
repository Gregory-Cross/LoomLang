# Compile on Linux (development only)

Use Python3.12, GCC (wrapper minimum8, tested14.2), git and
OCaml (tested4.14.1 for comparison). Verify this sealed package
and place exact base/patch files from SOURCE-BINDINGS under INPUTS
with their public relative paths. Use your own fresh empty WORK
or unchanged private wrapper cache. No checkout is modified.

    python -B compile-linux-r4.py --inputs INPUTS --work /tmp/loom-try --program INPUTS/examples/03-recursive-sum/program.json --kind value --input INPUTS/examples/03-recursive-sum/input-2.json --compare

This raw package uses R4; the proposed repository patch names it
compile-linux.py. Default profile a4-pair. For writing a unary
program and data/grant input, see bound examples/01-add-and-budget/
program.json, input-1.json and reference/ocaml/PROGRAM-INPUT.md.
For a full resolved start, replace program/kind/input by --start FILE.
--observer both prints two receipts. If tools aren't on PATH, give
--gcc PATH and --ocamlopt PATH; --lock PATH shares one machine slot.
You may lower --seconds and --max-bytes.

MATCH = whole nonempty complete equal record; MATCHED_REFUSAL =
both recognized document refusals, not a normal result. RUN =
native-only; NO_TEXT = explanation; DIFFERENCE/INCOMPLETE =
no claimed agreement. Every receipt says machine-code check and
Windows gate NOT RUN, not installed/accepted. No raw record retained.
Run only your trusted benign Loom programs; this is not a sandbox.

Prior source-bound 0606 count-only: Proth50 2.000s→0.244s, tiny
Eisenstein shelf12 0.074s→0.070s (same records). Compiling pays
more for repeated arithmetic, not one tiny run. Record size unchanged.
