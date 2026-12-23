# The limit on what is alive at one time

**PROPOSED · draft for the edition after edition 3.** Replaces PAGE.md of dot/0459 as the text to work from. It adds to edition 3 (`compiler/m2/editions/E3/EDITION.md`); everything not named here stays as there: documents, admission, prices, order, names of values, matching, failures, planned stops. **[Q1]** and **[Q2]** wait for the owner. If [Q1] is answered the other way, only L-3 changes; its other text stands at the end.

## L-1 · Words
- A *block* is what one formation makes. Two formations of equal contents make two blocks.
- The *size* S of a block is the construction that its formation paid: the digits of a natural, 1 and 1 for each field of a tuple, 2 for a case. Slots are inside this number and aren't counted again.
- An *owner* is one of the things listed in L-2. A block is *alive* while it has an owner. It counts once, however many owners it has.
- Values of the start, the empty tuple and none of the pool count nothing, also as fields. A formed tuple or case around them counts its own size.
- An *open call* is an activation from the commit of the entry or call that made it until its return. A self tail call keeps the open call it is in.

## L-2 · Owners, and when they let go
| Owner | from | to |
|---|---|---|
| operand | the commit of its event, or the end of the analysis, let or call that gave it | after the commit of the event that uses it. The operands of a call become the parameters |
| parameter, also a hidden one of a definition by rules | the commit of the call | the return, after all binders and variables. A match doesn't end it |
| variable of a rule | the match | the return |
| binder of a let | the result of its first part is held | the result of its body is held |
| binder of an arm | the choice is made. It holds the payload before the subject lets go | the result of the arm is held |
| subject of an analysis | its result is held | the choice is made, before the arm, the else or none |
| result of a body | it is held | the caller has it. The result of the entry stays to the end of the run |
| slot of a block alive | the formation | the block dies |
| argument of a failure | the call that no rule fits | the end of the run |

A binder counts as an owner whether or not it is read again. At a formation the new block and all operands are alive together. At a self tail call the new arguments are all there first, then the binders let go, inner first, then the old parameters. A failure, a cut or a planned stop ends the run; no request follows, so the order in which the rest lets go can't be seen in any number.

## L-3 · Open calls [Q1]
The *places* of a call at a moment are its names in scope (parameters, variables, binders) and the operands it already has. Two places may hold one value; both count.
- An open call counts one cell.
- While it waits for a call that it made, it also counts one cell for each of its places at that call. The arguments of that call aren't among them, they have moved.
- The places of the call that is running count nothing.

This number belongs to the written place of the call. It can be worked out before the run.

## L-4 · The check
The live size A is the sum of S over the blocks alive and the cells of the open calls. An event asks g:

| Event | g |
|---|---|
| add, sub, length, tuple, case, compare that form a value | S of the new block, equal to its construction price |
| the entry | 1 |
| a call that isn't a self tail call | 1 + the places the caller keeps |
| a self tail call, a read, get, a wrong kind | 0 |

The third grant L is a natural [Q2]. After the check of work and the check of construction, and before the full hold, an event with g > 0 compares A + g with L. If A + g > L the run ends there: nothing is paid, nothing is formed, no call is opened, and a hold on work is released. Equal is allowed. An event with g = 0 has no check. For add and sub this check comes after the size pass, whose result it needs.
A stop planned before the quote comes before all checks; one planned after the hold or the commit comes after them.

## L-5 · The record
- Every stop shows `alive`, the A at that event.
- A stop for this limit has the axis `live`, the phase `LiveCheck`, and shows `asked` g, `limit` L and `short` A + g − L. The deficits of work and construction are 0.
- When work or construction is short, the live check isn't reached and nothing is said of it.
- The record of a run holds L with the other grants, and the `peak`.

The *peak* is the largest A + g over all events with g > 0 whose check passed, whether or not they were then paid; 0 if there is none.

## L-6 · What follows (INFERENCE)
1. A run that returns or fails has the same end and peak for all grants that cover its price and L ≥ its peak. With exactly its price and its peak it runs again with the same record but for the grants. With L one less it stops for this limit.
2. A larger L never turns a return or a failure into something else.
3. A stop's peak is that of the events before it, and of the event itself if its check passed. It can depend on the grants.
4. L is no number of bytes. It says nothing of the start, of what is printed or of the host.

## L-7 · Examples (by hand, and the same in tools/alive.py)
`[..]` is a tuple. Each row: A before + g.
- `f(x)=x`: entry 0+1. Peak 1.
- `f(x)=let t=[x,x]; [t,t]`: entry 0+1, tuple 1+3, tuple 4+3. Peak 7. t is one block.
- `f(x)=[g(x),g(x)]`, `g(y)=add(y,1)`, x=3: entry 0+1; call 1+2 (x is kept); add 3+3; return, A=4; call 4+3 (x and the first result are kept); add 7+3; return, A=7; tuple 7+3. Peak 10.
- `h(n)=case n of 1(p)=>[h(p)]; 0(q)=>[]` on 1(1(0([]))): entry 0+1; call 1+3 (n, p); call 4+3; `[]` 7+1; return, A=5; tuple 5+2; return, A=4; tuple 4+2. Peak 8.
- `f(x)=case x of 1(p)=>p; 0(q)=>[q, .. 200 times]` on 1(3): entry 0+1. Peak 1.

## L-8 · Not settled here
Counted loops, memo, trail, sequences and handlers: which of them own what. §15.13 has a proposal for loops: old value and index when the body's result is held, the bound at the end.

## The other text of L-3, if [Q1] is answered "the written path"
> An open call counts F of its definition from the start. F = 1 + parameters + r(body); by rules F = 1 + parameters + the largest, over the rules, of variables + r(body).
> r(read) = 1. r(form with operands e1..ek) = max(1, r(e1), 1 + r(e2), .., k−1 + r(ek)). r(let x=a; b) = max(r(a), 1 + r(b)). r(analysis) = max(1, r(subject), 1 + r(each arm), r(else)). All written branches count, taken or not.

In L-4 the entry and a call then ask F of the definition they enter. The result for each site is worked out once, also where two operands are one site. The peaks of L-7 become 3, 11, 14, 13 and 203.
