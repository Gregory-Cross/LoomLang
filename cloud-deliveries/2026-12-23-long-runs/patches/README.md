# Three patches for the reference evaluator

They change `reference/ocaml/src` only and no byte of a record. Made against 4f07c55f, to be applied in this order; 1 and 3 also stand alone, as does 2.

| | What | Effect |
|---|---|---|
| `1-ledger.patch` | `core.ml`: under edition 3 keep the last entry of the ledger, not all. This is the patch of the alive-reader, unchanged | Memory no longer grows with the run: 81 → 14 MB at 297,525 lines |
| `2-text.patch` | `json.ml`, `nat.ml`, `program.ml`: compare names as texts; copy text in runs instead of letter by letter; make the text of `start_context` once for each run; write numbers below 2⁶⁰ directly | With 1 and 3, half the time |
| `3-slots.patch` | `program.ml`: the slots of a value as an array from their first read on | `get` no longer costs more at the end of a long list. At 90,000 entries some 1,500 turns took 1.53 s without and 1.11 s with it |

## Is the ledger patch right, and is it enough?

**Right.** The list is read by `Core.prefix`, `Core.records` and `Core.latest_record`. The first and the third are called in `driver.ml` for the older positional starts, the second in `program.ml:5703` for a form of loop (`For`) that edition 3 doesn't have. The patch acts only on a strict account, which only edition 3 opens.
**Enough.** With it alone the kept test passes, and program 2 needs 8.7 MB at 30,000 lines and 9.0 at 300,000. I found no second leak.

## What was checked

- The test set of edition 3, 434 documents under both observers: PASS plain and `renamed`, on the regular and on the probe image.
- The 13 suites of `linux-quickstart.py`: 13 PASS. Each patch alone: the set PASS, 13 suites PASS.
- `tools/text_test.ml`: the new writer against the old on 141,289 texts, repeated names and numbers: none differs.
- The same record as the image in 28 sizes of the four programs, and in 16 streamed comparisons under both observers, up to 1.16 GB each.

**Planted faults.** A wrong join of two limbs: the set fails on 8 answers. A broken escape: text_test finds 23,476. **A wrong slot in tuples of more than 6 entries passes the whole stored set and all 13 suites.** Only the comparison with the image finds it. The set lacks a `get` far into a long tuple.

## Before they can go in

The sources are pinned in `reference/ocaml/run.py`, and the probe has tables of places in the text. `python3 tools/repin.py OLD NEW` makes both for a patched checkout; the strict staging then accepts all 18 sources of each image. Each of the 1,529 sites covers the same text as before. **Still missing, and only the Windows machine can make them:** the identities of the two images (`REFERENCE_IMAGES`), and after them the digest of `run.py` in `stream_reference.py`. Its `check_pins.py` ends as INCOMPLETE here, with and without the patches: NOT RUN in effect.
