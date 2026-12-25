# Cold-reader response (programming literate; ARTICLE-R0.md only)

## What I learned

Loom gives each run two separately accounted, language-level costs: work and construction. These are neither timing nor live heap occupancy. An operation that cannot be afforded does not magically return some mathematical default. A record makes the paid path inspectable but does not itself establish that the implementation or input is correct. The article is unusually clear that mathematical evidence, exact metering, and executable correspondence are distinct obligations.

The interesting practical property is budgeting a checker even when the supplied certificate is mathematically wrong, provided its input is in the theorem's domain. I understand that to guarantee the checker can finish and give its permitted answer under the mathematical semantics, not that it accepts false evidence or that it can automatically find a certificate.

The article ultimately reports a negative result about Loom's demonstrated necessity, not a negative theorem about its potential. Direct Lean plus ordinary calculation tools achieved the small tasks tried.

## Where I would stop

I would keep reading through "A price you can work out". That's the first tangible rule that makes the language more than an abstract reporting concept. I might skim or stop at "We built a proof judge that already existed" because the topic suddenly shifts from the evaluator into Lean infrastructure and I have not yet been told why the judge was needed. I'd be persuaded to persist by a one-sentence connection: why check independent theorem submissions and what exact obligation the judge protects. The heading itself is attention-grabbing but overstates what the body actually demonstrates; overlapping functionality is not necessarily identical functionality or an exact substitute. I would return for "No job has yet needed Loom", which is a particularly useful and candid result.

The phrase "on any natural number n" followed immediately by n+2 is clear algebraically, but the opening example says "add 2 to 3" without explicitly making the 3 the variable operand. A one-line description of the same program with parameter n and constant 2 would remove that minor ambiguity. "On page one" is odd in Markdown; I'd write "the two incomplete comparisons above."

## Price calculation

For n=4, binary 100 gives a=3; b=2 for binary 10; m=max(3,2)=3; p=bits(2*(3+2+2))=bits(14)=4. Total work=3+3+2+3*(3+1)+4*4=36. Construction=bits(4+2)=bits(6)=3. Ending 6 with sufficient (36,3). For the control (35,3), the initial 3 work units leave 32; addition needs 33, so I infer refusal with no numerical sum. The theorem says less on either axis incurs refusal. I would not infer the exact refusal record or all fields from that theorem statement alone.

Opening example checks with n=3: a=b=2, m=2, p=bits(12)=4, total 3+2+2+9+16=32; construction bits(5)=3. The (31,3) case is illustrated expressly as paid (3,0), exhausted work.

## Proof, run, no answer: my interpretation

- A Lean source theorem establishes a mathematical universal within its stated domain and assumptions. First01.whole is an exact price claim for a specified program and admitted inputs. WalkAllowance.enough is sufficient, not necessarily minimal/exact. The refutation checker's yes-soundness theorem and sufficient logical allowance theorem are distinct; price isn't truth or physical resource prediction. The shelf audit connects a decoded program to the theorem's program, not every translation.
- Native Lean ran six questions and returned six expected answers. Loom's reference evaluator matched four. The other two hit an output capture cap and yielded no complete confirmed record; neither agreement nor disagreement. I cannot infer those two Loom executions internally did or did not reach a final answer.
- The 904 prior Linux evaluator runs reproduced stored hashes and lengths; identical bytes on one compiled example and evaluator are empirical comparisons, not a general compiler theorem or proof of every record's independent correctness.
- Rejection of a purported contradiction certificate is not evidence of satisfiability. An interrupted or missing report gives no mathematical conclusion; this differs from a normal refusal under insufficient work.
- The finite identity search on 81 integer quadruples found one surviving candidate among 41 up to sign. That is finite evidence tied to that candidate set. The separate computer algebra calculation and Lean proof are different kinds of evidence; the proof extends the identity to all integers. This is an already known identity, not a novel result.

## Judge overlap

An in-house judge replayed compiled declarations in a fresh kernel and compared fingerprints of the precise recorded theorem statements and dependent definitions. The article says maintained Lean 4.35 offers lake check for project proof replay and lake comparator for comparing named theorems against a separately trusted challenge and checking proofs. This overlaps at least the proof replay and theorem-comparison purposes. I cannot infer identical checking strength, equivalence of the implementations, support on the project's target platform, or that the maintained tool handles exact language-edition and program identity checks. The authors read docs/source, did not execute against these proofs, and would prefer the maintained comparator for new submissions subject to its requirements. Fingerprints are identity checks, not equivalence tests. A comparator can still faithfully compare the wrong theorem with the wrong challenge if that challenge does not capture the intended question.

## Possible overreadings or uncertainties

- "The evaluator checks two balances before each paid operation" might make a reader infer progressive real resource limits or a safe sandbox; expressly not measured seconds or memory. It says nothing about all external or unpaid processing, cap handling, or implementation fidelity beyond specified tests.
- "A yes proves" could be read as trusting any executable output. Later caveats correctly restrict this to the checker under the reference rules and its intended interpretation; I'd qualify the initial phrase in-place to avoid mistaken reading before reaching the caveats.
- "The rules also say..." about monotonic allowance reads as a language-wide theorem, although no named proof or domain appears here. I cannot tell whether it is a specified property, a derived proof, or tested. The article's wording supports an asserted rule, not an independently verified universal implementation guarantee.
- "Lean has checked a source theorem ... every typed input of this checker" gives a strong scoped claim, but the article doesn't show the precise premises or how typed lists are checked/admitted by the executable. "Answer" might mean either accept or reject under this theorem. I'm not entitled to infer malformed bytes are included.
- I don't know if the older workshop's 904 runs are diverse, independently generated, or cover complete emitted records rather than selected portions. I don't know the exact six refutation questions or which four agreed. The article avoids overselling them, but provides no reproducer or citations for a reader who wants to check.
- I cannot tell which parts of the proof audit are checks against actual compiled artifacts, versus decoding source mathematical objects, or exactly which shelf program/input translator is bound. The article specifically disclaims universal translation guarantees.
- I cannot infer how the 41 candidates were generated, whether the 81 quadruples were selected retrospectively, or how computer algebra checked the factor from the wording alone. I accept the reported experiment as finite, not a complete search of every possible expression or evidence of novelty.
- "No job has yet needed Loom" describes what was established on these trials, not a universal impossibility claim. The body makes that qualification well.

## Next experiment

Pick one mathematical question with two genuinely useful descriptions. State the object domains and a checked correspondence (including any conditions) and freeze test cases before looking at outcomes. Run a direct ordinary-tool workflow and a structured workflow using the same mathematical tools plus recorded candidates, correspondences and proof/refutation status. Compare the effort to formulate, verify and independently reproduce useful results, including failed conjectures, rather than merely run time. A fair comparison must try a strong direct rival, not handicap it by forbidding proof or logging. This is a proposal, not evidence that the structured approach wins; it doesn't require Loom. If no independently checked advantage survives, don't build language machinery around it. If a correspondence measurably helps, adopt just that mechanism.

I would welcome a concrete example of such a two-description question and a predeclared success threshold; the article currently describes a promising experimental method, but not an executable next experiment with a specific instance, cost metric, and decisive outcome.
