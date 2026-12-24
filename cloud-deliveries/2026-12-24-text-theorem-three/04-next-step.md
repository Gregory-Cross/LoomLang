# 4. Choices, proved

PROPOSED. [lean/](lean) is the folder `reference/lean/E3-text`; [E3-text.patch](E3-text.patch) adds it to the base 8ba9ad83 and **takes the place of the patch at 91167a78**. It needs `reference/lean/E3` only.

> Let T be a text and p a program with one definition and one parameter, made of the parameter, literals, `let`, `add`, `sub`, `compare`, `tuple`, `get`, `length`, written cases and **`case_of`, with any arms, with or without else, in a subject, a path, a `let` or an operand's part, to any depth**. Let `accepts T p` compute to true. Then for every computer with the 16 properties of `Assumed` and every start that edition 3 admits, that has p's literals and that the computer takes: if the run is whole, its payments, balances and end are those of p's run in `LoomE3`; and unless a limit is met, it is whole.

*Whole*: exit 0, and the last line isn't the build's own stop "stack guard". The proof is complete: no `sorry`, 528 theorems on Lean's three axioms, `leanchecker` passed.

**Changed after the statement was pushed** ([03](03-statement.md)), all of it small: `branch` treats only `if(b==0) {` as the beginning of a chain, which is what C does (needed for a choice without any path); numbers below 2^63 (page 02); comments.

## How the proof goes

- **(b1)** `w`, the cell of the value, comes from outside. The sentence that a form leaves all its cells empty but `w` holds as before, with `b + temps ≤ w`.
- **Braces.** `Form.later_code`: the lines of a form open no more blocks than they close. So `branch` finds the right path past any nested choice, and the end of a path leads behind the chain.
- **Which path.** `Paths.table_place`: the first arm with the case's number in the array `arms_i` is the one that `LoomE3.findArm` chooses.
- **A case that fits no path** can't be excluded inside the induction. There the evaluation ends `malformed`, and `admitted_never_malformed` of `LoomE3` excludes that at the top. That is why `Right` needs `enters`.

| | at 91167a78 | now |
|---|---|---|
| Lines in `Text/` | 1,997 | 3,062 |
| Suppositions | 13 | 16 (`r_enter`, `r_select`, `r_guard`) |
| Cases of `Machine.line` | 11 | 14 |
| Build, audit, `leanchecker` from nothing | 70 s | 102 s, beside another job |

## Texts through the kernel

Nine; the four old ones and five with choices ([Choice.lean](lean/Text/Choice.lean)). Four are real: `larger` and `double`, **programs 02 and 06 of the shelf**; `pair` (a choice in one site at both places of a `prim`) and `branch` (three choices), frozen tests of edition 3. `ways` is mine: arms that share a cell, paths with temporaries of their own.

## Covered, counted as before ([log](logs/cover.txt))

Documents, in brackets different programs, of those that the emitter turns into a text.

| Set | with a text | before | now |
|---|---|---|---|
| the shelf, 14 programs | 12 (12) | 1 (1) | **3 (3)** |
| `docs/start` | 8 (5) | 2 (1) | 2 (1) |
| edition 3: `tests/documents` | 268 (179) | 126 (63) | 139 (76) |
| edition 3: `mixed`, `prices`, `gaps`, `derived` | 182 (84) | 168 (70) | 170 (72) |
| `contrib/second-set` | 69 (30) | 64 (26) | 64 (26) |
| **all** | **539 (305)** | **361 (156)** | **378 (173)** |

**57 of the 305 programs have a text but no run**: it is a report, or the edition's screen refuses the program. No theorem about runs can cover them. So it is 173 of 248. What is left: 53 programs with calls, 18 with rules, and 5 others (three with names in octal, one with a number from 2^63 on, one document that the small reader of `textcheck` doesn't follow); one program counts twice.

## Measured, not proved

- **1,100 random programs, 846 of them with a choice**: `accepts` takes the emitter's text each time.
- **GCC images against the evaluator**: 100 programs, 2,436 runs under both observers, every record equal **byte for byte**. In the last 604 starts choices took an arm 308 times, an else 204 times, the bare none 218 times; 263 lines say that a subject was cut ([log](logs/panel.txt)). My first panel had only 13 arms in 614 starts, since random subjects seldom fit; so I steered them.
- **The arrays in C**: arms, columns and places for subjects of 74 of those images, printed by a compiled program, equal the characters' ([dumparms.c](tools/dumparms.c)).
- **`LoomE3` against the evaluator**: 1,218 starts, 7,533 events, no difference.
- **What the braces mean** ([braces.py](tools/braces.py)): `root` with scripted answers in C (GCC 13.3, `-O0` and `-O2`) and through `Machine.line` in Lean: five texts, 1,500 scripts each, the same calls and status. With `else if(b==1)` changed to `if(b<=1)` 43 differ.
- Four changed images of `ways` (another cell, arms exchanged, another alternative, no announcement): all four records differ from the evaluator's.

## Planted changes

27 in the build's own test, 14 of them new: four in texts, three in the reader, two in the layout, one in C's meaning, two in the statement, two in the suppositions. **27 of 27 are noticed where they are due** ([log](logs/faults.txt)). In the first round two of the new ones went unnoticed: no text had a path with temporaries, and one test tried two bounds at once. `ways` and a second test came from that.

**Example machines that fail at a limit:** two more, five now. One can't store the line that announces a subject and ends `incomplete`; the other breaks off with a fault where a path is selected and ends `invalid`. All 16 suppositions are proved of both, and neither ends with exit 0.

NOT RUN: Windows, the pinned compiler, clang for the images, the runtime's development build.
