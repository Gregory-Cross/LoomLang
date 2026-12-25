# The patch, read against my page

SOURCE (read or run here) unless marked. The patch read is `1-run-note` of `once-and-note`, in its mended form.

## The part in C and the bundler: taken unchanged

| My page asks | The patch |
|---|---|
| the same run | the functions that make a line return at once; prices, checks and order stand before or after them. The answer comes from the same walk with the same limits |
| the list unasked | one argument, `note=True`, gives `LOOM_NOTE`. I looked for variables of the surroundings that could: there is none, and the kept test now sets `LOOM_NOTE` and `CFLAGS` while it makes a program with its list |
| no byte differs with the list | shown below |
| never 0 | 5. **On my page I had written 0 for a result. I was wrong:** for edition 4, exit 0 claims a whole record |

## The command: eight faults that I saw, all mended

| Before | Now |
|---|---|
| the started program had **no bound on storage**: a loop that makes pairs held 2.7 GB after 20 s and went on | 4 GB, as `linux-compile.py` gives its own |
| when the command was ended, its program went on alone. My first mend left it running in 38 of 60 tries, if the end came just as the program started ([race.py](checks/race.py)) | the kernel ends it with the command, however that ends: 0 of 60. No note |
| a start that edition 3 refuses was told as "the run broke off" | it says that the program refused it *or* met a fault of its own, since a program of edition 3 doesn't tell them apart |
| `check` with a file that isn't there ended with a trace and exit **1, which means "the note is wrong"** | 3, nothing compared |
| a wrong word on the command line ended with 2, which means "refused" | 1 for `run`, 3 for `check` |
| a missing folder for the note was noticed only after the run | before anything is compiled |
| if the screen can't take the note (`> /dev/full`), `run` lost its own exit, though the note stood (INFERENCE from the text) | the note's own exit |
| both sides refused: "HOLDS", exit 0 | `BOTH REFUSED`, exit 3, as `linux-compile.py` treats it |

## The two kept tests and the tool

- **`run_note_test.py`** had two holes that my planted faults went through or would have: no program with a `let`, a rule or a choice, so a line that still goes out would have passed; and each start allowed 1000 of both, so work and construction could be mixed up in "left". The second went through my own first version too. It has 96 checks now, before 42.
- **`a1_once.py`** (already in the whole list, step 29): read, no fault found. NOT RUN by me.
- **`same_text.py`** looked only at units that the *old* tree has; a unit that is new would have been passed over. Mended in [tools](tools/same_text.py). It says "the same" for 13 profiles, and with a planted runtime "NOT AS EXPECTED".

## The same bytes with the list

[same-all](results/same-all.txt): for all 64 starts of the shelf and all 509 of the small set, each made by the tree before and after.

| | Same program file | Not compiled, by either | Output |
|---|---:|---:|---|
| shelf | 60 | 4 | 120 runs, all the evaluator's record |
| small set | 384 | 125 | 766 runs as `expected.tsv` says, 2 stopped at a limit of the build |

With a planted fault in the runtime the check says "NOT AS DUE".

## The notes themselves

[notes-all](results/notes-all.txt): for the same starts, each claimed line spelled anew from the record alone, by a comparer that takes nothing from `run-note.py`. **Every line is due.** With a planted fault: 737 wrong ([controls](results/controls.txt)).

## The command by itself, and shorter

It compiles through `linux-compile.py`: its own copy is gone, clang works too, and both share the checks before compiling and the bound on storage. `run` needs neither evaluator nor git. That saved some 25 lines, and the mends above took most of them back: 242 lines, before 243.

## The words

| Stumbled on | Now |
|---|---|
| "32 missing" | "not enough work for the step d.s, visit 1. It costs 32 more than was left, and wasn't paid" |
| "THE NOTE HOLDS" | "SAME END: the evaluator ran this start too, and each line that begins with "claimed" is what its record says. No step was compared: the note has none." |

**Two readers**, subagents told to judge the text alone. They run in this repository's session, so "knows nothing of Loom" is only nearly true. The first got a note with digests that I had made up, and noticed that; the second a real one.

- *May believe:* only that the note asserts it. Both added the sums up and said that this shows consistency, not truth.
- *After SAME END:* that ending, price and rest are the same, "whether the 51 steps or their charges are right" still open.
- *Would cite it?* No: get the list first.
- *Changed after the first:* "work ran out" though 23 was left; "rest", which can mean a pause; "no time", read as a slip; "on request", by whom?
- *Changed after the second:* "the program itself says" sounded sure; "made by", of what?; "no forgery", read as "there is none". It also held that only the claimed lines seemed doubtful; the head now says "in none of its lines". **Nobody has read these last changes.** Two notes: [an answer](results/example-answer.note), [a stop](results/example-stop.note).
