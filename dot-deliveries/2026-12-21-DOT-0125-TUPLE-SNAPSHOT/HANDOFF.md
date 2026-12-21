# DOT-0125 handoff

PASS, bounded author model and source reading only. Compiler/OCaml execution
and independent review are NOT RUN. The packet adds evidence files, not a
compiler source or fixture change.

- `REPORT.md`: source locations, both matrices, snapshot tables and standing.
- `PREDICTIONS.md`, `FIXTURE.json`, `checker.py`: pre-run expectations and
  replayable finite experiment. From this folder: `ulimit -v 1048576` then
  `python3 -B checker.py run FIXTURE.json .`.
- `SNAPSHOTS.json`, `MUTANTS.json`: complete observations and first
  counterexamples. `check_artifacts.py` is a second author check of recorded
  values, not independent review.
- `SOURCE_FIXTURE_IDS.json` and `RUN.log`: static 112-ID join, versions,
  commands, actual counts and times. No original fixture row was executed.

For independent review, derive counts from distinct immutable content before
looking at the author predictions. Check both matrices, inspect the first
field of the original immediately after each mutation, and compare the two
different mates of the shared left child at the split control. Do not infer
implementation execution from model agreement.

Lessons: Width and the stored-none result are separate observations; a local number is meaningful only inside its inventory or as one side of a traversal key.
New ideas: Keep a two-store crossed-number fixture with explicit insertion histories and a mutation-before-reconstruction probe; add the split-child control if the visited key changes.
