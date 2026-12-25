# Its ends, and faults planted

SOURCE, run here on Linux. Each row but the last two is in the kept test `compiler/run_note_test.py` ([its output](results/run-note-test.txt)).

| End | What it says | Exit |
|---|---|---:|
| an answer | `an answer`, the answer, price and what is left | 5 |
| allowance too small, either one | `no answer: not enough construction for the step d.s, visit 1. It costs 1 more than was left, and wasn't paid` | 5 |
| a price that nobody works out | `… It costs more than was left, and wasn't paid` | 5 |
| a planned stop, three kinds | `no answer: cut off because the start says so, under the hold at d.s, visit 1` | 5 |
| a fault in the start | `no answer: not begun, because of a fault in the start: missing-required-grant` | 5 |
| the document is refused | `no answer: the document is refused, nothing was run` | 2 |
| the same, edition 3 | `NONE. … It refused the document or met a fault of its own; a program of edition 3 doesn't say which` | 3 |
| too many open calls | `NONE. … stack guard at d.c, visit 3436: too many calls were open at once` | 3 |
| no more storage | `NONE. …: there was no more storage` | 3 |
| a number too long for the program | `NONE. …: a number or a value grew too long for this program` | 3 |
| too slow; killed from outside | `NONE. …`, with the time or the signal | 3 |
| the program can't write its last lines (`/dev/full`) | it ends with 3, not 5 | 3 |
| no room on the disk to compile | `NOT COMPILED`, no note | 3 |
| the program is gone | `NOT RUN, so there is no note` | 3 |
| the screen is full | the note stands whole in its file | 5 |
| no start, compiler or folder for the note; a note is there already; a wrong word | one plain sentence, nothing compiled | 1 |
| the command is ended | its program ends too, no note | 143 |
| `check`: a file is missing, the list can't be kept, the verdict can't be printed | nothing was compared | 3 |
| the compiler doesn't take the start, as rules that may not fit (`unmatched.json`) | `NOT COMPILED, so there is no note` | 3 |
| the disk is full just when the note is written | `NO NOTE: it could not be written` | 3, read only, NOT RUN |

**So "no rule fits" has words in the command that no compiled program can bring out today.** They are NOT RUN.

## Sixteen faults of mine

[All sixteen are seen by the kept test, and the clean tree passes](results/faults.txt). Those that I think nobody would look for:

- the line of a `let`, or of a search among rules, still goes out (5, 6): only a program with such a step shows it;
- the note names a limit one too high (8): the maker and the check read the same file, so only a run up to the limit shows it;
- only the first 4,000 bytes of the program's words are read (9), as `linux-compile.py` does for good reason: an answer of 6,021 digits shows it;
- a line of the record that comes in two parts loses its first (10);
- **construction left is counted from the work allowed (11)**: `run` and `check` share the function, so the two agree. My first version let it pass.

**One more came out of the trial itself:** fault 5 was once also "seen" by a check that has nothing to do with it. That was no accident of the machine but a race in the command, mended ([02](02-review.md)).

Lesson from the setting up: twice all faults were "seen" and so was the clean tree. The copy was at fault. Without that control I would have reported a success.

## What a note can never notice

Two such faults, [planted](results/never.txt): the note's test passes with both.

| Fault | The list |
|---|---|
| each value formed gets a wrong name | shows it: `DIFFERENT` |
| the program is asked for `ordinary` though the note says `linked-exact` | the two differ only in the record, so the note's word can't be checked |

And by the same reason (INFERENCE):

- two steps in the wrong order, or one done in place of another at the same price;
- two wrong prices that cancel out;
- a wrong answer or price. **The note alone shows none of these**; `check` does, since it asks the evaluator;
- a fault that the evaluator shares;
- that the run took place: anybody can type a note and its last line.
