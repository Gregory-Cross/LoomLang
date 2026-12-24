# Two guards read

- **A, names in the printed image: GO, with my patch in place of Dot's.** Take [a/late-words.patch](a/late-words.patch), after edition 4 is frozen. The finding is true and Dot's eight lines are right, but they cover two of the words with this fault.
- **B, a fingerprint for each theorem: GO, with one mend.** Take [b/fingerprints.patch](b/fingerprints.patch), on way A. All eight weakenings are noticed, by Dot's program too. That program could be blinded from inside the checked folder; mine can't be in that way.

## Still open

1. **A reader for my own lines**: `print_image` and its calls (part A), `Fingerprint.lean` from `main` on and `fingerprints.py` (part B), and the README paragraph. The rest of B is Dot's encoding, unchanged.
2. **NOT RUN:** Windows, the pinned compiler, and two tests that need it (`test_a1_import.py`, which fails here without my patch too, and `a1_sparse.py`).
3. **Left unread in the image**, judged by reading only: sizes and pointers of its tables, and the list of literals of an image that only reports ([a/FIELDS.md](a/FIELDS.md)).
4. The tree name of `compiler/m2/machine` goes from `a2db4bd` to `c158fbe`. Pages that name it after the freeze need the new one.
5. **Owner or team:** which hand-written pins go ([b/PINS.md](b/PINS.md)). The patch removes none.

Written 2026-12-24T11:02:36Z. SOURCE, run here on Linux (GCC, OCaml 4.14.1, Lean 4.34.0), unless marked.

## A. Names in the printed image

**1. True.** With `f` in place of the entry's name `d` the compiled program ends with exit 0 and five lines, and its record says `"entry":"f"`; the evaluator says `"entry":"d"`. The parameter gives the same picture.

**2. Dot's patch.** The right names come from the resolved program, not from the text, also in images that only report. It refuses no right image: 2,398 printed texts of the frozen starts and both sets are the same byte for byte, and the 626 refusals too.

**3. What else could be wrong unseen?** I changed twelve single words that are plain data, and compiled and ran each. **All twelve gave exit 0 and a wrong record** ([results](a/results/wrong-words.txt)). Dot's patch stops two of them, mine all twelve ([results](a/results/refused.txt)):

| Word | Where |
|---|---|
| entry's name, entry's parameter | all editions |
| name or count of a choice, declared or built in | every record of editions 3 and 4 |
| number of the edition | edition 2: a 3 passes |
| text of the report on a program's sole ground | images that only report |
| name of a site | the same images: it can hide a second ground, so they report where they must refuse |
| the same names, and the definition in the entry's row | programs of edition 1 with one definition. `a1_emit.py` prints them itself, and Dot's patch isn't called there |

Reread too, by INFERENCE and not run: the columns `first` and `screened`, the count of choices, the spoiled choices, and the `{0}` of the storage. All five groups, and the comparison with COLUMNS.md: [a/FIELDS.md](a/FIELDS.md).

**4. My patch.** `print_image` in `calls.py`, called by all three writers of an image. It turns the printed words back into text and compares them with the start.
- Right images: the same 2,398 texts and 626 refusals. 2,514 images with odd names (letters of other languages, braces, `NULL`, 20,000 letters, two names with the same beginning) go through. The wrong neighbour of each is refused.
- Kept test: 15 changed words in `writer_refusal.py`, 0.3 s in all. I took each part of the reread and each call out in turn, 17 times; the test failed each time.
- Cost: 0.14 of 12 s for a program of 20,000 sites.
- Other tests on the patched tree: 12 without images pass; 19 with images pass on Linux, among them edition 4's set.

## B. One fingerprint for each theorem

**1. The rule** has no hole that I found: 14 kinds of change that must move a fingerprint, 6 that may stay ([b/RULE-READ.md](b/RULE-READ.md)). The program had one: it imported the folder that it checks, so an instance there could make it write a new number as the old one. Mine reads the folder as data. For all 180 theorems the values are Dot's.

**2. The eight weakenings:** each moves one to five fingerprints ([results](b/results/eight.txt)).

**3. Time, size, use.** Dot's takes 23 s for 99 theorems. Mine takes 4 s for each folder after a build. The two lists have 142 and 38 lines, 16 KB together. Dot's message named only the theorems. Mine also lists the definitions among which the change must be, for the eight between 0 (the statement itself changed) and 86. The README says what to do then.

**4. The way in.** One patch, eight files. `check.py` of the shelf runs it by itself; in `E3` it is check 5: `python3 -B checks/fingerprints.py`.
- The list: the theorems that the two audits name, and for `E3` also those in THEOREMS.md.
- Two new faults in `E3/checks/faults.py`, both noticed. One of them, a theorem with one more hypothesis, passes E3's check 3 as it is today.
- The shelf's check from nothing passes in 5 min 5 s with other checks beside it, and its 38 old faults are noticed. Of `E3/checks/faults.py` I ran the control and the two new ones; the old ones are NOT RUN.
- The patch also applies after edition 4's series with way A. NOT RUN there: a Lean build.

Lessons: a check must not import what it checks, and a guard found for one word should be tried on every word that the same code prints late.
New ideas: PROPOSED (1) fingerprints for `reference/lean/E4` too: its check 7 has a digest of every statement, but says itself that it doesn't see a changed definition; (2) one list of who rereads each word of the C text, kept beside `calls.py`, so that a new column can't go in unread.
