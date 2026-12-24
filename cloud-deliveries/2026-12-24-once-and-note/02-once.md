# 2 to 6. Patch 2, line by line and by trial

**GO.** SOURCE, run or read here, unless marked. Linux, gcc 13.3 and clang 18.1 at `-O0`.

## What it does

I had expected the ready line to be dropped or put off (01, traps C and D). The patch does neither: `prepare_stop` spells the stop line as before, whole and before the hold. The *paid* line then copies four parts of it and spells the rest. So the traps turn round. The question is no longer "does the stop line tell too much?" but **"does a copied part leave out something that the event learned after the hold?"**

| Part | From, to | What the event changes after the hold | Read in this part? |
|---|---|---|---|
| 0 | `fragments` up to `unreserved` | `choose`: `route` from wrong-kind to in or out of range, `index`, `read`, `box`; `compare`: `reads` or `pass[0]`; `stage`: `emitting`, `pass[1]`, `part`, `divided`, `box` | `route` yes, but only through `A1_PAIRED`, `A1_HEADERS`, `A1_WRONG_SUM` and `== MEASURED`, which say the same for all three routes of a `get`. The digits here are always those of the size pass (`digit_ranges(l,e,0)`), which is over. A comparison's digits stand in its publication, behind the part |
| 1 | `balances_before`, `batch` | nothing | no |
| 2 | `observer` to the lists of what waits | nothing: no block, ticket, frame or count moves before `commit` | `e->before`, and such an event is never paid |
| 3 | `site`, `source`, `start`, `start_context` | `box` | only for a read, a literal or the entry, and they have no ready line, or it ends them |

`ok` and `state` differ between the two lines. I followed every use of both: inside the parts `state` is only compared with WORK and CONSTRUCTION, and neither line has those. `ready` is taken only with `e->lined`, which is set anew for each event, so no part of an earlier event can slip in.

## The promises of [01](01-promises.md)

| | Kept now by |
|---|---|
| A, C, D, E, F, G, H, I, K, L, M, N, O | **the same lines as before**: `prepare_stop`, `event_step`, `commit`, `a1_transport`, `finish_line` and `close_run` are untouched |
| B, no room for the paid line | the same. A copied part fails through `append`, as every piece does |
| F, too long | `append` tests the limit before it grows, for a copied part as for a letter |
| J, a fault of our own | found once, at the ready line. The second look at the same blocks is gone, and nothing touches them in between |
| P, planted growths | `A1_WATCH` counts as before, but a line grows in fewer steps. `a1_case` and `a1_form` pass unchanged |

**One end can change** (INFERENCE; I looked for it and never met it). If storage can't grow *and* the line would be too long inside one copied part, the run now says `record bytes` where it said `memory guard`. Both are incomplete with exit 3, and E4-e fixes no order between these two.

The other half of the patch, texts copied in one run in `string`: old and new function side by side on 265,281 texts, every text of one or two bytes among them, 115,018 with an escape: all alike. In fact the compiler refuses every name that needs an escape.

## Trials

| What | Runs | Different |
|---|---:|---:|
| all starts that compile: edition 4's set 768, edition 3's 262, the shelf 39; both observers, gcc and clang. Bytes, exit, standard error, live record | 4,276 | **0** |
| 468 starts of editions 1 and 2, both compilers | 1,872 | **0**, and each program is the same file |
| ten long starts, both observers, both compilers; 38 GB on each side | 40 | **0** |
| thirty starts of editions 1 to 4, each request refused, alone and with all later ones, before and after | 29,468 | **0** at 8,844 places |
| the same, each write not taken, cut to half, to one byte, one byte short, or killed half way | 5,180 | **0** |
| the longest record at every line's length, two to each side, and between | 3,337 | **0** |
| the same at *each* length up to the longest line, two starts | 7,556 | **0** |
| the same, together with each request refused | 17,624 | **0** at 5,221 places |
| a name made longer byte by byte, 1,100 lengths, four starts, so that every place meets the growth at 1,024 and 2,048 | 4,400 | **0** |
| the longest number at the real limit of 4,000,000 bytes: 1 shifted by 1,536,029 is the last that prints; twelve shifts around it | 12 | **0** |

"At a place": the patch makes fewer requests, so the n-th before isn't the n-th after. I compared a request of a function that spells by what stands before it, the other requests and the bytes sent, and there the *set* of ends must be equal; any other request, and every write, one to one. In each such run nothing was kept, and what stood was a beginning of the record or had the program's own stop.

**The team's tests**, unchanged, with patch 2 alone and with both: 23 of 23 with images (`a4_set`: 2,688 match), 22 without images, edition 3's compiled set with both patches 421 run, 0 failed (it calls itself "not a pass", since gcc isn't bound). `check_pins.py` ends with 2 on Linux, with and without the patches.

**My checks were seen to fail** ([planted-2](results/planted-2.txt)): six faults noticed, one of them, a limit one byte late, only by trying *every* length. One change that must be harmless was. One fault, a text cut at byte 31, no start can show, as names with such bytes are refused; that is what the trial of the 265,281 texts is for, and I planted nothing there.

## Time and memory

Seconds, whole process, output thrown away, before and after in turn; median of 7, of 3 for the four longer ones, one run for the graph. The machine was shared and the spread is up to 20 %, so read these as "a sixth to nearly a half".

| | before | after | less |
|---|---:|---:|---:|
| sum to 600 | 2.86 | 1.54 | 46 % |
| 100,003 is prime | 0.70 | 0.45 | 36 % |
| least Pell solution | 3.15 | 2.47 | 22 % |
| polynomial of degree 4 | 0.28 | 0.19 | 33 % |
| prime of 100 digits | 0.15 | 0.10 | 34 % |
| network of 10 wires | 0.29 | 0.18 | 36 % |
| primes below 3,000, edition 3 | 3.84 | 3.23 | 16 % |
| primes below 9,000, edition 4 | 0.32 | 0.26 | 18 % |
| graph, too little work | 2.53 | 1.93 | 23 % |
| graph on 42 points | 25.6 | 18.7 | 27 % |

**Memory:** the peak is the same within 80 KB of 2 to 8 MB. On the stack each runtime function that holds a line grows, `event_step` by 192 bytes (mingw); there is one such at a time, not one for each open call.

## 6. The proofs about the C text

**They don't rest on what the patch changes.** The theorem speaks of `program.c`, whose text the patch leaves alone (no file of `compiler/m2/machine` changes). No Lean file and no check of `text-theorem-four` or `-five` names `a1_records.c`, `prepare_stop` or a digest of the runtime.

**But the trial of its suppositions does.** `r_step`, "each event is one right line", is supposed of the runtime and was tried on the old one. I ran `text-theorem-five`'s own harness on the patched runtime: 3,267 runs, 564,414 checks, no violation (editions 3 and 4, gcc, a part of its matrix). NOT RUN: clang, depths 2 and 64 for grants and plans, its planted faults.
