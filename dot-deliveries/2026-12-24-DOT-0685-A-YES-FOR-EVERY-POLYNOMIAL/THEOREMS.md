# Checked theorem map versus the frozen numbered obligations

Every final named theorem below kernel PASS, standard permitted axioms only. Failed intermediate logs are retained, not accepted. All actual source lemmas refer to the unchanged bound 0682 resolved E4 program, not a replacement. No new native execution.

|Frozen step|Checked result/status|
|---|---|
|1 Main shape and scalar bounds|PolyMain685.mainShape/mainTyped; PolyMainRaw685.mainFsShape/mainRunsFacts. From any actual Runs returning natural 1, exact tuple of five naturals and factor-list tuple; actual source checks n,p≥2, a>0, prime trial answer, nonempty factor list, both signed packed shapes, M>2H, validation-call yes, positive f evaluation and subset-call yes. Derived numeric definitions are exact source expressions. PolyGuards685.maxDigValue, primeTrial checked.|
|2 Validation source chain|PolyValid685.validHeadShape, validStepTyped, validAll. Actual return1 implies every raw factor row exactly a pair of naturals and the entire recursive chain satisfies positive degree, cumulative degree bound, digits acceptance, actual irreducibility and distinct calls saying yes, and final exact degree/product equality. PolyTrial682.irreducSound already checked 0682, actual modular trial coverage; extra current Distinct source-value proof attempt failed simplification, so the meaning of distinct yes is still open as a source lemma.|
|3 Packed arithmetic and candidate coverage|PolyPacked685.digitsMeaning, evalMeaning, subMeaning, packBelow, lowerPack, candidateCovers, maxDigBound; PolyConvolution685.pack_add, pack_scale, pack_product, product_bound, decodeProduct. Core low-digit representation, addition/scaling/product packing, explicit no-carry bound and full base-p candidate representation. Full modular polynomial division remainder and normalized multi-factor product semantics as field facts still need a joined source theorem.|
|4 Coefficient bound|Math/Height685 and Math/HeightJoin685.coarse_factor_height kernel PASS: an elementary alternative H, no complex roots, from finite bounded nonzero integer evaluations and actual pointwise factor-product premise. Exact current tight H=(A+2)^floor(n/2) remains classical Cauchy/Vieta, not silently changed.|
|5 Field grouping|OPEN in core Lean. Named BaseGroupingClaim/ValidationModClaim in Missing685. Need field polynomial factorization and bounded-degree coprime cancellation.|
|6 Lift uniqueness|Math/Lift685.uniqueness kernel PASS from explicit Cancellation and matching monic degree tails; induction over modulus exponent, exact coefficient divisibility. No constructive Hensel existence. Field cancellation premise not assumed as axiom or proved by this induction.|
|7 Centering|Prior pure Center682 centered uniqueness checked; current PolyCenterJoin685.centerCorrect and digitInt_center establish the actual center recurrence's signed evaluation for good digit bounds.|
|8 Source subsets|PolySubsets685.subsetValue/subsetAll fix 0682 failed recursion. Actual value equation for all typed factor lists and every selected small-degree subsequence; no hidden coverage claim.|
|9 Forward eval divisibility|Mathematical product evaluation says true factor divides f(B); no faithful converse or remainder separation needed for soundness. The full coefficient product to actual packed grouped product/evaluation bridge is still open in core Lean.|
|10 Actual group contradiction|PolyCenterJoin685.groupContradiction; PolySubsetJoin685.noSubgroupDivides. Actual subgroup check cannot return yes for a covered nonzero small-degree subgroup with bounded centered digits whose signed evaluation divides N.|
|11 Final conditional raw theorem|PolyFinal685.typedYesNoFactors and PolyRawFinal685.rawYesNoFactors kernel PASS. The latter starts with arbitrary raw Value and actual Runs positive return, extracts fully typed main and list validation facts, and excludes any proper monic integer product given a proof of explicit sufficient CheckedAppearanceClaim. It is conditional, not an unconditional theorem of irreducibility.|

## Exact final checked statement

PolyRawFinal685.rawYesNoFactors (happearance:CheckedAppearanceClaim) (x:Value) {σ:Schedule}{k:Pair}{o:Outcome} (hr:Runs program σ x k o) (hy:o.result=.returned (.nat 1)) :

    ∃ n p a Fp Fm:Nat, ∃ gs:List (Nat×Nat),
      x=.tuple [.nat n,.nat p,.nat a,.nat Fp,.nat Fm,fsval gs] ∧
      ¬∃ q r, Factors (fcoeff Fp Fm (sourceT n p a) (n+1)) q r

Factors is an exact integer coefficient-product definition with q and r monic, each positive degree; their convolution coefficient equals the input coefficient for every i. A rational-factor claim additionally uses Gauss' lemma; no implicit axiom.

The premise CheckedAppearanceClaim in the same source requires for every mainFacts and every exact recursively checked validFacts (not arbitrary purported certificate), a proof of Appears. Appears quantifies every genuine proper-factor pair and requires a covered chosen subgroup of positive degree at most n/2, all its centered digits bounded, and its centered integer evaluation divides the original evaluation N. The source subset and group contradiction discharges the rest. This is the exact mathematical correspondence still missing, not a placeholder for "the polynomial is irreducible." The source proof cannot be used unconditionally until that premise is inhabited. Missing685.lean is typechecked and lists explicit sufficient subclaims TightBoundClaim, ValidationModClaim, BaseGroupingClaim, PackedSubsetClaim, LiftedCandidateBridge, SourceAppearanceClaim. They are definitions of propositions, NOT axioms or completed theorems. Some pieces have verified component lemmas; the full joins remain open. CheckedAppearanceClaim is the refined final bridge using the actual validation facts, rather than only mainFacts.

## Scope

No actual program alteration, no new document or evaluator run, no host/adapter/compiled equivalence theorem. No review of own prior source assigned as independent evidence. The statement reader checked only the frozen obligation list; its concerns are addressed as marked above.
