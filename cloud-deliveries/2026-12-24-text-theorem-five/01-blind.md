# What one must suppose about C and the runtime, with calls

Written 2026-12-24T21:24:53Z, before I opened any Lean file of this work or of its predecessors. Read for it: `runtime/a1.h`, `a1_runtime.c`, `a1_analysis.h`, `child.c` (base 8ba9ad83), the edition 3 page, and one C text of the emitter (`texts/walk.c.txt`).
**Not wholly blind:** I had read REPORT.md of text-theorem-four, so I knew that it has 25 suppositions, and the names `c_enter`, `c_leave`, `c_run`, `Machine.At`, `r_call`, `r_return`, `r_jump`, `r_step`, `r_exit`, `limit`. The contents below are from the C text.

SOURCE = I read it in the C text. INFERENCE = my conclusion.

## About C

| | Supposition | Why with calls |
|---|---|---|
| C1 | Statements run in order; `goto stop`, `return`, `if/else` and the closing brace do what C says | as before |
| C2 | `cell frame[n]={0}` and the initialiser of `activation f` give a frame of its own to every entry, and the caller's frame is unchanged when the callee returns, but for what the runtime writes through `f->caller` | recursion: the same function has many frames alive |
| C3 | `cell pass[k]={frame[a],...}` reads the cells **before** the following lines empty them, and the array lives until the callee returns | an argument would be lost or passed twice |
| C4 | In the callee's initialiser `r->activation`, `r->im->visits[call]` and `r->prefix` are read before any `a1_receive`, right after the paid call | the frame's origin is the call's own payment only if nothing lies between |
| C5 | Two live objects have different addresses. The runtime compares `t->holder==c` | tickets know their owner by address. A dead frame's address may be used again: then no ticket may still name it |
| C6 | The C stack holds D frames of the largest definition and the runtime's own on top. If not, the process dies, and doesn't end with exit 0 | recursion |
| C7 | `while(1)` around a body with a jump returns to its first line with the frame as the jump left it | loop of a self tail call |
| C8 | The compiler keeps all that at every -O level: no tail call that frees `pass` or `f` early (their addresses escape, so it mayn't) | |

## About the runtime

| | Supposition | Where in the C text |
|---|---|---|
| R1 | A paid call: visit +1, price (1,0), record, `activation` +1, `prefix` +1, landing place written; **no** ticket and no cell | `event_step`, `commit` with `dst==NULL` |
| R2 | The call is refused, in this order: arguments' check (fault), account, allowance (WORK), then depth (HOST, "stack guard"), then the planned hold | `event_step`: `deep` wins over `STOPPED`, since `prepare_stop` ends either way but the cause differs. **Order matters for the record** |
| R3 | The depth test is `f->level==A1_DEPTH`, level = caller's + 1, entry 1; a jump leaves it | `a1_tail` passes `tail` |
| R4 | A planned stop at `commit` in a call at the limit never happens, since the guard comes first | R2 |
| R5 | `check_call` can't fail on a text of the emitter: each argument's ticket has the ordinal that its landing place has | needs an invariant over **all** open sets, not only the top one |
| R6 | `a1_receive` + `a1_close`: the tickets go to the new frame, the set of this call is the top one | `pop_set` pops the top whatever it is: supposes that nothing was opened since |
| R7 | `a1_return` moves the value to the caller's `dest` of the call's node and overwrites site, visit and ordinal by the frame's origin; the caller's landing place already has them | `t->activation` becomes the caller's number **as it is now** |
| R8 | `a1_jump`: every check before the first move; new number, new `bound`; origin, caller, call and level stay | so a return after n jumps reports the first call |
| R9 | A failure in the callee: the callee has released and popped all its own, then the caller the same, up to the root; after that `a1_root` still projects a stop | order of releases can't be seen in the record |
| R10 | Ticket table: `capacity` is enough for D frames. It is a number **in the text**, D is a macro **of the build**. If they don't fit: "ticket table", exit 2, not a wrong record | `preflight` |
| R11 | Likewise `sets`, `positions`, `subjects` | `a1_open`, `a1_enter` |
| R12 | Counters (visit, commit, activation) stop as a fault at 2^62-1, never wrap | `A1_LIMIT` |
| R13 | The record of an event names the activation by `f->number`, and depends on nothing else of the callers | else frames below would have to be in the machine's state |
| R14 | Exit 0 only if `m1_program_run` returns DONE or REPORT; in edition 3 the stop at the depth limit is `controlled`, thus DONE | `finish` in child.c |
| R15 | The output is whole if the exit is 0: `a1_transport` notices a short write, and also a failure at the last flush | not read further here |
| R16 | The input is a well-formed offer for this program, and the pool's constants are what the text's literals name | `valid`, `install` |

## What I shall look for in the Lean text

1. C5, R5 and R7: is the state of the machine a *stack* of frames with an invariant for all of them, or is only the top frame described? What is said of the frames below when the callee writes?
2. R2 and R4: are guard and planned stop at one and the same call in the right order?
3. R10: the build's D and the text's capacity are two numbers. Does the theorem need them to fit, or does it give up with "or doesn't end with exit 0"?
4. Is the guard's stop allowed anywhere, or only at depth D? If anywhere, the sentence "calls were nested too deep" isn't what is proved.
5. The end: if the C run doesn't end, or ends by a crash, says the theorem nothing? Fine, but the public sentence must say so.
6. A supposition of the form "for all texts" that is false for a text nobody emits makes the whole theorem empty: every supposition must be true for *every* text or be limited to accepted ones.
