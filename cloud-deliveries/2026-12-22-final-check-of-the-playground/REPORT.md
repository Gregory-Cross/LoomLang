# Final check of the playground, pull request 1

**Yes. Exactly commit dd5f3a48cf6e4f9df5eed9640693d17e2bafcb41 may be merged (PROPOSED; the owner decides).** I found no fault that speaks against it. It was still the head of the pull request when this report was written.

**Still open, none of it a reason to wait**
- A name of about 20 letters or more, without a break, makes the page wider than a 320 px screen in three sentences: a failure, the selected step, a refusal. This was so on 701ca3dd too. New: a hidden character now takes eight or so letters, so 5 of them are enough. One line of CSS mends both (part 3).
- Part B of the review's REPAIRS.md is not done, as the pull request says: focus is lost at the last step, one colour contrast in dark mode is too low, and memory has no limit.
- The texts in `after-merge.patch` need the owner's yes. README.md and HOW-IT-WAS-BUILT.md are not right about the playground until they are in.
- The review's question whether LICENSE should say "and contributors" is the owner's.
- NOT RUN: Firefox, Safari, a screen reader, a real phone, the recorded Windows build, the contributor's own 37 planted faults and 5,700 random programs (not in the folder).

How it was run (SOURCE): I read the difference first. The contributor's code ran only through the review's `checks/box.sh`: user `nobody`, no network (tried: a request fails), no credentials, my clone hidden. The reference is 724fd4f, built with OCaml 5.5.1 on Linux; it gives the recorded digests of all 13 suites.

## 1. The difference from 701ca3dd

SOURCE.
- Two commits after a merge of main. That merge equals the automatic one. No file outside `playground/` differs from main.
- `loom.js` and `index.html` are the same bytes as in 701ca3dd. Changed: `app.js`, `style.css` (one rule), texts in `examples.js`, the two pages, and the test files.
- Nothing new reaches the network, stores anything or makes code from text. The page asked for its own five files only. The test scripts start the given compiler and evaluator, as before.
- No hidden or direction character in the 12 files; the few signs outside ASCII are all visible.

## 2. The repairs

SOURCE. Each fault was tried on both commits, except A7, which is a text. "Old" is 701ca3dd.

| Repair | State | Smallest example: old, then new |
|---|---|---|
| A1, `a3b-pair` has a reference | Done otherwise: the test has seven parts in a new order, and also compares the branch or rule taken | The old test on main 724fd4f says "refuses 2 of 28 files" and NOT RUN. The new one compares all, no difference |
| A2, a new document opens at an old step | Done otherwise, in `begin()` | Opens at "Step 2 of 2". Now "Before the first step" |
| A3, refused text comes back changed | Done otherwise: the page keeps the text or the error, not bytes | A file with byte 0xFF, then "Run this document": runs. Now refused. A pasted lone surrogate: runs, now refused. A 100 MB file: 9.7 s, now 0.03 s, unread |
| A4, direction characters | Done, and goes further: all blanks but the space, and right-to-left letters | 1234 was drawn as 4321. Now 1234 |
| A5, "To the end" | Done | A complete run of 250,002 steps stopped at 100,000. Now it reaches the end. Endless doubling: 1.2, 3.0, 4.6 s for three presses; now 1.3, 2.1, 2.1 s |
| A6, arrow keys | Done, Shift too | Right in the example list made a step. Now it does not |
| A7, what decides | Done | The sentence is in README.md, with the commit that the page follows |

## 3. Writing out hidden characters

