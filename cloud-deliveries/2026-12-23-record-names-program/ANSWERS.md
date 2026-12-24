# The answers, one by one

SOURCE marks a text or a run that anybody can repeat, INFERENCE what follows from it, PROPOSED what nobody has decided. Lines of DESIGN.md and EDITION.md are those of main `4f07c55f`. *Edition 4* is that commit with the fourteen patches of `5da7882b`. "The lines" are the stream of JSON lines that a build writes. The *start* is the start document: program, input, grant and labels in one JSON text.

## 1. What the texts say

| Text | Words | Standing |
|---|---|---|
| DESIGN 15.9, line 1944 | "Every run record holds the program, the input, the output, the fuel and the build; a run that uses sequences records more (§17.3)." | **decided** |
| the same line | "Run records also bind the complete hash, canonical-byte and meter descriptor, separately from the executing build; no complete wire form of a record is supplied." | proposed |
| 15.9, next paragraph | "Record the program and entry, admitted input and starting state, the executing build, and the complete canonical, hash and meter descriptors. ... The record can refer to already bound evidence by identity." | proposed |
| 15.9, on guards | "The precise wire bytes and authentication of the record remain open." | proposed |
| 17.3, line 2116 | "The record of a new run adds to the record of §15.9, which keeps naming the build" | proposed |
| 4.1 table, line 730 | "a run record (program, input, output, step bound, the build that ran it)" | proposed |
| 5.1, line 869 | "A run record is evidence relative to the build it names until the evaluator replays it." | **decided** |
| 5.1, line 870 | "A record's claim to name a build is not authentication ... Until that is specified, a build relies only on runs it made or replayed itself." | proposed |
| 15.8, line 1942 | `hash` is SHA3-256 under the profile `sha3-256-fips202-2015-bytes-v1`. Its adoption is open, and so is its review | proposed, open |
| RULES-EVALUATOR, EV-027, EV-028, EV-031 | "Every run record holds the program that ran", "... the input of that run", "names the build that ran it", each "a necessary retained field/evidence obligation, not a complete K-12 record or replay contract" | draft |
| E3-e, first sentence | "Bind source, exact offer, conversion, descriptor, required rows, program and map identities, image, build, variant, observer, schedule and expected bytes separately on both receipts." | **decided**, frozen |
| PROGRAM-INPUT.md, on `context` | "The labels in `context` are supplied by the caller. A fixture binding must associate them with the underlying program, build, admission and descriptors." | input page of edition 3 |
| RECORD.md, lines 57 to 64 | "the record has the labels from the start, not the program, so keep the start with it" | custom: a guide, no rule |

**What the lines hold of the five things** (SOURCE, MEMBERS and runs). The output: yes, in the last line. The fuel: yes, as `grant`. The program: its label, the names of definitions and sites that ran, and the shape of what ran. The input: only its name, such as `"x"`. The build: a label that the start's author chose, `"B"` in the examples, also if another build ran.

**Reading A: the lines are the run record, and edition 3 breaks the sentence.** For it: our pages call the lines "the record of a run". The sentence says "every" and "holds". EV-027 names as excluded "that same outcome recorded with ... no program". No text in DESIGN says that a record is made of several files.

**Reading B: the run record is the whole evidence of a run, and the lines are one part.** For it: E3-e, decided and frozen, puts program, input and build on receipts, apart from the lines. The launcher does it: its receipt has the digests of the start, the offer, the image and the build (`launcher.py`, `prepared_input` and `run`). DESIGN says itself that no wire form is supplied and that a record may refer to bound evidence by identity. The list has the build in it, and no build can say truthfully what it is. And if line 870 has to warn that naming isn't proof, a name written by the build can't have been the point.

**My verdict, INFERENCE.** Reading B. Edition 3's page doesn't break the sentence. But E3-e asks for receipts only where two runs are *compared*. Whoever runs one start with the evaluator and keeps `record.jsonl` has no run record in the sense of 15.9, under either reading. That gap is real, and no edition is needed to close it. The word "record" for both things invites the mistake. This is a difference between two texts, so the owner should settle it: OWNER.md, question 2.

## 2. Who needs it

First a fact that decides most rows. **The lines don't determine the start.** SOURCE, `checks/twins.py`, runs of the evaluator:

| Two starts | Their records |
|---|---|
| "compare the input with 100", inputs 5 and 6 | the same 8,872 bytes |
| "always 7", inputs 5 and 3,000,000 | the same 3,550 bytes |
| a branch that isn't taken holds `add`, or `mul` | the same 12,509 bytes |
| with and without a definition that nobody calls | the same 3,550 bytes |
| control: "compare with 100", inputs 5 and 9 | different |

