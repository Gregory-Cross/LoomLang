# Ten programs, and what is alive after every step

INFERENCE. Worked out by hand from `docs/design/DESIGN.md` 15.13 alone (commit d2a6cc4), before any other branch was opened and before any program for the count was written. This file is committed first and not changed later; corrections go to TEN-CHECK.md.

## How I read 15.13

- A *place* is one name in use, one waiting operand or one result. The frame of a definition is 1 + the most places held together between two Commits on any path through its body.
- `S`: a number its binary digits, a tuple 1 + its fields, a case 2. Values of the start (input, literals, standing constants) count 0, but a place that holds one still counts in the frame.
- In a step line: *asks* is the request, *sum* is live size before + request, *live* is the live size when everything up to the next paid step has let go.
- Reads of names and literals ask nothing and change nothing. They are left out of the tables.

Where the text left me a choice:

- **R1.** When a branch is chosen, the subject and the new binder are held together for a moment. I count both.
- **R2.** A definition by rules has one frame, the largest over its rules. Parameters stay in use beside the variables of the rule.
- **R3.** The arguments of a call belong to the callee's frame from the Commit of the call; the caller keeps its full frame while it waits.
- **R4.** A binder whose value is the standing empty tuple takes a place like any other.
- **R5.** A call to another definition in last position opens a frame, and the caller's stays open.
- **R6.** `sum` counts at entry, at formations and at calls. A jump asks for 0 and is no such event ("a self tail call asks for none").

`x` is the input. Big W and C throughout.

## P1 · one sum

`main(x) = add(x, x)`, x = 3. Frame of main: x and two operands, 1 + 3 = 4.

| Step | asks | sum | live |
|---|---:|---:|---:|
| entry | 4 | 4 | 4 |
| add → 6 | 3 | 7 | 7 |

Peak **7**. At the end only the result, 3, is alive.

## P2 · a name that is no longer needed

`main(x) = let a = ⟨x,x,x⟩; let b = length(a); add(b, b)`, x = 3. Frame: x, a, b and two operands, 6.

| Step | asks | sum | live |
|---|---:|---:|---:|
| entry | 6 | 6 | 6 |
| tuple a | 4 | 10 | 10 |
| length → 3 | 2 | 12 | 12 |
| add → 6 | 3 | 15 | 15 |

Peak **15**. `a` lives to the end of its let, though nobody reads it again.

## P3 · a caller that waits

`main(x) = ⟨f(x), x⟩`, `f(y) = add(y, 1)`, x = 3. Frames: main x and two fields, 4; f y and two operands, 4.

| Step | asks | sum | live |
|---|---:|---:|---:|
| entry | 4 | 4 | 4 |
| call f | 4 | 8 | 8 |
| add → 4 | 3 | 11 | 11, after the return 7 |
| tuple | 3 | 10 | 10 |

Peak **11**.

## P4 · a loop by a self tail call

`main(x) = loop(x, 0)`, `loop(n, s) = case compare(n, 0) of order.1 => s; else loop(sub(n, 1), add(s, n))`, x = 2. Frames: main 4; loop n, s, the first new argument and two operands, 6.

| Step | asks | sum | live |
|---|---:|---:|---:|
| entry | 4 | 4 | 4 |
| call loop | 6 | 10 | 10 |
| compare(2,0) | 2 | 12 | 10, after the choice |
| sub → 1 | 1 | 11 | 11 |
| add → 2 | 2 | 13 | 13, after the jump 13 |
| compare(1,0) | 2 | 15 | 13 |
| sub → 0 | 1 | 14 | 14 |
| add → 3 | 2 | 16 | 16, after the jump 13 |
| compare(0,0) | 2 | 15 | 13, after the return 6 |

Peak **16**.

## P5 · depth without building

`main(x) = down(x)`, `down` by rules: `down(option.1(v)) = let r = down(v); r`, `down(w) = w`. x = option.1(option.1(7)). Frames: main 3; down p, v, r and the result, 5.

| Step | asks | sum | live |
|---|---:|---:|---:|
| entry | 3 | 3 | 3 |
| call down | 5 | 8 | 8 |
| call down | 5 | 13 | 13 |
| call down | 5 | 18 | 18, after the returns 13, 8, 3 |

Peak **18**, and nothing is constructed.

## P6 · the child outlives the parent

`main(x) = let c = get(⟨add(x, 1), x⟩, 0); add(c, c)`, x = 3. Frame: x, c and two operands, 5.

| Step | asks | sum | live |
|---|---:|---:|---:|
| entry | 5 | 5 | 5 |
| add → 4 | 3 | 8 | 8 |
| tuple | 3 | 11 | 11 |
| get → 4 | 0 | – | 8, the tuple is gone, its field isn't |
| add → 8 | 4 | 12 | 12 |

Peak **12**.

## P7 · equal contents twice

`main(x) = ⟨add(x, 1), add(x, 1)⟩`, x = 3. Frame: x, the first field, two operands, 5.

| Step | asks | sum | live |
|---|---:|---:|---:|
| entry | 5 | 5 | 5 |
| add → 4 | 3 | 8 | 8 |
| add → 4 | 3 | 11 | 11 |
| tuple | 3 | 14 | 14 |

Peak **14**. One shared node would give 11.

## P8 · a call that no rule fits

`main(x) = g(add(x, 1), x)`, `g(option.1(v), w) = w` and no other rule, x = 3. Frames: main 4; g p, q, v, w and the result, 6.

| Step | asks | sum | live |
|---|---:|---:|---:|
| entry | 4 | 4 | 4 |
| add → 4 | 3 | 7 | 7 |
| call g | 6 | 13 | 13, then the failure keeps the 4 |

Peak **13**. The call is paid and its frame counts, although no body runs.

## P9 · a branch takes out the content

`main(x) = case option.1(add(x, 1)) of option.1(b) => add(b, x); else x`, x = 3. Frame: x, b and two operands, 5.

| Step | asks | sum | live |
|---|---:|---:|---:|
| entry | 5 | 5 | 5 |
| add → 4 | 3 | 8 | 8 |
| case | 2 | 10 | 8, after the choice |
| add → 7 | 3 | 11 | 11 |

Peak **11**.

## P10 · a recursion that keeps a tuple while it waits

`main(x) = g(x, ⟨x,x⟩)`, `g(n, t) = case compare(n, 0) of order.1 => t; else let u = ⟨t,t,n⟩; let r = g(sub(n, 1), u); get(r, 0)`, x = 1. Frames: main x, the first argument and two fields, 5; g n, t, u, r and two operands, 7.

| Step | asks | sum | live |
|---|---:|---:|---:|
| entry | 5 | 5 | 5 |
| tuple ⟨x,x⟩ | 3 | 8 | 8 |
| call g | 7 | 15 | 15 |
| compare(1,0) | 2 | 17 | 15 |
| tuple u | 4 | 19 | 19 |
| sub → 0 | 1 | 20 | 20 |
| call g | 7 | 27 | 27 |
| compare(0,0) | 2 | 29 | 27, after the return 19 |
| get → ⟨x,x⟩ | 0 | – | 19, after both lets 15, after the return 8 |

Peak **29**.

## A stop

With L one below the peak each run ends at the event with the largest sum: P1 add, P2 add, P3 add, P4 the second add, P5 the third call of down, P6 the second add, P7 the tuple, P8 the call of g, P9 the second add, P10 the second compare. Nothing is paid there. If W, C and L all fall short, W is named, then C, then L ("after work and construction").
