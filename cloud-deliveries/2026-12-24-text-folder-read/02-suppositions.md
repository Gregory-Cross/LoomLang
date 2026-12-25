# 2. The five suppositions

Written 2026-12-25T03:55Z. Line numbers: `compiler/m2/runtime/a1_runtime.c` at 24500252. RAN or READ is said each time; Linux, gcc 13, production form.

**For every text that the compiler writes, no false one was found. For two kinds of text that the delivered check also accepts, suppositions are false of the real runtime.** The README says that nobody need believe the program that writes the texts, so the check must refuse them. The mend is two clauses in `CText.sound` (patch 02); no proof changes.

## The two holes

SOURCE, RAN by a subagent and again by me: [tries/holes.py](tries/holes.py), [logs/holes-delivered.txt](logs/holes-delivered.txt).

| | A choice declared twice, `p/2` and `p/3` | A driver's array of 2^64 + 1 cells |
|---|---|---|
| Text | `choices[]={..,{"p","2"},{"p","3"},..}` | `cell pass[18446744073709551617]`, and the same number in `a1_carry` |
| Delivered `textcheck4` | accepted | accepted |
| Lean reads | the first `p` (`lookup`) | 2^64 + 1 |
| C reads | the one that halving meets first (line 390, `choice_number`) | 1; gcc only warns |
| Real run | input `p/2`: exit 0 and a **report**, where Lean counts no ground. Input `p/3`: exit 0 and a **run**, where Lean counts one | reads outside the array: signal 11, or stack-buffer-overflow under the address check. With 2^64 + 2: exit 0, right record |
| False | `s_report` and `s_run` | `c_enter` (the second argument isn't in `pass`); then nothing holds of `r_receive` |
| Why | `laid` never asked that the names differ. The head of `Begins.lean` says it did | `sound` bounds four sizes, not `Driver.room` |
| Seen by the author's tests? | no: they take texts from the emitter, which refuses such a program | no |

- **How bad.** The suppositions speak of every text that `laid` takes. So for the real runtime `Starts` was false as a whole, and `start_right` said nothing about it. INFERENCE: nobody who uses the compiler met either, and no run with exit 0 and a wrong record was found.
- **After the mend** both are refused, the eighteen texts are accepted, all proofs go through as they were. Two faults that take the clauses away again are noticed by the audit.
- Four more numbers may be chosen freely by a text: the sizes of the tables of tickets, sets, places and open subjects. RAN, 57 texts with sizes 0 to 5 ([tries/sizes.py](tries/sizes.py)), address and undefined-behaviour checks on: each ends with exit 2 and a named table, or with exit 0 and the same record.

## One by one

| | True? | Uses no more than it says? |
|---|---|---|
| `c_run` | Yes, READ. C leaves the lines only by a crash or a full stack, and that counts as a limit. By itself it can never be refuted, since "limit" is a word of the model; its force comes with `r_exit` | `Right.lean` uses the record, the limit and the status. **Hidden:** `Machine.At` also says how a driver goes round (`while((call=r->handed))`) and which way it takes. No `c_` names that; now the comment and the README do |
| `c_follow` | Yes, READ: `pass` stands outside the loop, and between `a1_hand` and the next definition nothing writes it. An old cell in it may point to a freed block; no accepted line reads one | Yes. Taking away its second half stops the proof (RAN) |
| `r_receive` | Yes, though it is unconditional. C has one way to say false (line 1015: entered for another call). A step gives true only after `commit` has set `called` to this row, a hand-over sets `handed` to the row that the driver passes on, and both print the same number. Counters stop at 2^62; the generation of a ticket isn't read here (RAN with all generations at 2^32 - 1: same bytes) | Yes. **But its truth hangs on `r->called`**, which `Memory` doesn't have; only "a state to which the lines have led" brings it in. Said now in the file |
| `s_report` | After the mend yes, READ. Only line 2148 writes a report, and each cause has its summand: visit 0, selected place, missing allowance, handle, faults in values. The text itself prints 0 for faults of the program. The unsigned counter can't pass over: each walk stops at 100,000. RAN: 2,500 random starts on one image, 1,346 with exit 0, no difference | Yes: "not 0" is all that `start_runs` uses |
| `r_done`, dropped | It was true, READ (lines 2153 to 2161) | Nothing leans on it. **The price:** a computer that never ends with exit 0 now meets all suppositions, so no theorem says that a good run exits 0. README and THEOREMS say so already |

## What is asked in silence

SOURCE for the first three, INFERENCE for the last. 1. The control flow above. 2. `c_enter` holds four things in one: the array, `a1_carry`, emptying, the new frame. 3. That a number in C is the number in Lean: checked by `sound`, now for all sizes. 4. `run` is a function of text and offer, though storage and the observer matter too; so one `Machine` stands for one actual run, and the theorem is right for each.

**NOT RUN:** Windows and its compiler; refused storage and full files (the author ran those); proofs that the suppositions are independent.
