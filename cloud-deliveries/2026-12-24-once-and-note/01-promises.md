# 1. Why each line is formatted twice today, and what rests on it

Written 2026-12-24T22:44:40Z, before either patch, `07-once.md` or the report of `short-run` was opened. Base: main `9100b7f1` with the ten patches and the eleventh. SOURCE is the runtime of that base (`compiler/m2/runtime`), E4-e of the page and `compiler/m1/runtime/INTERFACE.md`, unless marked.

**In one sentence.** Before an event takes its full hold, `prepare_stop` writes the *whole line of a stop that nobody has ordered*, with the cause `memory guard`, into `r->fallback`; if then a block, its digits or the paid line find no room, that ready line is sent, and sending it asks for no storage. In nearly every event it is thrown away, and `event_step` writes the paid line. So it isn't one line written twice: they are two lines of one event, with most of their text in common (`start_context`, the balances, the sites that wait).

**Who gets the ready line.** Each operation (`arith`, `form`, `choose`, `measure`, `compare`, `stage`, `retain_none`), each call, each event before whose quote a stop is ordered, and each event with an ordered stop at `hold`. Not `entry`, a read or a literal. So the gain can't be near a half where reads prevail (INFERENCE).

## The promises, with the place that keeps each one today

| | Promise | Kept by |
|---|---|---|
| **A** | *No room for the result.* After the FullHold, whatever request is refused, the stop line goes out whole, and after it the cuts and the projection as far as they find room; exit 3, `memory guard` | `e->state=HOST` after each refused request; `send=&r->fallback` |
| **B** | *No room for the paid line.* The same line goes out, since the event isn't paid yet: the block is dropped and no count moves | `record.failed` with `e.lined` |
| **C** | *That line asks for nothing.* Its spelling itself asks for storage in two places besides its buffer: `remaining` (a balance) and `natural` (a number). So "the buffer is large enough" isn't enough. | it is spelled before the hold |
| **D** | *It is the line of the moment before the hold.* The event moves on after it: `choose` changes `route` from wrong-kind to in or out of range and sets `index`, `read`, `box`; `compare` fills `reads`; `stage` sets `emitting`, `divided`, `part`; every one sets `box`. The line mustn't tell any of it. **A line spelled later from the same `event` would tell it.** | the order of the statements alone |
| **E** | *No room for the stop line itself:* nothing is held, nothing of the event is written, exit 3, `stop record storage` | `prepare_stop` returns false |
| **F** | *The stop line is longer than a record may be:* the run ends **here**, before the hold, with `record bytes`; in edition 4 also with the site and the visit. That is so also if the paid line would fit. | `fallback.over`, tested before `failed`; `A4_LINE` |
| **G** | *An ordered stop at `hold` or before the quote* is this line with another cause, and it ends the event with no request in between. An ordered stop comes before a `memory guard` of the same event (E4-e). | `HOLDS`, `STOPPED`; `controlled` |
| **H** | *The limit on open calls* is this line with `stack guard`: a call one too deep needs nothing after the line | `deep` in `event_step` |
| **I** | *The cuts* copy the member `stop` byte for byte out of the line that was sent. It must be there until the last cut is sent | `from`, `to`; `fallback` lives until `close_run` |
| **J** | *A fault of our own* (a dead block, a balance that doesn't add up) that the spelling finds is found **before** the hold and before any room is taken; exit 2 | `refuse`, then `r->fault` |
| **K** | *The disk is full, or a write is cut short:* what stands is a beginning of the record, cut at any byte; nothing is tried again, nothing later is sent, the payment stands, exit 3 `record transport` | `a1_transport` alone; it takes a finished line |
| **L** | *The run is stopped from outside:* whole lines stand, then at most one cut line, and never a byte of a line whose event wasn't paid. A paid line is spelled whole before the commit, and the commit comes before the first byte | `commit` takes `record`, then `a1_transport` |
| **M** | *Nothing between the first change of the state and the end of the commit can fail* | every request and test stands before `commit` |
| **N** | *The live record* counts a line as published also when its sending fails | `++r->published` in `commit` and before `a1_transport` |
| **O** | *Nothing is kept.* The buffer is given back once, on every way out | `free(r->fallback.data)` in `close_run` |
| **P** | *The planted controls* of the lines (`A1_FAIL_KIND` 1 and 2 with `A1_FAIL_AT`) refuse the n-th growth of the ready line and of the paid line, and the frozen answers say how each ends | `A1_WATCH` in `prepare_stop` and before `a1_record` |

## What follows for whoever wants to save the time

1. **D is the trap, C the second one.** Whoever spells the stop line only when it is needed must have (a) all its storage already, the two small requests too, and (b) the event as it was before the hold.
2. The room must be asked for **before** the hold, or E becomes A with nothing to send.
3. F needs the *length* of the stop line before the hold, or a bound that never says "fits" for one that doesn't, and never "too long" for one that fits. A bound that is only nearly right moves the end of a run near 4,000,000 bytes.
4. The number and order of the requests may change. So "refuse the n-th" before and after isn't the same trial, and the ends must be compared by *what* was refused and at which event.
5. The peak of memory may fall or rise: today both lines stand side by side.
6. K, L and N don't look at how a line was made. If the patch changes `a1_transport` or `commit`, that would be a surprise.
