# Trials on edition 4's real runtime

Written 2026-12-24T23:33:51Z. SOURCE, run here: main 9100b7f1 with patches 1 to 12, production flags, Linux, gcc and where named clang -O2.
`lab.py`, `trial.c`, `trial.h`, `faults.py`, `edge.py`, `batch.py` are those of text-theorem-five, changed: the search of rules is predicted, a driver's old cells are compared without opening their blocks. The folder must lie beside the trees `e3` and `e4`.
Again: `TREE=e4 python3 rules.py shelf|set|own|grants|plans|limits`, `hands.py runs|grants|plans`, `stale.py`, `notice.py silent|wrong|tables|room`, `asan.py`, `begins.py`, `own.py K/2`, `faults.py`, `faultm.py`.

## 1. "Or the runtime notices": is there a case that nobody notices?

**No.** Read in the C text: what each way out with false (or below 0) sets.

| Function | Way out | Sets |
|---|---|---|
| `a1_open` | table of places, table of sets | `fault` |
| `a1_receive` | entered for another call | `fault` |
| `a1_return` | set closed (`landing`), `owner` | `fault` |
| `a1_jump` | set closed, `owner`, argument's producer | `fault` |
| `a1_hand` | set closed, handed twice, `owner`, producer | `fault` |
| `a1_bind` | `owner`, full cell | `fault` |
| | its line | `resource` or `transport_stop` |
| `a1_enter` | table of subjects, visit's limit | `fault` |
| | its line | `resource` or `transport_stop` |
| `a1_select`, `a1_match` | subject, `owner`, no path or rule, full cell, ticket table | `fault` |
| | their line | `resource` or `transport_stop` |
| `a1_release` | empty cell without `cleanup`, `owner`, broken count | `fault` |
| `a1_step`, `a1_tail` | breach of the account, table, counter | `fault` |
| | limit of the build, room for a line | `resource` |
| | not paid, or stopped behind the payment | `stop` and `cause`; the guard and lack of storage without `controlled`, so exit 3 |

**And there is a second net:** a function that gives up *without a word* still ends the run with exit 2, nearly always "missing projection owner": the root then projects a run that neither stopped nor has a value.

| Experiment | Runs | Exit 0 with another record |
|---|---|---|
| 13 functions give up silently once, at the 1st, 2nd, 3rd, 7th call | 832; it happened in 463, all 463 exit 2 | 0 |
| each table smaller, also at 63 frames (`sum` of 61) and where the emitter's number is reached | 533; too small in 38, all exit 2 | 0 |
| the driver's array too small, gcc and clang, -O0 and -O2, with and without the stack protector | 138: killed or exit 2 | 0 |
| **the function gives true and the state is wrong** (22 faults) | 352 | **75** |

The last row is what the sentences themselves carry. Nobody notices: arguments exchanged at a jump, a hand-over or an entry; another visit or ordinal of the origin; one unit of work too much or too little; another rule, exchanged variables, the argument in place of its payload.
Noticed (exit 2): a value in the wrong cell, another origin at a hand-over, another row handed over, a set closed too early.

The array that is too small is no case of "notices": it is a write past an array. The address sanitizer reports it in all 14 texts tried, first in `a1_receive` or `a1_hand`, and is silent on the 8 unchanged ones. That it never ended with exit 0 is luck of the layout. So the check of the room in `driven` is needed.

## 2. Handing over

No violation in 4,017 runs and some 3.7 million checks of whole states (hands.py: runs, W 0 to 119, every plan at every call; clang -O2 for the plans): `c_follow`, `r_receive`, `At.over` hold for a driver inside a callee of a driver, a ring of three definitions, a hand-over inside a `let` and a choice, refusals of work and all three stops at the tail call.

**`r_hand` as it stood says too much.** Behind the arguments the array is not empty:

| Hand-overs in 108 programs | 615 |
|---|---|
| the array has no place behind the arguments | 442 |
| it has, and an OLD CELL lies there | **171** |
| it has, and it is empty | 2 |

The block of such a cell can be freed already (my harness crashed on one). **Nobody reads it:** with a poison cell written into each of these places all 108 programs gave the same exit and bytes; poison in the last argument too is noticed in all 65 programs in which a call was handed over. In the C text only `a1_receive` reads the array, one place for each parameter.

## 3. When a run begins

One image (`sum`), 758 offers: each ground alone, all pairs, threes, some 30 errors of a document, harmless changes, each for both observers, against a model written from the page. **No difference.**

- **Exit 0 means: a run, whose last line is the only one with `"kind":"public-projection"`; or a report, whose ONLY line has `"kind":"pre-entry"`.** Nothing else in 758 offers, in 400 runs of 200 of the set's documents as images, and in the 1,425 frozen records with exit 0 (1,362 runs, 63 reports).
- No start without a ground was reported, none with a ground ran. Two grounds: exit 2.
- With `ordinary` the selection isn't looked at: a bad one runs.
- A fault in the input's value is no ground if the handle isn't admitted. A literal beyond its choice counts once for each site.
- The words can't be forged: a string of a document has no quotation mark, backslash or line break (exit 2). Names with the words `pre-entry` and `public-projection` run as others.
- W 0 is no missing grant: a run of one refused event.
- A program with a ground of its own has an image without functions. It can only report.

One document of the set ended with exit 3 where the frozen record has a run (`far-shl-5-65b-64.5-0`, a limit of the build).

## 4. Rules

`a1_match` against a matcher of the harness's own, which knows only the table of heads: **no violation**, 11,429 searches with an answer in 8,517 runs besides the limits; the search's lines counted in the output are as many as the searches. 72 of 72 frozen records of the set's programs with rules that have an image are equal byte for byte.
It gives the first rule that fits, fills exactly the head's cells with the payloads in the parameters' order, sends one line, and changes nothing else: no balance, visit, prefix, activation, other cell. Reached by entry, jump and hand-over; two and three constructors deep; `con0`, also against a payload that isn't empty; places without a variable; shared cells.

| Below 0 | Exit | Moved |
|---|---|---|
| ticket table full | 2 | nothing |
| the line is longer than a record may be | 3 | nothing |
| the output is full at that line | 3 | nothing |

What the emitter writes: [RULES.md](RULES.md), `rules-two`, `rules-jump`.

## Planted faults

34 of 34 (faults.py, gcc and clang), 19 of 19 for rules and hand-overs (faultm.py), 6 of 6 for begins.py, poison: all seen.
At first "con0 takes any payload" was not seen: my inputs had no `none` with a payload. Three inputs more, then it was.

## NOT RUN

Windows and the pinned compiler; the development mode; -O2 for the runtime's own files; failed storage in `a1_match`; a program with rules that may match nothing (it has no image: 6 of the set's); reports and refusals on more than one image but for the set's own.
