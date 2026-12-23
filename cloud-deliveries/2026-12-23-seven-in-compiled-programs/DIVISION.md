# A division that finds no room

PROPOSED throughout. A division with a ≥ b needs b+1 digits beside its results, the remainder that runs along. The price has them in T. The image asks for them after the work is held and before it knows the construction. What if there is no room?

**Why the usual end doesn't fit.** The line of a memory stop says: the full pair [w,c] was held and is released. It is written before the full hold, when c is known. Here c isn't known yet. So this line would be false.

| | What the image does | True? | Cost |
|---|---|---|---|
| **A, built** | No line for this event. The run ends incomplete, exit 3, and stderr says `division buffer`. No projection | Yes: every line sent describes something that happened | None. The editions before end the same way when the digits of a sum find no room ("record storage" in `arith`) |
| **B** | The usual line, with `after` `hold` and a guessed or missing c | No | – |
| **C** | A new line: `HostStop` with `after` `work-hold`, only [w,0] held and released, then the projection with the cause | Yes, and it says the most | A new value in the edition, in MEMBERS and in every comparer. The line must be ready before the buffer is asked for |
| **D** | Ask for the buffer before the quote. If it is missing, use the existing line `before-quote` | Yes, in a form that exists | Room is taken before any work is paid, also for a division that will be refused. A missing buffer then hides a refusal for work |
| **E** | One buffer for the whole run, taken at the start | Yes | How long? Numbers grow during a run, so no length is enough |

**My lean: A now, C when the edition's text is opened next.** A says nothing false and needs no decision. C is better for a reader: today a run that ends for this reason has no projection, so it can't be told from the record alone why it ended. Changing from A to C later touches one place in `reckon` (`a4_event.h`) and one in the printer. It changes no record that exists.

**This is the owner's choice.** The path was read, not run: planting a failure of memory was excluded.

## Smaller choices in the division, also PROPOSED

- **The standing zero** of n divided by 0 is a block that the pool holds. If the pool already has a block of zero, it is that one. Otherwise it is made before the first event, in programs that have a `divmod`. So a division by zero needs room for the pair only. It costs one block in a program that never divides by zero.
- **All room before the first digit.** Quotient, remainder and pair are reserved together. If one is missing, the full pair is held, so the usual memory line is true.
- **The buffer's length.** The price counts b+1 digits. The machine takes as many words as the divisor has. No record says so.
