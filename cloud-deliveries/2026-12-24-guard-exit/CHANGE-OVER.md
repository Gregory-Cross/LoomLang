# 6 · From the first form to the second

SOURCE, made with the tools of `last-lines-four` ([tools](tools), unchanged; [fold.py](checks/fold.py) with other places). First form: `last-lines-four` at 86e5a53b. Second: [series](series), eight patches, on the same main.

**Not begun yet:** take [INSTALL.md](INSTALL.md) and [DAY.md](DAY.md) of this folder; nothing else.
**The first form is committed and not pushed:** `git apply --index change-over.patch` puts the difference on top; the tree is then that of the second form, `203de4c9601df40cf46c3a1c67fa2edf42d16d7d` (tried). It is a ninth commit, so block 10 of DAY.md must take the ninth commit for `$SEEN` (`[8]`), and INSTALL's count of 8 becomes 9. If section 2 is done already, the tree has other pins too and the name above doesn't hold.

## Patches

| Patch | First form, SHA-256 | Second form | |
|---|---|---|---|
| 1, 6, 8 | `1a6983dd2f0f…`, `ca507ca756b6…`, `1b0b37ac5cb8…` | the same files | |
| 2-edition | `a948c6acb76e…` | `1cfc6094cc69…` | EDITION.md, WORDS.md |
| 3-compiler | `3350e30e449e…` | `7c01152f49b5…` | `a1.h`, `a1_runtime.c` |
| 4-judges | `fc9e7920ed6f…` | `16f831d71864…` | `a1_compare.py`, `broken_off_test.py`, `a4_ends.py`, `a4_ends.json` |
| 5-last-place | `c01b9a39f5b9…` | `4f9179fbe5d6…` | `a1_hand.py` |
| 7-lean | `5b86aa1f039d…` | `1b881d3a1691…` | `pins.json` |
| 3-after-e3-words | `6d7f63c673b6…` | `fd2c14e6e9ac…` | as 3 |

## Names that Git gives (table of INSTALL 1)

| Folder | From patch | First | Second |
|---|---|---|---|
| `editions` | 2, 3, 4 | `b0f96aa` | `3dfd8ef` |
| `editions` | 5 to 8 | `07edb0d` | `7953676` |
| `runtime` | 3, 4 | `f44a889` | `1558e94` |
| `runtime` | 5 to 8 | `a4531a7` | `e91b943` |
| `machine`, `integration`, `src` | all | | the same |

## Digests

| What | First | Second |
|---|---|---|
| `E4/EDITION.md` (also in DAY.md row 2, in `pins.json`, and in the owner's yes) | `a34917ad720f6a7dc2c28fc35ec180ebc576fbc53275b8f19bf990c962f4e02d` | `c6b1611782c09210b44e793c97356f28dcd78823c37bbdcffb5d05c7a8f4f50a` |
| `E4/WORDS.md` | `23a7c28a3b6b97fcb685f1b6625559b1d08e1c0a61df063894ec5f4710e0145a` | `f474b4aed9768679daa1783135d6d32668abd4553114c693bd4c4d7a6d25b7a3` |

**The same in both:** MEMBERS, DIVISION-PRICE, descriptor, `checks.json`, the whole test set, the evaluator's sources, `run.py`. So the two images of the evaluator, their digests, the number of the source gate and the two long rows, if made for the first form, stay good.

**To make anew if made for the first form:** every compiled image of a4-pair with its receipt, and every receipt that binds a runtime source, `a1_compare.py` or the page.

## Numbers and pages

| Where | First | Second |
|---|---|---|
| `a4_ends` | 14 starts, 64 runs, 5 twins | 17, 80, 9 |
| `broken_off_test` | 7 tests | 8 |
| INSTALL 4, runs above `D` | exit 0 | exit 0 for edition 3, 3 for an a4-pair image |
| FREEZE.md, point 6 | | the exit at this limit, accepted by name |
| DAY.md | the row on `L` | also a row on the exit for DECISIONS.md, whose record only the owner's answer can give |

## Checks that INSTALL.md names

RUN on the second form: **section 0 and 1 from the page**, in PowerShell 7.4 with the arguments of 5.1 and `core.autocrlf=true`: `8 OK`, eight times `committed`, each name as in the table, 341 s with other work beside ([rehearsal](results/rehearsal.txt)). From sections 3 and 4 on Linux, not from the page and with GCC 13 in place of the pinned compiler: the large set plain and renamed (1,686 of 1,686 each), `a4_ends`, `a4_storage`, `e3_gaps`, `a4_texts` against the evaluator; the first five but `test_a1_import`; the nineteen; `older.py`. From 5: `quotes` and `pins`.

NOT RUN: Windows, PowerShell 5.1, section 2, the evaluator's 26 suite runs (its sources are unchanged), edition 3's set against a new evaluator image, `a4_limit`, the source gate, `test_a1_import`, `gate_trial` (needs Windows), the long rows, the rows with a plan, the Lean builds and the other five Lean checks. `check_pins.py` stops on Linux at "unexpected scanner tool entry", before it says anything.
