# The suppositions for calls, tried on GCC 13.3 and clang 18.1.3 (Linux)

**No sentence of Assumed.lean was found false.** Every number is from `logs/`; the inputs' digests are in `logs/inputs.txt` (Assumed.lean 4f4ea1db...). Tests only; nothing is proved.

## A. The runtime

**A1. Any order that next.py allows** (`nextruns.py`, my seeds). `logs/walk-*.txt`

| | programs | calls compared | differences |
|---|---|---|---|
| edition's set, programs with `"call"`, gcc / clang | 62 / 62 | 35,454 / 35,401 | 0 / 0 |
| own.py's five, gcc / clang | 5 / 5 | 7,799 / 7,458 | 0 / 0 |

22 of the 84 documents with `"call"` aren't usable (17 not read, 5 offers refused). 13 times a program was left after 12 s, with what it had till then.

**A2. The text's own order.** `at.py` follows `Machine.line` and `Machine.At`; `sentences.py` says what the Lean sentences say, and stops if a hypothesis doesn't hold. The calls so found are made one by one of the real runtime; after each, all frames, result, balances, trace, stop, record and answer are compared, and at a call the operands that its line names. Then the unchanged compiled text runs too. 11 programs of mine (`progs.py`), chains of definitions, and the edition's programs without rules. `logs/text-*.txt`, `logs/sums.txt`

| | runs | calls compared | differences | compiled text: same bytes and exit |
|---|---|---|---|---|
| gcc (11 logs) | 2,309 | 241,448 | 0 | 2,309 |
| clang (11 logs, same seeds) | 2,309 | 241,448 | 0 | 2,309 |
| gcc, development build (2 logs) | 649 | 39,217 | 0 | 649 |

- **No hypothesis failed**: at each line that a text reached, the sentence for it applied.
- **Depth.** Builds with 3, 4 and 64 frames. gcc: 129 runs ended at the limit, all with exit 0, the cause "stack guard", answer false. At that very call a plan before-quote (78), hold (52) or too little work (58; 0 left among them) comes first, as `pay` says. A plan for commit doesn't: the guard does. Plans whose cause is the word "stack guard" were among them.
- **a1_tail in the last frame** pays (59 times). **Loops:** up to 300 jumps in one run (`logs/loop.txt`).
- Among them: calls of f in the arguments of f's own call, waiting and in last place (`ackish`, `nestself`); an entry that jumps; an entry that calls itself.

**A3. Planted faults** (gcc, `faults.py`, `logs/faults-*.txt`): 19, in return (4), receive (2), jump (3), depth (6), open, close, abandon, the price. **A2 sees 18; A1 sees all 13 that it was given** (not the six of the depth). A2 does NOT see an `a1_abandon` that does nothing: in a text no line looks at the open sets after a stop, and `Memory` has none. A1 sees it.

## Each Lean sentence beside next.py

They say the same about cells, balances, trace and answer. "Needs besides" is what only next.py asks; it must then follow from the order of lines. In A2 next.py was asked at 155,100 (gcc) of these calls too, and always applied, but for `a1_tail` in `root` (below).

| Lean | next.py | Needs besides, and which lines give it |
|---|---|---|
| r_call, step | p_call | the call's set is on top (`a1_open` of this row is before it; inner calls have closed theirs); each argument holds the last payment for its place (the arguments' steps between the two); earlier fields of a waiting tuple are full (their steps come before, their releases behind the tuple's). At the limit Lean says only "false and a limit"; next.py has no depth |
| r_call, tail | p_tail | the same; the callee is the running definition (only there does the layout write `a1_tail`) |
| r_open | p_open | no open set of this row in this frame (`a1_close` or `a1_jump` takes it off before the next round); a free place (`room` in `laid`, and `a1_step` refuses the call that would begin frame D+1) |
| c_enter, r_receive | push, p_receive | the call is paid and nothing came between (`a1_step` stands directly before the block; the receives are the callee's first lines). Lean asks for a value in `pass` and an empty parameter instead |
| r_close | p_close | a set is open and all parameters are received (`a1_close` is the line behind the receives). The C function doesn't test it: elsewhere the counter would go below 0 |
| r_return | p_return | i is no parameter's cell (the root's cell lies behind them); no set or subject of this frame is open (the line is behind the body) |
| r_jump | p_jump | paid by `a1_tail` of this row; nothing else in the frame, no other set, no subject (the releases between `a1_tail` and `a1_jump`; the call is in last place) |
| c_leave | pop | the frame is empty (the releases before `return true`, the sweep before `return false`). Lean doesn't ask it |

- **Only Lean asks:** `below` begins with (k, c) and row k exists (r_return); arguments lie behind the parameters (r_jump); `guard = false` (`Ready`).
- **next.py is narrower than the runtime:** it has no `a1_tail` in `root`; an entry that calls itself in last place has it. Lean's sentences cover it and are right there. My copy of next.py allows it in A2.

## B. C itself

`blocks.py`: 11 emitted texts, compiled with `stub.c`. The stub answers by a script, moves labelled values, refuses a paid call in frame 7, and puts into a digest at each a1_ call: its name and index, of every open frame the row of its call and all cells, the result, and at a1_receive the array `pass`. Beside it `Blocks.lean` runs **the definitions `Machine.line`, `behind` and `CText.fn` themselves in Lean**, with the four rules of `At`, and with `enter` and `leave` as c_enter and c_leave say. `at.py` does it once more.

| | scripts | against Lean's | different |
|---|---|---|---|
| gcc -O0, gcc -O2, clang -O0, clang -O2 | 33,000 each | 1,203,841 a1_ calls, 6,867 jumps (at most 43 in a run), up to 7 frames | 0 each |
| at.py | 33,000 | the same | 0 |

`logs/blocks-8.txt`. The 33,000 scripts gave 3,938 different runs. Caller, level and origin of each frame were right, and each cell was copied whole. An earlier run (`blocks-7.txt`: 9,000 scripts on 6 texts, 0 different) broke off at the 7th text by a mistake of my script.

**Planted in the text** (`logs/blocks-plants.txt`; 1,000 scripts on `ackish`; gcc -O0 and clang -O2 alike), all 7 seen: `body:` one line later, 56 differ; `goto body` missing, 56; two cells of `pass` exchanged, 107; an argument's cell not emptied, 107; the frame not emptied at the start, 323; a refused callee ignored, 50; another row in the call, 107.

## Remarks

1. **r_call lets every call "meet a limit"**, not only one in the last of D frames. True, but weak: nobody can conclude from it that a run below D frames meets no guard. `Right` doesn't claim that either.
2. **After a planned stop at `commit`** the value is in its cell. `Stopped` leaves the cells open, so this is no contradiction.
3. **The edge of `room` was NOT reached** (`logs/tight.txt`): with each of the four tables one place shorter, 16 images of 4 programs at D = 4 still ran with exit 0. For the sets the reason is that the callee's first lines close the caller's innermost set. So a `room` wrong by one would not be seen here.

## NOT RUN

Windows and the pinned compiler; optimised builds of the runtime (it has the edition's flags, -O0; only B has -O2); refused storage, unsent or too long lines, and stack overflow inside calls; r_exit and r_done but for the exits seen; texts with rules in A2 and B; the edition's own texts in B; the spare cell's own content in B (its effect, emptied cells, is seen); numbers at the 64-bit limits.
