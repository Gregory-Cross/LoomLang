# Source meaning status

All 53 exact P.value equations passed. The count below distinguishes the specific checked mathematical/computational meanings from symbolic equations. Typed domains are hypotheses, not interchangeable with arbitrary input. All untyped values remain covered by the exact equations; unknown direct malformed helper termination is not promoted to result 0.

|ID|Definition|Standing|Kernel theorem/first missing proof|
|---:|---|---|---|
|0|size|PROVED on stated domain|sizeIntVal|
|1|mixed|PROVED on stated domain|mixedVal/zmixed_math|
|2|add|PROVED on stated domain|addIntVal|
|3|cmp|PROVED on stated domain|cmpIntVal|
|4|ladder|PROVED on stated domain|ladderVal (step>0)|
|5|nmul|PROVED on stated domain|nmulVal|
|6|mulmix|PROVED on stated domain|mulmixVal/zmulmix_math|
|7|mul|PROVED on stated domain|mulIntVal|
|8|q_nat_eq|PROVED on stated domain|qNatEq_all|
|9|q_isnat|PROVED on stated domain|isNatVal|
|10|q_rem|PROVED on stated domain|qRemVal (d>0)|
|11|main|PARTIAL (entry shape)|run_monic (arbitrary-value extraction; certificate dispatch remains)|
|12|f_valid|PROVED on stated domain|validTyped/valid_extract|
|13|f_len|PROVED on stated domain|lenVal|
|14|f_top|PROVED on stated domain|topVal/lastNat (nonempty)|
|15|f_monic|PROVED on stated domain|monicTyped/monic_extract|
|16|f_cons|PROVED on stated domain|actualCons|
|17|f_add|PROVED on stated domain|actualAdd/coeff_addP|
|18|f_scale|PROVED on stated domain|actualScale/coeff_scaleP|
|19|f_mul|PROVED on stated domain|actualMul/coeff_mulP|
|20|f_eq|PROVED on stated domain|actualEq|
|21|f_shift|PROVED on stated domain|actualShift/eval_shiftP|
|22|f_prime|PROVED on stated domain|primeVal (Nat)|
|23|f_remint|PROVED on stated domain|remIntVal (p>0)|
|24|f_eisenlower|EQUATION ONLY|certificate extraction/semantic implication not yet proved|
|25|f_eisen|EQUATION ONLY|certificate extraction/semantic implication not yet proved|
|26|f_res|PROVED on stated domain|actualRes|
|27|f_nlist_eq|PROVED on stated domain|nlistEq|
|28|f_resvalid|PROVED on stated domain|resValid (typed natural list)|
|29|f_natpoly|PROVED on stated domain|natpoly/liftValue|
|30|f_zeros|PROVED on stated domain|zeros/rawZeros|
|31|f_nz|PROVED on stated domain|nzNat|
|32|f_addmod|PROVED on stated domain|modAdd/rawModAdd|
|33|f_submod|PROVED on stated domain|modSub/rawModSub|
|34|f_mmul|PROVED on stated domain|modMul/rawModMul|
|35|f_step|PROVED on stated domain|stepVal|
|36|f_fieldrem|PROVED on stated domain|actualRem/actualZeroIff|
|37|f_enum|PROVED on stated domain|enumVal/enum_iff/completion_append|
|38|f_digits|PROVED on stated domain|digitsVal|
|39|f_irdegrees|PROVED on stated domain|degreesVal/noSmallMonicDivisor|
|40|f_irred|EQUATION ONLY|certificate extraction/semantic implication not yet proved|
|41|f_factorsok|EQUATION ONLY|certificate extraction/semantic implication not yet proved|
|42|f_factorprod|PROVED on stated domain|actualFactorProd|
|43|f_rowok|EQUATION ONLY|certificate extraction/semantic implication not yet proved|
|44|f_rowsok|EQUATION ONLY|certificate extraction/semantic implication not yet proved|
|45|f_subset|PROVED on stated domain|subsetVal/allow_iff|
|46|f_allallow|PROVED on stated domain|allVal|
|47|f_exclude|PROVED on stated domain|excludeVal/exclude_iff|
|48|f_mod|EQUATION ONLY|certificate extraction/semantic implication not yet proved|
|49|f_claim|EQUATION ONLY|certificate extraction/semantic implication not yet proved|
|50|f_bridge|PROVED on stated domain|bridge|
|51|q_order_eq|PROVED on stated domain|qOrderEq|
|52|q_isint|PROVED on stated domain|isIntVal/decZ_exact|

44/53 typed/arbitrary meaning lemmas proved on their listed domains; 1/53 partial main-shape extraction; 8/53 exact equations only.
