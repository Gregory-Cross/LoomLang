# Installing changes 1 and 2

PROPOSED. Nothing here is installed. The patches go on top of the **nine patches of the draft** (claude/cloud-2026-12-23-edition-four at `1e2c98c`), and both need the owner's yes first.

| Patch | Goes on | Tree after it (main at `4f07c55`) |
|---|---|---|
| `1-division.patch` | the nine (`5840335`) | `271db59` |
| `2-after-1.patch` | patch 1 | `1d91321` |
| `2-nothing-twice.patch` | the nine, **without** patch 1 | `16da858` |
| `design-1`, then `design-2-after-1`; or `design-2` | main; they touch DESIGN.md alone | – |
| `lean-1`, then `lean-2-after-1` | the Lean text of edition 4, see [LEAN.md](LEAN.md) | – |

So: only 1; only 2; or 1 and then `2-after-1`.

```sh
(cd "$P/patches" && sha256sum -c SHA256SUMS)
git apply --index "$P/patches/1-division.patch"
git diff --cached --check          # nothing but the document that tests white space
python3 -B compiler/m2/editions/E4/tests/run.py --check
python3 -B compiler/m2/editions/E4/tests/run_test.py
python3 -B compiler/m2/development/plan_runs.py kept
python3 -B compiler/m2/development/stream_compare_test.py
python3 -B compiler/m2/development/a4_descriptor.py
```

Then the evaluator is built, and it must match the set (552 documents, 1,104 runs). The digests of the two Windows images are made as in step 10 of the draft's INSTALL.md; the patches contain none.

**With the later series of fourteen** (claude/cloud-2026-12-23-edition-four-final): seen with `git apply --3way`. Patch 1 meets only `tests/SHA256SUMS`, a list that is made anew. `2-nothing-twice` meets that and one place in EDITION.md, the paragraph on missing room. `2-after-1` on the fourteen is NOT RUN. The digests that EDITION.md names for DIVISION-PRICE.md and descriptor.json, and those of the test set, have to be made again after such a merge. `tools/finish.py` makes the first.

**What gets void:** all compiled images of a4-pair, the receipts that bind a changed file, and every review of the changed bytes. The page of the freeze must bind the new ones.

**Back:** `git apply --index -R` with the same patch, the last one first.

## The reader's own count

The patches have γ = 2B + 2K(B+1) + 2b + 3. If the owner prefers the outside reader's schedule, with a sweep of its own for the correction, γ is 2B higher (B higher with change 2). The places are the same: one line each in `program.ml`, `a4_nat.c` and `plan_runs.py`, the row in EDITION.md and the descriptor, step (iii) in DIVISION-PRICE.md, and all records made again with `tools/upd.py`, `setbuild.py` and `readme.py`. NOT BUILT.
