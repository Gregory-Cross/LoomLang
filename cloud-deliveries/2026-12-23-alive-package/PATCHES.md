# The patches

PROPOSED. They go on main at 4f07c55 with `patches/1-evaluator.patch` of the branch cloud-2026-12-23-final-tree already in. In the root: `git apply --index PATCH`, in this order. Digests in `patches/SHA256SUMS`.

| Patch | What |
|---|---|
| `1-limit.patch` | the profile a4-live: L, the LiveCheck, `largest_alive`, the answer as a list. With its pins |
| `2-last-payment.patch` | the evaluator keeps only the last payment, for the editions from 3 on. One line, with its pins. Question 4 of OWNER.md |
| `rust-slots.patch` | apart from the others, on main alone: the Rust evaluator lets go at the end of a scope. A proposal to its author |

- **From where:** `1-limit.patch` is the merge of the branch alive-reader. It applied to the assembled evaluator without a conflict. I read it, made the site tables and pins anew (with `move_pins.py` of seven-in-todays-evaluator), and replaced its paragraph in `PROGRAM-INPUT.md`: that one said "read it as a3b-pair", which is wrong, and left out the list. No other line of the evaluator is mine.
- **Pins:** on Linux both the plain and the probe source equal their pins, and the build with pins runs. The digests of the two Windows images in `run.py` are still the old ones; `new_images.py` of the final tree writes them on the PC.
- **With the whole final tree:** its five patches, then these three, go on 4f07c55 without a conflict and give the same evaluator byte for byte. The sealed set of edition 3 then ends with PASS (434 documents, both observers). Images of compiled programs weren't built on that tree.

| Test | Result |
|---|---|
| 2,000 drawn programs with the seven operations, rules, loops and stops | 25,668 runs, 297,015 checks, **no difference** (`results/drawn.txt`, patch 1 alone) |
| 150 more with both patches, 60 on the probe image | 2,705 runs, no difference |
| the twelve programs, four long loops, the 19 examples of the page, the shelf | 61 of 61 equal at L large, just enough and one short (`results/fixed.txt`) |
| faults: 19, one in each of the nine phases of a division | 19 seen (`results/faults.txt`). Two were unseen at first, because my draw was blind there; I mended the draw and ran everything again |
| older profiles: 968 documents, both observers | 1,936 runs, equal bytes (`results/older.txt`). The 13 suites pass |
| before the entry: L missing, 0, very large, under another profile | as the page says (`results/grounds.txt`) |

What is compared: each event with its place, whether it is paid, all numbers of each LiveCheck, the form of a refusal by L, the sum paid, `largest_alive`, the end and the list. Not compared: the accesses of the projection.

**Open:** the comparisons with L have no guard mark, and the source gate is NOT RUN (it needs OCaml 5.5.2). NOT RUN too: Windows, `check_pins.py` (it stops here for lack of the pinned tools), failures of storage or delivery.
