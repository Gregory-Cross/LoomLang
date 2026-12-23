# Trial merge: the limit on live memory and the seven operations

PROPOSED, author's evidence only; it needs an independent review. Built on Linux with OCaml 4.14, one machine. All statements without a label are INFERENCE from my own runs. [TEXT.md](TEXT.md) was written from the texts before I opened any patch or evaluator source.

| File | What |
|---|---|
| `M1.patch`, then `M1-pins.patch` | on 3208040f: all seven operations and the limit, rule scope |
| `M2.patch`, then `M2-pins.patch` | on M1 with pins: last read |
| `plain-merge.patch`; `plain-merge-last-read.patch` on it | the merge with only conflicts solved, for reproduction. No pins: run draft B's `move_pins.py` against the tree with patches 1 and 2 (1 to 4) of draft A, else the build stops at the count of probe regions |
| `tests.py IMAGE scope\|last`, `tests.txt` | 19 tests, on 10 images for each rule |
| `drawn.py`, `drawn.txt` | 1,400 drawn programs |

Order of draft B: `1-bitwise`, `1a`, `2-mul-and-divmod`, `2a`, then a three-way merge with draft A. `M1-pins` were made with `move_pins.py`, since draft A's `pins.py` refuses: a site of the table got new text inside (`~e4_mode`).

## Where the two drafts touch

| Place in `program.ml` | Plain merge | Correction | Seen by |
|---|---|---|---|
| `e4`, `e3_rules`, `e3` | conflict | `e4` holds for a4-live too | all 19 tests, if `e4` leaves a4-live out |
| `rows` | conflict | a4-live beside a4-pair, with the seven | **no test**: `profile_faults` isn't asked for profiles with `e3_rules` |
| `arithmetic_wrong_kind_field` | conflict | both names | – |
| `formation` in `finish_binary` | conflict, two places | both edits: new name each time, `edges` | names |
| second deficit in the refusal by L of `run_arithmetic` | doesn't compile | `Some Nat.zero` | the compiler |
| **`stage_natural` in `finish_binary`: name** | **silent**: q and r are looked up by content, so 12 ÷ 5 gives pool label `two` twice, and the tuple is value 1 and not 3 | no look-up under the limit | "names", "a part taken out" |
| **the same: member `interned`** | **silent**: written | left out | "no member interned" |
| **body of a commit** (`Make`, `prepare_owners`) | **silent under scope**: one commit makes one body. Tuple, q and r cost c together on the tuple, and the parts are pool values. After `get` the part costs 0, V is too small. **Under last read** the next read of the part ends the run with an internal error | new action `Divide`: one body for each part, with its own cost | "a part taken out", "Euclid"; last read also "a bound division" |
| the cost of the tuple | not wrong alone, but wrong as soon as the parts have bodies: they would count twice | c less the parts, that is 3 | "a bound division" (scope), "a division waiting as an operand" (both) |
| **size pass of `divmod` with a ≥ b** | **silent**: no LiveCheck. The three values are formed however small L is, and `largest_alive` misses them | check after the construction check, before the stop at "hold" is prepared | nine tests, first "a >= b: checked" |
| its refusal | – | [w,0] is released, with a Release fragment. Copying the refusal of the paired rows would forget it | "releases the held work" |

So there are **four silent errors**, all in the division with y > 0: name, `interned`, bodies, check.

**Right without a hand:** the check of mul, shl, shr (also the far row), and, or, xor, and of the paired rows of divmod; names of the one-number rows; the room and the last-read walk (both read `Primitive (_, (l,r))` whatever the operation is); the first run of a shared child; the jump; the standing zero (body 0, no number); the dividend in ⟨0, x⟩ (draft B gives its body to the slot); the certified stop; the limit of the build after L.

## Results

- `tests.py`: merged images 19 of 19 under both rules. The plain merge fails 11 under each. Each correction taken back alone fails at least one test under each rule; `rows` alone fails none, as said above. The image without the correction of bodies also lacks that of the tuple's cost, since that one needs it.
- `drawn.py`, 1,400 programs: a4-pair gives the same bytes on both merged images as draft B alone; last read never needs more than scope; the run is the same with L = `largest_alive` and refused with one less; V is never above the construction paid. It can fail: without bodies and without the tuple's cost it stops. It does not notice a missing check or old names, those are for `tests.py`.
- 500 other drawn programs with only the old operations under a4-live, five sizes of L: same records as the images of draft A under both rules, but for the members `digit_reads`, `digit_ranges` and `accesses` (script not delivered).
- Both probe builds pass their pins; the tests were run on the scope one, 19 of 19.

## Choices

1. a4-live is read as **a4-pair** with the limit, so its old rows show `digit_ranges` too. Kept records of a4-live from draft A change in these members.
2. **a4-pair keeps the names of a3b-pair and `interned`**, as draft B left it. The names change for it is a patch of its own.
3. Parts have bodies in every profile with E3's account, not only under the limit. That also answers point 6 of the review of draft B: a dead quotient can be refused. No record of a4-pair changes in the drawn programs.
4. A part's body has the number −(2n+k) for part k of commit n. Numbers above zero stay the ordinals of commits, 0 stays the pool.

## Limits

- NOT RUN: the kept suites, OCaml 5.5.2, Windows, `compiler/check_pins.py`, the written-order scan, any compiled program, storage and delivery failures while a division has its three bodies.
- **Can't be pinned here:** the digests of the two Windows images (`REFERENCE_IMAGES` in `run.py`). The digests of kept records and of diagnostics were not touched. New comparisons have no guard or read site; the tables have the old 1,529 and 44.
- No division by rules was tested: a part as the argument of a definition by rules, or as a payload that a rule binds.
- L-f doesn't yet have the seven; the lines are in TEXT.md, part 3.

## Open questions

1. Owner: working space. It isn't in the amount alive. For a division it has b+1+8p digits, so it grows with the divisor, and a divisor from the document counts 0. PROPOSED: keep A and say in L-d that a build needs A plus the T of one event.
2. Owner or authors: choice 1. Is a4-live one edition with ranges, or a3b-pair's record with a limit?
3. Authors: choice 2. When does a4-pair get its names?
