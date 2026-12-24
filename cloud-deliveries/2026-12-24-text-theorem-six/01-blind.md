# What one must suppose for a handed-over call and for the new operations

Written 2026-12-24T23:07:03Z, before I opened any Lean file of this work or of its predecessors.
Read for it, in edition 4 (main 9100b7f1 with patches 1 to 12): `a1.h`, `a1_runtime.c`, `a4_event.h`, `a4_nat.h`, `a1_rules.h`, `a1_analysis.h`, `child.c`, the C text `texts/three.c.txt`.
**Not wholly blind:** I had read the reports of text-theorem-five (REPORT, 01, 02, 03, 04, 05), so I knew the names `At.over`, `c_follow`, `r_hand`, `r_receive`, `r_exit` and that there are 26 properties. What each says I didn't know.

SOURCE = read in the C text. INFERENCE = my conclusion.

## A call handed over by a driver: about the C text

| | Must hold | If it doesn't |
|---|---|---|
| T1 | The array of the driver has at least as many places as the widest call that can reach it: the first call **and every call that is handed over to it**. `a1_hand` writes `pass[j]` for all arguments of the call, and nothing at run time knows the array's length. SOURCE | C writes past the array: no meaning at all, and **nobody notices** |
| T2 | A definition that has an `a1_hand` is entered only from a driver. Called directly, its `return true` without a value would look like a normal return, and `r->handed` stays set | the caller goes on with an empty cell. The next step that reads it faults, but a *release with cleanup* of an empty cell is silent |
| T3 | The driver has a way for each site that can be in `handed` when the loop turns, and the way calls the definition that the image's row of this site names | wrong way: another function runs under the right payment, **exit 0, wrong record**. No way: `a1_lost`, exit 2 |
| T4 | The way passes its own site as `call`, the driver's `caller`, and the driver's array | `a1_receive` compares `r->called` with `f->call`, so a wrong site is noticed at argument 0. A wrong caller isn't |
| T5 | Before `a1_hand` all binders and old formals are released, after it stands `return true` and nothing else | a value left in a dead frame: in production nobody notices until the ticket table is full |
| T6 | `a1_tail` pays, not `a1_step`: no test of the level | an earlier limit, exit 3 |
| T7 | `root` hands nothing over | it has no `pass` |

## The same: about C and the runtime

| | Must hold | Where |
|---|---|---|
| H1 | `a1_carry` copies the arguments of the first call and empties the rest. The tickets still name the *first* array as their holder; `a1_receive` doesn't look at that | `a1_carry`, `a1_receive` |
| H2 | `a1_hand` either checks everything and then moves everything, or leaves a fault. It moves the arguments and puts down the site and **the origin of the frame that ends** | `a1_hand` |
| H3 | `a1_receive` at argument 0 takes the origin from `waiting` if something is handed, and clears `handed`. So `handed` is 0 while a definition runs, and after a normal return the driver's loop ends | `a1_receive` |
| H4 | `a1_close` pops the top set. It must be that of the call handed over: opened by a frame that is gone. Nothing may be opened between | `pop_set` |
| H5 | The value of the last definition goes to the cell of the call that waits, by `origin.site` and not by `call`, with the site, visit and ordinal of that call | `a1_return` |
| H6 | The level of the next frame is that of the one before; its number is the new payment's | initialiser, `a1_receive` |
| H7 | The caller's frame isn't touched by any member of the chain but the last one's return | |
| H8 | The driver ends: each turn pays 1, and the allowance is finite. Or it doesn't end, and then there is no exit | |
| H9 | A `false` from any member goes through driver and caller to the root, and each frame on the way sweeps its own cells. The members that are gone have none | text |

What a theorem could get wrong here: to say in `r_hand` that `pass` holds the arguments, *whatever the array's length is*. Then T1 must be a condition of `accepts`, or a text with `cell pass[1]` and two arguments passes.

## Each new operation

For every one of them: the visit counts first; both operands are read and stay owned; a planned stop comes at three places; the price is checked work first, then construction, but both at once where the quote knows both; `true` exactly if paid and not stopped.

| Operation | Special | Must be supposed |
|---|---|---|
| `mul` | scratch storage from `calloc` before the size pass | value, price by the widths, "digit buffer" is a limit and exit 3, not a record |
| `divmod` | three rows. By zero: the pair (0, n) **without a digit read**, both prices known at once. Short (n shorter than d): both at once. Else: work, then width | the row is chosen by the widths and by zero alone; result is a *pair* made of three blocks, the slot of a zero division is the standing zero, or the dividend itself |
| `shl` | the work can exceed any machine number: refused with a certificate, **no price in the line**. Zero shifted: both at once | that such a refusal happens only if the price really exceeds the grant; the meaning computes a price that the line doesn't show |
| `shr` | an amount of too many digits: no size pass | value 0, width 1 |
| `and`, `or`, `xor` | the width of the result is known only after a pass, so a refusal of construction comes after the work's check | value and exact width |
| all | an operand that is no number: `none`, price a+b+1 with work only | that the *kinds* are looked at before the widths' limits: here the sum of the widths is tested **first**, a limit, exit 3 |

## The limits

A limit sets `r->resource`, and `m1_program_run` turns that into exit 3; a broken account sets `r->fault`: exit 2. SOURCE: every `return false` in `event_step`, `a1_open`, `a1_enter`, `a1_select`, `a1_hand`, `a1_jump`, `a1_receive`, `a1_return` sets one of the two, or the stop is one with a line.
Two places where I must look whether anybody notices:

1. `a1_release` with `cleanup` on an empty cell returns true and sets nothing. A sentence "or a limit is met" there would be too generous.
2. Writing past an array (T1) or reading `given` past its end: no line of the runtime sees that. **A supposition that says "or a limit" for `a1_hand` must not cover it.**

## When a run begins

SOURCE, `m1_program_run` and `child.c`. Exit 0 has exactly two causes: `M1_REPORT` and `M1_DONE`. `a1_root` is called exactly if there is no ground; then with exit 0 the last line has `"kind":"public-projection"`. A report is the only line, with `"kind":"pre-entry"`.
The grounds: visit 0 or an unknown or structural selection, with the observer `linked-exact` only; a missing grant; a handle that isn't admitted; a ground of the program itself (counted by the emitter, a number in the text); a constant with an alternative beyond its choice. One ground: report, exit 0. Several: exit 2. The screen: exit 2.

INFERENCE: a user recognizes a run by the last line. The theorem can say it if "begins" becomes a function of start and text, or if the record says which of the two it is.

## Rules (for later)

R1: `a1_match` returns the number of the first rule in written order whose heads all fit, and gives every variable of that head, in the cell that the text's table names, one of its payloads. It releases nothing, pays nothing, and is asked only right after the entry or a jump.
R2: a call that no rule matches is a fault. The image must have one rule with variables only.
R3: the cells of a rule's variables are different from each other, from the parameters and from the temporaries of its body.
R4: a line that can't be stored is a limit.
