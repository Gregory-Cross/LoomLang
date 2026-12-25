# Reader 2: programming-literate, new to Loom

I read only ARTICLE-R0.md. The following is my understanding from the article, not independent verification of its claims.

## What I learned

Loom's reference execution has two independently metered budgets: work (a tariff attached to operations) and construction (logical cells built cumulatively, even if physical storage could be reused). Neither is a benchmark. Before a paid operation, the evaluator must have sufficient funds on both axes. A completed record describes the reached operations, debits and ending; it is not automatically a trustworthy proof of execution.

The interesting example is a budget that can be calculated before running a specific program on an admissible input. There is also a conditional theorem bounding the cost of checking graph certificates, even when a properly shaped certificate is wrong. Thus, a user need not know the mathematical answer before determining whether the checking computation has enough logical fuel. A rejection and a resource stop are different from a negative mathematical theorem.

The article is unusually candid that existing tools already provide the mathematical soundness, checker-specific counts and classical identity discovery demonstrated. Loom's distinction in these examples is the shared accounting at the language level and a shared execution-record format, not an established research advantage.

## Calculation for n=4

Binary 4 = 100, so a = 3. The fixed operand 2 = 10, so b = 2; m = 3. The argument to bits for p is 2(3+2+2) = 14 = 1110, so p = 4.

Work = 3 + 3 + 2 + 3(3+1) + 4(4) = 36.
Construction = bits(4+2) = bits(6) = bits(110) = 3.
Answer = 6.

I expect an uninterrupted admitted run with allowance (36,3) to return 6 at (36,3) and with (37,4) to do exactly the same with (1,1) remaining. A run with (35,3) or (36,2) refuses. The article supports refusal, but the exact details of a refusal record for this input are not stated by the formula. The earlier n=3 example is consistent: a=b=m=2, p=bits(12)=4, giving work 32 and construction 3.

## Evidence: proof, test, and absent answer

- The source theorem First01.whole is reported as universal over admitted inputs for this particular program in the absence of outside interruption. It gives an exact price, and less on either axis refuses. It is not a guarantee about arbitrary programs, file inputs, a real OS process, or compiled machine code.
- WalkAllowance.enough reportedly bounds a particular checker for shaped graph evidence. This is sufficient, not necessarily exact or minimal. The theorem guarantees an answer, not that the offered evidence is accepted. Similarly the refutation checker's source result concerns typed mathematical input.
- A mathematically sound yes is conditional on the checker, input correspondence and the theorem actually being the intended assertion. The article says rejecting evidence proves neither satisfiability nor unsatisfiability; interruption proves neither.
- Six questions were run with a native Lean checker and all six expected results returned. In the Loom comparison, four matched; two hit the capture cap and no complete result was confirmed. That means four agreements, zero established disagreements, and two unresolved. It does not support a 100% agreement claim, nor do those two count as a failed mathematical prediction.
- The reference evaluator's Linux reproductions of stored hashes and lengths for 904 runs and byte agreement of one compiled example are finite observations. I cannot tell from the article how independently the expectations were derived. Reproducing a record does not on its own establish that the record is correct.
- The identity trial (41 candidates, 81 quadruples) is finite observational evidence for the survivor. The independent algebra calculation is another way of obtaining it. The short Lean proof is what supports the identity for every integer quadruple. It is explicitly a classical identity, not a discovery.
- The reported account invariant and budget-monotonicity rule are mathematical rules of Loom, not assurance that its physical implementation never fails. The article does not supply these proof scripts or artifact bindings, so I cannot personally verify any theorem or test here.

## Where I would stop reading and why

I would initially read through the concrete n=4 example. It translates the price concept into something I can calculate, and the two independent balances are the article's strongest memorable hook. If I came for a practical programming-language introduction, I might stop after the graph checker guarantee in that section: I have learned the distinguishing feature, but have yet to see a use case where the feature changes the outcome or cost of an actual research workflow. The proof/test table is useful to a proof engineer; the later proof-judge tooling section feels like a separate project postmortem and risks losing a general reader.

The opening already admits that none of the tasks needed Loom, which makes its measured claims credible but also diminishes the forward pull. If I came specifically for the honest postmortem of a language project, I would read the whole piece. The conclusion fits that framing. “Page one” in the table is a confusing reference in a Markdown article without pages.

## Claims I might infer that go beyond the evidence

1. Every Loom program has a formula for its price. The article establishes particular checker/program theorems, not a general price-inference algorithm.
2. “A yes proves” might be read to mean any emitted yes is independently sound. That is only justified through a source theorem and separately established correspondence to the actual checked input and run. The article later states exactly this caveat.
3. “The record identifies the reached operations” could sound like a tamper-proof or complete audit log. The record is issued by the implementation, can be incomplete, and the article says only some records have applicable checks today.
4. Construction may sound like memory usage and work like elapsed time, both explicitly disclaimed. The size of the record itself can determine whether a result can even be collected.
5. Given more allowance, all real executions will reach the same result. The budget property is about the reference rules and no external stop, not scheduler, OS, capture or implementation failures.
6. The judge fingerprints give proof of mathematical equivalence or a maintained Lean tool has already replaced the bespoke tooling. Neither is supported.
7. The 904 stored captures constitute 904 distinct semantic test cases or an independently validated conformance proof. Neither their diversity nor expectations' independence is given.
8. Since the direct Lean implementation worked, Loom is redundant for every research task. The article concludes only that these trials established no task that requires Loom.

## What overlaps with the existing proof judge

The bespoke tooling's stated duties are fresh-kernel replay of already compiled Lean declarations, and comparison of saved representations/fingerprints of theorem statements and dependencies. The reported maintained commands are lake check (project proof replay) and lake comparator (comparison of a solution's named theorems against a separate trusted challenge, plus proof checking, possibly through an independent checker). Those duties substantially overlap. The comparator is recommended for new proof submissions; the article says the correspondence between the desired mathematical question/theorem and actual Loom program/edition still needs project-specific checks. Fingerprint inequality only establishes a representation change, not inequivalent mathematics. Even a successfully checked proof of the challenge cannot establish that the challenge itself is what we meant to prove.

Documentation and source were read, not an execution of Lean 4.35 against Loom. I cannot infer an actual successful migration, a working command on a particular platform, or that the maintained comparator subsumes every feature of the homemade judge.

## Next experiment

Compare two ways of answering the same mathematical question where two descriptions could help each other. Use the existing computation and proof tools in both. One baseline solves the question straightforwardly with those tools; the alternate makes candidate statements, objects, mappings between descriptions, and evidence statuses explicit. Fix the questions and holdout cases before answering; count verified outcomes, failed conjectures and effort to produce and independently check them, not just evaluator wall time. The criterion is whether a checked cross-description connection yields a genuine improvement beyond the plain workflow. If none does, pause new infrastructure; if one does, retain or build the smallest useful mechanism.

This is a proposed experiment, not a result. The article does not choose an actual mathematical domain, workload, numerical success threshold or independent checker for this comparison. Its strongest test would be a predefined result where the explicit correspondence makes a candidate possible or substantially easier to certify, and where the ordinary baseline has comparably skilled participants and the same input and tools.
