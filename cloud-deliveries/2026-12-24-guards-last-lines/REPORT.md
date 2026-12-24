# The guards' last lines read

- **A, the reread of the late words: PASS WITH NITS.** Take [a/late-words.patch](a/late-words.patch) in place of the author's. It is theirs, with five more words that gave exit 0 and a wrong record.
- **B, a fingerprint for each theorem: PASS WITH NITS, by reading; Lean NOT RUN.** Take [b/fingerprints-and-guard.patch](b/fingerprints-and-guard.patch): the author's patch, unchanged, and `guard.patch` in one. Alone: [b/fingerprints.patch](b/fingerprints.patch).
- **C, the second checker for edition 4: RETURN as delivered.** It says no to texts that a real build prints for the shelf's programs, and yes to some that can't give the record. Take [c/checker/](c/checker/), which mends both, once somebody has read my lines.

## Still open

1. **Lean.** This session wasn't allowed to download Lean 4.34.0 (the permission check stopped it). NOT RUN: 38 old faults of `E3/checks/faults.py`, its control and the two new ones; the build of B's two patches together. Commands: [b/READING.md](b/READING.md).
2. **A way round the fingerprints, INFERENCE:** a module named `Lean`, `Std` or `Init` in the checked folder, with an entry in its `lakefile.toml`, would be taken for Lean's own. No accident makes it, and the diff shows it.
3. **The checker isn't readable in an hour:** 1,450 lines. What could go is in [c/READING.md](c/READING.md).
4. NOT RUN: Windows, the pinned compiler, any image that a real build made.
5. After A the tree of `compiler/m2/machine` is `896ea93`, no longer `c158fbe`.

Written 2026-12-24T12:37:16Z. SOURCE, run here on Linux, unless marked.

## A

- **Five words were missing**, all plain data: the operation in a row of an image that only reports, the list of its literals, the number of bad cases in edition 2, the number of rows, and the site in the entry's row of edition 1's own writer. Each was compiled and run: exit 0, another record than the evaluator's.
- `print_image` takes nothing from the printed text. It refuses no right image: 8,028 emissions, the same bytes or the same refusal, odd names among them.
- The kept test has 22 changed words, 15 before. I took out 29 parts in turn; it failed each time.
- My own list wasn't blind: I had read the author's report first, which names twelve words. Details: [a/READING.md](a/READING.md).

## B

- The folder is read as data, so no instance, notation or elaborator in it can move a number back.
- A theorem that is missing, renamed or new in the audit ends in exit 1; so do another Lean, a broken build and a program that stops halfway. Tried with a stand-in for `lake`, so for the Python half only.
- Nit: a row deleted from the list of `E3` goes unnoticed for the 81 theorems that its audit doesn't name.
- The two patches meet in two lines of a README, so neither applied after the other. Of the old faults the five that need no Lean are noticed, and all 45 can be planted.

## C

- **No to right texts:** the number of open calls was fixed at 64; a build computes its own. For 130, five programs of the shelf got a no. Now it is an argument, or comes from the text.
- **Yes to wrong ones:** a line beyond the runtime's 4,000,000 bytes, an empty table, a table behind its user. The first needs no fault in the text at all. All three had been mended in the checker for edition 3; this one grew from an older ancestor.
- **Calls in last place and the seven operations: nothing found.** 223,389 single changes with the delivered file and 69,591 of several words with the mended one: no wrong yes. 1,098 records of right texts are those of the compiled programs and of the evaluator, byte for byte, wrong kinds among them.
- **Right texts, mended file:** all 1,452 records that the evaluator gives on edition 4's set and the hand-over starts get a yes with the same bytes. So do 13 of the shelf's 15 programs; for 07 and 14 the compiler prints no text.
- What a yes means now stands at the top of `checker.py`.

## My lines, for another reader

- **A:** [a/my-lines.diff](a/my-lines.diff), 19 lines added and 11 taken out.
- **B:** the merged block of `E3-shelf/README.md`, two lines.
- **C:** [c/my-lines.diff](c/my-lines.diff), some 20 lines of code and the text at the top. Look first at the number of open calls in `rule_reader.py`, `invariants.py` and `rule_machine.py`.

Lessons: a tool that grows from an older copy brings back the holes mended since, so run the old holes against it first; and a bound taken over from a forerunner (I tried its frame of 4,000 bytes) refused four right texts of the set.
New ideas: PROPOSED (1) one kept file of wrong texts for every checker of compiled programs, each new version run against it; (2) let `a1_bundle.py` call the checker with the depth of its own manifest; (3) a hand-over start in edition 4's set, which has none.
