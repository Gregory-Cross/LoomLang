# The theorem about compiled texts: read, and grown by calls

**1. What I read holds.** The proof at 7e08c8ab is right, and I found no supposition that is false of the real runtime on a text of the emitter. Two supposed more than they need: that a run comes to an end at all (`c_run`), and that a stop by the build's guard always gives exit 0 (`r_exit`). Both ask for less now ([02](02-reading.md)).

**2. Calls are proved, whole:** any number of definitions that call each other, the entry and themselves, in any place, and the self tail call, which is a jump. Nothing was left where it doesn't close. "No recursion" would not have been a smaller step: the induction runs over the work that is left, and a call pays before its body begins ([04](04-calls.md)).

**3. Every program of our sets without rules is covered, but five:** 225 of the 248 programs that can run, before 173; and 9 of the shelf's 14, before 3.

**The sentence for the public, for the version here:**

> For Loom programs without rules, made of any number of definitions that call each other and themselves, of literals, `let`, addition, subtraction, comparison, tuples, cases and choices: if a small checking program, whose yes is proved in Lean to be enough, accepts the C text that the compiler wrote, then that text, run on any input, any allowance and any planned interruption that the language admits, reports exactly the payments, the balances and the end that the language prescribes; or its last line says that calls were nested too deep for this build; or it doesn't end with exit 0. This supposes, by name, 25 things about the C compiler and the runtime library that were tried and aren't proved.

## Still open

1. **Nobody but me has read the new version.** First `Assumed.lean`: `c_enter`, `c_leave`, `c_run`, `Machine.At`, `r_call`, `r_return`, `r_jump`. Then `Source.lean`: `finished`, `Defn.main`, `Source.needs`, `Source.room`.
2. **The 25 suppositions aren't proved.** `r_step` is still the great one, and `limit` is still only a word.
3. **For the owner, as before:** in edition 3 the stop "stack guard" ends with exit 0. Now programs with calls are in the theorem, so the public sentence must name it.
4. **Nothing says that a run with fewer than 64 frames meets no guard:** `r_call` lets any call meet a limit. True, but weak ([05](05-supposed.md)).
5. The digest isn't compared with the program, and the way from the start document to the program isn't proved.
6. Not covered: rules (18 programs), names in octal, numbers from 2^63 on, edition 4 ([06](06-road.md)).
7. NOT RUN: Windows, the pinned compiler, clang for the panel's images, refused storage or too little stack inside a called function.

Written 2026-12-24T20:55:49Z. SOURCE, run or read here, unless marked. PROPOSED only, nothing for main.

## In numbers

| | before | now |
|---|---|---|
| Programs of our sets with a text, covered | 173 of 305 | **225 of 305** |
| the same, of those that have a run at all | 173 of 248 | **225 of 248** |
| Documents | 378 of 539 | 457 of 539 |
| Programs of the shelf | 3 of 14 | 9 of 14 |
| Texts through Lean's kernel | 9 | 14; of the five new ones four are real, two of them from the shelf |
| Suppositions | 16 | 25 |

- **Suppositions on real runs:** 241,448 calls in the text's own order and some 43,000 in other orders, gcc and clang each; and 11 texts against the Lean meaning of their C lines, -O0 and -O2. No difference.
- **Random panel:** 2,817 of 2,817 texts accepted. Of 5,702 runs of images 5,548 have the evaluator's record byte for byte, and 154 end at the 64th frame. They reached 21,195 waiting calls and 10,994 jumps; thin: 244 starts with a value, 8 programs at the guard.
- **43 of 43 planted changes** noticed where they are due, 16 of them new.
- Two things I didn't do as the card says. I had read `Assumed.lean` before writing what I would suppose, so a subagent that hadn't seen it wrote that list. And the trials and the panel were made by subagents; I repeated parts of both with seeds of my own and found the same.

## What the next session needs

The base 8ba9ad83, [E3-text.patch](E3-text.patch) (it replaces the one at 7e08c8ab), Lean 4.34.0. `python3 -B checks/check.py` in `reference/lean/E3-text` takes a few minutes from nothing, and up to 6 GB for one file; run no two fault runs beside each other on 16 GB. For the tools also the three writer patches of 8851ebc4 and a built evaluator. **Begin with rules, step (r) of [06](06-road.md).**

| Task | File |
|---|---|
| 1, 2 | [01-blind.md](01-blind.md), [02-reading.md](02-reading.md) |
| 3 | [03-statement.md](03-statement.md), [statement/](statement), as pushed before the proof (it says "24" suppositions; it is 25) |
| 4, 6, 7 | [04-calls.md](04-calls.md), [lean/](lean), [panel/](panel), [logs/](logs) |
| 5 | [05-supposed.md](05-supposed.md), [supposed/](supposed) |
| 8 | [06-road.md](06-road.md) |

Lessons: choose the measure of the induction before the kind of program: over the work that is left, recursion and loops were no harder than plain calls, and the "smallest step" that the card suggested would have been a condition nobody uses (04-calls.md); and a kernel that must add numbers through 64 rounds needs each number computed before the next round (`forced` in Source.lean).
New ideas: PROPOSED · put the runtime's sentences for calls beside `a1_single.py` as a kept test that runs when compiler/m2/runtime changes (supposed/tools/textruns.py) · let the image name its D, since the text's tables are sized for one and the build sets the other (compiler/m2/runtime) · have the image build run `textcheck` and report the covered share: it takes texts of 724 KB (compiler/m2/development) · a planned stop at commit in the last frame is lost to the guard: one frozen test for it (editions/E3/tests)
