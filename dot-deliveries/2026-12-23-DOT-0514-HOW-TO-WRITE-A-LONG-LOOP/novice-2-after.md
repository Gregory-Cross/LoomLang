# Novice 2 — after the new page

Read only the novice-after packet, including LONG-LOOPS.md. The two original pages are unchanged. My previous sketch incorrectly presumed a mutable for-loop. The new page resolves that mistake; it does not give me enough complete source to run my own new start here.

## Which exact sentences help

| Before problem | Exact helpful passage in LONG-LOOPS.md | My changed approach |
|---|---|---|
| Is there a loop statement or assignment? | L6 “There is no loop statement. Give a definition parameters for the things that change.” | Replace mutable i and sum by recursive parameters. |
| How to terminate and avoid a waiting call? | L7–11 “For a tuple, carry the tuple, the remaining count, and the running sum.” “The equal branch returns the sum. The other branch calls this same definition in last place.” “Do not add to the answer after it returns.” | Countdown and accumulator, return recursive result directly. |
| Syntax of branches and reads? | L17–22 “In a start, each expression is a site, in its definition's sites map.” “A parameter read is ["local","walk.i"], a constant read ["literal","zero"].” “A branch is ["case_of","test","order",[[1,"done"]],"step"]: order.1 means equal.” | I can now work out site links for zero-check branch, explicit reads and sub, rather than inventing mutable syntax. |
| Should I reuse an expression by sharing site names? | L20 “Use distinct written sites for each use; the links name sites, not evaluated values.” | Generate separate sites for count used to decrement and obtain a field, or use an obtained field via let when syntax is known. |
| Is list equality sufficient? | L65–66 “For two lists, compare their shape/length first and compare each pair of entries.” “A mismatch returns false immediately; a successful last comparison still needs the end check.” | Use an initial length check, then a loop with early mismatch and explicit terminal success. |
| Are recursive calls always tail calls? | L67–68 “Don't alternate calls between two definitions thinking they are both last-place self calls.” “Let an inner loop return, then let the outer loop make its own last-place self call.” | Keep one self-recursive definition per loop. I would not create mutual recursion. |
| How to estimate grant and output? | L33–35 “To get a safe grant, count the work and construction quotes from the edition rules, including the final check and entry.” “Run with ample grant first, then tighten it; refusal isn't a completed answer.” L39 “For a quick estimate, measure two smaller runs of the same shape.” | Estimate before a 2000-element run, then tighten once measured, rather than treating a low allowance as a mathematical answer. |
| Is a file or stack failure an answer? | L75–79 “The linked quickstart and example runner also impose output and time limits.” “A long record can hit their cap even if work and construction remain.” “A compiled image can stop at its own stack guard; a stop is not a result even with exit zero.” | Check final projection and diagnostics; do not merely raise allowance or treat exit zero as success. |

## Corrected concrete sketches

Use tuple t=(1,...,2000). Call walk(t,2000,0). In the mathematical control it returns 2,001,000.

```
walk(t,i,s) = if compare(i,0) equals order.1
                 then s
                 else walk(t, i-1, s + get(t,i-1))

same(A,B) = if compare(length(A),length(B)) is not equal
                 then false
                 else pairwalk(A,B,length(A))

pairwalk(A,B,i) = if compare(i,0) equals order.1
                       then true
                       else if compare(get(A,i-1),get(B,i-1)) equals order.1
                            then pairwalk(A,B,i-1)
                            else false
```

The second sketch tests equality, as the new page specifies shape then entries, not lexicographic ordering. For identical, changed-last and shorter test lists I still predict true, false, false. The countdown sees the changed last item immediately. It would be wrong to use countdown for lexicographic ordering (the earliest mismatch governs); the page does not describe that variant.

A partial concrete site map for walk that I can derive follows. Only the first four expression forms are directly illustrated in the page. I flag the call, add/get and full definition/input envelopes as needing verification, rather than claim this is valid JSON Loom.

```
test_l: ["local","walk.i"]
test_r: ["literal","zero"]
test:   ["prim","compare",["test_l","test_r"]]
root:   ["case_of","test","order",[[1,"done"]],"step"]
done:   ["local","walk.s"]
step:   recursive call with three ordered child sites:
          a parameter read of t, a sub(i,1), an add(s,get(t,sub(i,1)))
```

There would be distinct sites for both i and one reads in each subtraction and for the two t reads. The count is tested before subtraction, so zero never gets decremented.

## My 2000-entry resource estimate

L30–32 give observations at 10,40,100 and the empirical line formula 17n+12, which extrapolates to 34,012 lines at n=2000 for exactly that indexed shape; it is not a verified formula at 2000 or for my alternative loop. L40–44 give two sizes and the interpolation/extrapolation formula; I obtain 90,199,693 bytes (~90 MB decimal) at 2000, not a guarantee. The new page's 100-entry prediction error (26,543) warns against treating that value as a cap. The reference grant may not cover this even if performance is otherwise satisfactory; separately, the output cap could interrupt it.

I would run the 10,40,100 controls first, measure actual work and C, then add a larger intermediate case to check widening before trying 2000. The only observed payment shown is 6,607/621 at 40, insufficient for a safe exact larger grant: widths grow and the offered sequence can differ. If the output hits a tool limit, I would reduce the test or use the suggested bounded streaming comparison; no command for that mode is included.

L55–59 demonstrate independent record savings; I would try two entries per turn on the indexed tuple, with an odd final entry handling path, only after the simple loop passes. I wouldn't switch to an option chain immediately: L64 “The chain input itself is bigger, and input paths are bounded.” No numerical path bound is supplied; for 2000 nested chain nodes it could matter.

## Remaining uncertainties

- The instructions explicitly point to complete starts and command file (L12,50,83), but neither occurs in this packet. I cannot verify executable syntax for get, call, tuple, length, let, declaration/entry/root, construction of pooled true/false and start wrapper, or actual invocation path beyond general RUN. The first sketch is materially closer to a program but no evaluator was run.
- The example path in L50 is relative; from which directory should I launch, and what is the actual filename extension? The promised command file could settle this.
- No exact numerical input path cap, output cap, time cap, frame limit, safe 2000 grant, or streaming comparison procedure is supplied. It is right to give a limit warning, but concrete tool diagnostics and invocation would still help.
- The L14–15 mathematical countdown example contains two syntactically separate occurrences of i−1; if using a let to avoid one subtraction, what binder representation, scope, and call-last-position conditions apply? The passage L70 says counting down did not help the measured indexed loop because it needed a second subtraction; I cannot infer a universal saving from rewriting it.
- The page describes list equality, not ordered list comparison. I would not extrapolate its mismatch rule to an ordering result without specifying which ordering and forward traversal.
- “A stop is not a result even with exit zero” resolves a major beginner trap. Exact agreement still requires actual verified capture and separately justified expected evidence; neither follows from my estimates.

No execution or admissibility claim. The largest qualitative improvement is the move from invented mutable statements to a named accumulator with a last-place self call and an explicit terminal check. I can now design the loop reliably at pseudocode level, not run a new JSON start from this packet alone.
