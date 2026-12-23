# Review of six results around the record of a run

## Verdicts

| Result | Commit | Verdict | In one sentence |
|---|---|---|---|
| 0335 playground with the new names | 3d64d65d | **PASS WITH NITS** for the page, **RETURN** for `test/compare.mjs` | The names are right. Started through a linked folder, the new `compare.mjs` compares nothing and ends with exit 0. |
| 0333 tests of rule choice | aed53d73 | **PASS WITH NITS** | All 145 starts are right. Six wrong decisions pass all of them; 28 new starts close that. |
| 0336 right and wrong records | 17124284 | **RETURN** for the outside test | All 884 labels are right, but a checker that knows almost nothing about Loom passes all 884. |
| 0337 how to read a record | 36dd7238 | **PASS WITH NITS** | No number is wrong. Publish it only with the names, and with our patch. |
| 0328 decimal writer | 85183d22 | **PASS WITH NITS** | The writer is right, but can't go in alone: the source gate and other pins must change with it. |
| 0334 changed records | 3f21708d | **PASS WITH NITS** | The 117 changed records are of no further use. Keep 7 of the 40 starts. |

Each folder has a REVIEW.md with the details, and the corrections as a patch.

## Still open

1. **0335 goes in only together with the evaluator that has the names and refuses other labels.** With today's evaluator its comparison reports differences. After that, run `build_reference.py` and `compare.mjs` again and replace the two result files.
2. **0336: give it to the outsider only with `0336/0336-fixes.patch`,** as a new delivery, because the old bindings hold the digest of the old runner.
3. **0328 is a decision about cost.** It needs a Windows build, new digests of both images, and an approval of the renewed gate pins. Whole runs gain almost nothing from it (0.07 of 1.10 s). The loop in `of_bits_with_zero` of `core.ml` takes 0.72 s of the same run. PROPOSED: do both in one round, or leave both.
4. No page spells the entries of `accesses` in a rule line. Only `program.ml` does. PROPOSED: one sentence beside EDITION.md:150.
5. The evaluator used here for the decided names is our own scratch change, not the one that will go into main. Once that one exists, rerun the comparisons.

## How we checked

SOURCE (our runs, on Linux):
- The reference of main, built with OCaml 5.5.2, gives the recorded digest in all 13 suites.
- `tools/decided-names-evaluator.patch` changes the four places that form a value, drops `interned`, and refuses other labels. The result gives all 40 expected records of 0307 byte for byte. It agrees with the evaluator in Lean on that branch's 132 documents (built with Lean 4.33 instead of 4.34, for which one line of a proof had to change).
- Each result had a reader of its own, who wrote down expectations first. The main session reviewed 0335 itself and repeated the decisive claims of the other five with its own code, except for 0337, where it read the review and patch only.

## The six results

**0335.** All 1,325 comparisons agree. In Chromium without a window all 114 steps show the right names. The comparison is stronger than before in what it sees: the old one noticed no wrong name at all. It was weaker in how it starts (the linked folder), and it missed wrong names of operands. `0335/corrections-on-0335.patch` corrects both and has the two changes asked for: `build_reference.py` accepts exit 2 as a refusal (a message, no record), and the page refuses labels other than K0 and H0. It adds 18 small starts. With it 1,381 comparisons agree. `0335/combined-against-main.patch` is both patches in one, with a much smaller change to `compare.mjs`.

**0333.** Twelve starts by hand, as whole records, were right at first (24 of 24). Situations without a start: a built-in choice in a rule head, a payload ⟨7⟩ or a case where the empty tuple belongs, a failure inside a subject or operand, a self call inside a tuple, and more. We built two of the wrong decisions into an evaluator: 0 of 290 records of the 145 starts change, and 2 of 56 of the new ones. Of the lines called open, the one on where reading stops is not open: contract key 80 in `descriptor.json` and MATCH.md:13 settle it. Under the decided names only the six R16 starts change. Use `0333/expected-145.jsonl` with `0333/gap-starts.jsonl`.

**0336.** 60 records judged without seeing the labels: 60 as labelled. All 386 right ones equal our evaluator, all 480 wrong ones differ. No record is called wrong that the page allows, or the other way round. The runner fails clearly for an empty list, a missing file and a checker that always says the same. It missed two exchanged labels. The wrong records are too easy: 160 of them change only the first line. The patch adds 362 harder ones of 32 kinds, a page to start from and a repaired runner.

**0337.** A newcomer stops at lines 13 to 18, which speak of an old evaluator and a translator before the first record is shown. False: line 27, since not all of line 4 is what the caller sees. The exercise checks a file that is already there instead of the reader's own. The patch corrects these. PROPOSED place: `docs/reading-a-record/`.

**0328.** Our own proof agrees, and 5,000 numbers equal Python's. All suites keep their bytes, but that proves nothing about the new loop: no suite writes a number above 120 bits. The bound of four limbs is safe and gains nothing. `0328/one-writer.patch` uses one loop for all lengths, so the suites test it.

**0334.** It shows that a comparison of whole bytes notices a changed byte, and nothing about an evaluator that is wrong. The 117 are 18 changes, repeated. Seven starts are worth keeping, because the older sets lack their cases (confirmed by a separate count): `work-cut-add`, `work-cut-get`, `work-cut-length`, `construction-cut-add`, `construction-cut-sub`, `construction-cut-compare`, `construction-cut-length`.

## PROPOSED order of use

1. With the names: 0335 with our corrections, the 145 and 28 starts of 0333, the 7 of 0334.
2. Right after: 0337 with its patch, and 0336 as a new delivery.
3. Separately: 0328.

## NOT RUN

Windows; the real evaluator with the names; compiled programs; Firefox and Safari; failed storage or sending; an outsider's real checker; a second newcomer on the corrected page; the complete self-test of the source gate (it hit our limit of 550 s; the part on `nat.ml` passes). The authors' scripts were read, not run, except where the script itself is the result: the runner, the sample checker and the unpacking script of 0336, the check in 0337, and the patches. The first readings of 0336 and 0337 were not fully blind; their notes say why.

Lessons: a set of tests with a perfect score says little until something bad has been put through it: a checker that knows nothing (0336), a wrong loop (0328) and a wrong matcher (0333) each passed.
New ideas: (1) for every set of tests, keep one deliberately ignorant program that must fail it; (2) let every comparison script end with an error if it compared nothing; (3) keep one evaluator per decided but uninstalled rule as a small patch, so that results can be tested before the rule is in main.
