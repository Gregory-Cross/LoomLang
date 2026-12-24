# Novice 1 — before opening the proposed extra page

I read RUN.md and CHECK-A-RECORD.md in novice-before only. I did not click the other files/links: from these two pages I cannot write a legal Loom document confidently. This is a design attempt, not run code.

## Sum of 2,000 naturals

I'd want a single argument containing a tuple of 2,000 numbers, not a 2,000-argument call. RUN describes tuples of numerators and signed numbers; this suggests the input pool can contain a tuple with references to plain natural numbers. I choose zero-based indexing as a convention for now, not a fact established by these pages.

Proposed Loom-like pseudocode:

    entry(xs):
        return sum(xs, 0, 0)

    sum(xs, i, accumulated):
        if i = 2000:
            return accumulated
        else:
            return sum(xs, i+1, accumulated + field(xs,i))

The two arithmetic operations and field read happen on each turn. The next call is the last thing I ask for; no extra addition after it. I picked a count because the exercise says 2,000. If list length is supplied separately I'd check it before the loop. On e.g. 2,000 copies of 1 the expected result is 2000. Pool names must not duplicate equal numeric content (RUN "Don't write a value twice; use the name it has."). How to express repeated references in tuple syntax isn't given explicitly.

## Compare two lists

For equality, terminate on first unequal pair and return false; if both are exhausted at the same time return true. If an ordering rather than equality is needed, use the first unequal pair and, when one is a prefix, put the shorter first. I choose equality to start with:

    entry(pair):
        xs = field(pair,0)
        ys = field(pair,1)
        if length(xs) != length(ys):
            return false
        return equal(xs,ys,0)

    equal(xs,ys,i):
        if i = length(xs):
            return true
        if field(xs,i) != field(ys,i):
            return false
        return equal(xs,ys,i+1)

I think this is feasible because CHECK-A-RECORD mentions ordered rules, calls, binders, reached children and results, but these pages do not tell me the syntax of call, comparisons, case analysis, tuple operations, a list type or tail-position calls. They don't give a price formula or show whether calls in last place keep bounded stack, how to write a stop test without a separate condition form, or whether the list can be 2,000 fields. The browser's displayed steps might help planning, but RUN says its record is not written. I cannot derive a safe work/construction grant from the 36/3 tiny arithmetic example. I would use the reference tool, if the exact program could be written, then inspect the projection or refusal and the paid prefix as CHECK-A-RECORD directs, retaining the record because subsequent runs overwrite it.

Uncertainty: “return sum” might be an ordinary recursive call with 2,000 waiting frames, or the evaluator may recognise this form as a jump; the documents don't say. If recursion depth is bounded, this design might fail even with plenty of allowance. Nor do I know whether length is a metered bit-costing result, how to use the resulting number in repeated turns, whether there is native equality on tuples, or how to produce truth-case values correctly. I would ask for one exact working loop JSON before proceeding. No execution claimed.
