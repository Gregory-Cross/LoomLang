# 5. What the proved reader of C texts would have to learn

Written by a subagent, read and completed (layer e) by me. SOURCE: `text-theorem-five`, folder `e4/lean/Text` (4,951 lines), and the texts that [small.py](tools/small.py) writes for program 20. Estimates are INFERENCE. Nothing of it was built but [Pass.lean](lean/Pass.lean).

**In one sentence:** other text means a new proof beside the old one, 5,000 to 9,000 lines, and nearly all of it is due to the *new form of the text*, not to small numbers. In return 15 of 26 suppositions about the runtime fall away.

## What there is

- A text is a list of lines of **19 kinds** (`Stmt`), with **15 calls** of the runtime in them (`Call`): 34 forms. None has arithmetic, a price or a payment in it: all that is inside `a1_step`, and the supposition `r_step` says of it that it is right.
- Reading is the smallest part: `CText` has 452 lines, 9 %. The rest compares the lines with the program and follows them through a run.
- **What a form has cost:** choices 1,065 lines for 4 forms, calls 1,386 for 11: together some 165 for each. All 4,951 over 34 forms: 145. Edition 4: 855 new for one new way out of a function, seven operations in `r_step` and a driver, 440 thrown away. So I count 120 to 180 lines for each form.

## Layer by layer

| Layer | New kinds of lines | Lines of Lean |
|---|---|---:|
| **a. Own text in place of the runtime's steps**, every number a block | some 25 to 28: a variable made and set; `hold`, `drop`; a visit counted; a payment with a fixed price; one with a computed price; a price as an expression; an operation by the library; a comparison; a tuple and a case made; `get`; `length`; `switch`, `case`, `break`, `default`, the end; a call; `return`; `goto top` and its label; a constant; the four fixed values | **4,000 to 6,500**, of it 500 to 1,000 for "a block isn't given back while somebody still uses it" |
| **b. One word with a test** | the two-armed line of each of nine operations and of a comparison; `num`; `bits` | **+600 to 1,200**: ten times a sentence that the word and the price are the true ones, or the test sends us to the library |
| **c. Plain variables** | variables and operations without a test; the way from one form to the other | **+1,000 to 2,000**: not for the lines but for the bounds. A checker of a given list of bounds needs a proof that they hold in every run; `bounds.py` has two passes, kinds and sizes |
| **d. A stretch or a pass paid at once** | three sums that grow, their test, "begin again" | **+300 to 700**. The heart is proved here, 90 lines |
| **e. The list written by the text itself** ([06](06-record.md)) | fixed text with gaps, for some 25 kinds of line | **+0 or +1,000 to 2,500**. Today no Lean definition says how a line's bytes tell an event; `r_step` supposes it. One can go on supposing it, once for each kind of line, or define the lines |

The trial's text for program 20 has 1,543 lines (a), 1,561 (b), 1,592 (c); 3,100 (d), since both ways of paying stand in it. Today's has some 620 lines that call the runtime.

- **Stays:** the meaning of programs (`LoomE4`), the characters, much of what `Tree` says of lists and of last calls, and the outer sentence: a theorem of the form "if the checker says yes".
- **Changes:** what C means by a line (`Machine.line`, `At`): it now has values in variables, not only the names of cells.
- **Thrown away for the new text:** the layout by cells and rows, the table of rows, the drivers, nearly all of `Beside`. **But the old proof stays true for the old text.** PROPOSED: keep both.
- The old theorem speaks of the *record*. A text without one can only have a sentence on answer, price and stop.

## What need no longer be believed, and what must be instead

| | Suppositions |
|---|---|
| **Gone, 15:** the text does it itself | `c_follow`, `r_open`, `r_close`, `r_receive`, `r_return`, `r_jump`, `r_hand`, `r_bind`, `r_enter`, `r_select`, `r_release`, `r_releaseResult`, `r_clean`, `r_abandon`, `r_move` |
| **Broken up, 2:** `r_step`, `r_call` | the payment and its stop are proved. In (b) and (c) the values and prices of small numbers too. Left: the library's operations on long numbers |
| **Stay in other words, 9** | `c_run`, `c_enter`, `c_leave`, `r_begin`, `r_project`, `r_projectStop`, `r_limit`, `r_exit`, `r_done` |
| **New, about 5** | a new block is really new; `hold` and `drop` count right and give back only what nobody owns; the ten long operations; the input is read right; the four fixed values |

So about 16 for 26, and each of a smaller thing: `small.h` has 127 lines where the runtime's part has 3,300. But the trial's long numbers are done by GMP, which is another foreign library.

| New belief about C | Layer | How large |
|---|---|---|
| `uint64_t` adds, takes away and multiplies modulo 2^64; a shift by less than 64 | b, c, d | small: the standard says it |
| `__builtin_clzll(x\|1)` counts the zeros in front | b, c | small: a promise of gcc and clang, not of the standard |
| a field of a block keeps what was written there; a number may be the address of a block | a | middle: the standard leaves the second to the compiler |
| **`-O2` keeps the meaning** | all | **the largest.** Today's images are made with `-O0`. The text must then have no undefined place at all, and that isn't tried by comparing runs alone |
| `setjmp` and `longjmp` | d, as in the trial | avoidable, see below |
| the stack is large enough, or the program dies with a signal | a | small: that is no exit 0. But today such a run says its limit and place |

## A smaller road, found on the way

PROPOSED. **Let the fast text say only "answer and price" or "I don't know".** It says the second when the allowance doesn't suffice, when a number reaches 2^63, when anything is odd. Whoever starts it then takes today's compiled program, for which the proof exists.

- No stop, no visit, no way of paying step by step, no long numbers, no GMP, no `setjmp`: forms fall to some 20.
- INFERENCE: **3,000 to 5,000 lines** for a, b and d together; c isn't needed.
- What it loses: programs with long numbers gain nothing.

## Should a proof read C at all?

The other way: a list of some 25 instructions of our own, a proof about it, and a printer that writes one fixed line of C for each instruction.

- **That is nearly what there is.** `Stmt` *is* such a list, and `print` and `read` are its printer.
- It would save the 300 to 400 lines that show that reading and printing fit together, and the reader would no longer refuse a harmless blank. It costs one supposition more: the printer wrote the list that was proved.
- INFERENCE: 5 to 10 % less, no more. My lean: keep the reader. But choose the new lines as fixed macros, one for each form, each to be tried by itself as `text-theorem-five` did with the 26.

## The proved part: [Pass.lean](lean/Pass.lean)

Lean 4.34.0, no other library, no `sorry`, Lean's three axioms at most ([log](results/lean.log)). Four planted faults, each seen.

| Name | Says |
|---|---|
| `through_iff` | a list of prices, paid one by one, goes through exactly if both sums are there, and then exactly the sums are gone |
| `run_short` | otherwise it stops at the first event that the sums up to it don't cover: place, cause (work before construction) and missing amount |
| `once_right`, `program_right` | paying each stretch at once, and beginning again from the start (of the stretch, or of the whole run) when a sum isn't there, ends exactly alike |
| `gives_up` | the fast way gives up only if the exact run does stop |
| `sum64_right` | sums in machine words are true if no price is above B and n · B < 2^64 |
| `grows_bound` | the rule C of [bounds.py](tools/bounds.py): start + m · (W/24) |

**What it doesn't say:** that the text's prices are the program's; that what is computed after a stop that wasn't noticed yet comes to an end (each stretch is finite, and an operation whose own price isn't there gives up first); that `bounds.py` applies the rule rightly.
