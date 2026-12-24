# The sentences for the next steps

PROPOSED, in the form of the 22. The exact version is [next.py](tools/next.py), function `says`: for each call, the states that it supposes, and the state after. It isn't written in Lean. Each was tried with [nextruns.py](tools/nextruns.py) as the 22 were, on 189 programs of edition 3 and five of my own ([own.py](tools/own.py)): 51,836 and 6,521 calls, no difference ([logs](logs)).

`Memory` needs four things more: **the frames** under one another, each with its cells; **the open sets**, one for a call whose arguments are being paid, with the payment that stands in each place; **the open subjects**; and whether a call is paid and not yet entered. A value in a cell needs **the payment that stands for it**, or none (the variable of an arm or of a rule).

For all: nothing refused, wrong or closed; the entry first and once; the row belongs to the definition whose frame is on top; a cell to be filled is empty. "One line" is a line that is no event. Or a limit is met.

| Sentence | It supposes | It does | Seen; planted fault |
|---|---|---|---|
| `p_tuple`, `p_case`, `p_get`, `p_length` | as `r_step`, with the rows of `tupleQuote`, `caseQuote`, `getEvent`, `lengthEvent` | as `r_step` | found |
| `p_step`, for every event | besides: **(a)** each tuple or case that waits for this row, in this frame or in a caller, still has its earlier fields in their cells; **(b)** a row whose value goes to an argument has that call's set open; **(c)** a ticket is free | as `r_step`; and the place of the argument gets this payment | the three were found by the walks, see below |
| `p_bind` | the cell of the first part is full, the binder empty | moves the value, one line, true | found |
| `p_enter` | room among the open subjects | opens it, one line, true | found |
| `p_select` | this analysis is the innermost open one; its subject's cell is full; the arm's cell, or that of the meeting place, is empty; a ticket is free | gives the number of the path. An arm: the payload is in its cell, without a payment. The else: nothing. No case of this choice: `none` is in the meeting place, with the subject's payment, and the number is that after the last path. The subject's cell is empty, the subject closed, one line | arm, else and none; found |
| `p_open` | the call has no open set in this frame; room | an empty set on top, no line, true | found |
| `p_call` | its set is on top, and each argument's cell holds the payment of its place; the frame isn't the 64th | one event of price (1,0) without a value; the call is paid and not entered | found |
| (the text) | | the arguments leave their cells, a new frame begins with the activation's number | |
| `p_receive` j | the call is paid, parameter j not yet received, its cell empty | the value is there, true, no line | found |
| `p_close` | the call's set is on top | takes it off. **It isn't tested:** with no set open the counter would run below 0 | found |
| `p_match` | the parameters are full, no event since the call, the variables' cells empty, tickets free | the number of the first rule that fits; its variables have their values; one line | found |
| `p_return` i | cell i is full **and no parameter's**; nothing of this frame is open; the caller's cell is empty | the value is in the caller's cell with the call's payment, true, no line | found |
| `p_tail` | as `p_call`, but no bound of the frame | as `p_call` | frame 64: paid, where `p_call` stops |
| `p_jump` | the call is paid by `a1_tail`; the parameters' cells are empty; **the frame holds nothing but the arguments, no subject and no other set** | the arguments are in the parameters, the set is gone, true, no line | found |
| `p_abandon` | | takes off all sets of this frame at the top, and nothing else | with open sets too; found |

A refused event sends, after its own line, one for each open subject, and one more if it was a call to a definition by rules that ran out of work.

## What the walks taught me, and what I had not seen by reading

1. **(a)** `step 0`, then a second field of a tuple before its first: fault "record cell". The line shows the widths of the earlier fields. An addition doesn't mind.
2. **A rule's variable** can be read only while the parameter that it came from is still in its cell: fault "record binder".
3. **(c)** In one frame the free ticket follows from the size of the frame. With calls it doesn't, since the emitter counts tickets for its own order.
4. **`a1_return` keeps the mark "assigned".** A function that returned its parameter's own cell would make a value that no call accepts ("argument 1 assigned"). SOURCE: none of the 80 returns in the edition's texts does this; a read always makes a new ticket. A later emitter that saves that read would meet it. `t->assigned=false` in `a1_return` would remove the trap; PROPOSED only.
5. **The guard at 64 frames isn't a limit for `r_exit`.** SOURCE ([deep.txt](logs/deep.txt)): a chain of 64 calls ends with exit 0 and the line `{"cause":"stack guard"}`. `Memory.limit` counts "a stop by a guard" as a limit, so for programs with calls "exit 0 means that the record is the run's" is **false**. Either the exit must differ, or the theorem says "exit 0 and no stop by the stack guard". That is a decision for the owner before the step to calls.
6. The edition's set has no call that is itself an argument of a call. Slip 10 is found there by other lines.

## What isn't tried

NOT RUN: refused storage and lines not taken in these walks; the fault of `p_tail` was planted by comparing the two functions, not by a slip; 245 of the 434 documents: 193 that the emitter or this small reader refuses, and 52 whose offer the image refuses; heads that may match nothing, which the emitter doesn't know yet.
