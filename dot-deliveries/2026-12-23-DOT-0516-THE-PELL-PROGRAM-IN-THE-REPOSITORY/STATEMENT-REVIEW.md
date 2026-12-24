# Independent statement-only reader 0516

Read only review-only/THEOREMS.md and STATEMENTS.txt. No Lean bodies, prior program descriptions, other records, or evaluator output were consulted. This is a check of statement scope and elementary arithmetic, not proof or implementation verification.

## Exact scope of the two claims

**Soundness (smallest).** For every natural d,a0,x,y, every typed list rs : List Pell501.Row, and every actualPrice : Pair, a premise asserting an actual Returns shelf (inputV d a0 x y rs) (.case ⟨"pell",3⟩ 0 .empty) actualPrice entails:
- 0<x and 0<y;
- x²=d y²+1;
- for every natural X,Y with Y>0 and X²=d Y²+1, y≤Y **and** x≤X.

This is stronger than finding a solution or testing only one coordinate. The antecedent does not assume floorBound or checkedRows. It also does not conclude these predicates, so no rejection of a bad a0 or bad row list follows just from the theorem, unless the coordinates themselves violate a necessary conclusion. It asserts no particular actualPrice, no procedure to compute it and no price uniqueness.

**Converse (acceptsLeast).** For typed d,a0,x,y,rs as above, with the two specific premises floorBound d a0 and checkedRows d a0 (Pell495.start a0) rs, positive y, the equation, and the same universal coordinatewise least condition, there exists p : Pair giving that exact successful Returns. In particular there is no need to hypothesize 0<x separately: x²=d y²+1≥1 on naturals. The quantified competitors are all natural solutions with positive Y, irrespective of their row certificates; minimality is not restricted to rows or to a finite search range. The converse proves existence of *a return price conditional on all those premises*. It neither constructs a row list from an arbitrary d at this statement boundary nor asserts the existence of a least positive solution for all d.

The predicates floorBound, checkedRows, values inputV, shelf, Pell501.Row, Pell495.start, relation Returns and type Pair occur by name in STATEMENTS. Their definitions are not provided to this reader. THEOREMS describes their intended meanings, but I cannot confirm from the statements alone that they match the strict natural square inequalities, true nonempty complete first-period rows, exact six fields/order and selector, actual shelf program, or the semantics of a covered allowance and below-price refusal. These are precise scope dependencies, not observed contradictions.

## Arithmetic control: smallest positive nonsquare d=2

Take a0=1, x=3,y=2. The stated mathematical floor inequality is 1<2<4. Equation: 3²=9=2·2²+1. Both coordinates positive. If an arbitrary natural solution has Y=1, it demands X²=3, impossible (1<3<4). If Y≥2, the equation implies X²≥9, hence X≥3. Thus every positive solution has Y≥2 and X≥3, so the universal coordinatewise minimality premise holds.

Classically, sqrt(2)'s first continued-fraction period is [2]: with ordinary complete-quotient updates from (m,D,a)=(0,1,1), obtain (1,1,2) and then repeat. This is solely an arithmetic sanity check, not a claim that the typed Row list is that triple or that checkedRows accepts it; the predicate and encoding definitions are absent. **If** rs meets checkedRows and a0 meets floorBound, acceptsLeast gives some p for the positive tag of this typed least pair. It gives no numerical p. Conversely if any typed input d=2,a0,3,2,rs returns the positive tag, all three arithmetic conclusions of smallest are met, irrespective of how that a0/rs were constructed.

## Nonminimal control: same d, genuine positive solution

Take x=17,y=12. 17²=289=2·12²+1. It passes positivity and equation. But (X,Y)=(3,2) is a competing solution, and both y≤Y (12≤2) and x≤X (17≤3) are false. Thus the universal least premise of acceptsLeast is false even if floorBound and checkedRows are true. The converse says nothing about a return for these coordinates. More strongly, smallest rules out Returns shelf (inputV 2 a0 17 12 rs) (.case ⟨"pell",3⟩ 0 .empty) actualPrice for **every** natural a0, typed rs and price: substituting (3,2) in the conclusion gives a contradiction. This does not predict a particular rejection tag, successful negative-tag return, cut, error, or even termination. It is a necessary condition on the positive exact return, not a classifier of all run outcomes.

## Inputs and outcomes for which nothing further is claimed

- Malformed JSON, wrong field count/type/shape, signed negative coordinates, arbitrary row values not inhabiting the typed Row list, unsupported modes 1/2, and source text identity cannot be inferred from the signatures. They quantify over the typed inputV only. The stronger claim about shelf constructor correspondence in THEOREMS is not present in these two formal statements; separate evidence is necessary.
- Any typed row list or a0 is in the soundness antecedent, conditional on the actual positive return. Incorrect floor/rows have no converse guarantee. If a typed input with bad rows but genuinely least coordinates returned positive, smallest alone would not contradict it.
- d=0 and perfect squares are not excluded by the soundness quantifier. For d=0, positive solutions x=1, y≥1 exist, with least (1,1); any hypothetical positive tag must have those coordinates. The stated strict floor premise for d=0 is impossible. For d=k² with k≥1, positive Y forces kY≥1 and (kY)² < (kY)²+1 < (kY+1)², so no positive solution and hence no positive exact return by smallest. In all perfect-square cases the strict floor premise cannot hold. Neither theorem supplies a particular alternative return for such d. This illustrates why wording “every d” would overstate the converse.
- Zero or non-Pell coordinates, or genuine but nonleast solutions, cannot return the specified positive tag (conditional soundness). No additional outcome follows. Conversely an exact least pair is insufficient to apply acceptsLeast unless its other stated premises are verified.
- No scheduled interruptions, arbitrary grants, observable refusal trace, actual compiled/native behavior, resource bounds, actual elapsed cost, or arbitrary input admission guarantee follows. No positive-return claim is made for nonpositive tags. A semantic relation asserting exact Returns is not evidence that a real execution occurred.
- THEOREMS additionally discusses acceptsAnswer and backward inversion assertions, but their formal statements are not in STATEMENTS.txt. Their wording and applicability are not independently checkable from the restricted material.

## Wording verdict

Within the supplied interpretations of the named predicates, the prose headline and the two statements agree on their conditional mathematical result. No numerical or logical counterexample to that scope appears in the above checks. “Least positive solution” is appropriate because positivity and coordinatewise minimum both follow, with the competitor's Y positive. The explicit qualifications in THEOREMS correctly avoid claiming universal existence over d, arbitrary allowance, other modes or native agreement.

The prose claims about exact encoding, actual program identity, concrete row meaning, internal failed rows, the proof's recurrence and the exact-price model are not consequences of the isolated theorem *statements* and require independent source or proof evidence. I would not treat those assertions as established by this reader check. This is not a finding that they are false, nor a kernel PASS.
