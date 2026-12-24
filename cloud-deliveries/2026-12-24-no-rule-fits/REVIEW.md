# The patch, line by line

SOURCE unless marked: read and run here, on Linux. "Author" is the worker who wrote UNMATCHED.patch. Contract numbers are lines of `contract` in E3's descriptor.

**Does it still apply strictly?** Yes: `git apply --check --index`, no offset, no fuzz, no white-space fault. The five files have the same bytes in the final series as in its forerunner, and before and after the patch they have exactly the digests that the author wrote down.

## Runtime

| Lines | Verdict |
|---|---|
| `a1_rules.h`, `a1_match`: no rule fits | **Right.** All checks (the call was the last one paid, its target, one payer, each payment before the call) stand before the line, the line before the first move. `owner()` has already checked cell, ticket, generation, holder and block of each argument. Two arguments can't have one ticket, since a ticket has one holder |
| the same: `calloc` of the room | **Mended (1).** It asks for storage at the very moment when the run ends. Contract 88 and 110 want the room laid out before the run |
| the same: `resource="failure storage"` | **Mended (1).** The comparer (`a1_compare.py`, `RESOURCE_ERRORS`) doesn't know the word. A run that only lacked storage would get `comparison: established mismatch` (INFERENCE from the code; `resource_name` answers `None`, SEEN) |
| the move into the room | **Right.** Source cleared, holder and activation changed, count of owners unchanged, no step between that can fail |
| `r->open=0` | **Right.** No `analysis-subject-cut` follows a failure (contract 90, MEMBERS) |
| `a1_runtime.c`, release before `close_run` | **Right after storage and transport faults.** **Mended (2):** it ran also after an internal fault. Contract 88 forbids that, and its own fault then covered the first one: `holder pair` stood on stderr instead of `failure projection owner` (SEEN) |
| `free(r->failure)` in `close_run` | Right. Nobody reads the holders of the tickets after that |
| `a1.h`, `FAILED_CALL` at the end of `outcome` | Right. Every place that asks for `stop` or `state` was read; none takes "neither paid nor host" for a refusal, except `cause_field`, which isn't asked now |
| `a1_records.c`, first line (`head_coverage`, `possible_effects`) | Right for every definition by rules, also one that nobody calls. Written shorter in the mend |
| the line of the search | Right: order of members, every head, no `selected`, `failure` with all arguments, equal ones repeated |
| the projection | Right: accesses of all arguments in one list with one count and one limit, `failure_argument` in its place, numbers bare and all else in quotes, sample of linked-exact. All ways out free what they took |
| `valid_rules` | Right. The other checks on heads stay |

## Compiler

`choices.py`: the refusal goes, the other three stay. `heads` is still used. No printed text changes, and nothing in the lowering relied on it ([PLACES.md](PLACES.md)).

## The four questions of point 2

- **Who owns the arguments?** Until the call's commit the caller's temporaries, then the parameter cells of the new activation. The search only borrows. After the line is sent: the run itself, in a row of cells outside every frame. All frames are cleared before the projection, which reads from there. Then the last argument goes first.
- **The storage for the ending can't be had.** Every request was refused in turn in three programs, alone and with all later ones: 1,096 runs, each exit 3, a right beginning and nothing left over. In the mended patch the failing call needs no storage for its arguments; without that room the run doesn't start.
- **The record can't be written.** Line not stored, line not sent, projection not stored: exit 3, the line before stays, and the arguments go back from wherever they are.
- **A planned stop or the allowance at the same event.** Both come first, as the pages ask: at `before-quote`, `hold` and `commit` of the call no head is tried and no line of the search comes. If the work is short, the line says `unreached`. A stop planned further out never comes.

## What I had written down before

[OWED.md](OWED.md) against the compiled program: all of it holds, with two slips of mine that touch no rule: the live record calls the end `done`, not `ok`, and the example here declares `a` with 2 alternatives.