| Who | What they need | A digest in the lines | Verdict |
|---|---|---|---|
| **Gets a record by mail**, lines only | the start | says which start to ask for. Without it nothing can be checked | helps to find, not to believe |
| the same, with a start beside it | do they fit? | noticed at once if they don't. Running it again says so too, and says more | helps against mix-ups, **false comfort against a forger**, who writes the digest too |
| **Two people compare runs** | was it the same program, the same input? | yes, if program and input have digests *apart*. With one digest of the start a changed grant looks like another program | helps. With both starts at hand, comparing them is better |
| **A compiled program used by itself** | what is this image, and what did it run on? | the image can only copy or repeat (part 4) | false comfort for the program, honest for the input if it works the digest out |
| **A certificate checked after years** | the start, an evaluator of that edition, the edition's page | none of the three. A hash can be broken by then; a start that was kept can't | of little use. Keep the start |
| **A test set or a store of records** | which record goes with which start | the set has names, and SET.tsv and expected.tsv have digests | nothing gained |
| **A run of many hours** that nobody repeats | to trust it without running again | the claim of whoever wrote it, no more | **false comfort**, exactly where it is most wanted. Needs a signature or a checker |
| **A refused start** | which start was refused? | there are no lines to hold a digest | only something beside the record helps |

## 3. The answers

The example is the start of E4-i (13 divided by 3), 542 bytes with its line feed: `checks/base.json`. All digests come from `checks/names.py`. Sizes are over the 978 records that aren't empty, 17,327,050 bytes in 1,104 runs.

| | Answer | Exact bytes | Lines, rough | Longer by |
|---|---|---|---|---|
| 0 | **Nothing at all** | – | 0 | 0 |
| 1 | **Digest of the start's bytes**, in every `start_context`, in a first line or in the last | `"start_sha3_256":"<64 characters>"`. Here `36fd3702574931e621ae4cb492efb594f7610f915aa710605d52c7622d6ad7da` with SHA3-256 | evaluator 60, compiler 15, if the digest is only copied | under 5 % |
| 2 | **Two digests, program and input apart**, of a canonical form | `"names":{"input":"<64>","program":"<64>"},` | 350 in all (PLACES.md) | 7.51 % in every line, 1.33 % as a first line |
| 3 | **The whole start as the first line** | the start's bytes and LF, if it is on one line; else a rule for white space | evaluator 5, compiler: see below | 4.69 % |
| 4 | **A file beside the record**: the run sheet | RUN-SHEET.md in patch 16 | none in evaluator or image; script 90, of which the writing is under 40 | 0. One file of about 360 bytes for each run |
| 5 | **A digest as the label**: the start's author writes the program's digest into `context.program`, which every event line repeats | `"program":"loom-program-1:67dc451b..."` | 0. Works today, seen in a run | 0 to 5 % |
| 6 | **A signature** by whoever ran it, over the sheet | outside Loom | 0 | 0 |

The line counts are estimates. Only the script of answer 4 was written.

**0, nothing.** Honest, and it is what edition 3 does. The decided sentence and the word "record" stay in conflict, and a beginner's guide is the only place that warns.

**1, digest of the start.** No canonical form is needed, and `sha256sum` or the like can check it. But a compiled program can't work it out: its offer has no program and other spaces. It could only copy what it is given. White space in the start changes the name.

**2, two digests.** The only answer with which two people can say "same program, other input". It needs a canonical form. PROPOSED, as in `checks/names.py`: the text `loom-program-1`, LF, then the object {declarations, pool, program} written as MEMBERS writes a line, then LF. `pool` has what the literals and `builtin_pool` reach, each number in decimal. For the input: `loom-input-1`, LF, the object {pool, value} with what the offered label reaches, LF. Names of definitions, sites and labels stay in, since the lines show them. For the example: program `67dc451b3aa2a3038d3f8d10d97106cd3f6e0f56ffdc7e307b481321c4d3666f`, input `273f5cac2724485f7fe0517d3558df8eb1b86e0716b4fa119a8cba873f1ea417`.

SOURCE · I rewrote all 552 starts of the set in this form and ran them for `ordinary`: 549 gave the same record. Two have no such parts and are refused. **One gave another answer**: a zero written with two digits is a document error, and its canonical form is a right document. So a canonical form may be taken only of a start that was admitted. A refused start has no such name, though it needs one most. Other points that somebody would have to decide: does the order of definitions count, do labels count, are the choice of entry and the declarations part of the program? The compiler already has another form, P2-3 (`a2_subject.py`). It takes in the labels of the context and the admission map, counts positions in written order, and doesn't hold the input's value. **Two canonical forms for one thing would be one too many.** That alone speaks against doing this in a hurry.

**3, the whole start.** The only answer inside the lines that makes them enough by themselves. The evaluator has the bytes in hand. A compiled program doesn't: it would have to carry its source as a constant and put it together with the offer, which has other bytes for input and grant. It would then print a text that it doesn't obey, only claim. The first line also breaks "one line for each event, then the ending" for every reader.

**4, a file beside it.** The one who starts a build has all three things in hand: the start's bytes, the build's file, the output. So this is the only place where all five things of 15.9 can be written by somebody who has seen them. It works for edition 3, for refused starts and for any build. It can get lost.

**5, the label.** Costs nothing and works in editions 3 and 4. It is a claim by the start's author, one step further from the run than answer 1. Useful for somebody who sorts many records. Nobody checks it, so no page should ask for it.

