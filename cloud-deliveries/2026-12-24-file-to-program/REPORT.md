# From the bytes of a file to its program

**1. It is joined, for every file.** Proved in Lean: whatever start document the reader takes, what it hands over is what the file says, and the file says nothing else. "Says" is defined in 182 lines of rules that don't mention the reader. The outside pieces are right, but I didn't need them for this ([02](02-pieces.md), [03](03-carry.md)).

**2. Three programs of the shelf, and one more, have a theorem from the bytes to the claim of their page** ([05](05-shelf.md)). 15 to 53 s each, so it could stand beside every proof.

**3. The reader had a hole that nobody had seen.** It compares trees with a test that Lean hides from its kernel: not even `null == null` could be proved. That is why the outside model could never have finished, for any file. It is mended in the patch; the reader answers as before.

**4. Point 4 of `text-theorem-five` is closed for one document, not for its tool** ([06](06-ctext.md)).

**5. The evaluator's own reader: no difference** on 1,402 documents of the sets and 153 written as nobody writes them ([07](07-two-readers.md)). Tested, not proved.

## The sentence that a user may be told

> A start document says one program, one input and one allowance, and no other. It is proved that the theorems about the shelf's programs speak of just these, if the reader of edition 4's Lean text takes the document. So for programs 08, 10 and 13: if a run of your document by the rules of edition 4 returns the yes, the claim is true of the numbers that stand in your document.

**Proved:** `right`, `one`, `exactly`, `run_of_file`; for letters also that nothing written by the rules is refused (`read_iff`); `prime_any`, `pell_any`, `code_any`, and the theorems on single files.

**Believed:**

- that the 182 lines of rules say what the edition's page says, and that you read your file as they do. Two labels can look alike to you and differ;
- that the evaluator, or a compiled program, reads your document and runs it as the Lean text says. It has a reader of its own;
- that `run.py` made the document of *your* question. **What a user of the shelf keeps is `program.json` and an input; the document is made from both by a script**;
- for a single file: that the bytes in the theorem are those on the disk (the check compares them); Lean's kernel and its three axioms.

## Open

1. **Nobody but me has read any of it.** First `Written.lean`: if a rule there is wrong, all the rest is right about the wrong thing. Then the statements of `Shelf4/FromFile`.
2. **A file that says a start may still be refused.** Proved only for letters. The user sees the refusal; nothing false is claimed.
3. `textcheck4`'s own reader isn't tied to the rules. The cheap way: let it compare its program with the one of the proved reader, some 20 lines.
4. The definitions stand in another order in the text theorem than in the file, for 7 of the shelf's 15 programs. That this doesn't matter is proved now (`Reorder.same_runs`); joining it to a C text with several definitions isn't done.
5. That the reader takes the files of 10 and 13 was seen, not proved; for 08 and 01 it is proved.
6. The tool for single files takes them as `run.py` writes them: no spaces, ASCII, no planned interruption.
7. **NOT RUN:** Windows; the patches on main of today (e2c7b8b, which has edition 4 already); `text-theorem-five`'s own audit and faults on the changed reader; the old planted faults of E4 and E4-shelf; `leanchecker` on the outside modules.

**For the owner,** one sentence, after the freeze: may the reader of edition 4's Lean text be changed in one comparison and three words, so that what a document says can be proved, with no change to the edition or to any price? My lean: yes.

## In numbers

| | |
|---|---|
| Patches ([series](series)) | 20: rules, proofs, the kernel's way; 21: the shelf; 22: one C text |
| The final patches, built from nothing | E4: 60 files read again by the kernel; E4-shelf: 135; no warning; Lean's three axioms at most. The C text library: builds ([results/fresh.txt](results/fresh.txt)) |
| The changed reader beside the evaluator and the frozen records | checks 4, 5 and 9 of E4: 0 differences |
| Old theorems | no statement and no fingerprint moved; 237 statements new, 12 fingerprints new |
| Planted faults | 9 of 9 in rules, reader and kernel's way; 10 of 10 on the shelf, 2 controls pass ([results](results)) |
| Outside modules, from nothing | 38 of 38 build, 121 theorems, Lean's three axioms at most |

What I expected before opening anything is in [01-sentence.md](01-sentence.md). Right: the certificates follow the reader closely, and the kernel fails on strings and recursion, not on size. Wrong: I expected a difference between the two readers at the edges of the format, and found none. I didn't foresee the hidden comparison. No subagent was used.

Written 2026-12-25T01:09:37Z. SOURCE, run or read here, unless marked. PROPOSED only, nothing for main.

Lessons: before proving anything about a function that "always ends", ask Lean's kernel for its value on the smallest input; that showed in one line what three deliveries had walked past ([checks/opaque.lean](checks/opaque.lean)).
New ideas: PROPOSED (1) numbers for names, and a file as one number, wherever the kernel must check a large text, such as the C texts of `E4-text` (reference/lean) · (2) let `textcheck4` compare its program with the proved reader's (reference/lean/E4-text) · (3) keep `unusual.py` as a test that runs when a reader changes; six of nine planted faults show in it and three only there (reference/lean/E4/checks) · (4) have `run.py` say when two labels or names of a document look alike (examples)
