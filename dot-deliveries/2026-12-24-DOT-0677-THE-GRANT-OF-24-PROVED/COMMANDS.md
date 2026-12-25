# Reproduction commands (Linux, author-only)
Use the SHA-verified public inputs of card 0677 in a fresh input directory,
called `INPUT`, and this packet in `DELIVERY`. Use the exact public
Lean 4.34.0 and Python 3.12.16, OCaml 4.14.1 / GCC 14.2.0 with Zarith.
Do not use any installed owner evaluator or run the other author's scripts.
The shared build/run lock is represented by LOCK; obtain it anew. All
paths below are abstract placeholders for the reader's own scratch.

1. Check INPUT_BINDINGS and the output manifest. The y-1/y-2 patches add
   the program, not a new edition; extract the added source by taking
   the plus lines of the named new-file diff. The packet contains the
   exact 183-line y-2 graph and three example offers for convenience.
   Check the identical y-1 data graph; hash the new-file bytes. Program24
   is y-1's Program.lean with only its opening import changed to
   `LoomE4.Rules`. Compare that source, not a regenerated graph.
2. From a fresh writable working copy of DELIVERY, use the build helper
   with the root containing the card's reference/lean/E3 and E4 inputs:
   `python -B build.py INPUT LEAN LOCK WholeSolution24 FinalNone24 CapChecks24 GraphBinding24`
   (use FinalBest24 as an additional target if the report marks it checked).
   The helper resolves imports only in delivered Lean modules and named
   public inputs, uses one worker and serialized limit. Each core module
   is limited to 8 GiB virtual address space, 180 CPU seconds and 240
   wall seconds; the small follow-up modules used 120 CPU/150 wall.
   A higher virtual address cap than the native sample's 1 GiB is
   required for this Lean runtime. Actual checked kernel modules and
   object/source hashes are listed separately.
3. Recalculate the local maxima with python -B measure24.py examples/program.json --vectors.
   The unchanged mathematical formula is sized from
   the actual adapted input; all 40 offers have frozen predicted grants
   and endings in PANEL-FREEZE.json. Check each offer byte hash.
4. Native build: under LOCK, execute the card-bound
   `python -B INPUT/reference/ocaml/linux-quickstart.py SCRATCH_NATIVE build`.
   This Linux builder itself rechecks the 18 regular source hashes,
   limits virtual memory to 1 GiB and output file size to 64,000,000
   bytes. No source code edits in the evaluator. Build output image
   SHA-256 is in panel-linux.log (not a portability promise).
5. Under the same lock, run the author replay driver in fresh scratch:
   `python -B native_replay24.py INPUT examples/program.json SCRATCH_NATIVE/evaluator panel/*.json`.
   The driver extracts only the inequality adapter hunk from the bound
   y-2 patch into a fresh copy of examples/run.py (with Fraction/lcm
   imports), uses its ordinary program-stdin path and records only
   summary/hash fields. The public launcher enforces each child cap:
   1 GiB address space, 30 seconds, 64 MiB stdout, 1 MiB stderr, max
   8,000,000 input bytes and maximum grant 10,000,000.
   All 40 completed; no cap reached. Raw event captures are not delivered.

The logs record source-kernel commands and actual healthy author runs.
GraphBinding24 is a Lean runtime decoding/repr equality check, not a
kernel proof of JSON decoding equality. An initial definitional equality
attempt in graph-binding.log failed; it is evidence of that failed
attempt, not part of the proved module closure. The first composite
MainMore24 compilation reached 150 seconds (exit 124) and was split;
only separately passed modules are counted. No arbitrary malformed raw
evidence/start/limit/fault probes, no independent native execution,
no Windows build, no installation and no acceptance claim.
