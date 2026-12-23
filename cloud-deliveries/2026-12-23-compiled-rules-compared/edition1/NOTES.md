# Edition 1: faulty documents, evaluator against compiled programs

Commit under test: ab2a4884 (compiler/m2 in the branch is equal to it). gcc 13.3 on Linux with the stand-ins of ../shim.
A document is *refused* if the evaluator has exit 2. A compiled program refuses with exit 2 and nothing on stdout; the compiler ("emitter") refuses with ValueError.

## Result

SOURCE. 100 healthy documents, both observers, both build modes: all outputs byte-equal.
SOURCE. 1,000 faulty documents, one change each, all different, 153 kinds of fault (6 or 7 documents of each). Both observers, production mode for all, development mode also for 150.

| | documents |
|---|---|
| the evaluator refuses, for one or both observers | 917 |
| the evaluator gives a report before entry, for one or both observers | 83 |
| the compiler refuses | 465 |
| the compiler stops with a Python error (KeyError, TypeError ...), so also no program | 41 |
| also tried past `prepare()`, with an offer written by hand | 709 |
| difference in the compiler's own way | 97 |
| difference past `prepare()` | 49 (all 49 are among the 97) |

All differences go one way: the evaluator refuses, the compiled program runs (or prints a report). None of the 83 reports differs, also past `prepare()`. The two build modes never disagreed.
Per kind: results.txt. Per document: results.jsonl.gz. The smallest documents: smallest/, with what each side says in smallest.txt.

## The differences

Lines are those of ab2a4884, under compiler/m2.

1. **A string with an escape** (`"\u0050"` for `"P"`), as a value, as a name of a member, or in the program. 35 documents in 5 kinds. The evaluator takes no escape at all.
   SOURCE. machine/a1_emit.py:116: `start()` returns for E1 before the check that editions 2 and 3 have. integration/child.c:120: `ESCAPES true` for E1, so the image takes it, too.
2. **Minus zero** (`-0`) as a number. 7 documents. Python reads it as 0 and the offer then says `0`. SOURCE. machine/a1_emit.py:116, the same early return. The image itself refuses `-0`.
3. **An unknown member in the program or in a definition**, also `conditions`, `result_check` or `rules` beside `root`. 28 documents in 4 kinds.
   SOURCE. machine/calls.py:147-148 and 157 check this for edition 2 only; machine/a1_emit.py, `read()` (from line 184), never does. The member is in the hash of the program, but nothing reads it.
4. **A text of one letter in the place of the list of parameters** (`"parameters":"p"`), in a program of one definition without call and let. 6 documents.
   SOURCE. machine/a1_emit.py:189 asks for the length 1 only.
5. **A `fixture_key` that does not belong to the document**: another batch or start, no `@`, or nothing after it. 18 documents in 3 kinds. The evaluator wants `<batch>/<start>@` and at least one byte more (program.ml, `evaluate`).
   SOURCE. The image reads the key (child.c:549) and nothing uses it. EDITION.md E1-c gives the check of the digest to the replay tool, but says that the reference checks family and invocation.
6. **A reading on b2-pair or b3-pair when a definition has not one parameter.** 3 documents of 6; the other 3 have only unary definitions, and there both sides give the same report. The evaluator refuses, the program prints the report `unresolvable-profile`.
   SOURCE. machine/calls.py:430-431 returns before any check of the parameters; runtime/a1_runtime.c:1807 `if (o->reading) return true;`.

## Repair (PROPOSED): repair.diff

It applies to ab2a4884. SOURCE. With it: the 100 healthy documents stay byte-equal, all 97 differences of the compiler's own way and all 49 past `prepare()` are gone (results-repaired.txt).
- One case stays, seen in an earlier draw of the documents (2 of 1,000) and not in the final one: number 6 past `prepare()`, for a definition with two parameters that nothing calls. The image does not know how many parameters such a definition has. It would need one more number in `image`. The repaired compiler refuses the document.
- The two tests of the authors that write a document of their own need a proper key after this repair: development/runtime_finds.py:69 and 119 have `OWN/OWN` without an edition (the evaluator refuses that key too), and development/a1_release.c:283 has a reading and no key.
- INFERENCE. Editions 2 and 3 do not change: they had the escape and numeral checks, `read()` of a1_emit.py is not on their way, edition 2 had the member check, edition 3 has its own reader, and `valid_reading` is compiled for edition 1 only. Their outputs were not run again with the repair.

## Differences that are not counted

SOURCE (edges.txt: 37 odd documents that the evaluator runs).
- The compiler refuses names of sites, parameters and pool labels outside `[A-Za-z_][A-Za-z_0-9-]*` ("é", "a b", "0", "x/y"). The evaluator runs them. EDITION.md does not say so. The refusal is loud and before any program. An owner may want one sentence in the edition.
- `descriptors.canonical` other than K0, `hash` other than H0, and nonempty declarations: EDITION.md E1-c says so. A start named MIX3, MIX4 or MR-example needs the full digest in its key: also E1-c.
- Spaces between the parts of an offer: framing, the compiler's own way gives none.
- 41 documents stop the compiler with a Python error and not with a refusal that names the fault, mostly for missing members. No program comes out. Not repaired here.
- b4-pair, b8-pair and b11-pair, which the authors state as unrepaired: no document of ours has one of these profiles. NOT RUN.

## More runs

- SOURCE. 4,964 documents with one byte changed, dropped or put in, anywhere (extra.py bytes 5000): the evaluator refuses 4,456. 53 differ: 35 number 5, 1 number 1, and 17 of the uncounted sorts above (10 K0/H0, 5 a space in a hand-made offer, 2 names). With the repair only the 17 stay.
- SOURCE. The start documents stored in the repository for the four profiles (stored.txt), ordinary observer, production: the same result with and without the repair. The compiler's refusals there are refusals of the evaluator, too, except 14 with reading A or B (loops, outside edition 1). Three runs reach the compiled program's limit of 64 frames, which the edition states.

## Can these documents notice a fault? (planted.txt)

SOURCE. 22 plants in the runtime, among them all seven refusals of ab2a488. 21 are noticed.
Not noticed: the older check that the offered handle names an entry (a1_runtime.c, `if (input && !r->input) return M1_INVALID;`). Since ab2a488 the check of all handles stands behind it, so without the old one nothing changes. It is no gap of the documents.
In the first round two more were not noticed (a profile that needs a reading, a member twice), and in the second round the leading zero. Four kinds were added for them. "A member twice" is noticed by 1 document of 21 only, because the reader also refuses by the count of the members.

## Choices

- The purchase key given to the evaluator is always the one that belongs to the changed document, so a refusal for a wrong key on the command line does not hide anything (0 such refusals).
- Changes of the profile label are not tried past `prepare()`: an image has its profile in it.
- "One fault" is one edit. Some edits have two consequences (two missing rows, or an unknown profile and its schedule); the evaluator's answer is the measure.

## NOT RUN

Editions 2 and 3 with the repair; the authors' tests; Windows and clang; documents above 8,000,000 bytes; two faults in one document; loops (reading A or B); sanitizers and memory faults (out of scope).

## Again

`. env.sh`, then `python3 campaign1.py OUT.jsonl`, `python3 campaign1.py --table OUT.jsonl`, `python3 planted.py OUT.jsonl`, `python3 extra.py edges`, `python3 extra.py bytes 5000 OUT2`, `python3 smallest.py`, `python3 stored.py`. LOOM_M2 names a repaired copy of compiler/m2. Under one minute each on two cores.
