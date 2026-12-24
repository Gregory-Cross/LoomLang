import Guard
namespace LoomE3.Invert
/-- Result-leaf criterion: only terminal positions matter; initializers and
subjects may contain arbitrary calls. Safe says target cannot be returned. -/
inductive Avoid (target : Value) : Expr → Prop where
  | lit : w≠target → Avoid target (.lit s w)
  | letIn : Avoid target b → Avoid target (.letIn s a b)
  | caseOf : Value.none≠target →
      (∀ j b, (j,b)∈arms → Avoid target b) →
      (∀ b, b∈els.toList → Avoid target b) →
      Avoid target (.caseOf s e c arms els)

theorem findArmMember {j : Nat} {arms : List (Nat × Expr)} {e : Expr}
    (h : findArm j arms=some e) : (j,e)∈arms := by
  induction arms with
  | nil => cases h
  | cons p ps ih =>
    rcases p with ⟨k,b⟩
    simp only [findArm] at h
    split at h
    · rename_i he
      cases he
      cases h
      simp
    · exact List.mem_cons_of_mem _ (ih h)

theorem avoids {P : Program} {env : List Value} {e : Expr} {target : Value}
    (safe : Avoid target e) : ¬ Eval P env e target := by
  induction safe generalizing env with
  | lit hn => intro h; exact hn (litInv h).symm
  | letIn hb ih =>
    intro h
    obtain ⟨w,_,h⟩ := letInv h
    exact ih h
  | caseOf hn hArms hElse ihArms ihElse =>
    intro h
    obtain ⟨w,next,_,h,hr⟩ := branchInv h
    cases w with
    | nat n =>
      simp [analyse] at h
      subst next
      cases hr
      exact hn rfl
    | tuple vs =>
      simp [analyse] at h
      subst next
      cases hr
      exact hn rfl
    | «case» c' j payload =>
      simp only [analyse] at h
      split at h
      · split at h
        · rename_i b he
          cases h
          exact ihArms j _ (findArmMember (by assumption)) hr
        · rename_i b he he'
          cases h
          exact ihElse _ (by simp_all) hr
        · cases h
      · cases h
        cases hr
        exact hn rfl
#print axioms avoids
end LoomE3.Invert
