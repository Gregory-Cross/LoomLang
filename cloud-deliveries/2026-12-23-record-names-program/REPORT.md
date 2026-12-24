# Which program and input does a record belong to?

| Question | Verdict |
|---|---|
| Should edition 4's record name its program and input? | **No.** The lines stay as they are. One paragraph on the page (patch 15), and a file beside the record, the run sheet (patch 16) |
| Does edition 3 break the decided sentence of DESIGN 15.9? | **Its page doesn't**, if a run record is all the evidence of a run: E3-e, decided, puts program, input and build on receipts. A single run without a receipt does fall short of the sentence. No text settles the word |
| Can one tell the start from the lines? | **No.** Inputs 5 and 3,000,000, or programs with `add` and `mul` in a branch not taken, give the same bytes |
| Can a compiled program name its program honestly? | **Not today.** It compares two digests that it was given. With a changed literal in the offer, "always 7" answered 8 under the old digest |
| Is a delay of the freeze worth it? | For the paragraph, yes: it needs one reader. For digests inside the lines, no |

**Still open**
1. **The owner's two answers**, [OWNER.md](OWNER.md): the paragraph, and what "run record" means.
2. **Somebody else has to read patches 15 and 16.** I wrote both. A reader who knew only the pages found one false sentence and five that needed other words in my first text of 15. I rewrote it, and nobody has read the new text blind.
3. **Patch 15 changes the page's digest** to `ed2fc77b9c1a0d1d02bd010e66ff8ab3639375d80850ff6d903eecb9126b985e`, which row 2 of DAY.md must then name ([PLACES.md](PLACES.md)).
4. **Main has moved** to `fb5279fe` and has the comparer for long runs now, so the series of edition 4 has to be fitted first. I didn't do that. Patch 16 applies to that main as it is.
5. Compiled programs get no run sheet yet: about 30 lines in two files. That an image should check its literals is a finding for the compiler, whatever the owner decides.

Statements here are INFERENCE from my own runs on Linux (OCaml 4.14.1, gcc), unless marked.

## What is here

| File | What |
|---|---|
| [OWNER.md](OWNER.md) | one page in plain words |
| [CHOICE.md](CHOICE.md) | the choice and its strongest objection, pushed before anything was built |
| [ANSWERS.md](ANSWERS.md) | the texts word for word, both readings, eight uses, seven answers with bytes and cost, what an image may write, who has to be trusted |
| [PLACES.md](PLACES.md) | places in the compiler with estimates, and how to install |
| [patches/](patches) | 15: the paragraph. 16: `run_sheet.py`, its page, RECORD.md, and `linux-quickstart.py`, which now leaves start and sheet beside the record |
| [runs/](runs) | ten documents, each with start, record and sheet |
| [second/](second) | the second program |
| [checks/](checks) | the scripts of the tables below |

**The records of the ten documents did not change**, which is the point of the choice. New is `run.json` beside each. The evaluator itself isn't changed either: patch 16 changes the script that starts it.

## What ran

| What | Result |
|---|---|
| `twins.py`: four pairs of different starts, and a control | four times the same bytes; the control differs |
| `image_claims.py`: a real compiled program with five offers | as in ANSWERS.md, part 4. A wrong digest is refused |
| `names.py`: 552 starts rewritten in a canonical form | 549 give the same record, 2 have no such form, **1 gives another answer**: a wrong document becomes a right one |
| `ten.py`: the ten runs | nine are the frozen answers of edition 4. The tenth, MixA, is a start of edition 3, and `a1_case.json` names the same digest |
| `agree.sh`: second program, in JavaScript, written by a subagent from the page alone | 10 of 10 sheets the same, and one of a run ended by a signal. A planted byte gives another sheet |
| `planted.py`: 11 faults in a folder | as expected: 8 noticed without a run, 10 with one. **A false digest of the build is never noticed**, and the page says so |
| set of edition 4 with both patches | 1,104 of 1,104 |
| the 13 quick tests of INSTALL 1 to 14 | all exit 0 |
| `check_pages.py`: every command on the visitor pages | 86 as printed, 0 not |
| the fourteen patches with 15 and 16, in a fresh clone | the same tree as the tested one |

`image_claims.py` uses `both.py` and `shim/` of `claude/cloud-2026-12-23-review-of-compiled-seven`: Linux gcc, with stand-ins for a few Windows calls.

## NOT RUN

- Anything on Windows. `run_sheet.py` was only run on Linux. `check_pins.py` stops here at the compiler, which is another one than the pinned one.
- The compiled set of edition 4 and the drawn starts: no byte of runtime, compiler or evaluator changed.
- Answers 1 to 3 inside the lines. Their costs in lines are estimates; the sizes of the records are worked out from the stored ones.
- The sheet with a very long record.

Lessons: before you add a name to a thing, look for two different things that would get the same one, and for one thing that would get two; ten lines of script showed here that records don't determine their starts, and that a canonical form can turn a wrong document into a right one (checks/twins.py, checks/names.py).
New ideas: (1) an image checks its literals against constants of its own (compiler, PLACES.md); (2) the test set could hold a pair of different starts with one record, so that nobody builds a tool on the opposite (tests of the next edition); (3) call the stream "lines" and keep "run record" for the whole evidence, in every new page (DESIGN 15.9 and the guides); (4) the launcher's receipt and the run sheet could share one small format (launcher).
