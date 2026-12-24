# Novice 1 — after opening the proposed long-loops page

I have now read only novice-after/RUN.md, CHECK-A-RECORD.md and LONG-LOOPS.md. The first two are unchanged byte-for-byte in my comparison. I have not seen complete starts or LONG-LOOPS-RUN.md, so no actual execution.

## What changed for my sum

The exact sentence that answered my main question was: “There is no loop statement. Give a definition parameters for the things that change.” The next decisive one was “A call in last place gives back the called answer directly. Do not add to the answer after it returns.” I had guessed that self-call position might matter but now know it is the intended form. I would use:

    walk(t,i,s) = if i=0 then s
                  else walk(t,i-1,s+get(t,i-1))
    entry(t) = walk(t,length(t),0)

This is the example's model: remaining count, and field at decremented count. It differs from my ascending cursor, but summation is commutative so same exact result; zero count returns immediately. The warning “Counting down did not help our indexed loop: it needed a second subtraction to obtain the index” prevents me from assuming this shape automatically saves. For performance I'd test ascending index as well with a carried count.

Now I can sketch actual written site fragments, using distinct sites:

    "nread": ["local","walk.i"]
    "zread": ["literal","zero"]
    "test": ["prim","compare",["nread","zread"]]
    "done": ["local","walk.s"]
    "check": ["case_of","test","order",[[1,"done"]],"step"]

The exact sentence “A parameter read is [\"local\",\"walk.i\"], a constant read [\"literal\",\"zero\"].” and branch example supply this. The step would create distinct local/constant reads for sub, index field read, add and self-call. The page doesn't give literal JSON spelling of get, self-call, length, entry/context/pool declarations or a whole runnable document; it links complete starts rather than reproducing them. I cannot responsibly fill those from these three pages alone. I do now know "the links name sites, not evaluated values" and "A branch payload binder uses its position in the branch list, not the tag number", so I wouldn't reuse a computed temporary by linking another site's name. If the decremented count is used twice, I would try let-binding it once, but I need the exact let and local-binder syntax from a complete start.

## Compare two lists

I originally proposed repeated length checks in the loop. The sentence “For two lists, compare their shape/length first and compare each pair of entries” changes that: check shape and equal lengths once, carry the count, decrement it and stop false on mismatch. “A mismatch returns false immediately; a successful last comparison still needs the end check.” My revised pseudocode:

    compareLists((xs,ys)) =
        if lengths disagree then false
        else eqWalk(xs,ys,length(xs))

    eqWalk(xs,ys,i) =
        if i=0 then true
        else let j=i-1
             if get(xs,j) = get(ys,j)
             then eqWalk(xs,ys,j)
             else false

This traverses backwards for equality, which is fine for that claim. For lexicographic order I would preserve ascending position instead; the first mismatch must be in forward order. I also learned “Don't alternate calls between two definitions thinking they are both last-place self calls.” A nested comparison helper must return before the outer loop makes its last-place self-call. I would not use mutual recursion as a substitute. Exact syntax for shape checks and truth-case result writing still needs a complete document.

## Cost and actual test plan

Before reading this, I had no scale estimate. “Those observations give the line formula 17n+12 for these sizes; do not use it for a different loop” tells me when an estimate is reasonable, not a proof. If this same indexed loop's shape remained unchanged, substituting n=2000 gives 34,012 lines (extrapolation, not a guarantee). Using the two measured byte points exactly as suggested,

    B(2000) ≈ 465,618 + 1990*(1,818,393−465,618)/30 = 90,199,693 bytes

roughly 90.2 MB decimal, or 86 MiB. Width and pending frames change; the page says even at 100 the estimate differs from actual by 26,543 bytes. I would not use that formula to estimate my two-list equality loop. I also cannot infer exact work/construction at 2000 from 40 entries (6607/621), since the text says arithmetic charges depend on widths and the final check/entry count too. I'd start with 10 then 40 of representative input values, retain each result/paid total/record digest, derive width bounds from the edition's rules and use sufficient grants. No knowledge of the edition rules beyond these pages is assumed.

The crucial warning “A long record can hit their cap even if work and construction remain” changes my reaction to a failure. More grant isn't necessarily the fix. “Do not raise a grant to hide a tool limit.” I'd inspect diagnostic, completed projection and own exit, reduce input or compare with bounded streaming if supported. The chain option might save record bytes, but the input paths are bounded, so I won't assume a depth-2000 chain is admitted. The examples' 100-entry savings are separate measured analogues, not cumulative. I can select tuple representation, let-binding, two-per-turn if odd last entry handled, and narrowed values only where mathematics permits.

## Did this page unblock me?

Yes for the loop architecture, argument order, termination, and cost/record-testing plan. My earlier pseudocode was reasonable but underspecified; the repeated length lookup was unnecessary, and I no longer have to guess what a loop statement is. No for a standalone legal start from these pages alone: the linked complete examples and LONG-LOOPS-RUN.md are necessary to obtain all fields and exact syntax. A single compact, runnable starter with actual sites for get/length/call/let near the pseudocode (or a tested link to it) would close that novice gap. No execution or measured 2,000-entry run claimed.
