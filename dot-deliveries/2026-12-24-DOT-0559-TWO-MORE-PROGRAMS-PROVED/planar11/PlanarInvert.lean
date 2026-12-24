import Known
import Safe
import PlanarProgram
namespace LoomE3.Invert
theorem casInv {P : Program} {env : List Value} {s : Site} {c : Choice} {j : Nat} {e : Expr} {v : Value}
    (h : Eval P env (.cas s c j e) v) :
    ∃ w, Eval P env e w ∧ v=.case c j w := by
  cases h with
  | cas he =>
    obtain ⟨ws,q,z,ha,hop,hv⟩ := obtainInv he
    obtain ⟨w,rfl,hw⟩ := argsOne ha
    simp [Op.event,Op.priced] at hop
    obtain ⟨_,rfl⟩ := hop
    cases hv
    exact ⟨w,hw,rfl⟩

/-- Extension of result-leaf avoidance to a case constructor of different identity/tag.
    Deliberately no result-copy/call case: those require a separate derivation. -/
inductive AvoidCase (target : Value) : Expr → Prop where
  | lit : w≠target → AvoidCase target (.lit s w)
  | cas : (∀ v, Value.case c j v≠target) → AvoidCase target (.cas s c j e)
  | letIn : AvoidCase target b → AvoidCase target (.letIn s a b)
  | caseOf : Value.none≠target →
      (∀ j b, (j,b)∈arms → AvoidCase target b) →
      (∀ b, b∈els.toList → AvoidCase target b) →
      AvoidCase target (.caseOf s e c arms els)

theorem avoidsCase {P : Program} {env : List Value} {e : Expr} {target : Value}
    (safe : AvoidCase target e) : ¬ Eval P env e target := by
  induction safe generalizing env with
  | lit hn => intro h; exact hn (litInv h).symm
  | cas hn => intro h; obtain ⟨w,_,he⟩ := casInv h; exact hn w he.symm
  | letIn hb ih =>
    intro h
    obtain ⟨w,_,h⟩ := letInv h
    exact ih h
  | caseOf hn hArms hElse ihArms ihElse =>
    intro h
    obtain ⟨w,next,_,h,hr⟩ := branchInv h
    cases w with
    | nat n => simp [analyse] at h; subst next; cases hr; exact hn rfl
    | tuple vs => simp [analyse] at h; subst next; cases hr; exact hn rfl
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

#print axioms casInv
#print axioms avoidsCase
end LoomE3.Invert
