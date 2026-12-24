# Places in the compiler, and how to install

PROPOSED. Line numbers are those of main `4f07c55f` with the fourteen patches of edition 4. All line counts are estimates (INFERENCE); none of this is written. Main has since moved to `fb5279fe`, where `stream_compare.py` and `a1_emit.py` have more lines.

## For the choice: the run sheet of a compiled program

**Nothing has to change before the freeze.** The launcher's receipt already binds the digests of the start, the offer, the image and the build. What is missing is the same small file that the evaluator's runs get.

| File | Place | Lines, code / test | What |
|---|---|---|---|
| `compiler/m2/machine/launcher.py` | 203, `run`, before the return in line 247 | 20 / 25 | write `start.json`, `record.jsonl` and `run.json` into the run's folder. `original` has the start's bytes, `plan["image"]` the image, `result["stdout"]` the record, `result["exit"]` the exit. Only if the capture is final. Use `sheet` of `docs/start/run_sheet.py` |
| `compiler/m2/development/stream_compare.py` | 852, after `execute` | 10 / 10 | the same for long runs. They keep no whole record unless asked, so the sheet needs the digest that the reader already works out, and there may be no `record.jsonl` beside it |
| `docs/start/RUN-SHEET.md` | "A compiled program" | 3 / – | a sheet whose record wasn't kept, if that is wanted. It needs a decision, since `check` then has only a new run to go by |

## Worth having whatever is decided: an image checks its own literals

Today an offer with another value under a literal's label runs under the old program digest (ANSWERS.md, part 4).

| File | Place | Lines, code / test | What |
|---|---|---|---|
| `compiler/m2/machine/calls.py` | 1401, beside `subject` | 10 / 5 | print the literals' closure as constants |
| `compiler/m2/runtime/a1.h` | the struct of an image | 3 / – | the table |
| `compiler/m2/runtime/a1_runtime.c` | 599, `check_catalogue`, after a literal's label is found | 25 / 20 | compare the entry with the constant, all that it holds included. If they differ: "image or offer", exit 2 |

## If the owner wants two digests inside the lines (answer 2)

| File | Place | Lines, code / test | What |
|---|---|---|---|
| E4's `EDITION.md`, `MEMBERS.md` | E4-a, E4-e, `start_context` | 25 / – | the canonical form, the hash, the member |
| `reference/ocaml/src/program.ml` | 4882, `start_context`, and a new module | 100 / 30 | canonical writer, and SHA3-256: OCaml 4.14 has only MD5 |
| `compiler/m2/machine/a2_subject.py` | a second form beside `record` | 40 / 20 | the program's canonical text |
| `compiler/m2/machine/calls.py`, `runtime/a1.h` | 1402, the image's columns | 5 / 5 | the program's digest as a constant |
| `compiler/m2/runtime`, a new file | – | 120 / 40 | SHA3-256 and a canonical writer for the input, **trusted code** |
| `compiler/m2/runtime/a1_records.c` | 602, `context` | 5 / – | the member |
| the check of literals above | | 38 / 25 | else the program's digest is a claim |
| comparers and runner | `a1_compare.py`, `stream_compare.py`, `tests/run.py` | 15 / 20 | the member is expected and checked |
| the test set | `records.jsonl.xz`, `expected.tsv`, `SHA256SUMS` | – | 978 records made anew, not by our evaluator |

Together about 350 lines of code and 140 of tests, beside the set.

## Installing patches 15 and 16

- **15** goes in after patch 14 and before the images are built (between INSTALL 14 and 15): `step 15-lines-not-start "Say on the page of edition 4 what the lines of a run don't hold" '$PY -B $E4/tests/run.py --check'`. Then the name of `compiler` is `d30bca6`, and there are sixteen commits to push instead of fifteen. That name holds for `4f07c55f`; on today's main the series has to be fitted first (INSTALL 0).
- **Row 2 of DAY.md** names the page's digest `46f376bb...`. With patch 15 it is `ed2fc77b9c1a0d1d02bd010e66ff8ab3639375d80850ff6d903eecb9126b985e`.
- **16** doesn't belong to the edition and can go in on any day, before or after the freeze. It applies alone to `4f07c55f` and to today's main `fb5279fe`. It changes `docs/start` and `reference/ocaml/linux-quickstart.py`, which no freeze names. If it goes in together with the series, the name of `reference/ocaml` is `6a12e30` and no longer the one in INSTALL's table.
- `step` looks for patches in one folder: copy 15 there.