**6, a signature.** The only one that says something about *who*. It needs keys, and a decision on whom to trust. It can be put over a sheet at any time.

**Which hash.** The design proposes SHA3-256 for Loom's own identities, and its profile isn't adopted. Inside the lines I would use nothing else, so answers 1 and 2 wait for that decision. The sheet binds files, not Loom values. For files, everything here uses SHA-256: the freezes, the descriptors, the bindings, the launcher. So the sheet does too, and names it in the member `sha256`. INFERENCE · That uses no unadopted profile and prejudges nothing.

**What a compiled program would need.** Answer 1: one more text in the offer, copied. Answer 2: the program's digest as a constant and a check of the literals (part 4), and for the input a canonical writer and SHA3-256 in C, about 120 lines more of code that has to be trusted (an estimate). Answer 3: the source as a constant. Answers 4 to 6: nothing.

**What changes for edition 4's observers and stored records.** Answers 0, 4, 5, 6: nothing. Answers 1 to 3: both observers, all 978 stored records and `expected.tsv`, the digest of MEMBERS and that of the page, both comparers, the runner's `--renamed`, and the program made from the page alone that wrote the stored records.

**Later without harm?** Yes for each. An edition's rules hold for its own profile names, and no reader of `a4-pair` meets a line of a later profile. The one loss: records of a4-pair would never have the digest inside. The sheet covers them.

## 4. What a compiled program can honestly write

SOURCE, from `a1_emit.py` (`prepare`), `a1_runtime.c` line 1980 and `live.c` line 194: the image holds the digest of its subject as a constant. The offer brings a digest too. The image compares the two and refuses if they differ. It already repeats the offer's digest in its end-of-run report, on a channel of its own.

SOURCE, `checks/image_claims.py`, with the real program "always 7", built with gcc on Linux:

| Offer | What the image does |
|---|---|
| as the compiler made it | 7, the evaluator's record byte for byte |
| another program digest | exit 2, no line |
| the input changed, digest left | 7, the same record |
| **the literal's value changed from 7 to 8 in the offer's pool, digest left** | **result 8, exit 0** |
| the label `program` changed, digest left | 7, and the lines carry the new label |

**The fourth row matters.** The subject's digest covers the literals and their values. But the image takes the values from the offer and trusts that they fit. So "always 7" said 8, under the digest of "always 7". This is no fault of edition 4, whose page speaks of starts and not of offers, and the launcher makes the offer from the start itself. But it means: **an image that compares two digests has not checked its own program.**

| It could write | True when | What it must check first |
|---|---|---|
| "the offer called me P" | always | nothing |
| "my compiler called me P" | always. That P describes this code rests on the compiler | nothing |
| "I ran program P" | the compiler is right, and the literals are P's | each literal's value against constants of its own, not only the label |
| "I ran on input v" | always, if it works out the digest from the values that it reads | nothing. It needs the hash function and a canonical writer |
| "I ran start S" | never by its own knowledge: it hasn't seen S | can't be checked inside. It could copy, and that is a claim by the launcher |
| "I am build X" | never by its own knowledge | can't be checked inside |

PROPOSED · Whatever is decided here, the check of the literals is worth having, once images are used without the launcher. About 40 lines (PLACES.md).

## 5. "This record belongs to this program and this input"

The sentence has two meanings. **(a)** The lines are what the edition's rules give for this start. That is mathematics: true or false for ever, whoever wrote the lines. It can be true of several starts at once. **(b)** The lines were written by a run of this start. That is history. No file can prove it.

| Answer | When is (a) shown? | When is (b) shown? | Whom to trust for (a), and for (b) |
|---|---|---|---|
| 0 nothing | if you have the start and run it again | never | your evaluator; whoever gave you the pair |
| 1, 2 digests in the lines | not by the digest. By running again | if the build is honest and the lines weren't changed | your evaluator; build, sender, hash |
| 3 whole start | by running again, and now you surely have a start | the same | the same |
| 4 sheet | by running again | if whoever wrote the sheet is honest | your evaluator and the hash; the writer of the sheet, not the build |
| 5 label | by running again | if the start's author is honest *and* the build | the most people of all |
| 6 signature | by running again | if the signer is honest and the key is safe | the signer |

INFERENCE · No answer moves (a) by an inch: it always needs the start and a second run, or a checker of whole records, which isn't in this repository yet. The answers differ only in (b).

## 6. The choice

Answer 4, with one paragraph on edition 4's page: see CHOICE.md, also for the strongest objection. For edition 4 the paragraph is enough. The digest inside the lines belongs in a later edition, if anybody needs it.

**What would a delay of the freeze by some hours buy?** For the paragraph: that the only page which will never change says what its lines don't hold. It costs one more short text for the reader of patches 13 and 14, and a new digest of the page for row 2 of DAY.md. For answer 2: nothing. Some hours aren't enough to adopt a hash, choose between two canonical forms, make 978 records anew with a program that doesn't come from us, and have all that reviewed. In a hurry, the wrong form would be frozen for ever.
