# Independent wording review — THEOREMS.md only

Scope: I read only the refactored `reference/lean/E3/THEOREMS.md`. These are findings about what the document communicates, not a check of Lean declarations, proof terms, program correspondence, evaluator runs or completeness.

## Shortest walk — `ShortestShelf.shelfShortestRun`

**Question the text should answer:** With directed edges s→t of weight −1 and t→s of weight 0, so that arbitrarily cheap s-to-t walks exist, what does the theorem say if a typed mode-zero run does not return `shortest.0(a,b)`?

The stated implication would forbid such a successful finite-minimum return (a further lap improves any candidate walk). It does not establish which other result occurs, or whether this certificate is ever admitted with a sufficiently large allowance. A refusal or interruption is not a negative mathematical certificate; nor does the wording establish any meaning for an unsuccessful or different-tag return. The last paragraph does say "No return is asserted by soundness", but a reader might still mistake this for a solver that detects every unbounded or unreachable graph.

Wording improvements:

- Replace "If a Runs of that program" with "If an abstract run of the encoded program with any allowance and schedule returns …". `Runs` is not explained in this passage.
- State that the conditional conclusion is minimum among **all finite walks** of the supplied directed weighted graph, not merely simple paths, and only for selector 0 and the indicated tag. The existing walk definition is good; the heading "the whole finite certificate" could be mistaken for complete coverage of all selector kinds or a completeness theorem.
- Explain the signed-pair notation (which coordinate is positive, which negative), whether typed means just the representation shape or also semantic validity, and whether "signed-pair potential" is one value or a table. The text explicitly says indexed zero is rejected on success, which is useful; the broader typed-versus-valid distinction remains implicit.
- Change "No return is asserted by soundness" to "The theorem asserts neither that this input is accepted nor that execution returns any particular tag. Refusal, interruption and other outcomes by themselves prove nothing about shortest-walk existence or cost." The unproved converse is already correctly listed.

## Pell arithmetic lemma — `Pell.firstHit_minimal`

**Question the text should answer:** Does the conditional first-hit theorem establish that every nonsquare d>1 eventually hits a convergent satisfying the Pell equation?

No: the document explicitly disclaims existence, and this should be preserved. The theorem is about the least coordinates once a first hit exists, not an algorithm's termination and not a Loom-program theorem.

Wording improvement: retain the exact d-domain, index-from-zero convention and first-hit hypothesis. Explain which quotient/divisor is updated in the recurrence or refer to a precise definition; "updated numerator of the complete quotient" is not introduced by this account. The recurrence sentence can otherwise be read as algorithmic completeness even though none is claimed.

## Program 10 soundness — `LoomE3.PellWhole511.smallest`

**Question the text should answer:** For a typed six-field, mode-zero input with d=4, a wrong floor, or invalid period rows, what can we infer if the abstract run refuses, is interrupted, or returns something other than `pell.0(⟨⟩)`?

Nothing about whether the supplied pair is globally least follows from this stated implication alone. Its hypotheses concern a positive exact-price unscheduled return, not a negative outcome, admission or any arbitrary run. Unlike the earlier arithmetic lemma, the written theorem does not add d>1 or nonsquare as a premise. Does the actual conclusion also include strict floor and valid period rows, or are these merely intermediate facts used to derive the three results explicitly listed? The wording "prove these facts" obscures that distinction; the theorem's conclusion should list exactly what is recovered, with intermediate facts separately identified.

"The entry checks and each failed row's actual negative result prove these facts from the positive return" is especially hard to interpret: it sounds like a successful run contains failed rows. If intended as an exclusion argument, say that a failed entry/row would yield a negative result, hence cannot occur on the successful execution covered by the theorem. This is a wording suggestion, not an independent assertion of such a rule.

## Program 10 converse — `LoomE3.PellWhole516.acceptsLeast`

**Question the text should answer:** If the proposed coordinates really are least but the mode-zero certificate omits a period row or has a wrong a₀, does the theorem guarantee a successful run at some allowance?

No guarantee is stated. The strict floor and correct, nonempty, complete first-period rows are separate premises. This is a conditional converse for a supplied valid certificate, not existence of a certificate, construction of a period, or totality over least solutions. A reader also needs to know whether `checkedRows` means the canonical first-period sequence (including what marks its end), rather than merely an arbitrary list of locally consistent triples. No code was consulted, so I cannot specify that predicate.

Wording improvements: say "there exists an exact price p for the unscheduled abstract `Returns` judgment, so every allowance covering p returns the specified success and every smaller allowance is refused in that model." The final paragraph makes this distinction, but "No arbitrary-grant positive-return ... is asserted" could be mistaken for a denial of the covered-allowance guarantee just stated; better say "No positive return is guaranteed for a grant that fails to cover p, or for a run interrupted by a schedule." In particular do not import the shortest-walk theorem's arbitrary-grant/schedule conditional into the Pell theorem without checking its actual judgment.

## Overview judgment

PASS WITH NITS as documentation: the main limitations are present, particularly lack of existence/completeness and native correspondence. The shortest-walk and Pell paragraphs guard different judgments; keep that asymmetry visible. Rename or move the shortest-walk passage out of the section headed "What the theorems do not say" to avoid concealing a positive theorem. The near-parity of mathematical and operational vocabulary requires more direct statements that failure to obtain a positive return yields no mathematical negative result from these theorems alone. No proof correctness or execution evidence is claimed.
