# 5. What is supposed of C and of a frame

Written 2026-12-24T20:27:11Z. The sentences stand in [Assumed.lean](lean/Text/Assumed.lean), each with a comment in words. New are nine; "tried" is SOURCE from [supposed/RESULT.md](supposed/RESULT.md), made by a subagent, repeated in part by me with another seed (3,494 calls, no difference).

| Name | In words | Tried |
|---|---|---|
| `c_enter` | Where a block calls: `pass` gets the values of the named cells, the cells are emptied, the function begins with an empty frame of its own, the caller's lies below it | C |
| `c_leave` | When a function returns, its frame is gone and the one below is there again; nothing else changes | C |
| `c_run` | If the lines lead to a return, the function returns that, or a limit is met | C |
| `r_call` | `a1_step` and `a1_tail` on a call: one payment by `pay`, no value; or a limit, for `a1_step` also the build's depth | R |
| `r_open`, `r_close` | They change nothing that is looked at | R |
| `r_receive` | Argument j goes from `pass` into the empty parameter j | R |
| `r_return` | The value goes into the empty cell of the call in the frame below. With `r_jump` and `c_`, the only ones that move between frames or make one new | R |
| `r_jump` | The arguments go into the empty parameters | R |
| `r_done` | M1_DONE without a limit gives exit 0 | whole runs |

- **C**: 11 emitted texts compiled against a runtime that answers by a script, 3,000 scripts each, gcc 13.3 and clang 18.1, -O0 and -O2. After each of 1,203,841 calls all open frames were compared with the Lean definitions run in Lean. No difference. 7 of 7 planted changes seen.
- **R**: each call on the real runtime, one at a time, in two ways: in any order that the sentences allow (43,253 calls with gcc, 42,859 with clang), and in the text's own order (241,448 with each). No difference, and no hypothesis of a sentence failed at a line that a text reached. 19 faults planted in the runtime: every one is seen by one of the two ways, 18 by the text's order. The other one is an `a1_abandon` that does nothing: no text looks at the open sets after a stop.
- **The depth**, with builds of 3, 4 and 64 frames: 129 runs ended there, all with exit 0 and "stack guard". A plan for before-quote or hold at that same call, or too little work, comes first; a plan for commit doesn't.

## What the sentences lean on

They speak only of states to which the text's own lines lead (`Machine.At`). So what they don't mention must follow from the order of the lines, and the table in RESULT.md says from which: that a call's set of arguments is open and on top, that each argument carries the last payment for its place, that a frame holds nothing else at a jump. Written for every state, several of them would be false (the doubts of 7e08c8ab and of `runtime-sentences` were of this kind).

**A ticket is free, a set has room:** `accepts` computes the need of every chain of D frames and compares it with the text's tables (`Source.room`). This is the only place where D matters, and the proof doesn't use it: it makes the sentences *true*, not the theorem.

## Doubts

1. **The edge of `room` wasn't reached.** With each table one place smaller, 16 images of 4 programs still ran. A `room` that is wrong by one would not be noticed by a run. But the four numbers of L15 are exactly those in the text for all 457 accepted documents ([room](logs/room.txt)), so emitter and rule would have to be wrong alike.
2. **`r_call` lets any call meet a limit**, not only one in frame D. So nobody can conclude from the theorem that a run with fewer frames is whole. One sentence more would give it; the count of frames is `below.length + 1`.
3. `limit` is still a word, and no variable of C.
4. NOT RUN: refused storage, lines that are too long or aren't taken and too little stack *inside* a called function; numbers at the edge of 64 bits; the pinned compiler; Windows.
