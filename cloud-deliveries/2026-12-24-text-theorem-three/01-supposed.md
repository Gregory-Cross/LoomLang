# 1. What I would suppose, written before opening the version's Lean files

Written 2026-12-24T18:23:22Z. SOURCE for this: `a1_runtime.c`, `a1_analysis.h`, `a1_case.h`, `a1.h`, `child.c` at 8ba9ad83, one text of the emitter, and of the delivery before its REPORT, 03, 04 and 05. **Not opened yet: `Assumed.lean`, `CText.lean`, `Source.lean`, 01 and 02.**

## Of C and the machine

1. The compiler takes the text. (A text can be too large for it; C promises only 127 blocks in one another, and an `else if` is one more each time.)
2. `root` does its lines in order. `if(!f(..)) goto stop;` goes on exactly if f gives true.
3. After `stop:` the loop goes from the last cell to cell 0, `cleanup` true.
4. The stack can be too small: then the process is killed by a signal. **It says nothing then**: no exit code of its own, no word on stderr.
5. The static arrays begin as zeros, one process makes one run.

## Of the runtime

6. `m1_program_run` starts `root` only if `valid` holds, the offer is this image's, the catalogue has the literals and the input, and there is no ground for a report. A **report also ends with exit 0** and isn't a run; the statement must set it apart.
7. `a1_step(i)`: counts the visit under the *first* copy; takes the operands at `args`, checks the schedule, then work, then construction, then the hold, writes one line, fills `dest` with a block and pays. True exactly if paid and no stop after it.
8. It wants: `dest` empty, operands full, a free row in the table of tickets. Else the run is INVALID (exit 2).
9. `a1_release`: wants a full cell unless `cleanup`. `a1_bind`: full source, empty variable, **writes a line** and so can meet a limit. `a1_move` and `a1_project`.
10. Limits, each with exit 3 and a word on stderr: a refused `malloc`, the longest line, a pipe that doesn't take a line.
11. Limits with **exit 2**: 2^62-1 visits or commits, SIZE_MAX of work. No machine reaches them.
12. A stop of the plan and "stack guard" set `controlled`, so exit 0; "memory guard" without it ends with exit 3 though its line was written.

## Where I expect a hole

- **"or the run itself says that it is incomplete" is too much**: 4 above. A killed process says nothing; whoever started it sees a signal.
- The cause of a planned stop is a free text in the offer. If a plan may say "stack guard", the *line* alone can't tell the build's limit from a plan. A statement that names this line must ask whether the plan has it.
- A supposition on `a1_step` that speaks of every state, and not of those that the lines lead to, was false before. I look whether `At` really reaches only such states, and whether it is not so narrow that nothing is said of a state that occurs (after a stop, in the loop of releases).
- `print`: a name with a sign outside plain ones; a column in the wrong place.
