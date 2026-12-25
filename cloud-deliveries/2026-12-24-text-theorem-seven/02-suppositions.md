# The 30 suppositions, each with four questions

Written 2026-12-25T02:00:22Z. SOURCE, read or run here, unless marked.
**No second one like `r_hand` was found.** None of the 30 is false in any state that I could reach. That is trial and reading, no proof. But:

1. **Four say more than the proof needs**, among them the two that are left of `r_hand`'s kind, "equal" of a whole of which a part is read: `c_run` (the whole state of the machine), `c_follow` and `r_receive` (the whole array `pass`), `s_report` ("exactly one ground"). They are weaker now, and everything is proved again.
2. **One isn't needed at all for the public sentence:** `r_done` ("without a limit the exit is 0"). It is gone. **29 remain:** 26 in `Assumed`, 3 in `Starts`.
3. **One explanation was false of the real record.** `Assumed` said of the balances "as the member `settled` of the *last line* says them". The last line has no such member. It is the last line *of a payment*. And the last line's `available`, which a reader would take for the balance at the end, isn't that: with the observer `linked-exact` it gives the balances behind the *selected* payment. One run of `nested` on 2 with allowance (100000, 100000): last line `"available":[99999,100000]`, settled balances at the end (99651, 99980). No proof is touched; the public sentence is ([04](04-sentence.md)).

The changes are in the folder patch ([06](06-folder.md)). Faults planted in the changed ones: [trial/logs/weaker.txt](trial/logs/weaker.txt).

## The table

*True*: in every state reached. *More*: does it say more than is needed? *Seen*: what if it were broken: **S** the runtime faults (exit 2 or 3); **N** nobody notices, exit 0 and another record is possible. *Tried*: the attempts below.

| | True | More | Seen | Tried |
|---|---|---|---|---|
| `c_run` lines lead to the return, so the function returns it, or a limit | yes | **yes: the whole state.** Now memory and status | N | A E F |
| `c_enter` new empty frame, `pass` filled | yes | no (mended by six) | N if arguments are exchanged | A B E |
| `c_leave` the frame below is back | yes | no | N | A B E |
| `c_follow` the next definition of a driver | yes | **yes: all of `pass`.** Now the values that are there | N | A B E |
| `r_begin` empty memory, balances = allowance | yes, also beyond 2^64 | no | N | A C |
| `r_step` one payment, its price and value | yes | no; it holds all arithmetic | N | A B C D E F |
| `r_call` the payment of a call | yes, also with a plan at the depth limit | no | N | A B D F |
| `r_open` | yes | no | S | B D F |
| `r_receive` | yes; it is unconditional, and the layout excludes the C function's fault | **yes: all of `pass`.** Now the other places' values | S for a wrong entry, N for exchanged values | A B E |
| `r_close` | yes | no | S | B |
| `r_return` | yes | no | S for the cell, N for the visit | A B F |
| `r_jump` | yes | no | N if exchanged | A B E F |
| `r_hand` | yes since six | no | N if exchanged | A B E F |
| `r_bind` | yes | no | S | A B F |
| `r_enter` | yes | no | S | A B F |
| `r_select` first arm with the number, else the path behind | yes | no | **N** | A B F |
| `r_match` first rule that fits | yes | no | **N** | A B F |
| `r_release` | yes; "or a fault" isn't said, unlike `r_return`. A fault there would need a broken count | no | S | A B E F |
| `r_releaseResult` | yes | no | S | A E F |
| `r_clean` | yes, also behind a stop at a jump, a hand-over, a payment | no | S | A B D E F |
| `r_abandon` | yes | no | S | A B |
| `r_move` | yes | no | S | A |
| `r_project` the last line says the result | yes, as the whole record; see 3 above | no | N | A C F |
| `r_projectStop` | yes; the last line says only `axis` or `cause`, the place stands in the line before | no | N | A D F |
| `r_limit` a limit stays one | yes, by the meaning of the word | no | | F |
| `r_exit` exit 0 only without a limit | yes | no | N | D F |
| `r_done` | yes | **not needed: gone** | S | F |
| `s_last` | yes | no | N, the user is told wrong | C |
| `s_run` | yes | no | N | C |
| `s_report` | yes | **yes: "= 1".** Now "not 0" | N | C |

