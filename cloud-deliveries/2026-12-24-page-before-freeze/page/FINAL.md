# Patch 12, last form: use `12-page-stops.patch`

It goes on after the eleventh, **in place of** `12-page-storage.patch`. Never both. PROPOSED; the owner hasn't seen it.

| | Old | New | For the owner |
|---|---|---|---|
| EDITION.md, E4-e | "and a lack of storage for the line of an event" | "and a lack of storage at an event between its FullHold and its Commit" | If a compiled program has no room left for a result, it may say so in its record, as ours always have. |
| MEMBERS.md, "The lines of a run, in order" | "A call that is interrupted by the schedule has no such line, not even after its Commit." | "A call that is interrupted, by the schedule or by a stop of the build, has no such line, not even after its Commit." | If a program stops itself at a call, it says nothing about rules that it never tried, as ours always have. |

| | SHA-256 |
|---|---|
| `12-page-stops.patch` | `02ff263860f8e242c45dde39cd86f677841d2a7a823f4735ba5cb1470c483b65` |
| `EDITION.md`, for the yes to the freeze | `f7514f6f3b91c88a05c4272e160fa9e4676fe785ad1bd18631bfe9a24766274d` |
| `MEMBERS.md`, named in the page | `2c9dc07434fed3eef837f999719e2cc0a856a87ee6a36f8d074f9cba4a61f41c` |
| `DIVISION-PRICE.md`, `WORDS.md`, descriptor, the test set | as before |

The patch changes the two digests in `pins.json` and MEMBERS' digest in the page itself. Tree of main with patches 1 to 12: `151a67cff6ad1e629ed7282d94cc88e2ac20c296`; `compiler/m2/editions` in it: `50f2bb6`.

**In the install page** (`last-form`, PAGE-FORM.md): one more step after `11-page-words`, twelve commits, the values above, block 10 of DAY.md `[11]`. FREEZE.md's point 6 as PAGE-FORM.md says for eleven.

**To run again**, all done here on Linux and passed: `pins.py`, `quotes.py`, the set's `run.py --check`, `a4_page`, `a4_descriptor`, `broken_off_test`; besides them `a4_ends` and `a4_storage`. No program, record, price or exit changes, so nothing has to be built again, but receipts that bind the page or MEMBERS. NOT RUN: anything on Windows; the build of the Lean text, in which only `pins.json` changes; the large set of images.
