# Predictions before the model check

Written 2026-12-21T22:21:10Z, based on the pinned public text and independent paper derivation.

1. All 82 descriptor projections should match in the model: 13 ordinary admissions, 67 ordinary refusals, 1 chain and 1 deep error. The deep rows are conditional on a symbolic layout, not evidence that the unlisted generator built those bytes. Ordinary reconstructed spans use a half-open endpoint convention for the synthetic model; only equality sensitivity, not original reader endpoints, is claimed.
2. Source, name/parameter records, declaration and node spans and literals have internal gates. Entry, local slot, call target and primitive tag changes with fixed metadata should pass the paired walk and disagree with the expectation. Same-arity nonliteral swaps should pass internally but disagree in shape; changing a raw literal's matching resolved literal to a different form should fail internally.
3. Whole-child reordering moves spans and should fail even when swapped children project identically. Malformed synthetic tuple counts should hit the paired arity check. Malformed integer values on fixed indices should reach formatting, which has no ordinary range gate. Cardinality edits not representable directly on fixed-arity variants differ from typed alternate tuples of the wrong length.
4. A same-span change to the ignored word in an independently altered synthetic raw reference, or to the raw program EOF, can pass both stages without changing the projection. Neither is a change to the resolved 13 valid baseline models or a Reader output claim.
5. Every independently edited present refusal output field should change the ordinary formatter result; there is no ordinary refusal-side verify_program comparison. Mutating a code independently after describe is not the same as choosing a new typed cause. The explicit wrong-cause control should change only the code for its Unknown_call case, while a non-Unknown_call diagnostic with that control should fail.
6. For the compressed chain, altered depth with raw fixed should fail paired validation; synchronized raw and checked depth changes should keep internal eligibility and fail expectation. A nonzero index or wrong leaf must fail the chain projector. For the deep error, a different all-zero path length should change the output and a nonzero component should fail before comparison.

## Independent paper shape values
Each line shows the part after "ok|entry=". Paper resolution from fixture source was separate from the executable model; it is not independent review or compiler execution.

    accept.identity 0|0:main[x]=$0
    accept.literal 0|0:main[x]=n1844674407370955161600000000007
    accept.first-order 1|0:twice[x]=add($0,$0)|1:main[x]=tuple[call#0($0),sub(n2,n5),mul(n7,n7)]
    accept.forward 0|0:main[x]=call#1($0)|1:later[z]=$0
    accept.self 0|0:f[x]=call#0($0)
    accept.mutual 1|0:a[x]=call#1($0)|1:b[x]=call#0($0)
    accept.unreachable 1|0:dormant[z]=call#0($0)|1:main[x]=n1|2:spare[y]=tuple[]
    accept.wrong-runtime-kind 0|0:main[x]=add(tuple[],$0)
    accept.ordered 0|0:main[x]=tuple[n3,$0,n3,tuple[n0],sub($0,n1)]
    accept.row-global 1|0:row[y]=$0|1:main[x]=call#0($0)
    accept.row-local 0|0:main[row]=tuple[$0]
    accept.case-sensitive 1|0:Main[ADD]=$0|1:main[_1]=call#0($0)
    accept.adjacent 2|0:a[x]=n0|1:b[y]=call#0($0)|2:c[z]=tuple[]

Predicted ordinary admission totals: 22 definitions, 51 expressions, of which 11 literal, 19 local, 7 tuple, 5 arithmetic, 9 named call. Independent refusal descriptor census: 59 in-definition, 8 entry; 26 absent paths, 13 present-empty, 20 nonempty with 25 components; 137 facts. Expected 465 present coordinate/component/fact/code edits, plus separately named whole-path controls.
