# Install

PROPOSED. For each patch: `git apply --index PATCH`, then `git commit -F MESSAGE` with the file of the same name ending in `.msg`. Digests: `shelf/SHA256SUMS`, `proofs/SHA256SUMS`.

**The shelf** ([shelf/](shelf/)): on `main` at `8ba9ad83` with the eight patches of `last-lines-four/series`, then `01-program-16`, `02-program-17`. Afterwards `python3 examples/run.py all` prints 34 lines, all `MATCH`.

**The proofs** ([proofs/](proofs/)): on the folder `reference/lean/E4-shelf` of `twelve-and-four-read` (bc2fc009), that is `main`, the eight patches, way A of three-proofs-read (eleven patches) and `b/01` to `b/04`; then `01-proth`, `02-rows`, `03-audit`. Then, in `reference/lean/E4-shelf`:

~~~
python3 -B checks/check.py --fresh
python3 -B checks/check.py --faults
~~~

Order between the two: either, but the pages of 16 and 17 point to the folder's README, so put the proofs in first or together. With both in, `check.py` also demands that the program files of the folder and of the shelf are the same bytes.

**Clashes to know of** (SOURCE, their branches as pushed):
- good-for proposes `16-large-prime` and `17-rows-as-numbers` with the same numbers. Whichever goes in second is renumbered: the folder name, its row in `examples/catalogue.json` (then `CAT_SHA` in `run.py`), the table and counts in `examples/README.md`, and the two names `SAME` in `checks/check.py`. 16-large-prime is program 08 on edition 4 and 16-proth-prime its shorter successor for primes of one form; both can stand.
- proofs-joined replaces `b/` by its `e4/01`–`e4/06`. On that base the three proof patches need fitting in `Shelf4.lean`, `checks/Audit.lean`, `checks/check.py` and the README (the new modules themselves touch nothing of theirs but `Shelf4/Prim.lean`, two added lines). NOT RUN.

SOURCE: the shelf alone, and the proofs followed by the shelf, were applied from these files in a fresh clone of GitHub ([results/rehearsal.txt](results/rehearsal.txt)). NOT RUN: Windows.
