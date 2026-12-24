# Replay instructions (source-bound draft; Linux)

These commands use a scratch folder, not a repository write. Materialize every source in INPUT_BINDINGS before proceeding, and verify each SHA and length. The scripts expect the materialized inputs under q0625/inputs and this packet under q0625/delivery in the scratch folder; adjust paths consistently if relocated. Let D denote that packet, T a new temporary scratch source folder, B a new sibling reference output folder, L the official Lean4.34.0 binary, and LOCK a single shared build/run lock; never run overlapping heavy jobs. No executable downloaded or installed by this card.

1. Run python3 "$D/stage625.py" "$T" from the scratch parent. It applies only Lean sections of the exact ordered named patch sequence, and derives the two E4 shelf value/reading modules. CACHE-MATCH.tsv records all reused exact source/object identities. A clean reproduction should build dependencies in import order, or reuse only objects matching that table and the exact Lean edition. The source match is a necessary condition, not a proof of an arbitrary opaque object.
2. Copy final Lean files SquaresProgram, SquaresProof, SquaresMath, SquaresTheorem, Panel625, GraphRead625 and CertificateHints into T. Set LEAN_PATH="$T:$T/olean" and LEAN_NUM_THREADS=1, then from T, for each final module in the above order (except GraphRead625 uses --run), invoke:

       flock -w 180 "$LOCK" bash -c 'ulimit -v 8388608; exec timeout 150 "$@"' _ "$L" -j1 -s65536 -o Module.olean Module.lean

   All final #print axioms reports are in proof logs. GraphRead625 can be run with --run and its raw constructor frame compared to the result of read-graph.py for starts/yes.json; publish only digest/byte count. The final panel also checks exact model admission.

3. Stage fresh OCaml reference with python3 "$D/stage-reference.py" "$T-ref". Run the named reference/ocaml Linux build script in staged source, with output B outside that source; preserve its 1 GiB internal cap and hold LOCK with a 150s timeout and 4 GiB outer VM cap. Exact version OCaml4.14.1. See REF-BUILD-R0/R1 and REFERENCE-EXE.sha256. A sibling output folder is mandatory.

4. Generate the main ten start documents and the corresponding Lean graph with the supplied generate.py, not a different reader edition. Run forecast.py against starts/ and compare with FORECAST.json. Then invoke:

       python3 "$D/run-observations.py" "$D" "$B/evaluator" "$LOCK"
       python3 "$D/run-observations.py" "$D/grant-panel" "$B/evaluator" "$LOCK"

   Both each read a separate freeze and use a 60s reference timeout, 4 GiB VM, 8MiB stream cap and 180s lock wait. The equivalent direct learner command for the yes document is evaluator BATCH/START ordinary program-stdin BYTE-LENGTH < starts/yes.json (extract BATCH, START and exact byte count from the document; never guess). Observe public result order.1 and paid pair 294,21; using linked-exact as observer also produces the specified meter observations. Compare only the public metadata, not private record payloads.

5. The second generator and graph in second/ are draft program + statement only; the source readback is not evaluator admission. For patches, copy the two original docs and apply each patch in a fresh scratch directory with patch --batch --fuzz=0 -p1. For the helper patch, compile the new module against the checked exact E4 Lean environment. Never apply them to main.