SOURCE.
- **It changes only what is shown.** The function is in `app.js` alone, its result goes only into the page, and `loom.js` gets the text as typed. The text box keeps the original.
- 135 starts with such names (14 hidden characters, right-to-left letters, accents, and the nine starts of part 4), 270 runs: the evaluator agrees with the reference on all. `f` and `f` with U+200B stay two functions, and the same holds for choices.
- What is written out can't be confused with a real name, since a document may not contain a backslash.
- **It reaches every place.** 14 characters, each in every kind of name, in 12 documents (results, failures, stops, reports, errors) and in a file name. I looked through all text and attributes of the page after every step: none gets through. On the old commit each did.
- Right-to-left letters (Hebrew, Arabic, Adlam) stand in the order written, in all seven places looked at. On the old commit all seven were turned round.
- Among 38,198 further characters, 18 drew nothing here. INFERENCE: mostly gaps in this machine's fonts. U+FFFC may be worth adding. Marks that sit on the letter before them are still drawn as such; they change no number, but a tall stack could cover a line (NOT RUN).
- Very long names: nothing breaks. 5,000 letters are quick. A run whose names all hold 1,000 hidden characters takes up to about a second for each step at 320 px. This slows only the reader's own tab.
- PROPOSED, for the widths: `#outcome p, #problem p, #problem li { overflow-wrap: anywhere; }`. Tried in Chromium: 5,000 letters then fit.

## 4. The evaluator against the reference

SOURCE. The review's `compare.cjs`, under both observers, with the value of every step.

| Starts | Documents | Runs | Differences |
|---|---:|---:|---:|
| All E3 documents, both profiles | 246 | 492 | 0 |
| Random programs, the review's four seeds and a new one | 3,500 | 6,998 | 0 |
| The review's own starts | 566 | 1,132 | 0 |
| At the limits | 25 | 50 | 0 |
| For the unnoticed faults | 12 | 24 | 0 |
| Names with special characters, and new sentences of the pages | 135 | 270 | 0 |

- 8,966 runs, of every kind of outcome. Two more random runs were CAPPED and count as nothing.
- The review's 30 planted faults are all noticed again.
- The contributor's own test gives `results.txt` byte for byte, and `build-results.txt` except for the compiler's version. With each of three faults planted by me it fails, as it should.
- Two claims of the README checked: 56 of 122 starts reach an analysis or a paid call with rules (true); taking the last fitting rule passes all `a3b-pair` starts of E3 and suite `a3b` (true).

## 5. The page

SOURCE, Chromium.
- All 17 examples: 16 forward, back, to the end and by the buttons of the list, the same view each time; example 13 is refused, as intended. 882 points, none failed.
- At 320 and 375 px no example makes the page wider, with the editor open or closed. Only the table of steps scrolls, inside its own box.
- Hostile names (2,646 points): nothing ran, nothing was stored. No exceptions.
- Two of the review's scripts still report one point each: the dark contrast of part B, and "lone surrogate pasted runs", which expects the old behaviour that A3 asked to end.

## 6. Trial merge

SOURCE. In a clone only.
- No conflict with 724fd4f, nor with main as it is now, feefe95b36d9004145eb0fa0bf2057ff9417573e. The merge adds 12 files and changes none.
- On the merge with feefe95 the reference again gives all 13 digests, and the contributor's test gives the same `results.txt`.
- Eight of the repository's small Python checks pass, on main and on the merge alike. `check_pins.py` and the source gate's `selftest.py` need the Windows toolchain and stop here in the same way on both, so they say nothing (count them as NOT RUN).
- feefe95 changed four pages and no code. INFERENCE: nothing in it contradicts the playground. RULE-NOTES.md says of some places that the pages are silent; the newer pages now answer several of them. The README names 724fd4f as the commit it follows, so this is not wrong, only older.

## 7 and 8. Texts

- `after-merge.patch` (PROPOSED): one line in the README's table with the link and the credit, and one sentence each in README.md and HOW-IT-WAS-BUILT.md that the playground is an exception. Only additions. Apply it with `git apply --unidiff-zero after-merge.patch`; tried on the merged tree. It has no context lines because one of them would hold a person's name.
- `THANKS.md` (PROPOSED): the thank-you, with what may follow later.
- `checks/`: my own scripts and how to run them.

Lessons: try each repair on the old commit too; a script that expects the old behaviour then shows up as such and not as a new fault.
New ideas: PROPOSED: (1) keep `names.cjs --starts` as a check for the reference, which had no starts with hidden or right-to-left names; (2) let a small script rerun the contributor's test whenever `reference/ocaml` or edition 3 changes, so that the second evaluator doesn't fall behind unnoticed.
