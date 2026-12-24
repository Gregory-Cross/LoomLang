# How to write a long loop
These are Edition 3 examples. Try them with the reference evaluator described in [RUN.md](RUN.md).
The worked comparisons are complete starts, not fragments that you paste into a Loom program.

## A loop that gives back a sum
There is no loop statement. Give a definition parameters for the things that change.
For a tuple, carry the tuple, the remaining count, and the running sum.
Ask whether the count is zero with compare and case_of (choice order).
The equal branch returns the sum. The other branch calls this same definition in last place.
Pass the count minus one, and add the tuple field at that index to the sum.
A call in last place gives back the called answer directly. Do not add to the answer after it returns.
The shape below is just an explanation; use the complete starts beside the examples.

    walk(t,i,s) = if i=0 then s
                 else walk(t,i-1,s+get(t,i-1))

In a start, each expression is a site, in its definition's sites map.
A parameter read is ["local","walk.i"], a constant read ["literal","zero"].
An operation is ["prim","sub",["left","right"]], naming its child sites.
Use distinct written sites for each use; the links name sites, not evaluated values.
A call is ["call","walk",["arg1","arg2","arg3"]].
A field read is ["get","tupleSite","indexSite"]; a length read ["length","tupleSite"].
A tuple is ["tuple",["child1","child2"]].
A let is ["let","initializerSite","bodySite"]; inside the body, a local at
definition "walk" reads the initializer via "walk.letSite", where letSite is the let's own site name.
Define literal labels in the pool; re-use a label when its value is equal.
The shelf program contains the entry, parameters, root and sites in full; input-1 and input-2 provide data/grants.
From the repository root, pass a complete start in examples/14-long-loop-pairs/starts to the command page.
A branch is ["case_of","test","order",[[1,"done"]],"step"]: order.1 means equal.
A branch payload binder uses its position in the branch list, not the tag number.

## Count before trying a large input
A read, call, compare and add all cost work. A new sum costs construction.
The arithmetic charge depends on the widths of the numbers obtained, not just the operation name.
Each turn in our indexed version pays for the comparison, index arithmetic, field read,
new sum and recursive call, including the individual child reads.
A choice also writes structural lines; not every line is a paid event.
Our indexed example on 40 entries has 692 lines and paid 6,607 work / 621 construction.
For the same program at 10 entries it has 182 lines; at 100 entries it has 1,712.
Those observations give the line formula 17n+12 for these sizes; do not use it for a different loop.
To get a safe grant, count the work and construction quotes from the edition rules,
including the final check and entry. If uncertain, test a shorter run and bound wider operands.
Run with ample grant first, then tighten it; refusal isn't a completed answer.

## How big is the record?
Add the byte length of every line, including its LF. Each name, number and pending argument repeats.
For a quick estimate, measure two smaller runs of the same shape.
The indexed run's 10 and 40 entries wrote 465,618 and 1,818,393 bytes.
Use B(n) ≈ 465,618 + (n−10)(1,818,393−465,618)/(40−10).
At 100 entries that predicts 4,523,943 bytes; actual 4,551,236, error 27,293 bytes.
This is a measured interpolation/extrapolation, not an exact size guarantee.
Digits of counters, wider numbers and pending frames all change the size.
Avoid a recursive call *inside* arithmetic: the unfinished call's context repeats.
A caller waiting around the whole loop also writes its pending operands repeatedly.

## Five savings to try, not five promises
Each row below is an independent measured analogue, not a cumulative speedup.
Run the before and after starts rN-0 and rN-1 under examples/14-long-loop-pairs/starts.
Their complete programs have the same answer within each pair; sizes here are 100 entries.

| Try this | Before → after record bytes |
|---|---:|
| Use narrow numbers when the mathematics permits (r9, equal-width subtraction returning zero). | 5,971,402 → 3,778,990 |
| Walk a chain of option payloads, not an index (r5). | 4,551,236 → 2,898,101 |
| Pass two updated values directly, not via a helper's pair (r7). | 7,073,308 → 4,549,524 |
| Process two entries per turn, handling an odd final entry separately (r8). | 4,551,236 → 3,387,571 |
| Let-bind an obtained field used twice (r6). | 6,912,643 → 5,477,639 |

Narrowing must preserve what is being computed; don't truncate an exact number.
An option chain contains a payload tuple with the entry and the rest; none ends it.
The example uses a branch binder for the payload and passes its tail in a last-place self call.
The chain input itself is bigger, and input paths are bounded. Use a tuple if you need index access.
For two lists, compare their length first; unequal lengths give false.
If equal, start a definition with both tuples and their remaining count.
At zero return true. Otherwise compare get(left,i−1) and get(right,i−1).
In the equal branch call yourself with i−1; in the other branch return false.
Use truth.1 and truth.0 cases over the admitted empty tuple for the answers.
Don't alternate calls between two definitions thinking they are both last-place self calls.
Let an inner loop return, then let the outer loop make its own last-place self call.
Keep a helper argument only if needed; compute expensive arguments before reading passed ones.
Counting down did *not* help our indexed loop: it needed a second subtraction to obtain the index.
Check the actual work, construction and bytes rather than assuming an advice rule always saves.

## Limits are not answers
The start is bounded by the edition and reader contract, not by the allowance.
The source of examples/run.py limits its input to 8,000,000 bytes,
stdout to 64 MiB, time to 30 seconds and each grant to 10,000,000.
These are tool settings, not Loom prices; we read them, not re-measured them.
The reference runner source has a separate 8,000,000-byte stream bound.
The earlier measured wall report documents the compiled 64-open-call guard
and reports exit zero at that stop; we did not re-run the compiled image.
A long record can hit a tool cap even if work and construction remain.
A compiled image can stop at its own stack guard; a stop is not a result even with exit zero.
Read the final projection and diagnostic, not just the process exit.
Do not raise a grant to hide a tool limit. Reduce a test input or use a bounded streaming comparison.
Keep start, evaluator, observer, record digest, byte and line counts, and own exit together.
Equal bytes alone don't prove the program right: two implementations can share a mistake.

The command file [LONG-LOOPS-RUN.md](LONG-LOOPS-RUN.md) beside this page gives the measured starts,
the raw evaluator invocation, and the exact evidence boundaries.
