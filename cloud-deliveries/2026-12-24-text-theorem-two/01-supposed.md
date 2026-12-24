# What must be supposed, written before the Lean files were opened

Read for this: `compiler/m2/machine/LAYOUT.md` (with the writer patches), the emitted texts `sum.c.txt` and `nested.c.txt`, and in `compiler/m2/runtime` the functions `a1_step`, `a1_release`, `a1_move`, `a1_project`, `a1_abandon`, `a1_transport`, `m1_program_run` and what they call. Nothing of the Lean folder and nothing of the report except the lines that name the base. All of this is SOURCE unless marked.

**Words.** A *fault* is `r->fault`; a *resource stop* is `r->resource`; a *transport stop* is `r->transport_stop`; a *stop* is an event that wasn't paid. A run is *clean* if none of the first three happened and no storage was refused.

## About C

- C1. A `static` array with an initializer holds these values, in this order of members, when the run begins; `tickets`, `visits`, `projection` and `frame` begin as zeros.
- C2. Statements run in order; `if(!f(...)) goto stop;` calls f once and jumps iff the answer is false. `||` and `&&` stop early.
- C3. `for(size_t i=N;i-->0;)` visits N-1 down to 0, once each.
- C4. A literal string with octal escapes is the bytes that it says; two texts joined by a backslash and line end, a trigraph or a macro would be read otherwise, so a text needs to be free of them (or they need to be read as C does).
- C5. `A1_GUARD(...)` gives its text in the development build and nothing in the other. In both the text must mean the same but for the filled stack.
- C6. The machine stack holds the frames of `a1_root`, `root` and the runtime's functions.
- C7. The build defines `LOOM_A1`, `LOOM_A2` and `LOOM_A3` and none of the `A1_PLANT_*`, `A1_FAIL_KIND`, `A1_SEND_RECORD`, `A1_O9_LIVE`. The members of `node` and `image` depend on these.

## About each call

- S. `a1_step(r,f,i)`, for a local, a literal, the entry, a sum or a difference:
  - S1. supposes that `r` is clean and not yet stopped, that the cells of the operands of row i are full and owned by this frame, that the cell `dest` of row i is empty (only the development build looks), that a ticket is free (`preflight`, else the fault "ticket table"), and that this site's count of visits and the prefix are below 2^62-1.
  - S2. If the allowance suffices and the schedule doesn't stop here: writes exactly the line of the paid event, puts the value into the cell `dest`, adds the price, answers true.
  - S3. If the work or then the construction doesn't suffice, or the schedule stops here before the quote, in the hold or after the commit: writes the line of the stop (after "commit": of the payment, whose cell is then **full**), then, only if that line went out, the lines of the cuts; answers false. The three members `fault`, `resource`, `transport_stop` stay empty.
  - S4. An answer false is **not** always such a stop. Rare cases:
    - a. *Storage refused at the stage* (`allocate_block`, `a1_reserve`): writes a stop line with the cause "memory guard", state `HOST`, and **no** fault and no resource. The text goes on to the projection and writes a whole, well-formed record, which isn't that of the program's run; only the end status (`M1_INCOMPLETE`, "memory guard") says so.
    - b. *Storage refused while a line is made* (`record.failed`): for a primitive with its line ready, the same as (a); else the resource "record storage", and nothing written.
    - c. *A line of more than 4,000,000 bytes* (`A1_RECORD_BYTES`): the resource "record bytes", nothing written. It needs no lack of storage: a sum of two numbers of some hundred thousand digits is enough, since the line holds the reads of the digits. So **no** sentence "for every input the step writes the event's line" holds of the real runtime without this exception.
    - d. *Account capacity, quote capacity, stage size*: past 2^64-1, a fault. An allowance beyond `size_t` is cut to `SIZE_MAX`; correct as long as the sums stay below, which the test beforehand makes sure.
    - e. *Transport*: a write that fails or is partial sets `transport_stop`; the record is then a proper beginning, maybe in the middle of a line.
  - S5. Both operands may be the same *block* (two locals that read one parameter): owners are counted, so this is harmless. Both operands the same *cell* doesn't occur in a text by L2, which gives each place its own row.
  - S6. A sum with a value of width... the width of 0 is 1, so nothing has the price 0. An empty tuple as an operand gives none.
  - S7. If the operands aren't both numbers, the value is none, with another line and price.
- R. `a1_release(r,f,i,cleanup)`: for a full, owned cell it empties it, frees the ticket, drops one owner and answers true, and writes no line. For an empty cell it answers `cleanup`, with a fault if false. So the release in the good way supposes that the cell is full; the one in the sweep supposes nothing about full or empty, but still an owner that fits if it is full.
- M. `a1_move(r,f,i)`: the cell is full and owned, the place of the result is empty. No line. Without that a fault.
- P. `a1_project(r)`: 
  - P1. with the last event paid and a value at the result: writes the line of the result and, **if the offer has a `reading`, one more line**, the reader's.
  - P2. after a stop: writes the line of the stop, without value. A stop "after commit" too: `b` is asked for only with `stop==PAID`, and the value was swept before.
  - P3. fails without a line past the limits of bytes, accesses and depth (`A1_PROJECTION_BYTES`), or if storage or transport fails.
- A. `a1_abandon`: gives up the open argument sets of this frame, none in a text without calls. No line.

## Around the text

- W1. `m1_program_run` calls `a1_root` only if the offer fits the image (hash, profile, declarations, schedule with a target that has an event), the catalogue is in order, both parts of the allowance are there, the selection names a known site and its visit isn't 0, and no other ground was found. Otherwise the record is a report or none. So the statement about `root` needs "this start is admitted".
- W2. The `subject` in the image must be the hash of the document, else the offer is refused: any change of the document which leaves the tables the same still changes that text.
- W3. `valid(im)` must accept the tables, else no line at all.
- W4. The rows give the *names* that stand in the lines (definition, occurrence, site, literal): a text with a wrong name writes a wrong record though every value is right.

## What I'd expect of a right theorem

The list must contain S1 as *premises that are proved from the text* (full, empty, free ticket) and not as gifts; S4a to e and P3 as an explicit "or the run says itself that it is incomplete"; W1 to W4; C1 to C7. A sentence "`a1_step` gives the event that the program has next" would be too strong if "next" is not computed from the row and the cells: it would then already say what is to be proved.
