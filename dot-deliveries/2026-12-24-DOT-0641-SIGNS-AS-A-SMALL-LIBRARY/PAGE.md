# Negative numbers today (ordinary Edition 4 library, not a new integer type)

Declare choice signed with two cases. signed.0(n) is +n (including zero), signed.1(n) is −n for positive natural n only. Both cases hold a natural magnitude. **Zero is signed.0(0)**; construct with fromNat(n) or negative(n), never forge a negative zero.

A complete runnable unary-main start is examples/reader-1.json. Run it with the Edition4 reference reader as any resolved start (e.g. the exact named Linux quickstart from your verified final E4 source). It returns the determinant −13 of [[2,5],[3,1]] and its division by4:
 
    ⟨signed.1(13),⟨signed.1(4),3⟩⟩

The quotient is −4 because −13=4·(−4)+3 and 0≤3<4. examples/reader-8.json is the same mathematical program at n=8, returning determinant+1 and canonical quotient zero, remainder1. Both actually run in both observers; no signed primitive or new tariff.

To reuse the complete library, copy library.json (declarations, pool and program definitions) into your own resolved document, set your own unary main as entry, and use its helper calls: fromNat(n), negative(n), negate(x), add(x,y), subtract(x,y), multiply(x,y), compare(x,y) (order.0/1/2), abs(x) (natural), dividePositive(x,d) (pair signed quotient, natural remainder). Merge pool by value: retain one label per distinct value, rename colliding labels and matching literal references, don't overwrite your input or definitions. Keep choice signed's arity2 and rename conflicting definitions together with calls. For an easier first edit, copy a complete example and change the input admission to a correct pool entry. All examples state their input and grant explicitly.

Caller must check d>0 before dividePositive; the main test harness returns option.0 on zero without calling it. All operations assume canonical typed inputs; this is not a general validator, negative literals, implicit promotion, signed bitwise or new integer semantics. Exact user-facing result prices depend on sign path and width. Use generous bounded grant then inspect actual paid pair, not a guess from another example.
