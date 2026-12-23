import Lean.Elab.Command
import LoomE3
/-
Every theorem of the library rests on Lean's own three axioms at most. checks/build.py runs this file; it fails
on `sorry`, on `native_decide` and on any added axiom, and if one of the theorems that README.md names is missing.
-/
open Lean Elab Command

def named : List Name := [`LoomE3.run_exactly_one, `LoomE3.price_independent, `LoomE3.larger_allowance,
  `LoomE3.refused_agrees, `LoomE3.finishes_iff_covers, `LoomE3.finishes_iff, `LoomE3.account, `LoomE3.events_comparable,
  `LoomE3.get_route_hidden, `LoomE3.add_range, `LoomE3.sub_range, `LoomE3.admitted_never_malformed,
  `LoomE3.program_returns, `LoomE3.program_fails, `LoomE3.Sum.correct, `LoomE3.Gcd.correct, `LoomE3.Search.correct,
  `LoomE3.Names.run_erase, `LoomE3.Names.kth_forming_event, `LoomE3.Names.counter_counts,
  `LoomE3.Names.one_name_one_value, `LoomE3.Names.made_number_paid, `LoomE3.Names.held_cost_paid,
  `LoomE3.Names.core_decides, `LoomE3.Names.dead_stays_dead, `LoomE3.Names.dead_at_end,
  `LoomE3.Names.two_ways_one_run, `LoomE3.Names.translation_gives_old_record]

run_cmd do
  let env ← getEnv
  let allowed := [``propext, ``Classical.choice, ``Quot.sound]
  for name in named do
    unless (env.find? name matches some (.thmInfo _)) do throwError "no theorem {name}"
  let mut count := 0
  for (name, info) in env.constants.toList do
    if (`LoomE3).isPrefixOf name then
      if info matches .axiomInfo _ then throwError "added axiom {name}"
      let bad := (← collectAxioms name).filter (!allowed.contains ·)
      if !bad.isEmpty then throwError "{name} rests on {bad}"
      if (info matches .thmInfo _) && !name.isInternal then count := count + 1
  logInfo m!"axioms: {count} theorems, with those that Lean generates; none rests on more than {allowed}"
