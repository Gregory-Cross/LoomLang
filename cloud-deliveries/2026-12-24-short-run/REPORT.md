# A run without its list, as a finished proposal

**For the owner: [OWNER.md](OWNER.md), half a page with one question.** PROPOSED throughout; nothing is decided, no edition is changed.

## Verdicts

1. **Worth having: yes, as a tool of ours and no part of the language**, if the list stays the normal form. It is 30 to 50 times faster than a compiled run with its record (the graph on 42 points: 1.0 s in place of 41.8), and it is good for trying many candidates before making the record of a few.
2. **What it is:** it is carried out like a run and counts like a claim. DESIGN §15.9 calls lines, start and run sheet together a *run record*; without the lines there is none. So the output is a **note**, a word that DESIGN §4.1 has already: "A note is not evidence".
3. **It stands wholly beside edition 4.** No sentence changes, because the program ends with exit 5 and writes nothing on standard output. Edition 4's own judge calls all 1,307 such runs that owe a record incomplete, never a match ([03](03-edition.md)).
4. **Patch 1, [1-run-note.patch](patches/1-run-note.patch): GO on Linux after somebody else has read it.** About 95 lines in the runtime and the build, 212 in the command. All 761 programs with a record stay the same file. All 1,516 notes that claim an ending hold.
5. **The trial's second idea is right, its one line isn't.** It breaks a rule of editions 3 and 4 and writes wrong output when storage runs out. **Patch 2, [2-format-once.patch](patches/2-format-once.patch), does it safely: 13 to 45 % less time at the same bytes. GO on Linux after a second reader**, also if the owner says no to the note ([07](07-once.md)).
6. **The argument against it** is not refuted. The default and the exit answer it better than words can ([08](08-reader.md)).

## Still open

1. **The owner's yes or no** to the note. Patch 2 changes no output and doesn't need that question.
2. **Nobody but me has read either patch.** The checks are mine too.
3. **The new wording of the note has no reader.** One reader read the first wording; I changed it after that.
4. **A wrong list with the right end isn't noticed** by a note. A planted wrong name changed 20 of 102 records and no note. This can't be mended.
5. **The settling costs the evaluator's time**, 2.5 minutes for the graph. The compiled program with its record would take 42 s, or 30 with patch 2, but shares its C runtime with the program that made the note. The command offers only the evaluator.
6. The command has its own few lines for compiling on Linux. If `linux-compile.py` is installed, the two should share them.
7. Patch 1 brings no kept test. [ends.py](checks/ends.py) could become one.

## NOT RUN

Windows, the pinned compiler, launcher and gate; `check_pins.py`, which stops as INCOMPLETE on Linux with and without the patches (I found no digest of a changed file in `compiler/`, `reference/` or `docs/`); the team's tests that plant a failure at a certain growth of a line; clang; the ending "no rule fits", since such programs don't compile yet; killing the command itself.

## Where things are

| Task | File |
|---|---|
| 1 what it must say, pushed before I opened the trial | [01-first.md](01-first.md) |
| 2 the form, every ending | [02-form.md](02-form.md), [example.note](results/example.note) |
| 3 edition 4 | [03-edition.md](03-edition.md) |
| 4, 5 the patch and the command `compiler/run-note.py` | [patches](patches) |
| 5, 6 faults, all starts, ten long runs | [06-measured.md](06-measured.md) |
| 7 each line once | [07-once.md](07-once.md) |
| 8 the argument and the readers | [08-reader.md](08-reader.md), [OWNER.md](OWNER.md) |

**Planned stops and too little allowance:** the note names site and visit, and for an allowance how much was missing. That was the trial's gap: it gave only "work" or the cause.

**Both patches** apply to the base in either order and give the same tree. Of the kept tests that run on Linux I ran twelve with both patches in and without: ten end with 0 either way, `plan_runs` also with its two arguments, `bundle_files` needs Windows' compiler.

Where my first page was wrong: it wanted a count of the values made. I left it out; the count of paid steps does the same work.

Lessons: ask old editions too when a flag has two meanings: `controlled` meant "the start ordered it" or "the limit on open calls", and only a test in edition 3 showed that my note told the second as the first. And an inference of the kind "this can't change the old programs" costs one minute to test; mine was wrong (results in 07-once.md).
New ideas: PROPOSED · refuse each request for storage in turn as a standing check of every change to the runtime (checks/short.py; compiler/m2/development) · the member `start_context` is the same in every line and is formatted anew each time: keep its text once per run, for a further saving (a1_records.c) · a search tool that makes notes for many inputs and records for the few that matter (SkeinLab) · take the first two lines of the note as the pattern for any output of ours that claims and doesn't show (visitors' pages)
