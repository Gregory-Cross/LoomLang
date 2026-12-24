# The series

Seven patches, in two forms. [without-L](without-L) leaves out the member `L` of a division's record, [with-L](with-L) keeps it. SOURCE: cut from one tested tree for each form by `tools/cut.py`; after the seventh patch the tree is that one, byte for byte.

**Base:** main `875e89ad` with the twelve commits of `three-installs`. They also apply, unchanged, to today's main `c6ef29ca` with eleven of them (REPORT.md, "Main has moved").

| Patch | Same as in `edition-four-whole` (`order/1`, `patches/2` to `7`, `last/1` and `3`), and besides |
|---|---|
| `1-evaluator` | nothing |
| `2-edition` | the sentences of [PLACES.md](PLACES.md); document 565; a stricter runner with two tests; one row in its README |
| `3-compiler` | `a4_page.py` reads the column *When*, the count of rows and one price more; two counts in `a4_set.py` |
| `4-judges` | two mends in the comparers, two rows in `broken_off_test.py`; `check_pins.py` pins the evaluator that the Lean text names, not only its form |
| `5-last-place` | the repair of [gate/GATE.md](gate/GATE.md) with its tests; the example has number 15, since 14 is taken now |
| `6-design` | the names of the records; ten rows; a row in DESIGN's table on shifts; the thanks. The same file in both forms |
| `7-lean` | digests, and 565 in place of 564 |

**Where the two forms differ:** six patches of seven, but 15 files in the end:

```text
 compiler/m2/development/a4_compared.json         |  32 +-
 compiler/m2/development/a4_page.py               |   8 +-
 compiler/m2/development/stream_compare_test.json |   8 +-
 compiler/m2/editions/E4/EDITION.md               |   6 +-
 compiler/m2/editions/E4/MEMBERS.md               |   1 -
 compiler/m2/editions/E4/tests/SHA256SUMS         |   4 +-
 compiler/m2/editions/E4/tests/expected.tsv       | 274 ++++-----
 compiler/m2/editions/E4/tests/records.jsonl.xz   | Bin 209244 -> 209044 bytes
 compiler/m2/runtime/a4_event.h                   |   2 +-
 reference/lean/E4/checks/later.py                |   2 +-
 reference/lean/E4/checks/pins.json               |   4 +-
 reference/ocaml/run.py                           |  10 +-
 reference/ocaml/src/guard-sites.json             |  18 +-
 reference/ocaml/src/program-sites.json           | 706 +++++++++++------------
 reference/ocaml/src/program.ml                   |   4 +-
 15 files changed, 538 insertions(+), 541 deletions(-)
```

With `L` 137 of the 1,130 records have `,"L":N` more, and nothing else is different in them. In `program-sites.json`, `guard-sites.json` and `run.py` only places and digests differ.

**How the two were made:** with `L` first, then `tools/noL.sh`. Before my changes the form without `L` was the tree of `edition-four-whole`, byte for byte, but for the sentences, the document and the counts above.
