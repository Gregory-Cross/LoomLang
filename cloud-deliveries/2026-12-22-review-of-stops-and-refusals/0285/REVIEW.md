# Review of card 0285: every reason to refuse a start document, a3a-pair

**PASS WITH NITS.** All 178 documents and all 178 neighbours were run on the evaluator. The author is right on 177 of 178 verdicts, on every count of faults and on every cause. The one difference, `no-terminal-lf`, belongs to the frame of the compiled image, which the evaluator does not have.

**Use.** As a test panel for the refusals of edition 3 on a3a-pair, for the evaluator and for the compiler's reader. KEEP.jsonl has the list with the measured answers.
**Correct first.**
1. Mark `no-terminal-lf` as an offer's frame, not a document.
2. Attach the exact messages, loci and records. The author gives a cause and a number only; `candidates.py` has all 25 loci, KEEP.jsonl the measured records.
3. Do not say "every reason": 17 refusal texts of the evaluator are missing (finding 4). OWN.jsonl supplies them.
4. Decide the labels K0 and H0 before `label-not-digest` becomes a common test (finding 6).

## Findings

1. SOURCE (runs, `candidates.out`). 107 stated document errors: 106 refused with exit 2, no record, and a message that names the intended fault and place. 25 single reports: exit 0, one line, category, cause, whole locus and all extras as the table in E3-d says, byte for byte the record I wrote by hand. 33 several-ground documents: the stated number each time (30 times 2; `double-05`, `-15`, `-16` have 3). 13 admitted: they run, with ending, result and price as I worked out from E3-b. No candidate is refused for another reason than its own.
2. SOURCE. All 178 neighbours are accepted: 168 return a value, 5 end at their scheduled stop, 4 are cut for work, 1 for construction. In 52 pairs the two documents differ in more than one place. Most need it (a renamed site and its parent). In four document errors (`analysis-subject-binder`, `too-many-pattern-children`, `pattern-name-dot`, `ruled-parameter-hidden`) the neighbour drops the whole analysis or rule, so it does not show the fault alone. I mended just the fault: each then gives exactly one report, missing-operation-row (`own.py`, group tight). The candidates are good, their neighbours are loose.
3. SOURCE. The other observer answers otherwise in 14 documents, all through the selection (E3-d: "Ordinary ignores selection faults after syntax"). The list is in `candidates.out`.
4. SOURCE (`texts.out`). The list of causes is complete: 21 causes in E3-d, all 21 occur, 12 of them alone. The list of document errors is not. My search of the evaluator's source finds 140 refusal texts (a few of the 65 left are no texts, just pieces of code). 0285 reaches 58, my documents 17 more, 65 stay. Those 65 belong to other profiles or modes, or to the command line, or stand behind an earlier check (a label twice in the pool or among the definitions is found by the JSON reader first), by my reading of the source. The 17 are: a text not closed, nesting beyond 64, a comma missing in a list, half a null, an empty site, an unknown pattern word, an else that is no text, a schedule of a wrong kind, another schedule word, two equal compound pool entries, a handle offered twice, no definitions, two binders with one spelling, an entry by rules, a call without arguments to a definition without parameters, the walk bound, and (a3b-pair alone) the screen for an analysis under a primitive.
5. SOURCE and INFERENCE. "Nine causes can never stand alone on a3a-pair" is right. Four need a written analysis and five a definition by rules. E3-d (EDITION.md:106) counts one missing row for each of them, "even when unused", apart from everything else. A document error counts nothing. So at least two grounds. On a3b-pair I ran the smallest document I found for each cause: each gives exactly one report with the right cause, locus and extras, under both observers (18 runs). The same program on a3a-pair gives 2. With just the fault mended, a3b-pair runs, paid (2,0), and a3a-pair gives missing-operation-row alone. Among 501 single reports from changed starts none of the nine appears on a3a-pair, and no missing row on a3b-pair (`spread.out`). The edition's own Report16 to Report24 hold these nine on a3b-pair already, so I don't put mine in the KEEP list.
6. SOURCE: one disagreement between evaluator and compiler. **Labels.** The evaluator takes any text for `descriptors.canonical` and `descriptors.hash` and copies it to the records. The image refuses all but K0 and H0, exit 2, "image or offer" (`compiler/m2/runtime/a1_runtime.c:1787`). Smallest document: `smallest-labels-K0-H0.json` (the author's `label-not-digest`). Also a document with one ground is reported by the one and refused by the other. The edition only says "K0 and H0 are labels" (E3-a, EDITION.md:11). PROGRAM-INPUT.md:25 says strings. That is a **silence of the pages**, no clear fault of the evaluator. PROPOSED: add to E3-a either "any other label is a document error", with a check in the evaluator, or let the image pass them through.
7. SOURCE (`compiler_side.out`). Compiler side on all of these: 485 pairs of document and observer. 255 document errors: refused too, 176 in `a1_emit.prepare`, 31 in the emitter (`choices.document`), 48 only by the image. 84 single reports and 67 runs: the same bytes. 68 counts: the same number. 6 screens: refused too. Apart from the labels, the only difference is 3 documents by rules on a3b-pair, "rules not supported yet", which is known. So `prepare` alone is not a reader of the document: 79 of the 255 pass it. That is by design (its text says "the envelope only").
8. SOURCE (`spread.out`). A search with one change at a time in five starts: 12,670 changes of the JSON tree and 3,000 of single bytes, one observer each. 14,508 document errors, 194 counts, 501 reports, 467 runs. 80 disagreements, all the labels of finding 6. No proof, but good evidence that both readers draw the same line.
9. SOURCE (`frames.out`). The author's limits, tried: 100,000 visits, reserved labels and reserved grounds pass and one more is refused, on both sides. 8,000,000 bytes with LF pass the image, one more ends with exit 3. The evaluator's own byte count accepts at most 8,000,000. One difference that is no refusal: with 100,000 visits the evaluator returns the wide value, and the image stops with exit 3 "projection bytes", its output limit.
10. SOURCE: silence of the pages, as the author says in OPEN.md 1: with two document errors in one document no page says which is named. The tests here compare the message, so they pin this evaluator, not the edition. Two readers should be compared by "document error" alone.
11. INFERENCE. The repository has more of this than the author could know: byte-cases.json has all 21 causes with exact lines (29 of the 178 fall under them), and `compiler/m2/development/e3_offer.py` has 231 refusals for the compiler, by hand.

No fault of the evaluator was found.

## Method worth keeping

PROPOSED. The compiler's images can be built and run on Linux: `linux-shim/windows.h` has the few names the runtime uses, and `image.py` calls `a1_bundle` and `gcc -O0`. MixA of the edition runs, and 1,039 runs and single reports here gave the evaluator's bytes. This is a trial build, not the pinned one, and grants nothing. It allows wide comparisons without the PC.

## Faults planted

| Check | Plant | Seen |
|---|---|---|
| candidates.py | another message, locus, number, price, a refused neighbour | one difference more each time (`candidates-plants.out`) |
| own.py | wrong position in one expected locus | 2 differences (`own-plant.out`) |
| compiler_side.py | one record changed | "other bytes" (`compiler_side-plant.out`) |
| spread.py | none; it found the labels by itself | 80 |

My own errors, corrected after the first run of own.py: one cut text was cut a byte too early, and one hand price was 30 instead of 31 (a sum of width 2). The evaluator was right both times.

## What was run

| Script | What | Result |
|---|---|---|
| candidates.py | 178 + 178, exact bytes, stated observer; the 178 also under the other | 1 difference, the frame |
| own.py | 105 own runs and 6 limits | as expected |
| texts.py | refusal texts of the source against all messages | 58 + 17 of 140 |
| compiler_side.py | evaluator beside reader, emitter and image | 5 apart: labels (2), rules (3) |
| spread.py | 15,670 changed starts, fixed seed, not capped | 80 apart, all labels |
| frames.py | 10 frames, 6 limits | as E3-a and A04 say |
| keep.py | duplicates by message, or by cause, locus kind and extras, or by the causes of a count | 149 kept, 98 not in e3_offer.py |

The KEEP list has documents of 0285 (pointer: file and line, member `bad_hex`) and of OWN.jsonl. `stop_place` is absent since none of them is kept for a stop.

## NOT RUN

- The pinned Windows build, and images in development mode.
- The author's scripts (read only), the 96 quotations, the edit distances, and the claim of 41 smallest one-byte repairs.
- A proof that my smallest documents are smallest.
- Rules on a3b-pair in the compiler (not supported yet).
- Storage and transport faults, and documents near 8,000,000 bytes in the evaluator.
