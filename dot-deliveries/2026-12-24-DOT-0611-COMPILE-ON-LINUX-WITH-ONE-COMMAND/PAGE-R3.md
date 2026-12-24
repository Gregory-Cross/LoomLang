# Compile on Linux (development, not installed)

Use Python3.12, GCC8+ (here tested14.2), OCaml4.14+ for
comparison, git for applying the exact public patches to scratch.
Get the bound base and last-lines-four series files as listed in
SOURCE-BINDINGS.json and its shards. Arrange them under INPUTS
with their public relative paths; do not patch your own checkout.
The command verifies exact pre-/post-source and regular reference
profile bytes; creates an empty scratch WORK, never edits them.
 
    python -B compile-linux.py --inputs INPUTS --work /tmp/loom-try --program INPUTS/examples/03-recursive-sum/program.json --kind value --input INPUTS/examples/03-recursive-sum/input-2.json --compare

Default profile is a4-pair. For authoring a tiny unary value
program and data/grant JSON, use the exact bound
examples/01-add-and-budget/program.json and input-1.json
(source grammar, nested primitives documented in PROGRAM-INPUT.md).
For a full resolved E3/E4 start, replace program/kind/input with
--start FILE. For shelf program template use its catalogue kind
and the data/grant input file. Default observer ordinary; use
--observer linked-exact or both. If tools aren't on PATH, give
--gcc PATH and --ocamlopt PATH. Use --lock PATH shared by all
work using the same machine; without it the work folder has
its own lock. Choose a new empty /tmp workspace or the same
unchanged wrapper-created work cache. Smaller --seconds and
--max-bytes are allowed. No network access or installed
compiler is required.
 
One receipt per observer (both prints two): MATCH (whole nonempty complete bytes,
both exits/ending), MATCHED_REFUSAL (both recognized document
refusals, not a program result), RUN (native only), NO_TEXT
(reason), DIFFERENCE, or INCOMPLETE. It prints result and
stream SHA/counts, not private event bodies. Every receipt says
machine-code check/Windows gate NOT RUN — not installed or accepted.
A limit/stop is no agreement. A missing/old GCC is setup
incomplete, not a mathematical or admission ground.
 
Prior bound 0606 measurements: stable 50-digit Proth arithmetic
2.000s evaluator vs0.244s C (same record); tiny Eisenstein
shelf12 0.074 vs0.070s, so build cost isn't worthwhile once.
Native record size remains unchanged; do not extrapolate.
