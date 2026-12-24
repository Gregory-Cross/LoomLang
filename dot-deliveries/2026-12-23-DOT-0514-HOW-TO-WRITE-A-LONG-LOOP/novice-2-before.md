# Novice 2 — before the new page

I read only the two provided pages RUN.md and CHECK-A-RECORD.md.

## What I would attempt

I want to sum the naturals 1 through 2000 (expected mathematical result 2,001,000) and compare a list with an identical copy, a same-length changed-last-element list, and one shorter list. I would begin with the program x+2 mentioned in RUN, then construct a pool with each natural under one unique name. RUN's example of tuple-based systems suggests that the input list can be a tuple of those names. I cannot see the linked example JSON in this packet, only its description.

My first sketch is not validated Loom syntax:

```
sum(xs):
    total = 0
    for i from 0 through length(xs)-1:
        total = total + xs[i]
    return total

same(xs, ys):
    if length(xs) != length(ys): return false
    for i from 0 through length(xs)-1:
        if xs[i] != ys[i]: return false
    return true
```

I would interpret “compare lists” first as equality (same length and each position equal), not necessarily lexicographic order; if ordering is intended, compare the first differing element and then use length when one is a prefix. The equality controls should return true, false, false. For lexicographic comparison, use identical, changed-last (increase the last by one), and proper prefix controls; expect equal, less, greater respectively when comparing the original with those lists.

## Where I get stuck, and likely mistakes

- There is no definition of a loop, binding or iteration syntax. I used mutable assignment and a for-loop in conventional pseudocode; I cannot tell whether Loom permits either. I would need a literal executable example or a rewriting rule to express my iteration.
- There is no concrete JSON program grammar here, nor example of tuple access, length, compare, if/case dispatch, recursive call, how parameters are bound, what an entry must look like, or whether a conditional result can be a tuple. The linked WRITE.md is not supplied. I cannot safely fabricate a start document.
- RUN says do not write equal values twice, but is a list a tuple? If the same test tuple exists twice, am I supposed to reference it twice? How to represent two empty lists or zero in a custom input? The certificate example suggests label reuse but doesn't show the start shape.
- If recursion rather than loops is the answer, 2,000 iterations may be a frame problem; the docs don't say whether recursion in tail position can reuse a frame or how to write it, how to express a terminated iteration, or whether self-calls are permitted.
- RUN says work/construction are separate and its short-grant example stops; I cannot calculate the needed allowances for 2000 operations from these two pages. I might naïvely start with an arbitrarily high grant. CHECK-A-RECORD says “derive reads, prices, reservations, results and balances” but requires the missing E3 page.
- The browser can show steps but “doesn't write records.” I would use the Linux reference if I want a record, comparing the ordinary result and exact budgets. I would copy the previous record before another run to avoid replacement. This does not establish that 2,000 iterations can run in the browser or Linux build.

No program was run, and neither sketch is represented as admissible Loom. My first design mistake is assuming the existence of conventional mutable loops just because the task says loop.
