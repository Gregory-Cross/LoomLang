# Review of five results on records and widths

| Result | Verdict | Usable now for | Correct first |
|---|---|---|---|
| 0294, whole records from the pages | **PASS WITH NITS** as the logical ledger it says it is; **not** a set of expected records | a desk check of prices, order, producers and endings of its 12 starts | two values in A02; the pages need the missing section on members (below) |
| 0295, descriptor against the pages | **PASS WITH NITS** | the statement that rows, prices, forms and populations agree; three real items | split "the page settles it" from "nothing settles it" |
| 0299, random programs | **PASS WITH NITS** | a quick smoke set; its `model.py` as a second opinion on prices and endings | five small replacements in the maker before it is a standing test |
| 0301, paid width against finished width | **RETURN** | nothing until repaired; then a last guard on *paid* sums and differences | the line breaks 16 rows of the frozen controls. `0301/arith-width-R1.patch` repairs it |
| 0290, a short record | **PASS WITH NITS** as a design note | a map of the choices | the page does not fix the bytes; no hash covers the ending |

Each verdict covers only the exact bytes of its branch. It is no adoption, no freeze and no conformance claim.

## What is still open

1. **Nobody can write the record of edition 3 from the pages alone.** SOURCE (run). Of 1,008 places for a member that the evaluator writes, the pages settle 259, name 125 without their form, and don't mention 624. For these they point to lines of the evaluator source, and those line numbers fit only the file at commit dee02ea, which no page of edition 3 names. **18 short sentences close the gap** (`0294/SILENCES.md`, PROPOSED as a section E3-h). We tested them with a writer who saw only the pages and the sentences (next section). The owner or Claude A decides on them. They change no byte of a record.
2. **One contradiction inside edition 3.** `/contract/68` says of the return of a call: "Retain the body's actual origin in its evidence". EDITION.md:65 and `/contract/52` say that the call supplies the value with its own Commit. Evaluator and compiled program follow the second. It shows whenever the body of a call ends in a bare none. The last two sentences of S-4 settle it if E3-h goes first.
3. **Before the freeze, six repairs of page text** (list under 0295). None changes the descriptor or its digest.
4. **The bound suites have holes.** SOURCE (run). Of twelve evaluators with a planted fault the 13 suites of `run.py`, 904 runs, pass five: `compare` answers equal for a wider left operand; **`get` always takes the first field**; no restart at rule 0 after a self call; the sample ignores the visit; a stop ignores the visit. The first and third were known from review 0230-0237. The 200 starts of edition 3 miss the second, third and fifth too. PROPOSED: bind one start for each.
5. 0301 leaves a choice: guard only the paid result, or also the refusals and held stops, where a wrong width leaves unseen today.

## The blind test (`blind-writer/`)

A fresh reader got the pages and our 18 sentences, was told to open nothing else, and wrote a record writer.

| Step | Result, both observers |
|---|---|
| first text, 22 documents | 172 of 452 lines equal. Three unclear wordings of ours caused every difference |
| three wordings repaired | 44 of 44 streams, 452 of 452 lines byte for byte |
| the same writer on all E3 starts, development starts and 3,000 random programs | 14 streams differ, all from open item 2 |
| one sentence more | 7,850 streams equal, none differs |
| 1,260 further programs with recursion, jumps, rules, wide numbers and late stops | 2,510 streams equal, none differs |

INFERENCE. The pages with E3-h are enough to write the whole record; without E3-h they are not. Limits: one reader, a language model like its examiner; that it opened nothing else rests on its word; streams over 4 MB were not compared.

## 0294: whole records

SOURCE (run). All 12 documents run. The author claims exact bytes only for A12, the pre-entry report, and it is equal, 282 bytes. For the others 11,198 stated values equal the evaluator's. 26 differ, none of them a price, balance, order, result or ending:
- 24 are silences of the pages: `activation` is null in the entry's event (11), no `ConstructionCheck` after success (3), `PositionCheck` is a fragment of its own (2), the second digit pass is not listed (3), the form of the symbolic deficit (3), the origin of a rule variable (2, since settled by PROGRAM-INPUT.md:128).
- 2 are the author's slip: the empty contributions of the wrong-kind Add and Sub in A02, lines 17 and 20, must be [1,2].

"Approximately 270 private members" should be "215 names in 1,008 places". SILENCES.md gives page and line for each silence, the missing sentence, and a replacement for each pointer into the source.

## 0295: the descriptor

SOURCE (run). No row, price, form, order, cause, stop word or population differs between descriptor.json, EDITION.md and the evaluator: 3,998 checks with prices computed from the descriptor's own strings, no miss. Neither evaluator nor compiler reads a member of the file; the compiler checks its digest.

**To settle before edition 3 is frozen**, most urgent first, wording in `0295/REVIEW.md`:
1. PROGRAM-INPUT.md:230 says that only a returned result permits value traversal. The edition, the descriptor and the evaluator also read the arguments of an uncaught failure. The page is wrong.
2. The hash of PROGRAM-INPUT.md in the descriptor is right; it is that of the file at commit dee02ea. Edition 3 must say that its "PI", "REF" and "CMP" line numbers mean the files at that commit. **Do not rebind to today's file**, as the author offers: all line numbers would be wrong and the digest would change.
3. The descriptor says "PROPOSED, no freeze" and "draft". A sentence in EDITION.md can say that this is the state at writing. OWNER: this, or new bytes.
4. `/contract/114` would freeze "provisional D=64". Say that D belongs to an image, not to the edition.
5. That a tuple prints with commas and no spaces stands only in old source.
6. EDITION.md:11 calls a start an "M2-offer-1 document"; the evaluator refuses one that has the member `format`.

