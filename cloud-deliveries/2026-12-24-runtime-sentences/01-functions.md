# What the runtime's functions do to the state

Written from `compiler/m2/runtime` at 8ba9ad83 (production build of an E3 image: LOOM_A1, A2, A3; A1_DEVELOPMENT 0) **before** `Assumed.lean` was opened. The commit order of this branch shows it. SOURCE for every line here is the named function; how the lines are grouped is INFERENCE.

Which functions: the bodies of the three texts of the delivery (`sum`, `nested`, `deep`) call `a1_step`, `a1_release`, `a1_move`, `a1_project`, `a1_abandon`, and nothing else of the runtime. They are called by `a1_root`, which `m1_program_run` calls. The program supplies `a1_image`, `a1_root`, `a1_cell_name`, `a1_cell_full`, `a1_empty`, `a1_full`.

## The state

`run r`: `prefix` (commits so far), `activation` (activations so far), `formed` (values formed so far), `published` (lines), `spent`, `latest`, `sample_cost`, `sample_spent`, `sampled`, `stop` (PAID, WORK, CONSTRUCTION, HOST, AFTER; starts as PAID), `cause`, `controlled`, `resource`, `fault`, `transport_stop`, `accepted` (bytes), `pending`, `fallback`, `dying`, `result` (the cell of the image, `projection`), and the arguments' `depth` and `used`.
`activation f`: `cells`, `number`, `origin`, `caller`, `call`, `bound`, `level`.
The image has `tickets` (one row for each live handle: block, holder, activation, ordinal, visit, generation, assigned, site, bound, origin, subject, payer) and `visits` (a counter for each node).
A block has `refs`, `state` (PRIVATE, LIVE, DYING, FREED), name, digits, width.
Outside it: the bytes on `sink`, and the counters of `live.c`.

A cell is *owned by f* if `owner` accepts it: its block is not null, its index is in the table, the ticket's block is not null, the generations agree, the ticket's holder is this cell, its activation is `f->number` (0 for the result cell), the ticket's block is the cell's, and the block is LIVE with `refs` > 0.

## a1_step(r, f, i): one event of node i

Order of what happens:

1. `op > CASE`: fault, nothing else changed.
2. `visits[first(i)]` is A1_LIMIT: fault. Else it is counted up, **whatever happens later**, and copied to `visits[i]`.
3. For a node that is no primitive, find the block: ENTRY takes `r->input`; LITERAL takes `r->literals[first(i)]`; LOCAL takes the block of `cells[binding]`, which must be owned by f; a CALL has none. No block, or a dead block: fault.
4. The schedule stops this node at this visit *before the quote*: the line of the stop is made; HOST, `controlled`, no price looked at. **This comes before the operands of a primitive are looked at.**
5. Otherwise, a node that is no primitive costs (1,0). `spent.w` is SIZE_MAX: fault. Grant W < `spent.w`+1: WORK with a deficit of 1. Else a scheduled stop *under the hold*: HOST, `controlled`. Else PAID. ENTRY and CALL fault if `activation` is A1_LIMIT.
6. ADD and SUB: both operands must be owned by f, left first (they may be the same cell). Both natural: the price is from the widths alone (work) and from the digits (construction, the width of the result; a difference that would be negative is 0, and the width of 0 is 1). Sums past size_t: fault. Work short: WORK, before the digits are read. Construction short: CONSTRUCTION. Then the hold schedule: HOST. Then the block is made, PRIVATE, named `formed+1`. No storage: HOST with the cause "memory guard". One operand no natural: price (left width + right width + 1, 0), result the built-in none.
7. PAID and the schedule says *after the commit* at this visit: AFTER. A cut therefore wins over a planned stop after the commit.
8. Unless HOST, the record is made. A fault met by the printer cancels; a record over 4,000,000 bytes is the resource "record bytes" and nothing is committed; no storage for it turns a primitive's PAID into HOST, and for the others is the resource "record storage".
9. PAID or AFTER: checks (block live or private, `refs` not SIZE_MAX, a free ticket, `prefix` not A1_LIMIT), each a fault. In production a full destination cell is **not** tested; it would be overwritten and its ticket lost.
   Then the commit. ENTRY: `activation`+1, and f gets that `number`, `origin` (0, visit, prefix+1), `bound` prefix+1, `level` 1. `prefix`+1. `published`+1. The **first free** ticket gets the block, the cell, `f->number`, the ordinal `prefix`, the visit, its old generation, not assigned, the site i, and zeros in the rest. The cell gets block, index and generation. If the block was PRIVATE, `formed`+1. The block is LIVE and has one owner more. `spent` grows by the price; `latest` is the price. If the node and the visit are the selected ones, `sampled`, `sample_cost` and `sample_spent` are set.
