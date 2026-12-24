# May the faster evaluator go in before edition 4?

**Yes, and it should.** PROPOSED: install [b](b/INSTALL.md) on `main` now, with `$K = 'main'`. It then waits for no freeze.

SOURCE: both orders were gone through in clones, with invented Windows digests in the pins, so that a patch that leans on them would fail ([tools/order.sh](tools/order.sh)):

```text
1-evaluator: applies, moved, in order/
2-compiler: applies, as delivered
3-tests: applies, as delivered
4-gate: applies, as delivered
5-depth: applies, as delivered
6-one-exit: applies, as delivered
7-set-and-words: applies, as delivered
8-page: applies, as delivered
9-decisions-and-set: applies, moved, in order/
after edition 4, 1 applies
after edition 4, 2 applies
after edition 4, 3 applies
after edition 4, 4 applies
after edition 4, 5 applies
after edition 4, 6 applies
(b) first, then edition 4: bc777dc3ab43cfc82330464dbfe0eee040c2718c
edition 4 first, then (b): bc777dc3ab43cfc82330464dbfe0eee040c2718c
```

**Both orders end in the same tree, byte for byte.**

## Why it may

- It changes no record, price or exit of edition 3: 3,000 drawn starts, the sealed set in four forms, the 13 suites on both images. So it needs no word of edition 4 and says nothing about it.
- The patches for `main` fit as they are.
- The evaluator that edition 4 freezes is then the faster one, and is frozen once. In the other order the freeze names an evaluator that is replaced soon after.
- **The price of the long division is still open.** If it changes, `program.ml` changes, and with it the two tables of places. INFERENCE: in the order "edition 4 first" patches 3, 4 and 5 of this series, which carry these tables, then have to be made again. In the order "this first" nothing here is touched, only `order/9-…`.

## What must be made anew for edition 4 then

| What | State |
|---|---|
| `1-evaluator.patch` | **made:** [order/1-evaluator.patch](order/1-evaluator.patch). The 688 changed lines of `program.ml` are the same; only the places in the two tables and the digests in `run.py` differ |
| `9-decisions-and-set.patch` | **made:** [order/9-decisions-and-set.patch](order/9-decisions-and-set.patch). The same holds. It leaves out `RUNNER_SHA256` in `stream_reference.py`, which step 10 of that page writes on the PC |
| patches 2 to 8 | as they are, not touched |
| `INSTALL.md` of edition 4: digests of the two patches, the column "Tree after it", its base commit | to do, by a script, once this is in |
| its step 10, the two images | the same command. **But `new_images.py` asks for the old `program.ml`** (`7c9bbac4…`) and stops. Use `b/pin.py REGULAR PROBE`, which asks for the sources that are there |
| its source gate | against the probe image after this change, made before patch 1 |
| its rows for the owner | the number is another one, NOT RUN. This change alone carries 2,971 against `main`, 3,002 against edition 4 |
| the Lean text of edition 4 | nothing: it shares no file |
| comparisons of edition 4 with the evaluator | nothing is lost: 3,000 drawn starts and the whole set give the same bytes on both evaluators |

The review of patches 1 and 9 covers their old bytes. INFERENCE: since the end tree is the same as in the other order and the changed lines of the program are the same, somebody only has to compare digests; no line has to be read again.

**If edition 4 goes in first:** `$K = 'four'` on the same page, and nothing has to be made anew, unless the price changes.
