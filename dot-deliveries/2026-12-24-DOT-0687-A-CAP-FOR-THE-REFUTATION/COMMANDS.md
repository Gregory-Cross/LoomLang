# Commands
Use the exact card-bound public inputs (972 rehashed), Lean 4.34.0
core, Python 3.12.16, OCaml 4.14.1 with Zarith, GCC 14.2.0 on Linux.
No installed owner machine, no repository writes. The paths WORK,
INPUT, LEAN, LOCK, NATIVE are the reader's own scratch, bound
inputs, Lean executable, shared slot and scratch executable directory.

The program is the added examples/23-refutation/program.json from
series/2-program-23.patch of the two-certificates draft. Its bytes
are identical to the added reference/lean/E4-shelf/data/23-refutation.json
from series/1-proofs-23-24.patch. Extract only the added plus-lines of
those new-file diff hunks. Program23Original.lean is the corresponding
exact added Refute/Program.lean; Program23.lean retains every graph
definition, removes value-level theorems, and replaces the import
of Shelf4.Meaning with the E4 operational Rules. No body changes.
ExactBody23 adapts the bound prior ExactBody20 proof to cover both
plain and ruled calls. The bound Graph20 source is copied verbatim as
GraphReader23.lean. The graph-runtime check compares the entire decoded
representation, not a kernel loader theorem.

Fresh rebuild: copy checked Lean source into WORK/lean then
    python -B build.py WORK INPUT LEAN LOCK Program23 ExactBody23 Tariff23 Rows23 Consequence23 CapChecks23
Build the remaining checked source calls and whole theorem:
    python -B build.py WORK INPUT LEAN LOCK Clauses23 FollowsBudget23 Outer23 Steps23 Whole23
The currently bound 0676 CACHE-CORE.json recorded 13 exact source
and object hashes, including Borrow's E3 source closure. Each
current source, each borrowed source and each cache object was
rehash-compared before reuse. CACHE-CORE-VERIFIED.json records the
same entries. The cache is not a different source input. The build
uses one shared lock, flock -w 600, 8 GiB virtual memory, Lean one
thread -j1 with -s65536, base CPU180 sec/wall240 sec. Subsequent
author modules CPU120 sec/wall150 sec. A reached limit or source
error is NOT RUN/PARTIAL, never a proof.

Graph:
    python -B build.py WORK INPUT LEAN LOCK GraphReader23
    LEAN_PATH=WORK/olean LEAN -j1 -s65536 WORK/lean/Bind23.lean
under the same shared lock. The complete representation comparison
is the output GRAPH-CHECK.log.

Body counts:
    python -B graph_vectors.py examples/program.json
matches BODY-VECTORS.json from the exact body expression graph.

Replay:
    python -B INPUT/reference/ocaml/linux-quickstart.py NATIVE build
under LOCK, with the exact regular evaluator source hashes and
default Linux quickstart source build (1 GiB address cap, 64,000,000
file-size bound). Run the author replay in a fresh working directory:
    python -B replay.py INPUT examples/program.json NATIVE/evaluator panel/*.json
under LOCK, 1 GiB VAS, 120 CPU and 150 wall seconds for panel;
the bound launcher's child limits 1 GiB, 30s, 64MiB stdout and
1MiB stderr also apply. The driver extracts only the exact public
mathematical refutation adapter hunk into a fresh copy of the
bound example launcher and observes ordinary reference runs.
Check every frozen offer hash and predicted answer against
NATIVE-PANEL.log. USER-TABLE.csv contains measured price and
record size for all 30. No raw private records kept. All 30
completed with no cap, no stderr, correct answer and price ≤grant.
