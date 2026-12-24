# Trial of the sentences about calls: a harness of its own, both editions

**Verdict: no sentence is contradicted.** E3: 7,788 runs, 1,195,468 checks, 0 violations. E4: 9,366 runs, 2,482,254 checks, 0 violations. All planted faults are seen (23 of 23, 34 of 34).
E3's `r_receive` and `r_return` don't hold word for word in E4; what replaces them is in the E4 table. All claims are SOURCE (measured here) unless marked.

## The harness
`trial.h` stands behind `#include "a1.h"` in program.c and sends each runtime call of the text through `trial.c`. Before and after the call it takes a snapshot of every live frame
(address, number, bound, level, call, origin), every cell (block, ticket index, generation, a digest of the value's whole content), `spent`, `prefix`, `activation`, visits, open sets, result,
end words, and in E4 `handed` and `waiting`. The state after a call is **predicted** from the state before and the image's table, then compared. The state before a call is compared with the
last one plus what C may do in between (nothing, enter, leave). So a change that no sentence names is a violation too. `sentences.py`, `at.py` and `next.py` were not opened.
The harness is transparent: 108 runs in each edition against the same image without it: same exit, bytes and stderr.

Programs: the 5 texts, 67 documents of the set (51 plain, 16 with rules), own ones `nested`, `nested-jump`, `mutual`, `rotate`; in E4 also the starts of `a1_hand.json` (101).
Varied: inputs, W 0..40 and C 0..12, plans (before-quote, hold, commit) at every call and visits 1 to 3, depths 2, 3, 64. The whole matrix ran with gcc -O0; inputs, W and C and plans at depth 3
also with gcc -O2, clang -O0, clang -O2 for program.c. Exit 2 or no harness line (E3 144 runs, E4 84): the start was refused before `root` (equal pool values, or a screened analysis), so nothing was checked.

## Counts (violations: 0 everywhere)
| sentence | E3 | E4 | kinds |
|---|---|---|---|
| 1 enter: frame empty, arguments gone, all else the same | 10,002 | 16,064 | arity 1 to 4, one or more sets open, frames 2 to 64 |
| 1 `pass` is exactly the arguments' blocks | 10,002 | 16,064 | E4: 8,288 of them behind a carry |
| 2 receive / close / open | 15,504 / 10,002 / 16,949 | 56,658 / 28,215 / 37,150 | open never false; close with other sets open 1,449 / 5,701 |
| 3 r_call, true (spent +1, +0; no cell) | 13,673 | 31,618 | step 10,002, tail 3,671 / step 16,064, tail 15,554 |
| 3 r_call, false | 1,733 | 2,116 | no work 120 / 170, planned 566 / 909, stack guard 751 / 584, commit 296 / 453 |
| 4 return | 3,772 | 6,879 | natural, tuple, case; E4: 3,660 to another row than `f->call` |
| 5 jump | 3,671 | 3,403 | arity 1 to 4, also in `root` |
| 6 leave, against the last call AND against the entry | 10,002 | 16,064 | true 3,772 / 6,879; false: no work, no construction, planned or guard, commit |
| 8 release (full; cleanup on empty too) | 156,760 | 300,152 | |
| nothing between two calls of one function | 336,578 | 715,884 | |
| extra: each full cell and its ticket name each other | 364,226 | 769,445 | after every call without a fault |
A false call at `commit` HAS paid (spent +1, prefix +1, activation +1). At `before-quote`, `hold`, stack guard and too little work nothing is paid; the visit counts in each case.
Extra events (`a1_enter`, `select`, `match`, `bind`, `move`, other steps, `abandon`) are checked too, `select` and `match` only for everything outside the own frame.

## Planted faults (logs/e3-faults.txt, e4-faults.txt, e4-faults-clang.txt: each with the sentences that saw it, counts, exits)
| fault | seen by | exit |
|---|---|---|
| return leaves the callee's cell full; writes one cell off | 4, tickets; 4, 6 | 0; 2 |
| jump moves argument 1 into 0; swaps two; leaves a cell; keeps its set | 5 | 2; 0; 0; 2 |
| receive forgets a cell; empties the caller's array | 2 | 2; 0 |
| text: calling block keeps a cell; `pass` swapped; frame begins full | 1 | 0; 0 (E4 0 and 3); 0 |
| call costs 2; costs C; clears an argument; paid without work | 3 | 0; 0; 2; 2 and 0 |
| close pops twice; pops nothing; open one place short | 2, 6 | 2; 0; 0 |
| release empties a second cell; cleanup in the callee empties the caller's cell; abandon leaves a set | 8; 6; abandon | 2; 0; 0 |
| return pays 1 more; return changes the value's content | 4 | 0; 0 (E4 0 and 3) |
| E4: hand keeps a cell; crosses arguments; closes the set; other origin; checks after the first move | hand | 0; 0; crash; 2; 2 |
| E4: receive without origin; without reset of `handed`; carry with a rest; carry one short | receive, carry | 2; 2; 0; 2 |
| E4 text: driver's array changed; no way; one turn only | pass, lost, next way | 2; 2; crash |
15 of the 23 in E3 and 16 of the 34 in E4 end with exit 0 in every run of the production build, so the exit alone doesn't tell them.

## (a) The edge of the tables (logs/e3-edge.txt, e4-edge.txt)
- `set_count` one too small: `a1_open` gives false, **exit 2**, `argument set table`. `position_count` one too small: **exit 2**, `argument set width`. Same in E3 and E4, gcc and clang -O2.
  In E4 this too is `fail`, not a limit with exit 3.
- The emitter's number **is reached exactly**, at depth 64 as well: `leaf` (main calls a function without calls: 1 set, 1 place), `leaf-3-deep` (id(id(id x)): 3, 3), `leaf-second-place` (2, 4),
  `root-jumps` (1, 1). At depth 1 every program here reaches it. One smaller fails each time. So `r_open` needs the emitter's number, no less.
- In programs where two or more frames of the longest chain contain calls it wasn't reached (`nested`: number 3, 5 at depth 2, 3; reached 2, 3). INFERENCE: the number adds the nesting w of
  every frame, but a callee closes its call's own set before it opens one, so a waiting frame holds at most w-1. The number then has slack of at least 1 for each waiting frame with calls.

## (b) A call in the last allowed frame (logs/e3-last.txt, e4-last.txt; the same table at depths 1, 2, 3, 64)
| plan at this visit | enough work, E3 | enough work, E4 | one unit too little, both |
|---|---|---|---|
| none | exit 0, `stack guard` | **exit 3**, `stack guard` | exit 0, axis work |
| before-quote | exit 0, the plan's cause | exit 0, the plan's cause | exit 0, the plan's cause |
| hold | exit 0, the plan's cause | exit 0, the plan's cause | exit 0, axis work |
| commit | exit 0, `stack guard` | **exit 3**, `stack guard` | exit 0, axis work |
Order: before-quote, then work, then hold, then the guard; commit is never reached. With `hold` ordered with the cause "stack guard" too the exit is 0, with `commit` and that cause 3.
E3: a plan with that cause that doesn't act still gives exit 0 and `stack guard`, as `Memory.guard` says. `a1_tail` never meets the guard.
E4, exit 0 with a `stack guard` that the plan didn't order: **never** in 10,368 runs at depths 1, 2, 3 (736 ordered ones: each record equals that of depth 64; 3,382 with exit 3: none equals it).
With the planted fault "the limit counts as an answer" the comparison fails, as it should.

## Sentences for E4 (each tried in the way above, 0 violations)
| sentence | tried |
|---|---|
| `a1_carry(r,call,given,pass,room)`: for j < arity(call) `pass[j]=given[j]`, the other places up to `room` are empty; `given`, `r`, frames and tickets stay | 8,288 |
| `a1_hand(r,f,i,pass)`, true: `pass[j]` = the cell of argument j, these cells are emptied, and then f's whole frame is empty; places from the arity on stay as they were; ticket: holder `pass+j`, activation still the old one; `r->handed=i`, `r->waiting=f->origin`; call i's set stays open; spent, prefix, activation, visits, other frames stay | 12,151 |
| `a1_hand`, false: `r->fault` is set, nothing has moved, the run ends with exit 2. Never without a planted fault | 4 (planted), 4 twins seen |
| next way of `group_N`: a fresh empty frame, same `caller` and so the same `level`, `call=r->handed`, number = activation, bound = prefix; `pass` is the driver's array as `a1_hand` left it | 12,151 |
| `a1_receive(..0..)` when `r->handed`≠0: also `f->origin=r->waiting` and `r->handed=0`; else as in E3 | 12,151 |
| `a1_return`: the value goes to `nodes[f->origin.site].dest` in the caller, not to that of `f->call` | 6,879 (3,660 differ) |
| `group_N` gives true iff its last definition did so by `a1_return`; at the first false it gives false at once. Then `handed` is 0, the call's set is closed, frames below are as at the entry but for the returned cell | 16,064 (with calls without a driver) |
| `a1_lost` is never called; a call that is handed over needs no room below the limit (`a1_tail` has no guard) | 0 calls |
`handed` is reset only in receive 0. That is safe: a call without arguments is refused by the emitter (tried).

## NOT RUN
Development mode; -O2 for the runtime units; sanitizers; the Windows compiler; the observer `linked-exact`; failures of storage or of the output (false by `resource` or `transport`); account capacity;
depth 1 in the big matrix (only in a and b); programs whose frames have more than 72 cells; the direct value that `definition_N` or `group_N` returns (read from where the caller goes on);
W and C and plans for the set's own documents (only W 3, 9, 17 and the start's own); any proof.
Again: `TREE=e3|e4 [CC=clang] [OPT=-O2] python3 batch.py bare|inputs|grantsD|plansD|set|hands`, `faults.py`, `edge.py`, `last.py table|sweep K/9`, `false.py`, `totals.py`.
