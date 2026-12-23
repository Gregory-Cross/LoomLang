# Parts 3 and 4 · The size of an open call, and what the limit promises

An open call *waits* while a call it made is running. The *running* call is the one on top. *Places* are names in scope and operands already there. V = blocks alive in cells.

## The rules compared

| Rule | An open call counts | Checked at |
|---|---|---|
| **path** (DESIGN's proposal, dot/0452) | 1 + the most places on any written path, from the start of the call | entry, call, formation |
| **one** | 1 | the same |
| **held** | 1 + the places held now, the running call too | every paid event, reads too |
| **machine** | the cells a compiled program reserves | the same as path |
| **at the call** (mine, not listed) | 1; and while it waits, 1 for each name in scope and each operand already there | the same as path |

"At the call" in one sentence: *an open call costs one cell, and what it goes on holding while another call runs costs one cell each.* The entry asks 1. A call asks 1 + the places the caller keeps, without the arguments, which move into the new call. The return gives the same amount back. The running call's own places aren't counted: there is only one running call, and its places are bounded by the text of the program.

## Numbers (SOURCE, tools/rewrite.py)

| Program | path | one | at the call | held |
|---|---:|---:|---:|---:|
| `x` | 3 | 1 | 1 | 3 |
| `let y=x; y` | 4 | 1 | 1 | 4 |
| `let a=[x,x,x,x,x]; let b=x; [a,b]` | 16 | 10 | 10 | 15 |
| the two lets swapped | 17 | 10 | 10 | 15 |
| `case x of 1(p)=>p; 0(q)=>q` | 4 | 1 | 1 | 4 |
| with `0(q)=>[q, 200 times]`, not taken | **203** | 1 | 1 | 4 |
| `[[x,x],x]` | 10 | 7 | 7 | 10 |
| the inner tuple made by a helper | 11 | 7 | 7 | 10 |
| a tuple of 200 reads (block of 201) | 403 | 202 | 202 | 403 |
| recursion 20 deep, 50 operands wait in each | 1227 | **151** | 1135 | 1182 |
| the same, the call written first | 1207 | 151 | 187 | 234 |

On 750 drawn programs: one ≤ at the call ≤ held ≤ path, always. The peak by path is 2.0 times the peak by "at the call" in the median and 6.0 times at most.

## Each rule

| | path | one | held | machine | at the call |
|---|---|---|---|---|---|
| **Worst surprise for a writer** | a run that forms nothing is refused because of a branch it never takes | 1,000 operands wait and the count says 20 | a run ends at a plain read | the count changes with the compiler | a running call's own operands aren't in the count (at most those written in one body) |
| **Rewriting without change of result** | a let more, two lets swapped, a branch added: changes | only what changes blocks or calls | lets and order change it | nearly everything changes it | only what changes blocks, calls, or what is held across a call |
| **Evaluator** | work out F for each definition once | add 1 | keep a running number, check at each event, also after a rule has matched | know the compiler's layout | work out one number for each call site once |
| **Compiler** | the largest number of filled cells of a body, not worked out today | a constant | a constant for each event, a check at each read | has it | a constant for each call site: the filled cells left at that call, which `verify_definition` in `machine/calls.py` already follows |
| **Lean** | a function by recursion over expressions, and a proof that it bounds what is held | nothing | the size of the whole state at each step | impossible without a model of the compiler | the length of the list that the waiting call keeps |

Notes
- **Renaming** changes no rule's number.
- **Machine** isn't a candidate. A compiled frame has a cell for *every* site of the body (`machine/calls.py:52-54`), so it isn't F either, and a second compiler would have another number. The reference would then follow a build, against §15.11.
- **Lean, for every rule** (SOURCE `reference/lean/E3/LoomE3/Run.lean`): a value there is its content, so two blocks of equal content can't be told apart, and the stack has no mark where a call begins; a last call to another definition leaves no trace. All rules need names for blocks and such a mark. `Names/Named.lean` has names for values.
- **All rules** count names that will never be read again, and open a frame for a last call to *another* definition. Two definitions that call each other in turn need L in proportion to the turns (P1 in 01-hand.md).
- **dot/0452** compares path with one only. It argues that path gives a storage factor that doesn't depend on the program, and then its own factor is 8+3D with D the depth of the written body. So that advantage is not shown. Its "1,207 of 2,000 stopped sooner" follows from drawing L below 33 and says nothing about real programs.

**Lean: at the call.** It departs from the paragraph "What is alive at one time" in §15.13 in one place, the proposed size of a frame, which is open there. It keeps the decision that open calls count. Cost now: a patch of 61 lines on top of the trial, tried: a build with it agrees with alive.py on 750 of 750 programs at three limits each (tools/call-rule.patch). Cost of taking path now and changing later: every recorded peak and live stop changes, so it has to be settled before the first one is frozen.
Three other answers I considered: refuse the question (count blocks only) fails, since recursion that forms nothing then holds W/2 calls at L=0; path without branches that can't be reached needs a proof for each program; two separate limits, for blocks and for open calls, are simple but give the writer a fourth number to choose.

# Part 4 · What the limit promises

**Claim (INFERENCE).** For each program P there are numbers a, b(P), such that an evaluator exists whose storage during a run is at most

    a·L + b(P) + a·(I + digits of W and C)      words, under "at the call"

I is the size of the start. A word holds a reference, a site or a counter's digit group.

*Proof.* The state between two events consists of four parts.
1. Blocks: at most a words for each cell. A digit, slot or header takes a bounded number of words, and a dead block is given back at once. The release needs no storage of its own: the dying block's count serves as a cursor and one field links it to the next.
2. Waiting calls: the references a call keeps, and the site of the call it made. The body is a tree, so that site fixes everything that is still to be done in it. That is one word more, the "1" of the rule. No depth of the body enters.
3. The running call: at most F(d) ≤ Fmax(P) references. This is b(P).
4. Counters: spent W, C, live size, visits for each site, the number of the last formation.

Parts 1 and 2 are together at most a·L, by the check at each request and because nothing else grows. During one event come the new block, checked before its storage is taken, and scratch for the digits of the operands. Each operand is alive or of the start, so this is at most a·(L+I). One line of the record names the operands, the digits read and what waits in the open calls, so it is of the same order, times the length of a name. ∎

Under "path" the same holds with b(P) smaller. Under "one" the factor of L becomes a·Fmax(P). All three depend on P in some place.

**The evaluator of today.** SOURCE, measured:
- During a run the claim fits what I see. 250, 1,000, 4,000 and 16,000 turns with a constant peak take 17, 17, 17 and 20 MB. Recursion with peaks (path) of 1,182, 2,554 and 5,498 takes 17, 18 and 30 MB.
- **At the end it breaks.** `let a=[x,x]; let b=[a,a]; let c=[b,b]; ..` k times has a peak of 4k+3 by path. The result is printed as a tree, whole, in memory:

| k | peak | printed | memory of the evaluator |
|---:|---:|---:|---:|
| 14 | 59 | 8 MB | 92 MB |
| 18 | 75 | 126 MB | 1,126 MB |
| 20 | 83 | 503 MB | **4,975 MB** |

So the storage of a whole run is **not** bounded by L today. Sent in pieces, with a cursor for each level, the printing needs storage in proportion to the depth, which L and I bound; its length stays exponential.

**A compiled program** (INFERENCE from the source, NOT RUN: the runtime needs Windows). Blocks: at most 92 bytes for each cell, asserted at `runtime/a1_case.h:37-40`, without the allocator's own share. Open calls: a C frame under 4,000 bytes each and at most 64 of them, whatever L is. Record lines are built whole, up to 4,000,000 bytes, and the projection too; the program above then ends at that cap with exit 3 and not in an unbounded store. So a compiled program's storage is bounded, by its own constants, and L governs only the blocks. The development build also keeps the headers of dead blocks to the end, which L doesn't bound.

**What it doesn't promise, in one sentence:** L says nothing about bytes, about the size of the start, about the length or the storage of what is printed, or about whether the host has the storage at all.
