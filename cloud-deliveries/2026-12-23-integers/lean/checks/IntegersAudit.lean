import Lean.Elab.Command
import LoomE3Integers
/-
Every theorem of `LoomE3.Integers` rests on Lean's own three axioms at most; it fails on `sorry`,
on `native_decide` and on any added axiom. Then the axioms of the main theorems, one by one.
-/
open Lean Elab Command LoomE3.Integers

run_cmd do
  let env ← getEnv
  let allowed := [``propext, ``Classical.choice, ``Quot.sound]
  let mut theorems := 0
  for (name, info) in env.constants.toList do
    if (`LoomE3.Integers).isPrefixOf (privateToUserName name) then
      if info matches .axiomInfo _ then throwError "added axiom {name}"
      let bad := (← collectAxioms name).filter (!allowed.contains ·)
      if !bad.isEmpty then throwError "{name} rests on {bad}"
      if (info matches .thmInfo _) && !name.isInternalDetail then theorems := theorems + 1
  if theorems = 0 then throwError "nothing selected"
  logInfo m!"theorems of LoomE3.Integers without a foreign axiom: {theorems}"

#print axioms Number.value_injective
#print axioms Number.value_surjective
#print axioms Number.one_zero
#print axioms Number.no_negative_zero
#print axioms quotRem_right
#print axioms quotRem_natural_natural
#print axioms quotRem_natural_negative
#print axioms quotRem_negative_natural
#print axioms quotRem_negative_negative
#print axioms rem_natural
#print axioms IsQuotRem.unique
#print axioms quotRem_eq_ediv_emod
#print axioms rounds_inv
#print axioms divide_right
#print axioms emitFunded_right
#print axioms emitFundedNegative_right
#print axioms place_K_formed
#print axioms schedule_funded
#print axioms schedule_fundedNegative
#print axioms schedule_shortNegative
#print axioms difference_pass
#print axioms pairCells_le
#print axioms width_iadd_le
#print axioms width_isub_le
#print axioms width_imul_le
#print axioms length_reservedFunded
#print axioms length_reservedNegative
#print axioms fields_fit
#print axioms no_pair_by_zero
#print axioms zeroPair_nonneg_fails
#print axioms divmodPair_right
#print axioms idivmod_right
#print axioms idivmod_pair_iff
#print axioms iadd_right
#print axioms isub_right
#print axioms imul_right
#print axioms ineg_right
#print axioms iabs_right
#print axioms icompare_right
#print axioms quotient_zero_iff
