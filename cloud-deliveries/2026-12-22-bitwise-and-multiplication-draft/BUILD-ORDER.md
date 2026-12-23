# The order of building

**PROPOSED.** Each step can be tested alone and leaves E1 to E3 byte for byte as they are. Paths are under `compiler/m2/` unless they begin otherwise. The files were found by searching at commit 7bae139e, so confirm each one before the edit. Steps 0 and 1 change no image. The bitwise operations come before `mul` and `divmod`: they need fewer decisions and the first applications want them.

| Step | What | Files | Test of the step alone |
|---|---|---|---|
| 0 | Decide points 1, 2, 3, 4, 5 and 7. Then freeze the page, the descriptor and the starts. | new `editions/E4/` with `EDITION.md`, `descriptor.json`, `checks.json`, starts | `cases/check_pages.py`; the digest in all three files is the same |
| 1 | The number functions, not yet called. | new `runtime/a4_nat.c`, `runtime/a4_nat.h`; new check in `development/` | `check/compare_with_python.py`, `check/plants.py`, on the pinned Windows compiler |
| 2 | The reference learns `and`, `or`, `xor`. | `reference/ocaml/src/program.ml`, `reference/ocaml/run.py` (its pins), `reference/ocaml/PROGRAM-INPUT.md` | the `and`, `or`, `xor` starts on both observers against `checks.json`; the earlier suites byte for byte |
| 3 | The emitter knows profile a4-pair, with E3's forms only, and the always present zero (point 2). | `machine/a2_subject.py` (EDITIONS), `machine/a1_emit.py` (`edition`, profile sets), `machine/calls.py` (REFERENCE_ROWS, A1_ROWS), `machine/a2_export.py` (VERSIONS), `runtime/a1_runtime.c` (the catalogue's names, near `natural_zero`), `runtime/a1_records.c` | E3's own starts under the new profile: the same records but for the profile's name and the name of a computed zero |
| 4 | `and`, `or`, `xor` in the image. | `runtime/a1.h` (`operation`, `event`), `runtime/a1_runtime.c` (`children`, `valid`, `attempt`, a new function beside `arith`), `runtime/a1_records.c` (labels, `price`, `evidence`, `fragments`, `publication`), new `runtime/a4_bits.h`, `machine/a1_bundle.py`, `machine/a2_subject.py` (PRIMS), `machine/choices.py` (the form `prim`), `machine/calls.py` (VECTORS, forms), `machine/arms.py` (PRIMITIVES), `machine/a2_export.py` | 85 starts of `and`, `or`, `xor` against the reference, without the 9 interruptions; `programs/drop-least`, `least`, `disjoint` |
| 5 | `shr`, then `shl`, in the reference and the image. `shl` brings the certificate. | as steps 2 and 4 | 70 starts, without the 6 interruptions; `member-yes`, `member-no`, `insert`, `inner-paid-outer-refused` |
| 6 | A faster `m1_nat_decimal` (point 14). It can come at any time, and should be there before `shl` is used for real work. | `runtime/m1_nat.c` | the old and the new text on many numbers; all present records byte for byte |
| 7 | `mul`, in the reference and the image. | as steps 2 and 4 | 36 starts; `fourth-power`, `none-goes-up` |
| 8 | Room for two number names and one tuple in one event. No new operation yet. | `runtime/a1_runtime.c` (`event_step`, its publication and its clean-up), `runtime/a1.h` | all earlier starts; a fault of each reservation in turn, as `development/a1_release.py` does for the present ones |
| 9 | `divmod`: first the zero divisor, then the short row, then the funded one. | as steps 2 and 4. The reference already has the operation under b8-pair | 37 starts; `divmod-…`, `computed-…`, `horner` |
| 10 | Interruptions, when E3's images have them. | `runtime/a1_runtime.c`, `runtime/a1_records.c` | the 21 `stop-` starts |

## Notes for the author

- **Units.** The checks of an image fix its seven translation units (`machine/a1_bundle.py` UNITS, `machine/record_units.py`, `machine/production_profile.py`, `development/twins.py`). Two ways: include `a4_nat.c` in the unit `m1_admission` behind a flag `LOOM_A4`, as `a1_order.h` is included today. Or add an eighth unit and change the four lists. The first touches less.
- **Flags.** `LATER` in `a1_bundle.py` refuses an unused header, so the new files need the flag there.
- **The order of the enumeration.** `A1_WRONG_SUM` tests `op<TUPLE`, `waits` and `primitive` test `op>=ADD`. Put the seven between COMPARE and TUPLE. Then all these tests hold without a change. The table `labels` in `a1_records.c` must follow.
- **The event for a sized row** is `arith` with other functions: `a4_price`, WorkCheck, the size pass, ConstructionCheck, `prepare_stop`, `a1_reserve` with the exact width, emission, the lookup of the name. Keep the check that the width of the emitted number is the measured one.
- **The scratch of a division** (as many words as the divisor) must be there before a digit is read. SHIFT and BITWISE say so for theirs: "make the T workspace available before reading a digit". Allocate it after WorkCheck. A failure there is a stop under the work hold, which `arith` does not have today.
- **The grant's width for `shl`.** `a4_price` asks for β(W) of the work that is left. Only b ≥ β(W)+2 matters, which is W < 2^(b−2) for b ≥ 3. For b ≤ 62, `a1_at_least(work, spent+2^(b−2))` answers it. For a larger b, compare the decimal text with that power once, and only if it has more than 18 digits.
- **`a4_reads`** is called after each size pass and appends one range to `event.reads`. Its enumeration A4_DIVISOR stands for both sweeps that the page makes over the divisor.
- **Fault plants.** The runtime keeps its plants in the source (`A1_PLANT_…`). `check/plants.py` plants by replacing text, so `a4_nat.c` stays free of them. Either way works for the project's runner.