## The attempts

Real runtime, production flags, Linux, gcc. As a second opinion the Lean evaluator `e4run`: each payment with place, visit, event, price and balances, the end, the balances left; and for the begin `textcheck4 --begins`. Scripts in [trial/](trial).

| | States that a drawn program doesn't reach | Runs | Result |
|---|---|---|---|
| **A** | Random programs of 2 to 5 definitions with rules, jumps, hand-overs, `let`, choices, all operations, numbers around 2^32, 2^64 and 2^96; most cut or stopped at a random payment (`j4.py`) | 20,082 | no difference |
| **B** | The harness of six, which predicts the whole state after each call, on the odd cases: one block in every parameter and payload, arms whose number isn't their place, places that read alike, plans at the build's limit of calls (`states.py`) | 1,105, 223,421 states | no violation |
| **C** | Starts: allowances and visits at 2^64 - 1, 2^64, 10^40; case numbers at 2^64; a fault reached on 2^2 to 2^71 paths through shared parts, among them just 2^32 and 2^64, where a counter could pass over to 0; one label reserved twice; the words of a report in names and causes (`j2.py`) | 98 beside Lean, 40 image only | no difference. The runtime stops the counting at 100,000 |
| **D** | A plan at each payment **and** an allowance that is just enough or short by one there, with the causes `memory guard` and `stack guard`; plans at the 2nd to 4th open call when no more are allowed (`j1.py`, `j3.py`) | 1,125 and 277 | no difference |
| **E** | All units with the address and the undefined-behaviour sanitizer; gcc -O3; clang -O2 (`san.py`) | 27 programs each | no report, the same bytes |
| **F** | Each single request for storage refused, and all from one on, in 9 programs with rules, jumps, hand-overs, the seven operations, plans (`fail.c`, `fail.py`). `a1_match` had been NOT RUN | 14,986 | **never exit 0 with another record.** 4,744 have a whole other record, all with exit 3 |

The 8 differences in the log of `j3.py` are no differences: signs such as `??/` in names, which the emitter writes in octal and `accepts` refuses to read.

**Planted faults: 12 of 12 seen** ([trial/logs/plant.txt](trial/logs/plant.txt)). `r_select`'s was not seen at first in 752 cases: no program had arms that stood in another order than their numbers. I added two, then it was, in both.

## Names that the emitter would never write

`accepts` doesn't believe the emitter, so I made texts with names exchanged in document and text alike (`names.py`):

| | `accepts` | Image | Danger |
|---|---|---|---|
| a site of `main` named `entry` | refuses, unless the array `first` makes both rows one place | then the runtime refuses the image (`valid_copies`) | none: visits would be counted together in the theorem and apart in C |
| a site of a called definition named `entry` | **accepts** | runs, right record | none for the theorem. But **the language refuses this document** |

So `accepted` doesn't say that the language admits the program. The theorem says it in a premise (`admitted`, `screened`), `textcheck4` doesn't ask. PROPOSED: let it ask; until then the sentence must keep "that the language admits".

## Independent?

INFERENCE. Each names a function or a line of its own, or the same function under conditions that exclude each other (`r_step`, `r_call`; `r_project`, `r_projectStop`; `r_release`, `r_clean`). In `Model.lean` no proof of a `r_` or `c_` supposition uses how a state was reached. So a machine that differs in one function in one state breaks just that one. `r_exit` alone speaks of the exit, the three `s_` alone of a whole start. Not shown for each in Lean: NOT RUN.

## NOT RUN

Windows and the pinned compiler; development mode; more than 40 or so definitions; values of some hundred megabytes; faults of the operating system when it writes.
