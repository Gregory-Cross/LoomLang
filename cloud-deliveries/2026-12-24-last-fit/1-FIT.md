# 1. The fit, file by file

SOURCE, run here on Linux, unless marked.

**The tree below.** Main had all of it when I began, and two commits more. So the series stands on **main `e4a12b5d42c3ba3f624e17a7b81fc308b78a1b55`** (tree `ab9e6a58`).

- Main's commit `20f5d416`, without its five lines in `check_pins.py`, is exactly the tree `919304a5…` that the task names.
- **The five lines:** main has its own (`ab43305e`), in other words than behind-list's step 33. They ask for the same file, the same seven digests and the same refusal of an eighth. **33 is left out for good**; the accounting says 0 unknown with main's lines.
- The two commits after that change `reference/lean/E3/checks/texts.py` and its digest in `E4/checks/edition3.txt`. No delivery touches either file.

## New numbers

Main's steps went up to 40. A begins at 41, B at 51, C at 61, so there is room between them.

| Now | Was |
|---|---|
| **A** 41, 42, 43, 44 | behind-list 34, 35, 36, 37 |
| **B** 51 to 55 | behind-list 38 to 42 |
| B 56 | `owner/sentence.patch`, **with another wording** ([2-READ.md](2-READ.md)) |
| **C** 61 to 65 | text-folder-read 01 to 05 |
| C 66 | text-folder-read 06, written anew, and one page more |
| C 67 | new: what the theorem doesn't ask about names ([3-THIRD.md](3-THIRD.md)) |

**A 45 is new**: ten faults that the reading of 43 found ([2-READ.md](2-READ.md)).

**No file belongs to two of A, B and C.** So each goes in alone, any two, or all, in any order, and the tree at the end is the same (tried, [results/script.txt](results/script.txt)). [fit.py](fit.py) puts them on a new clone; the messages are in [plan.json](plan.json).

## Where a delivery met main

| File | What main had changed | What I did |
|---|---|---|
| `compiler/check_pins.py` (33) | the same five lines in other words | main's stay |
| **`E3/checks/Judge.lean`, `judge.py`** (C) | the judge got stricter: it refuses a number of parameters that the kernel cuts, a Lean of another version, any word printed beside a yes, and a text that leaves a file out | C brought **copies of the older judge** (61) and took them away in a step that "may be left out" (65, was 05). **It may not any more:** without 65 the folder would be judged by the weaker one. 61 to 67 go in together. The new judge takes the folder |
| `E3/checks/texts.py` (C) | new in main, and C's own `checks/texts.py` has the same name on the same search path | nothing: `check.py` finds its own first. Seen by its line `texts: 18`; the other one would say `hostile texts` |
| **`reference/lean/WHAT-IS-CHECKED.md`** (C) | new in main. It says "four folders" and "Nothing here speaks of … a compiled program" | **both false with C.** Mended in 66, with the 29 assumptions as something that we trust. No patch had met this file, so no script would have said it |
| `README.md`, the row *Proofs* (C) | rewritten: "Nothing is proved" is gone | the old 06 doesn't apply. The same sentence stands in the new row. "Not proved … anything about the code of … the compiler" stays true beside it: a file is checked, not the compiler |
| `examples/README.md` (B's sentence) | three other sentences | applies. Read at its place: "The other two are not proved" stands above it and still means the two conditions before it |
| `E4-shelf/README.md` (B) | the row on program 12 | applies; the lines don't touch |
| `E4-shelf/checks/fingerprints.txt` (B) | one theorem more, `proth` | applies. 182 theorems now, 0 moved |
| `E4/checks/edition3.txt` | new digests of edition 3's checks | B and C change nothing in `E3`, so nothing moves |
| `docs/start/check_pages.py`, `COMPILE.md` (A) | nothing since the whole list | applies |

## Where they meet each other

- **A and C.** A changes the runtime about which C supposes 29 things. Every change stands under `#ifdef LOOM_NOTE` or is a macro that is `((void)0)` without it; the programs with their list have the same machine text (`same_text.py`, 13 profiles). So the suppositions speak of what they spoke of. A program *without* its list has the same `program.c`, so `textcheck4` would accept it, but it never ends with exit 0: the theorem says nothing about it.
- **B and C.** B gives edition 4's reader its limit of 8,000,000 bytes, and `textcheck4` asks this reader. The folder was built and checked on both: main with C alone, and main with A, B and C.
