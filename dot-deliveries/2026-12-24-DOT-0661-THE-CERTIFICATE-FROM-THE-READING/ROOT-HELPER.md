# Coauthor root walk helper (not independent review)

Three exact Lean modules passed on 4.34.0 core, sequentially under shared lock, 8 GiB address-space cap, 90 s per invocation; only standard axioms (no sorry/native_decide). The initial R2 attempt failed to load Lean IR under 4 GiB and is not a pass. R3 tuple updated-state inference and RootBudget R0 record projection/ground-loop errors were corrected and rerun.

GroundInvariant661: forM_seen661 propagates successful seen preservation through lists, ground_seen661 and tag_seen661 preserve seen, and roots_seen661 establishes that any successful exact rootGroundsFuel run leaves the seen field unchanged. Final R4 log.

RootBudget661: forM_walk661 composes successful bounded walk-monotone operations; forM_ground_walk661 preserves walked exactly; roots_walk661 establishes strictly increased walked and final walked ≤ walkBound from any successful exact rootGroundsFuel run. Final R1 log.

RootRecovery661: forM_recover661 and roots_recover661 establish an exact same successful state for any fuel at least sf.walked - st.walked, where the premise is an already successful rootGroundsFuel run. Thus for the actual root walk wrapper the bound is enough to reproduce an existing success. It does not say every arbitrary input succeeds or all error cases are fuel independent. Final R0 log.

The source modules use exact staged E4 Decode and inherited core types. No claims about installed evaluator behavior; proof is the Lean module judgment. Parent lead owns full card join.
