# The order of building

**PROPOSED.** Each step can be tested alone. Every step leaves the records of E1 to E3 as they are, byte for byte; that is a test of each step. Paths are under `compiler/m2/` unless they begin otherwise. SOURCE · The files were found by searching at commit 9485e685; confirm each before the edit. "Starts" are those of `cases/checks.json`, for both observers. `cases/records/` has 112 whole records of 56 starts, and `checks.json` has the digest of every record, so a comparison can be byte for byte for all starts.

DECIDED · The bitwise operations are built first.

| Step | What | Where | Tested against |
|---|---|---|---|
| 0 | Last review of this text. Then the descriptor with its digest. Text, descriptor and starts are bound by their digests, but not frozen: E4-g asks for the records of the reference first, so the freeze is a step after 11. | new `editions/E4/` | `cases/make_cases.py --check`, `members/render.py --check`, `pages/changes.py --check` |
| 1 | The number functions, not yet called. | new `runtime/a4_nat.c`, `runtime/a4_nat.h` | `check-c/compare.py`, `check-c/plants.py`, on the pinned Windows compiler |
| 2 | The reference learns the profile a4-pair with the old operations only: names by number, no look-up of contents, the zero mark, ranges in place of single digits, no `interned`. | `reference/ocaml/src/program.ml`, `reference/ocaml/run.py` (its pins), `reference/ocaml/PROGRAM-INPUT.md` | E3's own starts with the profile changed: `cases/evaluate.py` gives the expected bytes. The earlier suites byte for byte |
| 3 | The reference learns `and`, `or`, `xor`. | as step 2 | 85 starts (`and-`, `or-`, `xor-`) and `member-…` as far as `shl` is not used; `drop-least`, `without-constants`, and `ruled-call-refused` for the reference only |
| 4 | The image learns a4-pair with the old operations only. | `machine/a2_subject.py` (EDITIONS), `machine/a1_emit.py`, `machine/calls.py` (REFERENCE_ROWS, A1_ROWS), `machine/a2_export.py` (VERSIONS), `runtime/a1_runtime.c`, `runtime/a1_records.c` | the records of step 2; `equal-values` cut down to its sums |
| 5 | `and`, `or`, `xor` in the image. | `runtime/a1.h`, `runtime/a1_runtime.c` (a new function beside `arith`), `runtime/a1_records.c` (labels, price, evidence), `machine/a1_bundle.py`, `machine/a2_subject.py` (PRIMS), `machine/arms.py` (PRIMITIVES), `machine/calls.py`, `machine/choices.py` | the starts of step 3; the 9 interruptions `and-stop-`, `or-stop-`, `xor-stop-` |
| 6 | `shr`, then `shl`, in the reference and in the image. `shr` brings `header_size`. `shl` brings the certificate. | as steps 3 and 5 | the starts `shr-`, `shl-`, `certified-small-`; `member-`, `inner-paid-outer-refused` |
| 7 | A faster text of long numbers, `m1_nat_decimal`. It can come at any time and should be there before `shl` is used for real work, because its time grows with the square of the length. | `runtime/m1_nat.c` | the old and the new text on many numbers; all records byte for byte |
| 8 | `mul`, in the reference and in the image. | as steps 3 and 5 | the starts `mul-`; `fourth-power`, `horner`, `none-goes-up`; `missing-grant` and `analysis-as-operand` before entry |
| 9 | Room for three new names in one event. No new operation yet. | `runtime/a1_runtime.c` (the event step, its publication and its clean-up), `runtime/a1.h` | all earlier starts; a failure of each reservation in turn, as `development/a1_form.py`, `a1_kinds.py`, `a1_case.py` and `a1_order.py` do it now |
| 10 | `divmod` in the reference: the price and the schedule of [division/DIVISION-PRICE.md](division/DIVISION-PRICE.md), the row by the mark. b8-pair keeps its old row. | `reference/ocaml/src/program.ml` | the starts `divmod-`; `matched-rule` and `unmatched-after-division`, for the reference only, since an image does not run a definition by rules yet; the suite `b8` byte for byte |
| 11 | `divmod` in the image: the zero divisor, then a < b, then a ≥ b. | as step 5 | the starts `divmod-`, `computed-…`, `zero-by-zero-computed`, `length-is-zero-divisor`, `quotient-is-remainder`, `first-of-division`, `division-in-a-sum`, `let-shared-division` |
| 12 | The freeze of the text, the descriptor and the starts, after the reference's records agree with `cases/records/` (E4-g). | `editions/E4/` | the digests of step 0 |

Steps 1, 2 and 7 don't depend on each other. Step 4 needs 2; step 5 needs 1, 3 and 4.

## Notes for the author

- **Names (step 4).** The runtime now looks for equal contents and marks a hit (`a1_runtime.c`, `e->hit`, `install_content`). For a4-pair no search is made, every formed value takes `r->formed+1`, and the index of contents has no use. This is less code, and a dead value need not be remembered.
- **The zero mark.** An image has it already: `m1_nat_zero` asks one word of the number. The record says `zero-mark`. A control should swap the names of two zeros and see that nothing but the names changes.
- **Every record has the same members** as `members/members.json` says. A comparer can read that file.
- **The order of the operations.** The tests `op<TUPLE` and `op>=ADD` in the runtime hold without a change if the seven stand between COMPARE and TUPLE. The table `labels` in `a1_records.c` must follow.
- **Units.** The checks of an image fix its translation units (`machine/a1_bundle.py`, `machine/record_units.py`, `machine/production_profile.py`, `development/twins.py`). Including `a4_nat.c` in an existing unit behind a flag, as `a1_order.h` is included, touches less than an eighth unit. `LATER` in `a1_bundle.py` refuses a header that is not used, so the new files need the flag there.
- **Scratch of a division** (as many words as the divisor) must be there before a digit is read. Allocate it after WorkCheck. If that fails, the run ends by a limit of memory under the work hold. `nat_divmod` is told its row and answers *false* without scratch. `nat_size_divmod` must not be called without it.
- **The far row of `shr`** goes through WorkHold without a size pass. Don't send it through PairCheck: the record differs.
- **`shl` and long amounts.** `a4_price` asks for the width of the work that is left. Only b ≥ bits(W)+2 matters.
- **Interruptions.** SOURCE · The commit after the base (724fd4f1, on `main`) lets images of E3 stop at all three places. So the 21 `stop-` starts can be used from step 5 on. The first draft still had them as a step of their own.
- **Fault plants.** `cases/plant_faults.py` shows which faults of the prices, names and ranges a comparison must notice. The same list is a good start for controls of the image.
