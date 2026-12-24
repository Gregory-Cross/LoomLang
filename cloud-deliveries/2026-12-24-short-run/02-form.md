# The note: its form, and every way to end

PROPOSED. The words: a program made **without a record** gives a **note** at its end. Not "short record", not "receipt", not "fast mode". DESIGN §4.1 already has the word: "A note is not evidence, and no licence can cite one."

~~~text
NOT A RECORD. One program says how one run ended. Nobody has checked it.
The program kept no list of its steps, so nothing here shows where the answer or the price comes from.
This note is no evidence. The lines that begin with "claimed" can be wrong; the others only name what was used.
Work and construction are the prices of Loom, no time. What an answer means stands on the page of its program.

claimed ending  an answer
claimed answer  7
claimed price   36 work, 3 construction, for 4 paid steps
claimed rest    4 work, 2 construction, of 40 and 5 allowed

start           "mine/first"
start sha256    (64 digits), 666 bytes
program sha256  (64 digits)
prices          a3b-pair
observer        ordinary
made by sha256  (64 digits)
its limits      64 open calls at most

To make the record and compare: python3 compiler/run-note.py check THIS_NOTE START --evaluator EVALUATOR
The last line is the sha256 of all lines above it. It finds an accident, not a forger.
end of note     (64 digits)
~~~

A whole one: [example.note](results/example.note). `made by` is the digest of the compiled program. The program can't know it; the command that starts it adds it, with the digests of start and program.

| How it ends | "claimed ending" | Price, rest | Exit of the program | Exit of the command |
|---|---|---|---:|---:|
| an answer | `an answer` | yes | 5 | 0 |
| too little allowance | `stopped: work ran out at main.sum, visit 1; 1 missing`. Construction likewise. If the missing amount was never computed, the note says so | up to there | 5 | 0 |
| a stop that the start orders | `cut off because the start says so: under the hold at f.c, visit 2`, or `before the quote`, or `after the payment` | up to there | 5 | 0 |
| no rule fits | `no rule fits` | up to there | – | – (the compiler doesn't take such programs yet: NOT RUN) |
| a fault of the start before the entry | `not entered: ` and the cause | none | 5 | 0 |
| the document is refused | `the document is refused, nothing was run` | none | 2, with `refused:` as always | 2 |
| a limit of the program: open calls, storage, length of a number | `NONE. The run broke off, and this says nothing about the program: stack guard at f.c, visit 2611` | none | 3 | 3 |
| killed, crashed, too slow | `NONE. …` with the signal or the time | none | signal | 3 |
| the program's last lines are cut, or its error stream is full | `NONE. …` | none | 3 | 3 |
| the disk of the note is full | no note and no part of one, only a message | – | 5 | 3 |
| the command itself is killed | no note under its name; a file ending in `.part` may remain | – | – | NOT RUN |
| the compiler doesn't take the program | no note, only a message | – | – | 3 |

**What `check` does.** It compares the digests, makes the full record with the reference evaluator, writes anew what the note should say, and compares every line. `--record FILE` keeps the record. It answers `THE NOTE HOLDS`, `THE NOTE IS WRONG … The record holds`, `ANOTHER START`, `ANOTHER PROGRAM`, `ANOTHER BUILD`, `THIS IS NO WHOLE NOTE`, `NOTHING TO SETTLE` or `NOT SETTLED`. I avoid the word *agreement*: DESIGN §8.10 keeps it for more than this.

**What the note can't show.** Another way to the same end. I planted a fault that gives sums a wrong name in the list: 20 of 102 records differ, and **all 102 notes hold**. That is no gap to be closed; it is what is given up.
