# Part A, line by line

Written 2026-12-24T11:39:18Z. SOURCE, read or run here on Linux (GCC 13.3, OCaml 5.5.2), unless marked. MEND-ONLY.patch is `mend`.

**Page first.** [OWED-FIRST.md](OWED-FIRST.md) was pushed before any file of the delivery was opened. OWED.md there says the same on price, lines, members, projection, exit, order and owners; no difference. It adds the 64-frame stop, rightly: that comes under the hold of the call.

## The mend in the runtime

| Lines | Right | Needed | Short |
|---|---|---|---|
| `a1.h` `a1_covered` | yes, also for no parameters and for a head that isn't the last | yes: two places ask the same | yes |
| `a1.h` fields `failure`, `failure_room`, `failed_arguments`, `failed_definition` | yes | yes. `failure_room` is what stops a write past the end | yes |
| `a1_rules.h` `reserve_failure` | yes: greatest number of parameters among definitions without cover | yes, contract 88 and 110 | yes |
| its call in `a1_runtime.c` | yes: after the pool, before the first event, not for a report or a refusal | yes | yes |
| `a1_match`, the checks | yes: whole vector before the line, line before the first move | yes, contract 88. The checks can't fail in a sound image | yes |
| `a1_match`, `a1_matched(…,s->alternative)` in place of `k` | the same value | only so that `a1_rules.py` still finds its line once | yes |
| `a1_match`, the move | yes | yes | yes |
| `a1_match`, **`r->open=0`** | harmless | **no.** Only `a1_cut` reads it from there on, and that runs only at a stopped event. Without it no byte changes. Its comment names an effect that it doesn't have | **taken out** |
| `a1_runtime.c`, no release after a fault | yes: contract 88 sends a failed check to the internal fault path, and `close_run` still counts what is held | yes: else the second fault hides the first | yes |
| `a1_records.c` `context` | yes | yes | yes |
| `walk_value` with a count as argument and answer | yes, one count over all arguments | the old form was right too; this keeps the lines that older tests edit | yes |
| comments | right | yes | yes |

## Does another program notice?

**No.** 35 drawn programs with a head of variables in every definition by rules and 20 without rules: the same sequence of requests for storage (kind, size, order), the same output, exit and live record as with the base alone ([checks/store.py](checks/store.py)). The run's own record on the stack is 32 bytes larger (INFERENCE, from its fields).

A program whose rules always fit, but without a head of variables only (say `a.0(x)` and `a.1(x)` for all of `a`), can't be told from one that fails; it was refused before. It now asks once more, for 24 bytes for each place.

## The room

- **Size:** the number of parameters of a definition is in the image. The room has as many places as the widest definition without cover.
- **Arguments larger than that:** there is no such thing. A place holds a handle (block, ticket, generation), not the value. More places than room can't come from a sound image; the check `n>r->failure_room` makes it an internal fault, before the line. Large values only matter for the length of the projection, whose store is asked for at the end; if it is missing, the run is incomplete.
- **Shared cells:** two arguments may name one value; each has its own ticket and its own hold, so each is given back by itself. The cells that rules share are those of the variables, behind the parameters. They are still empty when no rule fits. After a jump or a hand-over the parameters are those of the last call.
- Contract 110 says "Preallocate before decode". The room comes after the decoding. No event has happened yet, so no record can show it. PROPOSED: leave it; a fixed array in the image would change the printed text of every program.

## The kept tests

| Test | Does it still test what it was made for? |
|---|---|
| `rule_shapes.py` | yes. The two refusals are now texts that are looked at; the entry by rules is still refused |
| `a1_offer.py` | yes. 201 + 21 = 222 images; "capture of a definition by rules" was hidden behind the old refusal |
| `e3_offer.py` | yes, and "enter" now also asks that there is no failure |
| `e3_stops.py` | yes, better: the three cases run as the edition has them, without a rule added |
| `a4_set.py` | yes. Its three documents now count as matches |
| `a1_rules.py` | yes. The fault taken out is no fault any more |
| `a1_case.py` | yes. The file itself is unchanged |
| `plan_runs.py` | yes, **one sign too weak:** the model took a payment with the ordinal of the failed call itself for an argument's. The runtime refuses that. `>` is now `>=`, and nothing else changes |
| `a1_analysis.py` | yes: one argument more, the old value if it isn't given |

## The new test, and my faults

`a1_unmatched.py`: 20 starts agree with the pinned OCaml's build of the evaluator, 43 changes come out as said, 1,096 refused requests.

| My fault | new test, as delivered | `a4_set` (its 3) | `a1_rules` starts | `e3_offer` | runs that differ in 24 drawn programs | |
|---|---|---|---|---|---|---|
| one argument too few is kept | sees | sees | – | – | 16 | |
| each argument of the line has the first one's payment and origin | sees | sees | – | – | 16 | |
| the search is paid twice, after its line | sees | – | – | – | 1 | |
| every rejected head costs one work | sees | sees | – | – | 24 | |
| open subjects stay open | – | – | – | – | – | no fault: the line was needless, and is gone |
| only the last head is asked for cover | – | – | – | – | – | **a gap.** The new test has a start and a change for it now, and sees it |
| only the first head is asked for cover | sees | – | sees | – | 26 | |
| room is counted in heads, not in parameters | sees | – | – | – | 4 | |
| arguments are numbered from 0 in the projection | sees | sees | – | – | 24 | |
| the failing definition is that of the frame's first call | – | – | – | – | – | no fault: the call of the frame always names this definition |
| what is left is shown, not what was left at the selected event | sees | – | – | – | 4 | |
| nothing is given back at the end | sees | – | – | sees | 24 | |

So ten real faults: nine were seen by the new test as delivered, all ten by the test as it should go in. "–" means that the test passes with the fault.

## Run by me

| What | Result |
|---|---|
| my drawn programs ([checks/gen.py](checks/gen.py)), both observers, all bytes, exit, owners | 270 drawn, 16 left out since their record is longer than 3 MB; 254 programs, 508 runs, **0 differ**, with the mended patch and again with the final one. 280 runs end where no rule fits, 202 of them inside open forms, 96 after bindings were thrown away, 34 in a definition reached from `d` ([results/drawn.txt](results/drawn.txt)) |
| the same with address, undefined and leak checks | 24 programs, 48 runs, clean |
| kept tests on the mended patch | all 24 that build images and all 25 without pass ([results/kept-mended.txt](results/kept-mended.txt)); edition 3's twelve documents by rules: 0 failed |
| on the final patch | the new test, `a4_set`, `e3_offer`, `e3_stops`, `a1_rules`, `a1_analysis`, `a1_offer`, `a1_case`, `a4_compared`, `plan_runs`, `rule_shapes`: pass |

NOT RUN: Windows and the pinned compiler; `a1_e2_rows.py`, `a1_e3_rows.py`; `check_pins.py`; the development mode on my own programs; the kept tests not named in the last row on the final patch.

## The patch as it should go in

[A-FINAL.patch](A-FINAL.patch) on edition 4's eight patches. [A-NITS.patch](A-NITS.patch) is what I changed on MENDED.patch: one statement of the runtime taken out, `>=` in the model, one start and one change more in the new test, two needless pieces of text gone from it. No runtime line is new.
