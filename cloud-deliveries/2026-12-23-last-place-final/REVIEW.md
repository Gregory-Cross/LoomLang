# The unread patches, each for itself

SOURCE means seen here by me on Linux: gcc 13, OCaml 4.14.1, and **GCC 16.2.0 for Windows targets** from conda-forge. The pinned compiler is also a 16.2.0, but another build. `calls.py` says how the pinned one clears an array: from 7 places on in a loop, from 11 on by `memset`. The one here does exactly that. INFERENCE: where it makes an image that the check refuses, so does the pinned one.

| Patch | Verdict | In one line |
|---|---|---|
| `1-last-place-edition-4-only-on-nine` | **RETURN** alone, **PASS WITH NITS** with my patches 2 and 3 on top | right in what it does; its images are refused on the PC from a call of 7 arguments on |
| `2-room-in-driver-edition-4-only` | **RETURN**, mended | the same fault, and more often: 55 of 100 drawn programs refused |
| `2-room-in-driver` (editions 3 and 4) | **RETURN** | the same lines at other places. Not part of my series |
| `3-sentence-for-edition-4` | **RETURN**, mended | more than one reading, and one sentence that isn't true ([READERS.md](READERS.md)) |
| `4-room-check` | **PASS** as a check, not taken | its number is right, but it doesn't help with the fault |
| `5-kept-tests` | **RETURN** for this series, mended | does not go on the variant for edition 4 only, and misses one second way of a fault |

## The fault that both ways have

The array for the arguments has empty places at its end, or is empty altogether, and is written `{...,{NULL,0,0},{NULL,0,0}}`. GCC 13 for Windows writes that without a loop and without a call. GCC 16.2 doesn't. The check of the image refuses a loop that isn't a jump, and a `memset` anywhere but at the start. It is right to do so. So the program has no image.

| Widest call of the group | Patches 1 and 4 | Patches 1 and 2 | My series |
|---|---|---|---|
| 1 to 6 arguments | taken | taken | taken |
| 7 to 10 | refused, "other way back" in the caller | refused, the same in the driver | taken |
| 11 to 100 | refused, "clearing of the frame" | refused, "call in a driver memset" | taken |
| **100 drawn programs** | 3 refused | **55 refused** | 0 refused |

Again: `tools/wide.py` and `tools/image16.py`, with `WINGCC` set. No earlier run could show it, since all used GCC 13.

**Mended:** the array in the driver has no initializer. `a1_carry` gets its size, copies the arguments, and empties the rest. So GCC has nothing to clear.

## Patch 4 or patch 2? **Patch 2, as mended**

| | Patch 4 | Patch 2, mended |
|---|---|---|
| where the array is | in every caller that waits | once, in the driver |
| a caller's frame | grows with the widest call of a group it has nothing to do with, 24 bytes a place | as before the change |
| the array's size | in each caller, checked against the plan, and the plan now counted anew | in one place, counted anew there |
| the fault above | could be mended too, by a filling function in each caller | mended in one place |
| cost | none at run time | one more copy of the arguments for each call that waits, and 24 bytes a place in the driver |

What would turn me round: a measured loss of speed in calls that wait. I measured none, and each such call writes some 3 KB of record.

## Patch 1, by its hunks

| Where | Judgment |
|---|---|
| `a1.h`, `A1_WAITING` and the two new members | right. All of it stands under `LOOM_A4`. For older editions the macro gives the old expression |
| `a1_records.c` | right. The object code of older editions is the same |
| `a1_receive` | right. It compares with the last paid call before it takes the first argument, and takes the origin only after a hand over |
| `a1_return` | right: place, site, visit and ordinal come from the call that waits |
| `a1_hand` | right. Every check before the first move, nothing asked of memory, no event between the last release and the receipt. So no stop can fall between two moves |
| `arms.last_calls`, `groups`, `gone`, `check_endings` | right. I found the same places a second way, from the page's words, in 300 programs: 2,658 calls, no difference |
| `calls.py`: lowering, `verify_definition`, `form`, `verify_wrapper_order` | right. After the hand over nothing may be left in the frame, on every path |
| `calls.py`: `longest`, `frames`, `storage`, `subjects` | right. A frame counts with the most that any later member needs |
| `calls.py`: `print_body`, `verify_body`, the array of the caller | **the fault above** |
| `calls.py`: `verify_drivers` | right for the ways. The room isn't counted anew (known, closed by 2 or 4) |
| `a1_bundle.py`: `generated`, `call_sites`, `through`, `deepest`, `stack_walk` | right. Nit: the comment of `handing` says "Only E3 has them". It is E4. Mended in 3 |
| `check_image.py`: `checked_driver`, `checked_sites`, `silent_end` | right for what they say. Its comment names what they leave open |
| `a1_hand.py`, `a1_hand.json`, `plan_runs.py`, `a1_deep.py` | right. No start had a call of more than 3 arguments, so the fault above was not in reach |
| not in it: `stack_report.py` | nit, mended in 3: its pattern left the drivers out |

## Patch 2, by its hunks

| Where | Judgment |
|---|---|
| `calls.py`: `DRIVER`, `driver_opening` | **the fault above**. Mended |
| `calls.py`: `verify_drivers` | right: the room is counted anew from the nodes |
| `calls.py`: `called_through`, `verify_body`, `print_body` | right. The caller's text is again the one from before the change, with the driver's name |
| `a1_carry` | right, with two lines that do nothing: it says where each value is held and empties the caller's array. I took each out, and no run and no check changed. As with any call nobody reads that array again, and `a1_receive` says who holds the value. Both are gone |
| `check_image.py`: the carry | right: once, before any other call, and no way back to it |
| `a1_bundle.py`, `plan_runs.py` | right. `plan_runs.py` follows the mended text |

## Patch 5

`a1_frames.py`: its new row sees the two planted faults, but not a second way of the last: a bound that takes the member with the largest frame of its own, though a smaller one goes on. A row more closes that. `a1_hand.json`: its start `widens` stands under a3b-pair, so it doesn't fit the variant. I put it under a4-pair, with streams made anew, and added `wide`, a call of 12 arguments.

## What is new in my patches, and needs a reader

- **2:** three lines of `calls.py`, `a1_carry` (one line), one pattern and one condition in `plan_runs.py`.
- **3:** `handed` and three lines in `a1_bundle.py`, two in `check_image.py`, a pattern in `stack_report.py`, four rows of tests. The member `hands` is in the manifest of a4-pair alone. A row is the printed function, the number of the site there, `definition.occurrence`, and the definition called. The check of the image compares the whole list with the program.
- **4:** two starts, two faults planted in the carry, three wrong drivers, two rows for the bound.
- **5:** one row of a table on the page. **6:** program 14, a member `profile` in `catalogue.json`, and three lines of `examples/run.py`, which knew only edition 3.
