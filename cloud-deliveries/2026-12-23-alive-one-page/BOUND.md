# Storage, derived from the limit

L bounds cells. What does that say about words and bytes? V = cells of values alive, K = cells of open calls, so V + K ≤ L at every check. I = cells of the start.

## An evaluator

**Claim (INFERENCE, proof below).** For each program P there is an evaluator whose storage during a run is at most a·(L + I) + b(P) + (digits of W, C, L and the counters) words. a doesn't depend on P. With the result shown as a list of blocks this holds to the last line of the record.

1. *Values.* A cell is a digit, a slot or a header, each at most a words. A dead value is given back at once. The release needs no storage of its own: the dying value has a cursor and a link to the one above it. SOURCE: `advance_drop` in `program.ml` does this.
2. *Waiting calls.* For each: where it waits (1 cell), and what it keeps (1 cell each). The text of the body is a tree, so the place of the call fixes what remains to be done, but for one bit where an operand is shared.
3. *The running call.* At most F(d) places, with F the number of A-g of PAGE.md. The largest is b(P). This is the one part that L doesn't bound.
4. *One event.* The new value is checked before its storage is taken. Scratch is at most a few times the digits of the operands, which are alive or of the start. For a division it is not counted in L, but bounded in the same way.
5. *One line of the record* names the operands and all that waits in open calls: at most a names for each cell of L + I, and b(P) more.
6. *The result as a list.* Everything in it is reachable from the result, so it is alive or of the start: at most L + I cells and as many names. The table that finds equal contents has one entry for each. ∎

Without point 6 the claim is false, as alive showed.

**Under the path rule** (Q1 no) b(P) falls away and the rest stays. **Under last read** (Q2 yes) the same proof holds, but the evaluator must also let go at the last read.

**The evaluator of today.** SOURCE, run here (`tools/memory.py`, `tools/printing.py`; the measuring itself needs 13 MB, so 13 means "13 or less"):

| Program | peak (A-c) | memory during and after the run |
|---|---:|---:|
| loop with a constant amount alive, 100 / 400 / 1,600 turns | 30 / 36 / 42 | 13 / 13 / 13 MB |
| recursion that waits, 50 / 200 / 800 deep | 343 / 1,751 / 8,583 | 13 / 13 / 13 MB |
| list that grows, 100 / 400 / 1,600 | 879 / 4,295 / 20,359 | 13 / 13 / 13 MB |

It shows no breach and proves none: a leak below 13 MB would not be seen.

## Printing

`let a = ⟨x,x⟩ in let b = ⟨a,a⟩ in ..`, k times. alive's program with a peak of 83 is k = 20 (61 by PAGE.md): 4,975 MB in alive's run. SOURCE, run here:

| k | peak | as today: last line, memory | as a list: last line, memory |
|---:|---:|---:|---:|
| 6 | 19 | 30,647 bytes, 13 MB | 2,750 bytes, 13 MB |
| 14 | 43 | 7,897,010 bytes, 54 MB | 6,054 bytes, 13 MB |
| 18 | 55 | 126,355,250 bytes, 775 MB | 7,718 bytes, 13 MB |
| 200 | 601 | can't be printed | 84,135 bytes, 13 MB |

**Is the list the right answer? Yes, with one change to the idea.** alive proposes named blocks beside the tree. Beside the tree doesn't help, since the tree is what costs. And names of formed values would make equal results look different: 4 formed first or third would print another text. So the list has each different *content* once, numbered by its place. Then equal results have equal lists, whatever the run did, and comparing two results is comparing two texts.

| | Gains | Costs the reader |
|---|---|---|
| a small result | nothing | `⟨4,3⟩` becomes `[["natural",4],["natural",3],["tuple",[0,1]]]` and `result` 2. A viewer has to put it together; six lines of code do (`tree` in tools/printing.py) |
| a list of 400 pairs | nothing | the last line is 5 % longer |
| a result with shared parts | length in proportion to what is alive | nothing. Its size as a tree can be worked out without writing it |

What else was possible: *in pieces* keeps memory small, but the text stays 2^k long, for the writer and for whoever checks it. *Refusing* a long result needs a price for printing, a change of the meaning of W. *A short print with a mark "too long"* loses the result. PROPOSED: a list in the record, and the playground and the scripts print the tree as long as it is short.

## A compiled program

SOURCE, measured by a subagent on Linux with deep's stand-in for `<windows.h>`, base 9703460 (tools/compiled/RESULT.md); I didn't repeat its runs. The pinned Windows compiler: NOT RUN.

| Part | Today | Under L |
|---|---|---|
| values | at most 92 bytes asked for each cell (`runtime/a1_case.h:37-40`), and up to 128 with what malloc adds, for a number of one digit. Dead ones are reused at once in production, never in development mode | ≤ 128·V bytes. Holds, once L is checked |
| open calls | a frame below 4,000 bytes each, or the build is refused; at most 64 frames | each counts at least 1, so ≤ 4,000·K bytes, or ≤ (the program's largest frame)·K. A stack of 64 frames can't be used up while L ≤ 64 |
| owners' tickets | 112 bytes for each frame cell on the worst chain, a fixed table | grows with the allowed depth, not with L |
| one record line | built whole, at most 4,000,000 bytes; then exit 3 | must be sent in pieces, or its bound must be named beside L |
| the result | built whole, the same cap: the doubling program ends with exit 3 at k ≥ 14, nothing of the result is sent | as a list: 200 lets fit easily |

**So a bound in bytes holds today for a compiled program, but by its caps and not by L.** To derive it from L: (1) check L at the six places that alive names in 04-compiled.md, (2) print the list, (3) take the depth from deep's patch, so that the stack is bounded by the program and not by 64, (4) send a line in pieces, (5) say in the manifest that the bound is for production mode. Then storage ≤ 128·V + 4,000·K + the fixed tables + one line's buffer.
A smaller factor for K needs frames whose cells are reused. That is work for the compiler and no reason for a rule of the reference.
