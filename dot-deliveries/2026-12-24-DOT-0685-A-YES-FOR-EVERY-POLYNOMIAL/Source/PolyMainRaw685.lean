import PolyMain685
namespace LoomE4.Poly682.Main
open LoomE4.Poly682 LoomE4.Poly682.Arithmetic LoomE4.Poly682.Guards
set_option maxRecDepth 100000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false

theorem impossiblePrimeTail (o:Option Value) :
    (o.bind fun x => match x, (Value.nat 1) with
      | .nat u,.nat v => if u=v then some Value.none else some (.nat 0)
      | _,_ => some Value.none) ≠ some (.nat 1) := by
  cases o with
  | none => simp
  | some w =>
    cases w <;> simp [Value.none,option,Value.empty]

theorem mainFsShape (n p a Fp Fm:Nat)(fs:Value)
    (h:program.value 17 [.tuple [.nat n,.nat p,.nat a,.nat Fp,.nat Fm,fs]]=some (.nat 1)) :
    ∃ xs, fs=.tuple xs := by
  cases fs with
  | tuple xs => exact ⟨xs,rfl⟩
  | nat v =>
    rw [value_plain (d:=def_main) rfl rfl] at h
    simp [body_main,ev_branch,rlet,rget,rlen,rloc,rlit,rcall,rprim,evs,branch_nat,ord,primEvent,divmodOf,getEvent,lengthEvent,
      guard_value,if_yes_zero,if_zero_yes,az,branch,Value.none,option] at h
    exact False.elim (impossiblePrimeTail _ h.2.2.2)
  | case c j v =>
    rw [value_plain (d:=def_main) rfl rfl] at h
    simp [body_main,ev_branch,rlet,rget,rlen,rloc,rlit,rcall,rprim,evs,branch_nat,ord,primEvent,divmodOf,getEvent,lengthEvent,
      guard_value,if_yes_zero,if_zero_yes,az,branch,Value.none,option] at h
    exact False.elim (impossiblePrimeTail _ h.2.2.2)

/-- Actual returning positive main run yields all derived numeric checks and both actual validation/subset calls.
Their deeper verified meanings are separate theorems. -/
theorem mainRunsFacts (x:Value) {σ:Schedule}{k:Pair}{o:Outcome}
    (hr:Runs program σ x k o) (hy:o.result=.returned (.nat 1)) :
    ∃ n p a Fp Fm:Nat, ∃ fs:List Value,
      x=.tuple [.nat n,.nat p,.nat a,.nat Fp,.nat Fm,.tuple fs] ∧ mainFacts n p a Fp Fm fs := by
  have hv:=value_of_run hr hy
  change program.value 17 [x]=some (.nat 1) at hv
  obtain ⟨n,p,a,Fp,Fm,fs,rfl⟩:=mainShape x hv
  obtain ⟨xs,rfl⟩:=mainFsShape n p a Fp Fm fs hv
  exact ⟨n,p,a,Fp,Fm,xs,rfl,mainTyped n p a Fp Fm xs hv⟩
#print axioms mainFsShape
#print axioms mainRunsFacts
end LoomE4.Poly682.Main
