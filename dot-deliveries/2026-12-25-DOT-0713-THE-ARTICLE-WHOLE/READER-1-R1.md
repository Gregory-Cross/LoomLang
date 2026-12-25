# Cold-reader follow-up: ARTICLE.md

Read the revised article only. I retain my prior cold-reader impressions as comparison; no source or claim-list verification here.

## What improved

- The judge transition now explicitly explains the actual need: verifying submitted proofs requires the right statement and definitions, not only a proof. The revised heading ("We built a judge; Lean already offers one") avoids implying identity of implementation or capability. I'd read through instead of skimming here. The overlap, preference for maintained tooling, project-specific obligations and untested compatibility remain distinct.
- "The program ... adds the constant 2 to its input n" removes the operand ambiguity. I still calculate (36,3) for n=4, gives 6, and see there is no general pricing algorithm claimed by this example.
- The extra sentence at the top of the record section explains why an emitted yes alone proves nothing about correspondence. It substantially reduces a likely overreading.
- The 904-run description now identifies the aggregate hashes and lengths for 13 suites, and explicitly excludes the inference that every expectation was independently derived.
- The search experiment now specifies 41 bilinear candidates and the complete three-value four-variable census. I can see the candidate count: four bilinear coefficients, 3^4 choices, identify nonzero choices with their negatives, include zero: 41. The census count is 3^4=81. The result remains finite and not novel, with the all-integer proof stated separately.
- The final section now provides a concrete shortest-walk certificate-transfer pilot, strong rivals (recalculation, existing incremental methods), common graph edits, budget/checks and a quantitative 25% proposed effort reduction with unchanged checkable coverage. That's a meaningful improvement over a generic proposal and not presented as a result.

## What remains unclear or potentially misleading

1. The opening still says "A yes proves that no assignment satisfies the conditions" unconditionally; the caveat finally appears after three intervening paragraphs. I understand the intended qualification, but would make the opening itself "Under the reference rules, a yes means..." and retain the later expansion about the executable. This is editorial, not a new factual objection.
2. "A theorem of the reference rules says that an uninterrupted run which finishes with one allowance will finish with the same outcome and price if given more." The standing of the claim is clearer (theorem), but "finishes" needs care. I would ordinarily consider the (31,3) refusal to be a finished run, yet a larger allowance yields 5 instead. I suspect the theorem means a normally completed, non-budget-refused run; the statement should explicitly say what outcomes its premises admit. Without the theorem I cannot determine exact scope. This is the one potentially important remaining ambiguity.
3. The Markdown still refers to "the first page" immediately before the price derivation. "The opening example" reads better.
4. "admissible non-number" and the result none are introduced once; I don't know what qualifies as admitted or why none is a normal semantic outcome distinct from refusal. The surrounding passage conveys a useful distinction, although a brief example or definition could help a newcomer.
5. The pilot is concrete enough for an article, not quite an executable protocol. "Small changes" should eventually specify change classes and whether all three cheapest-walk outcome kinds are included. What is the second description (pre-edit and post-edit mathematical instances, with certificates related by an explicit transfer?), and what time/effort units are tracked? Define the same effort log and coverage obligations for both methods, including failed transfers or rechecks. A quarter less effort could mean preparation and verification combined or each independently; select one before the experiment. None of that needs to be settled in this introductory article, but those choices are necessary before using its proposed threshold.

## Stop point and take-away

I would now read through to the end. The work is still interesting precisely because the article clearly acknowledges both existing tools and incomplete experimental runs. I did not infer that Loom gives physical resource limits, proves every compiler output correct, solves the refutation problem automatically, or is required for discovery. I infer a plausible language-level shared metering/record benefit that has not yet been shown to beat a direct approach on a meaningful mathematical task. The ending offers a fair route to finding out and a reason to stop if it fails.
