import Lean
import LoomE4
open Lean LoomE4
/- own audit: which constants the main theorems rest on -/
def tops : List Name := [`LoomE4.run_exactly_one, `LoomE4.price_independent, `LoomE4.larger_allowance, `LoomE4.refused_agrees,
 `LoomE4.finishes_iff_covers, `LoomE4.account, `LoomE4.divmod_right, `LoomE4.div_exact, `LoomE4.divmod_attained, `LoomE4.bitwise_steps_enough,
 `LoomE4.short_steps_enough, `LoomE4.LongDivision.division_steps, `LoomE4.LongDivision.size_pass_keeps, `LoomE4.LongDivision.buffer_enough,
 `LoomE4.LongProduct.product_steps, `LoomE4.LongProduct.sum_small, `LoomE4.shl_zero, `LoomE4.shl_certified, `LoomE4.certified_stop, `LoomE4.digits_inside, `LoomE4.digits_enough,
 `LoomE4.Names.kth_value_formed, `LoomE4.Names.division_event, `LoomE4.Names.counter_counts, `LoomE4.Names.construction_is_cost,
 `LoomE4.Names.made_number_paid, `LoomE4.Names.one_name_one_value, `LoomE4.Names.held_cost_paid, `LoomE4.Names.core_decides,
 `LoomE4.Names.dead_stays_dead, `LoomE4.Names.two_ways_one_run, `LoomE4.Edition3.same_runs, `LoomE4.Edition3.same_run, `LoomE4.Edition3.same_entry,
 `LoomE4.Edition3.same_record, `LoomE4.Edition3.up_onto, `LoomE4.Halves.solves, `LoomE4.Euclid.solves, `LoomE4.computes_divmod]
run_cmd do
  let env ← getEnv
  for t in tops do
    logInfo m!"{t}: {← Elab.Command.liftCoreM (collectAxioms t)}"
  -- opaque, unsafe or partial constants of LoomE4 reached from the theorems (types and proofs)
  let mut todo := tops; let mut seen : NameSet := {}; let mut odd : Array Name := #[]
  while true do
    let c :: r := todo | break
    todo := r
    if seen.contains c then continue
    seen := seen.insert c
    let some i := env.find? c | continue
    if i.isUnsafe || i.isPartial || (i matches .opaqueInfo _) || (Compiler.getImplementedBy? env c).isSome && (`LoomE4).isPrefixOf c then odd := odd.push c
    todo := (i.type.getUsedConstants ++ ((i.value? (allowOpaque := true)).map (·.getUsedConstants)).getD #[]).toList ++ todo
  logInfo m!"reached {seen.size} constants; opaque, partial, unsafe or replaced: {odd}"
  let mut impl := #[]; let mut opq := #[]; let mut ax := #[]
  for (n, i) in env.constants.toList do
    if (`LoomE4).isPrefixOf n then
      if (Compiler.getImplementedBy? env n).isSome then impl := impl.push n
      if i matches .opaqueInfo _ then opq := opq.push n
      if i matches .axiomInfo _ then ax := ax.push n
  logInfo m!"in LoomE4.*: axioms {ax}; opaque {opq}; implemented_by {impl.size}: {impl.toList.take 6}"
#check @run_exactly_one
#check @price_independent
#check @larger_allowance
#check @refused_agrees
#check @finishes_iff_covers
#check @account
#check @digits_enough
#check @bitwise_steps_enough
#check @LongProduct.product_steps
#check @LongProduct.sum_small
#check @Names.kth_value_formed
#check @Names.division_event
#check @Names.counter_counts
#check @Names.construction_is_cost
#check @Names.made_number_paid
#check @Names.one_name_one_value
#check @Names.held_cost_paid
#check @Names.core_decides
#check @Names.dead_stays_dead
#check @Names.two_ways_one_run
#check @Edition3.same_runs
#check @Edition3.same_run
#check @Edition3.same_entry
#check @Edition3.same_record
#check @Edition3.up_onto
#check @Halves.solves
#check @Decode.documentOfBytes_ok
#print Solves
#print Runs
