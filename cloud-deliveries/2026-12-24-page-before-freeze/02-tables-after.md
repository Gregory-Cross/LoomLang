# 2 · The same table with patch 11, and what the programs do

SOURCE for words and runs, INFERENCE for the readings. Short names as in [01](01-table-before.md). Programs: contract 114, the runtime (`event_step`, `prepare_stop`, `stage`, `arith`), the reference evaluator, and the two judges (`tests/run.py`, `stream_compare.py`). Runs: [checks/meets.py](checks/meets.py) (14 meetings, evaluator and compiled program), [checks/guards.py](checks/guards.py) (every request for storage refused in turn, 18 kinds of event, 36 images, 5,682 runs), on Linux with GCC 13 and stand-ins. Rows that aren't here are the same in all three tables and in the runs.

| Pair | Page, 10 patches | Page, 11 patches | Programs |
|---|---|---|---|
| SQ – RW, RC, RT | SQ, by the phases | SQ, said in words | SQ |
| L – SQ | two readings | SQ | SQ |
| L – RW | two readings | RW | RW |
| L – SH | two readings | SH | SH |
| L – SC | two readings | L | L |
| L – S told | open | open | L: at such a call no line of a payment is made, so none can lack room |
| S told – SH | open | SH | SH |
| S told – SC | S, by the form | the same | S |
| S told – N | open | open | N: the length is tested before the room is asked for |
| S workspace – RC, SH | S can come first | the same | S first |
| S other, L – S other | open | open | open: a request can fail anywhere |
| N – RW, RC, RT, SQ, SH, SC | the refusal; SQ; SH; N before SC | the same | the same, both builds |

**With patch 11 the page and the programs nowhere give two different winners.** The four doubtful pairs of table 1 are settled, each in the way that contract 114 has always said.

## Where something still differs

| | Difference | Smallest start | What follows |
|---|---|---|---|
| D1 | The page lets a program tell a lack of storage "for the line of an event". Our programs also tell it when the event's **result** has no room | `d(x) = ⟨x⟩`, the request for the tuple's block refused | the finding is right, see below: patch 12 |
| D2 | L told where the start orders SH: a difference by the page's letter, "incomplete" for both judges | `d(x) = d(x)+1`, 64 calls open, a stop ordered at `hold` of the next | allowed: "a judge may claim less" (E4-f). No program of ours does it |
| D3 | A limit on a price or an account (`quote capacity`, `account capacity`) can come before a refusal | 1 shifted left by an amount whose price is above 2^64, W too small and not certified | allowed: no order is fixed for these. READ in the runtime, NOT RUN |

## The finding on `memory guard`

**Right.** SOURCE: with one request refused, the stop stands at the event for each forming row, and the function refused is `allocate_block` or `a1_reserve`, which make the result, not the line ([results/guards.txt](results/guards.txt)). `get`, a wrong kind and a literal never ask for a result, and there only the line's requests give the stop (a literal none). So with patch 11's new sentence an honest run of our own program is one that the page doesn't allow, although both judges take it as "incomplete".

**A third case?** None in edition 4. `a1_order.h:91` (the digits that a comparison reads) is one in edition 3, but in an image of edition 4 that text is never filled: digits go into ranges without storage. All other places that set this state are a stop by order, the bound on open calls or a planted fault.

**Better words.** The proposal names two cases. PROPOSED instead: name the span of time.

| Old | "a lack of storage for the line of an event" |
|---|---|
| Proposed to me | "a lack of storage for the result or the line of an event that has reached its FullHold" |
| **Patch 12** | "a lack of storage at an event between its FullHold and its Commit" |

Both make our programs right. Mine is shorter, and it forbids nothing to another builder: who asks for workspace, or for the frame of a call, only after the FullHold has the same reason to tell it and writes the same bytes. A list of two cases would call that wrong, and no judge could ever see why. The sentence after it stays: the stop stands "in place of the line of that call, or of an event that has reached its FullHold".