10. `stop` and `cause` are set from the outcome **in every case that did not cancel**. If nothing was committed, `published`+1. The line is sent. If that fails: `transport_stop`, and the commit stays.
11. The answer is true only if there is no fault, no resource, no transport stop, and the outcome is PAID. After AFTER the value is in its cell, and the answer is false.

What it does not do: it never looks at `r->stop`, `r->fault` or `r->resource` on entry. A step after a run has ended still counts a visit, pays and commits if it can, sets `stop` again to its own outcome, and prints unless `transport_stop` is set. Only its answer may be false.
A step whose line cannot be sent leaves `stop` PAID (or its own outcome).
A cancelled step leaves `stop` as it was, but the visit is counted.

## a1_release(r, f, i, cleanup)

`i` = SIZE_MAX means the result cell. The cell is empty: with `cleanup`, true and nothing changed; without, a fault. The cell is full but not owned by f: a fault (the first fault stands or is overwritten: `fail` overwrites, `fail_holder` does not), nothing else changed. Else: the cell becomes all zero, the ticket all zero with its generation one higher (32 bits, so it wraps), the block has one owner fewer. At 0 owners a natural is freed; a tuple's slots are released one after another, without recursion. The answer is false only if a slot is empty or dead. With `cleanup` a full cell is treated just as without it.
It writes no line, and changes neither `prefix` nor `spent` nor `stop`.

## a1_move(r, f, i)

`cells[i]` must be owned by f; else a fault. Then the result cell gets the three members of the cell, the ticket's holder is the result cell and its activation 0, and `cells[i]` is all zero. In production a full result cell is **not** tested: it would be overwritten. It never looks at `stop`.
Owners, generation, ordinal and site don't change.

## a1_project(r): the closing line

`stop` is PAID: the block is that of the result cell. Empty: a fault "missing projection owner", no line. Dead: a fault, no line. `stop` is anything else: no value is printed even if the result cell is full; the line says the axis (work or construction) or the cause (HOST, AFTER).
One line is sent. With the linked observer it has the balance, and the price of the selected event: the sampled ones, or if the selected event was never paid `spent` and (0,0). It gives nothing back, and changes no cell. `published`+1 unless the line failed. No storage or too long: a `resource`; a write that fails or is short: `transport_stop`; both answer false. If `transport_stop` was set before, nothing is written, `published` still grows, the answer is false.
It can be called twice, and then writes two lines.

## a1_abandon(r, f)

While the top argument set belongs to `f->number`, it is taken off. With no open set it does nothing. (`depth` 0 in all three texts.)
A frame that never paid its entry has the number 0.

## The end of m1_program_run

Before `a1_root`: the image and the offer are checked, the pool is made. `spent`, `prefix`, `formed`, `published` are 0, `stop` is PAID, all cells and tickets are empty.
After it: every remaining ticket is released (counted as a backstop), the pool is given back, and the status is decided: a fault gives INVALID whatever `a1_root` said; a resource or a transport stop gives INCOMPLETE; DONE with `stop` HOST and not `controlled` gives INCOMPLETE "memory guard".

## The functions of the program text

`a1_image` gives the address of a constant. `a1_empty`, `a1_full`, `a1_cell_name`, `a1_cell_full` give a constant text and change nothing. `cell_name` in the runtime steps over the first words "full destination " of `a1_cell_full`, so it rests on every such text beginning with them.