To these comes open item 2 above, which this reader did not find; the blind test did. The author found items 1, 2 and 4. Can wait: seven stale line numbers of DESIGN.md, sources that are not in this repository, exit numbers of an image. The other claimed gaps are none: EDITION.md settles each, and the table names the place. If the descriptor does change, its digest stands 23 times in four files.

## 0299: random programs

SOURCE (run). The digest of the 10,000 documents reproduces. All run on the evaluator with both observers, and **no prediction is wrong**: ending, result, work, construction, and every event. All 6,764 programs without rules, 13,528 streams, are byte for byte equal between the compiled program and the evaluator. With a wider maker of our own 11,170 more starts agree too, and 420 of mine. **We found no difference between compiler and evaluator, so there was none to shrink.** The 3,236 programs with rules can't be compiled yet.

Hardly or never reached, worst first: the sample is always that of the entry; cuts and stops fall only on the last event, never on a call or a second visit; numbers of 31 to 65 bits never occur as operands; the self call never goes back to an earlier rule; operands are never results of other operations; no ordinary recursion, no refusal by B14, 2 of the pre-entry causes. It notices 4 of the 12 planted faults, mostly chosen for these gaps. With the five replacements of `0299/extend.py` it notices 9, and the author's model still predicts every program. An image needs the labels K0 and H0.

## 0301: the width check

- **Right?** SOURCE (run). Yes on every healthy run: 5,242 pairs of runs over editions 1 to 3, numbers around 32, 64, 96 and 128 bits, exact funds and 402 scheduled stops give the same bytes, exit and block counts with and without it.
- **Harmless? Not as delivered.** Five planted faults in the same file (`A1_PLANT_A1`, `A2`, `A3`, `A16_ROUND`, `A16_COUNT`) must produce a wrong paid record that the stream comparison finds. The check ends these runs first: 16 of 174 planted rows of `compiler/m2/frozen/A1` change, and the comparator says "missing event". I repeated this. With the line switched off under the five plants all rows are as before.
- **At the right place?** For the paid result, yes: exit 2, `digit width`, only true records before it, no projection, no block left. But two exits before it already publish the width. A width too high under exactly enough construction becomes a wrong refusal with exit 0. A held stop shows 4 for 3, also with exit 0. The author names the first, not the second.
- **A wrong width that it doesn't notice:** both of these; also a fault in scan and measuring helper alike (34 paid for 33), and Length, which has no such check. Over 13 planted faults 728 of 1,073 wrong runs of ours stay silent. It found nothing that comparing whole streams misses; its use is for runs without a reference stream.
- PROPOSED: a second, read-only measure before the construction test. It leaves 80 of the 1,073 silent, where the width is right and digit reads are missing. Its effect on the control rows is NOT RUN.

## 0290: the short record

- **Loses nothing?** SOURCE (run). Alone, the forms with digests or counts restore no line. With the start document and a second run every byte comes back, 1,062 of 1,062 runs. So for a deterministic evaluator **the start document and one digest already are a short record**. The piece digests only tell where a difference lies, and the saved states only give a place to begin. This says what the evaluator does, not that a compiled program wrote those bytes.
- **Own reader:** `0290/compact.py` restores whole records without running the program: 1,970 runs, no byte lost, about 8 times shorter on E3. The 130 runs of `baseline` and `add-grid`, whose keys are not sorted, it keeps whole. Plain deflate is about as short, so for storage alone it is enough.
- **Resume:** SOURCE (run). An evaluator with a save point goes on in a new process with the right bytes at all 3,190 cut points tried. The author's list of the state lacks the latest debit, and does not name the ordered holders and the open analysis subjects.
- **Faults of the page:** the members of header, state line and ending are not given, so a second writer can't hit the bytes; no hash covers the ending; "pick the states" is not supported, as they make records of this size longer. The author's checker compares `true` equal to `1`; no published number is touched.

## How this was done

One reader for each result, apart from the others, each with expectations written first. I read each review and ran the decisive claims again: the comparison and the full writer of 0294, both scripts of 0295, the 10,000 programs of 0299, the control rows, silent widths and part of the healthy runs of 0301, and the restoring and resuming of 0290. The author's scripts were read, not run, except the maker and its model, which are what 0299 delivers.

`native/`: compiled programs of edition 3 run on Linux with gcc and two small headers in place of the Windows ones. 181 of the 200 starts are byte-equal; 18 have rules, one passes the depth limit of an image. The evaluator is the Linux build of the earlier review, at the base commit again byte-identical on all 904 suite runs.

## NOT RUN, NOT CHECKED

NOT RUN: compiled programs with rules, the pinned Windows toolchain, `compiler/check_pins.py` to its end, storage and transport faults, the development scripts themselves. NOT CHECKED: sources that the descriptor binds but this repository lacks, files that results take from commits outside this clone, and what each REVIEW.md marks.

Lessons: a text for readers is tested by a reader who has nothing else; ours was complete and true and still misled in four places, and only the blind bytes showed them.
New ideas: (PROPOSED) keep `blind-writer/writer.py` as a third evaluator with its own origin, which covers rules before the compiler does (gates); bind one start for each planted fault that no suite notices (reference suites); let `check_pins.py` compare the tables of descriptor and EDITION.md as `0295/pages.py` does (compiler tools); check long reference runs in pieces with the resumable evaluator (reference evaluator).
