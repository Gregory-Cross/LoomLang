# For the reviewer of the two patches

PROPOSED: both patches. Base: `f2d9b048`. Apply with `patch -p1` in this order: `1-bitwise`, `1-pins`, `2-mul-and-divmod`, `2-pins`. Read the first of each pair. The two `-pins` files come from `checks/move_pins.py` (17,300 lines each): run the script again and compare. Line numbers are those of `reference/ocaml/src/program.ml` after both patches.

**A choice that is not decided.** `bitwise_steps`, line 3843, sets the steps of `and`, `or`, `xor`: now `r + 1` (the review's R+1). For the draft's price write `ignore r; 2 * (widest + 1)`, then run `move_pins.py`. I tried both.

## New since the reviewed patches

554 lines are added; 43 of them stand in neither the reviewed patches nor corrections 1a and 2a. 2 are in PROGRAM-INPUT.md.

| Lines | What | Ask |
|---|---|---|
| 5649–5654, `stage_natural` | No look-up by content, no `interned`: the two edits of `names_division.py`, written for today's code | Is the order quotient, remainder, tuple fixed by the text? Three nested `let`s, so yes |
| 4406, 4525–4528, 4537, 4553–4559, 4569 | `Divide`: quotient and remainder get a body each, keyed −(2n+k) for payment n | **The place to read first.** See below |
| 5578–5587, 5676 | `formation` and `tuple` hand the parts on | Can another row reach `parts`? |
| 5605–5606 | The standing zero goes into the private tables of today's Stage | Is it there after a failed Stage? It must not be |
| 3843, 3861 | The price as one line | Is `r` min(a,b) for `and`, max(a,b) for the others? |
| 3628–3629, 3747–3750, 5891–5893 | Three expressions with competing operands, now in fixed order | Same meaning as before? |

## Where the danger lies

1. **Bodies of the parts.** Main now forgets a value's digits when its body dies. In the reviewed patch the parts had body 0, "pool": that would be right in every record, but a dead quotient would never be forgotten. I took the idea from the trial merge (`M1`) and left out its amounts. No record shows it: two of my planted faults here stay silent (no bodies; a body with the wrong name). A body that dies too early does show, as an internal error.
2. **The dividend in ⟨0, x⟩** is held by the slot (line 5609). With the names by number a missing holder is now visible. The start `dividend-lives-in-the-pair` sees it.
3. **One function for old and new rows** (`run_arithmetic`, `finish_binary`). The order of checks, holds and stops for `add`, `sub`, `compare` and `get` must be the old one. 40,901 older runs and 13 suites say so.
4. **The same reading twice.** `e4.mjs` and the patches come from one text. `blind/model.py` was written from the text and pages alone, by a subagent of mine that had not seen patches or records.
5. **Pins.** `move_pins.py` moves 1,529 read sites and 44 guard sites and adds none. One read site has new text inside (`~e4_mode`, patch 1).

## What the gates say

- **Source gate, with OCaml 5.5.2:** exit 0 for patch 1 and for both against main; no guard-flow row. A planted unread guard gives exit 1.
- **The rows it carries as an open item grow**, in full mode from 14,324 to 14,885. The new comparisons have no guard mark and no probe site. Is that wanted for I10? It is the state of the reviewed patches too.
- **Written-order scan, with 5.5.2:** main itself has 34 flagged rows (43 in the probe). Both patches add 41, all of the class "raise only": two operands that could each raise an internal error (`results/written-order.txt`). The rule of STAGE2.md would refuse them all until reviewed.
- `REFERENCE_IMAGES` in `run.py` has the digests of the old Windows images. A build on the PC stops there until both rows are renewed.

## NOT RUN

- The pinned Windows toolchain, and so `run.py build` and `run.py run` themselves. The suites ran through `checks/suites.py`, which judges as `run.py` does.
- `compiler/check_pins.py`: it stops on Linux already at the base (`gcc.exe`).
- `stage5.py check`: its edition is bound to an older commit.
- Any compiled program; Lean; the playground.
- Storage failure and failed delivery while a division has its three bodies.
- A product beyond 8,000,000 digits. It was tried with the limit lowered to 40 digits (`checks/limits.py`).
- How much memory the bodies of the parts save.
