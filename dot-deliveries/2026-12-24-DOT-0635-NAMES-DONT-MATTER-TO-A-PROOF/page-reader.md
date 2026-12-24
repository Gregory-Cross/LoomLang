# Independent statement-only reader (0635)
Read only delivery/STATEMENT.md, SHA-256 d448f5a1aeab3f427cea48cd58f898db2bf0dd8fab1f75be29c930db0a9ee528. The following are ordinary mathematical paper examples, not executed evaluator tests. No proof or implementation was consulted.

## 1. Display-name rename versus preserved binding indices
A tiny source-like program is:
    main(_) = let x=2 in let y=5 in x

The final read refers to the outer binder and the return is 2. If the outer x and its displayed use are textually renamed to y, without avoiding capture, the result is:
    main(_) = let y=2 in let y=5 in y

Resolving the final y lexically now selects the inner binder, so its return is 5 (assuming same-name nested lexical binders are admitted; otherwise the changed text fails admission). This is not an allowed rename in theorem 1: the last local position changed. A correct alpha rename to a fresh name z, or merely changing display labels while leaving all resolved read indices alone, still returns 2. Both versions merely return an existing natural, so no claim of a price difference is needed. The distinction is between source spelling and a resolved binding identity, and is adequately explicit in the statement.

## 2. Choice identity and tag
Let P and Q be distinct declared two-case choices, both with tag 1 carrying a natural. Keep those declarations and input fixed. Use two ordered rules:
    main(P.1(a)) = 7
    main(v)      = 9

For admitted input P.1(2) the first rule matches and returns 7. Renaming only the pattern's P to Q makes it fail and selects 9. The change is excluded by theorem 1's requirement to preserve choices (name/count and case number), even though arities, locals and occurrence strings could be unchanged. With both P and Q declared, the example is not merely an unknown declaration. Exact syntax or sort restrictions are not in the statement, so this is a schematic resolved example conditional on admitting the two patterns for the same input domain. If they are not jointly admitted, the admission difference is itself outside the theorem.
 
A tag change is analogous: keep P and its count fixed, change the first rule to match P.0 with suitable payload while the input remains P.1(2), and the branch selection changes. A valid whole vocabulary transport, if ever adopted, would have to translate input, patterns, case tags and answer values in a coordinated way; the frozen theorem wisely excludes it.

## 3. Rule order and price
Take two overlapping rules with the same intended result:
    f(x) = add(x,1)       -- x=2, returns freshly formed 3
    f(y) = 3              -- returns a literal 3

On admitted input 2 the first rule performs addition. Reversing the two rules returns the pre-existing literal 3, rather than evaluating the addition. With normal E3/E4 arithmetic formation semantics, the first path has the additional positive construction charge for a fresh two-digit natural; the second doesn't construct that value. Thus equal result need not mean equal price. Exact W/C values are not forecast because tariff clauses were not supplied. For an unequivocal return-value control, replace the second rule's literal 3 with 4: before the reversed rule ordering the answer is 3, afterwards 4. Ordered choice is not a rename. If the admission checker rejects a second wholly shadowed rule, a first matching constructor rule and a second wildcard rule, as in example 2, give the same order discrimination on its constructor input.

## 4. Appended definitions and formerly out-of-range calls
Use numeric definition positions, with entry position 0. In the old raw graph, let definition 0 call index 1 on its input; no other definition exists. The lookup is out of range and does not deliver an ordinary return. If the old graph is rejected in source admission, no claim about its runtime price is made. Append at index 1 a definition that returns its argument. The original call now has a legitimate target and on 2 can return 2. The condition that *every syntactically written old call* targets an old index rules out this case, including if the offending call were written in an unused arm. Merely preserving the earlier successful lookups misses this example because there were no successful calls to preserve.

Control: entry 0 returns its admitted argument unchanged. Append an unrelated self-recursive identity-shaped definition 1, whose body calls 1 again. No call to the new definition is made from the old entry; the old ordinary trace stays unchanged. This says nothing about whether the combined source is admitted or whether executing definition 1 by itself would terminate. It illustrates the local operational theorem rather than a whole-source-language validity theorem.

## 5. Markers and exactness
An occurrence label is not an arithmetic datum, but traces and schedule markers mention it. For example, a single ordinary add at site a under a fixed planned interruption at a before its event must be renamed to site b together with the schedule marker. Otherwise the interruption may not select the intended event. The page's explicit transport of every site, visit, instant and cause addresses this; exact record *structure modulo renaming*, not identical serialized bytes, is the relevant promise. No physical or native claim follows.

Verdict: PASS for statement scope and exclusion of these smallest counterexamples. The actual theorem still owes the simulation proof, including source/record fields that store definition and occurrence strings; I have not audited those. Rule/branch order, capture avoidance, choice identity/tag transport, unchanged old indices and same declarations are substantive premises rather than editorial details.
