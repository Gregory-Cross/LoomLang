# 4. Calls, proved

Written 2026-12-24T20:26:42Z. PROPOSED. [lean/](lean) is the folder `reference/lean/E3-text`; [E3-text.patch](E3-text.patch) adds it to the base 8ba9ad83 and **takes the place of the patch at 7e08c8ab**. It needs `reference/lean/E3` only.

> Let T be a text, D a number, and p a program of any number of definitions, each with parameters and a body without rules: parameters, literals, `let`, **calls of any definition anywhere, its own and the entry included**, `add`, `sub`, `compare`, `tuple`, `get`, `length`, cases, `case_of`, to any depth. Let `accepts D T p` compute to true. Then for every computer with the 25 properties of `Assumed` whose build has D frames, and every start that edition 3 admits, that has p's literals and that the computer takes: if the run is whole, its payments, balances and end are those of p's run in `LoomE3`; and unless a limit is met, it is whole.

*Whole*: exit 0, and the last line isn't the build's stop "stack guard". The proof is complete: no `sorry`, 700 theorems on Lean's three axioms. **`Assumed` and `Right` are as they were pushed before the proof** ([statement/](statement)), but for one comment (on `taken`). In `Source.lean` only the way in which one sum is computed was changed (`forced`), because the kernel could not finish it.

## The smallest kind that is worth a theorem

"Several definitions, no recursion" isn't it. The induction runs over the work that is left, not over the calls: a call pays 1 before its body begins. So a program that calls itself is no harder than one that doesn't, and "no recursion" would have been a condition that nothing in the proof uses. **Calls that wait, recursion included, and the self tail call closed at once.** Nothing was left where it doesn't close.

## How it goes

- **`Form.beside`** follows the lines of one form. Its outcome is *a value* or *the next call* (`Went`), or the end of the run. One layout function has both cases, by one argument `last`: nothing for a form not in last place, else the definition, its number of parameters and the variables that are full. So there is one lemma where the road had two.
- **A jump** (`jump_beside`) needs to know that the frame holds nothing but the parameters, the listed variables and the arguments (`Stays`).
- **`rounds`**: a function at `body:` comes to its value after any number of jumps. Each round has less work.
- **`calls_beside`**: a call that waits. The induction gives it for all calls with less work.
- **`Halted.up`**: a stop in a called function empties its frame, returns false, and so is a stop of the caller, up to `root`.
- **The two invariants of the road** are there without a sentence of their own: `Memory.below` stands in the equation for the state after each form, and is the same.

| | at 7e08c8ab | now |
|---|---|---|
| Lines in `Text/` | 3,062 | 4,450 |
| Suppositions | 16 | 25 |
| Kinds of lines in `Machine.line` | 14 | 19, and the block that calls |

The road said 2,500 to 3,000 lines for all three steps. It was 1,388.

## Example machines

`Model.lean` proves all 25 of a whole family. One machine never meets a limit, so the theorem isn't empty. Six meet one. The sixth is new: it refuses a call in a frame that is too deep, writes a whole record that isn't the program's, and **ends with exit 0**; only `guard` tells it. So the condition on the last line is needed. That these machines do their lines to an end is no longer proved in general (it is false for lines that loop); `exec` computes it, and `exec_run` proves that the computed run is the machine's.

## Texts through the kernel

Fourteen: the nine old ones and five with calls ([Called.lean](lean/Text/Called.lean), [Twice.lean](lean/Text/Twice.lean)). `sum` and `walk` are **programs 03 and 04 of the shelf**, both recursive. `loop` (a jump) and `entry` (an entry that calls itself, so the text has it twice) are edition 3's own. `turns` is mine: two definitions that call each other, one of which also jumps. The kernel needs some 5 to 17 s and up to 5.6 GB for a file; a text of 224 KB (shelf 08) is far beyond that.

## Covered, counted as before ([log](logs/cover.txt))

Documents, in brackets different programs, of those that the emitter turns into a text. Compiled `textcheck`, not the kernel.

| Set | with a text | before | now |
|---|---|---|---|
| the shelf, 14 programs | 12 (12) | 3 (3) | **9 (9)** |
| `docs/start` | 8 (5) | 2 (1) | 8 (5) |
| edition 3: `tests/documents` | 268 (179) | 139 (76) | 193 (106) |
| edition 3: `mixed`, `prices`, `gaps`, `derived` | 182 (84) | 170 (72) | 178 (80) |
| `contrib/second-set` | 69 (30) | 64 (26) | 69 (30) |
| **all** | **539 (305)** | **378 (173)** | **457 (225)** |

57 of the 305 have no run at all. **So it is 225 of the 248 that can run, and every program without rules but five.** Left: 18 with rules, and 5 others (names in octal, a number from 2^63 on, one document that the small reader doesn't follow). All five shelf programs that are left have rules.

## The random panel ([panel/](panel))

- **2,817 of 2,817** programs with a run and plain names: `accepts` takes the emitter's text. 2,843 of the generated ones have calls, 1,422 a jump, 773 mutual recursion, 2,163 a call of the entry.
- **GCC images against the evaluator**: 176 programs, 5,702 runs. 5,548 records are equal **byte for byte**, 154 end at the 64th frame, none differs otherwise. I repeated it with a seed of my own: 281 texts, 12 images, 414 runs, no difference.
- **What was reached**, one observer, all starts: 21,195 waiting calls, 10,994 jumps (746 in one run), depth 63, 3,396 mutual calls, 6,837 calls in arguments, 1,455 stops inside a called function, 1,156 at a call. **The thin places:** only 244 starts returned a value, 122 of them runs with full allowance; the stop at 64 frames comes from 8 programs; a planned stop right after a jump's payment, 52.
- **`LoomE3` against the evaluator**: 500 of these starts, 43,803 events, no difference.
- **`textcheck --changes`** on two texts with calls: 38,343 small changes, 361 still accepted, each one a sign of the digest.

## Planted changes

43 in the build's own test, 16 of them new: six in texts with calls, one in the reader, three in the layout, two in C's meaning, one in the statement, three in the suppositions. **43 of 43 are noticed where they are due** ([log](logs/faults.txt)). In the first round 38 were, and five stopped the build elsewhere than I had written. Four of these were my entries (two changes left an unused name, for which the build has its own warning; two stop a file of texts that is now built first). One had no message; the likely cause is the memory, since two kernel runs of up to 5.6 GB each shared 16 GB. Alone it was noticed as due.

Besides: 24 in images (22 seen, the other two change no behaviour), 19 in the runtime and 7 in what C does with the lines ([05](05-supposed.md)).

NOT RUN: Windows, the pinned compiler, clang for the images, the runtime's optimised build.
