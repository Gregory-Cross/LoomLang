# Part 7 · The compiled side: where the count would stand

By reading only; NOT RUN (the runtime includes windows.h). Lines at commit 9703460. RT = `compiler/m2/runtime/a1_runtime.c`. A subagent read the files; I checked the lines marked ✓ myself.

## Life of a block
Reads share a block by its count of owners. Edition 3 has no interning and no late release. A block comes to life only in `commit` (RT:1103 ✓) and dies only in `died` (RT:102 ✓). The order of releases matches §15.13 at every event (INFERENCE): operands after the commit, a let's binder after its body's result, parameters last to first, and at a self tail call binders and parameters once the new arguments wait.

## Sketch
| Event | L check, after C and before the hold | asks |
|---|---|---|
| tuple, case | between RT:1413 ✓ and 1414 | `request.c` |
| add, sub | after the size pass, between RT:1316 ✓ and 1322 | `request.c` |
| length | between RT:1469 ✓ and 1470 | `request.c` |
| compare | `a1_order.h`, between 74 ✓ and 75 | 2 |
| entry, call | after the check of work at RT:1574 ✓, before the depth stop at RT:1579 ✓ | the constant of the site |
| read, get, wrong kind, self tail call | none | 0 |

- `live` rises in `commit` by `request.c`, and by the site's constant for the entry and a call. `commit` doesn't know that a call is a self tail call; the caller does and has to pass it on.
- `live` falls in `died` by the shallow size, if the block isn't of the pool, and in `a1_return` (RT:992 ✓) by the same constant as at the call.
- The shallow size needs no new field: the width of a natural, else arity + 1.
- The site's constant is a new column of the node table. By "at the call" it is 1 + the filled cells left at that call; `verify_definition` (`machine/calls.py:566` ✓) follows that set. By "path" the largest set over a body would have to be worked out there.
- A new outcome beside WORK and CONSTRUCTION, a third grant in the offer (`integration/child.c`), and the fields of the record (`a1_records.c:547-597, 835`). This is most of the work.
- `live.c` counts owners and blocks, no sizes and no peak. It can serve as a check at the end: `live` must be 0 before the pool is closed.

**Cost** (INFERENCE): a few machine instructions for each formation, death, call and return, none for a read or a move, three numbers of 64 bits for a run. Building the record line of an event costs far more. Live size stays below spent C plus open calls, so the 64-bit rule for those covers it; a sum past it is a fault, as today.

## The depth of 64
`DEPTH = 64`, "Provisional", `machine/a1_emit.py:26` ✓. The 65th open call ends as a stop of the host with cause "stack guard", nothing paid, exit 0. I found no derivation of the number. The tables of owners are laid out for 64 calls, and the frames lie on the C stack.

How the two fit together:
1. They are different things. L is a grant and its stop is a result that the reference shares. 64 belongs to a build; its stop is never agreement (CONFORMANCE.md).
2. Every open call counts at least 1, by all rules but "blocks only". So with L < 65 the depth stop can't occur. Beyond that it still can.
3. At one call L comes first, then the depth. The reference has no depth, so with this order a live stop at the 65th call agrees with it.
4. When the depth becomes storage taken from the heap, L already bounds the number of open calls, and the table can grow up to L entries. Then 64 can go. While the frames stay on the C stack, L can't replace it: 4,000 bytes for each cell of L is no bound anyone wants.
5. PROPOSED until then: the manifest names 64 and the run's report says which of the two came first. The session that looks at 64 should know point 4.

## Also met before L
4,000,000 bytes for a record line and for the projection (`a1_records.c:12` ✓), 8,000,000 bytes of output for a child, 4,000 bytes for a frame (about 160 cells of 24 bytes), so the 200-field tuple of part 3 doesn't build at all. A definition by rules without a last head that always fits is refused at build (`machine/choices.py:189` ✓), so failures don't arise there yet.
