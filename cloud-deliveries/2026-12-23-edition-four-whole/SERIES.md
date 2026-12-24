# Where each old patch went

SOURCE: made by `tools/cut.sh` from two trees, one without and one with the calls in last place. The end of the seven is the tested tree, byte for byte.

| New patch | Purpose | Made of |
|---|---|---|
| `1-evaluator` | the reference evaluator knows the seven operations, at the final prices | the parts under `reference/ocaml` of 1, 7, 9 of the seventeen, of `1-division` and of `2-after-1`; the digest of `run.py` in `stream_reference.py`; `.gitattributes` |
| `2-edition` | the page, its files and the test set | everything under `editions/E4` of 3, 7 to 14 and 17, of both prices, and the sentences |
| `3-compiler` | compiled programs do the seven | 2, 3, 5, 6, 9, 11 and both prices, where they touch the machine, the runtime and the tests of images; the new `a4_page.py` |
| `4-judges` | comparers, long rows and gate judge as the page does | 4, 15, 16, the comparers' tests of 5, 6, 9, 14, 17 and of both prices |
| `5-last-place` | a call in last place may be handed over | `1-last-place` to `6-shelf`, all six: the page's row goes in with the code that it allows |
| `6-design` | the decisions | `design-1`, `design-2-after-1`, their words mended since the owner has said yes; the rows for DECISIONS.md |
| `7-lean` | the Lean text | `E4.patch` with its nits, `lean-1`, `lean-2-after-1`, new pins |

| Old patch | Now in |
|---|---|
| 1-evaluator | 1 |
| 2-compiler | 3 |
| 3-tests | 3 and, for the first form of the set, 2 |
| 4-gate | 4 |
| 5-depth | 3, and 4 for the comparer |
| 6-one-exit | 3, and 4 for the comparer |
| 7-set-and-words | 1 and 2 |
| 8-page | 2 |
| 9-decisions-and-set | 1, 2, 3, 4 |
| 10-broken-off | 2 |
| 11-limit-test | 3 |
| 12-words, 13-mays | 2 |
| 14-one-answer | 2 and 4. Its words for the four points: `last/1-points` |
| 15-long-rows | 4 |
| 16-comparers | 4 |
| 17-own-stop | 2 and 4 |
| 1-division, 2-after-1 | 1, 2, 3, 4 |
| design-1, design-2-after-1 | 6 |
| lean-1, lean-2-after-1 | 7 |
| last place 1 to 6 (`5-page-on-fourteen`) | 5 |
| Lean text a/E4 | 7 |

**Why the page comes before the compiler:** the descriptor stands with the page, and the compiler's tests read it. **Two things moved for a test:** `a4_ends.py` asks the comparer, so it comes with patch 4; and the table's name for long rows of edition 4 in `a1_emit.py` goes with patch 4, else `long_rows_test.py` fails after patch 3.

## What was settled by hand where parts met

| Place | What met | Taken |
|---|---|---|
| E4, Words, *pass* | the seventeen say what an *action* is, the price patch that the size pass keeps digits | both sentences |
| the same | "the four parts of a round": after the prices a round has two | "the two parts" |
| E4-e, no room for the workspace | "asks" in the price patch, "may ask" in patch 13 | "may ask" |
| WORDS.md | 6·7 costs [82,6]: the old price, left over by the price patches | [79,6] |
| the set's list of digests, the digests on the page, `checks.json`, the pins of the Lean text | all | made anew by `tools/seal.py` |
| the Lean README, room for the result | the mended nit and the words of the new prices | the nit's sentence on R, the new one on T |
| DESIGN 15.12 | "would replace the owner's decision and needs a record of its own" | decided on 2026-12-23, `RECORD NAME` |
