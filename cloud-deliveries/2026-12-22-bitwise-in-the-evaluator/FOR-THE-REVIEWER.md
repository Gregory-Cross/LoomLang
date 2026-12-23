# For the reviewer of the patch

PROPOSED: both patches. The base is commit feefe95b. Apply in this order with `patch -p1`: `1-bitwise`, `1-bitwise-pins`, then `2-mul-and-divmod`, `2-mul-and-divmod-pins`. Each pair can be reviewed alone. The `-pins` files are made by `checks/move_pins.py`; read the script, not its 17,000 lines.

**Where to look** (`program.ml`, by name)

| Place | What to ask |
|---|---|
| `run_arithmetic` | It served `add` and `sub`; now each row brings its price, its widths, its size pass and its emission. Do checks, holds, refusals and stops stand in the same order as before? |
| `Bits.quote` | Prices and S against table E4-b. The far row of `shr`; the certificate `b ≥ bits(W)+2` |
| `Bits.measure`, patch 2: `Product`, `B8.scheduled_division` | Which digits are read, and in which direction |
| `Widths.short`, `Widths.image` | When an unwritten end becomes 0; when point and interval join |
| `Ranges` | A range is made from the reads. A pass whose reads are no range stops with an error |
| `finish_binary` | In patch 1 only the name of a wrong kind and the ranges of `compare`. In patch 2 the whole division: `prepare` runs after the size pass for `divmod.funded` |
| `rows`, `e3_rules`, `node` | The names under each profile |

**What could be wrong**

1. *The same reading twice.* `e4.mjs` and this patch were written from one text by the same kind of model. A sentence that both misread shows no difference. The pages MUL, SHIFT and BITWISE were not used as a third judge.
2. *Names.* The patch keeps the old names and `interned`; the comparison translates. Whoever changes the names must cover five places: `run_arithmetic`, `formation` and `stage_natural` in `finish_binary`, `length` in `run_access`, and `construct`. `compare/names-stand-in*.patch` shows them. It is a test tool, not a proposal for that change.
3. *Two edits of one file.* The other patch will meet this one in `e3`, `rows` and near `identify`. After joining, run `move_pins.py` again: every pin depends on the joined bytes.
4. *The image digests.* `REFERENCE_IMAGES` in `run.py` still names the old Windows images. A build on the PC makes the new image and then stops there, until the two rows are renewed.
5. *The standing zero of n/0* (patch 2). If the pool has no zero, it is stored at that event and can't be found by its content. With the old names a later computed zero then gets a name of its own. The text of the edition has no rule for that mixture.
6. *Holders* (patch 2). Quotient and remainder have no body of their own in the ownership account; they count as pool values. No record can show this. Is it right for the account of storage failures?
7. *Written order.* New code uses plain lists and records and not the `_loom_order_` bindings. The operands there have no effects, by my reading. The source gate and the written-order scan were NOT RUN.
8. *Long shifts.* Time grows with the square of the width: 0.2 s for 1·2^20,000 and 2.4 s for 1·2^100,000. `run.py` stops a run after 12 s.
9. *Exit 4.* A paid shift wider than an array can be ends so, without a further line. Is that the wished answer for a limit of the build?

**How to look quickly.** Build with `shared/build_reference.sh` of the branch on stops and refusals. Then `checks/run_suites.py`, `checks/old_profiles.py`, `checks/old_editions.py` and `compare/compare.mjs`; the commands are in part 7 of [REPORT.md](REPORT.md).
