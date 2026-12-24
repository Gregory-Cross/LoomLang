# One list for the day after the freeze

**GO, all of it, with the corrections that are in this folder's patches: 23 patches in the series, and 22 letters for the owner, joined into nine questions.** The list: [LIST.md](LIST.md). How: [INSTALL.md](INSTALL.md). For the owner: [OWNER.md](OWNER.md). It takes the place of `third-reader`, `for-visitors` and `script-and-names`, and stands on `last-form`.

**No theorem of the two deliveries is wrong.** Several sentences on their pages were, and one check of ours would have failed on the day.

| Patch | Verdict |
|---|---|
| `series/21-roughly-how-many` | **GO** as delivered |
| `series/22-more-compilers`, the script | **GO.** No false `SAME` with the true evaluator. One test more |
| `series/23-names`, the theorems on names | **GO, mended.** They say what is needed, for every change that `Alike` allows. As delivered they made edition 3's own check 5 fail |
| **p**, negative numbers | **GO, mended.** The theorems hold in a visitor's own program. Six sentences of the page corrected |
| **q**, the exercise | **GO, mended.** Done by a reader without a hint. Two hints and the test for "yours is right" corrected |
| **r**, two sentences on prices | **GO, mended.** "40 digits" didn't say decimal; a reader took them for binary |
| **s**, the allowance for 21 | **GO, mended.** The proof holds. The page let one hope that the number covers wrong evidence too: it doesn't |
| **t**, a comparison less | **GO** as delivered |
| **u**, which compilers | **GO, mended.** Its numbers were those of the old test set: now 895 starts, run again whole with all six |
| **v**, a proof carried over | **GO, mended.** A proof of one's own couldn't be carried over as the page said |
| **a to o**, third-reader | unchanged; its patch 13 fitted to `last-form` |

## Still open

1. **The owner's nine questions.** They can be answered now; nothing of this goes in before the freeze.
2. **The order on the day:** last-form's ten patches, the freeze, `e3/01` to `e3/05` of proofs-joined, then this list. It goes onto last-form with and without the mends in the words of the page. If main moves in a file that a patch touches, `apply.py` stops and names it.
3. **Nobody has read** the 30 files in `Shelf4/Colours/Price` as a whole; Lean has checked them. That is the price of question 9.
4. **The script**, not mended: a few cases end in a Python traceback, and one `BROKEN OFF` can hide a difference in the same line ([02-READING.md](02-READING.md), 4). None gives a `SAME`.
5. `with-allow/allow-21` waits for a command that isn't in the list, and its sentence is right as it stands.
6. The freeze was played by a stand-in. If a price or an operation changes, stop: s has to be proved again.

What I found, with the numbers: [02-READING.md](02-READING.md). What I had expected before opening anything: [01-EXPECTED.md](01-EXPECTED.md).

## What was run

SOURCE, Linux, four processors. The tree with every yes is `48a33e0df91a8d1d6989dac51cd1bc5096acf626`, without any `cfaa0fa30eca13185841daa3c8c6151dc42d0a7a`.

| | Result |
|---|---|
| proofs from nothing | `E3` 36 files, `E4` 49, `E3-shelf` 69, `E4-shelf` 165: all passed. This ran on a tree that differs from the last one in words of six pages, in no Lean file and no check |
| `E3`'s fingerprints | 148 theorems, 0 moved or new; as delivered 6 new, exit 1 |
| the check of `E4-shelf` with p and not s, with s and not p | 134 and 162 files, passed |
| planted faults | four of mine for each delivery: all eight noticed now; as delivered one was noticed by nothing. The authors' five for p and s: all noticed |
| pages | 554 as printed, 0 not; with every no 291, 0 not; the pages on proofs as they say |
| the ten definitions against Python | 9930, 0 wrong |
| 895 starts with gcc 9, 13, 14 and clang 14, 18, 20 | each: 699 the same, 127 not compiled, 66 refused, 3 broken off; my own comparison agreed each time |
| shelf; writer and its slips; three real programs; browser | 52 `MATCH`; 0 wrong, 20 of 20; 12 of 12; 0 differ in nine parts, also on the 895 starts |
| `apply.py` | seven choices of letters on new clones, each as computed. All 324,240 allowed choices: taken file by file, 808 states, no patch refused |

**NOT RUN:** Windows, macOS; the pinned compiler and `check_pins.py`; the whole sets of planted faults of the four proof folders; a person as visitor. All readers, I too, are language models.

Four subagents: one did the exercise, one used the pages, one attacked the script, one read my corrections (twelve findings, all taken). What they reported I tried again where a verdict or a sentence rests on it.

Lessons: a delivery that adds theorems has to run *every* check of the folder that it adds them to, not those that its own install page names; and a sentence "in all our runs, not proved" is an invitation to look for the run that breaks it: here it took one long number.
New ideas: PROPOSED (1) keep for each file of a list of patches what it must be for each choice of the letters that touch it, in place of one number for all pages: 808 states stand for 324,240 choices, and the installer can name the file that differs (`plan.json`, all later lists) · (2) let the pages take their counts of test starts from the set itself by `check_pages.py`, since 843 went stale in one evening (docs/start) · (3) one script that runs all numbered checks of a proof folder, so that no install page has to list them (reference/lean) · (4) plant "compares a thing with itself" in every comparing tool: `prepare.py` could be given that hole and no check noticed (all check scripts)
