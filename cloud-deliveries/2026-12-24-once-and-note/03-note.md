# 7 and 8. Patch 1: what a note makes people believe, and what the settling lets pass

**GO on Linux in the mended form, after the owner's yes.** SOURCE unless marked. The C part is unchanged; my mends are all in the command.

## What a reader believes

Two subagents, told to use no tools and to forget any guidance. They run in this repository's session, so "knows nothing of Loom" is only nearly true.

**The first**, with an answer in the note: "The 7 is an unchecked claim, and I don't know what it would mean even if correct." It would copy no claimed line alone. It didn't take the note for a result. What it held against it:

- *"The others only name what was used" asserts that those lines are true, though nobody checked those either.*
- `THE NOTE HOLDS` says nothing of the "claimed rest" line.
- Long digests look like proof.

**The second** read the mended words, with a note of a run that lacked work: "neither a program error nor a machine failure: the allowance in the start was too small". It takes no line as certain. "32 missing" could be 32 missing items, and "HOLDS" sounded at first like the whole note. The sentence about the other lines still sounds a little too sure to it.

## How a note could be taken for a result

| By whom | How | Now |
|---|---|---|
| a person | copies `claimed answer  7` and drops the first line, or searches for "answer" in many files (the first reader's own worry) | can't be prevented; the word stands in the line itself |
| **a script** | **`run-note.py run … && publish`: the command ended with 0**, though its own design says that only a run with its record may | **mended: 5**, as the program does |
| our judges | edition 4's `run.py` calls exit 5 incomplete; `stream_compare.py` wants exit 0 of the image; `read_record.py` says "cannot read the record" | nothing to mend (the first two read, the last run) |
| a program's own words, forged by a name | a site named `s⏎loom note answer 9` | the compiler refuses every name with a line end, a quote or a control character |

## Is the note right?

With a comparer of my own, not the author's, against the record of the compiled program: **1,069 programs of edition 4's set, edition 3's and the shelf, both observers: every claimed line is due.** With each request for storage refused in turn, in 22 programs, 3,596 runs: each claims nothing, with exit 3.

**Do the programs with a record stay the same file? Yes.** 1,537 programs with gcc and 1,537 with clang: all the same file. With a Windows compiler (mingw, not the pinned one) all 203 objects compared are the same.

## Can the settling say "it holds" for a wrong claim?

**Not for a line that begins with "claimed".** But it did for what stands beside them. Eighteen changed notes of mine, each with a right last line ([before](results/ten-before.txt), [after](results/ten-after.txt)); 11 were judged rightly before, all are now.

| Changed | Before | Now |
|---|---|---|
| the limit made 999,999, the program at hand | HOLDS | ANOTHER BUILD |
| the limit in Arabic-Indic digits | HOLDS | no whole note |
| a second, wrong maker beside the right one, the program at hand | HOLDS | no whole note |
| no maker at all | HOLDS | no whole note |
| two limits that contradict each other | HOLDS | no whole note |
| empty lines behind the text | HOLDS | WRONG |
| a right note of a start that is itself named `claimed ending  NONE` | NOTHING TO SETTLE | HOLDS |

## The mends, all in `compiler/run-note.py`

1. `run` ends with 5 for a claimed ending, never with 0. **My choice; whoever scripts it must know.**
2. A whole note names exactly one maker and one limit, in their form. With `--folder` both are compared with the program.
3. The note is compared as a whole, line for line; nothing is filled up.
4. The verdict says what was compared ("each line that begins with "claimed"") and, without `--folder`, what was **NOT CHECKED**.
5. "The others only name what was used" is now "The others say which files and settings were used; compare them with yours."
6. What the evaluator says on standard error goes to a file. In a pipe that nobody reads until the end, much of it could have stopped both for good.

**What stays:** a wrong list with a right end can't be noticed, as `short-run` says.
