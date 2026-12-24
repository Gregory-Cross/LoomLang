import MoreInvert
import Safe
namespace LoomE3.Invert

theorem casInv {P:Program} {env:List Value} {s:Site} {c:Choice} {j:Nat} {e:Expr} {v:Value}
    (h:Eval P env (.cas s c j e) v) : ∃ p, Eval P env e p ∧ v=.case c j p := by
  cases h with
  | cas h =>
    obtain ⟨ws,q,next,ha,he,hv⟩ := obtainInv h
    obtain ⟨p,rfl,hp⟩ := argsOne ha
    simp [Op.event,Op.priced] at he
    obtain ⟨_,rfl⟩ := he
    cases hv
    exact ⟨p,hp,rfl⟩

inductive TagAvoid (target:Value) : Expr→Prop where
  | lit : w≠target → TagAvoid target (.lit s w)
  | cas : (∀ payload, Value.case c j payload≠target) → TagAvoid target (.cas s c j e)
  | letIn : TagAvoid target b → TagAvoid target (.letIn s a b)
  | caseOf : Value.none≠target →
      (∀ j b, (j,b)∈arms→TagAvoid target b) →
      (∀ b,b∈els.toList→TagAvoid target b) →
      TagAvoid target (.caseOf s e c arms els)

theorem tagAvoids {P:Program} {env:List Value} {e:Expr} {target:Value}
    (safe:TagAvoid target e) : ¬Eval P env e target := by
  induction safe generalizing env with
  | lit hn => intro h;exact hn (litInv h).symm
  | cas hn =>
    intro h;obtain ⟨p,_,he⟩:=casInv h
    exact hn p he.symm
  | letIn hb ih =>
    intro h;obtain ⟨w,_,h⟩:=letInv h;exact ih h
  | caseOf hn hArms hElse ihArms ihElse =>
    intro h;obtain ⟨w,next,_,h,hr⟩:=branchInv h
    cases w with
    | nat n => simp [analyse] at h;subst next;cases hr;exact hn rfl
    | tuple vs => simp [analyse] at h;subst next;cases hr;exact hn rfl
    | «case» c' j payload =>
      simp only [analyse] at h
      split at h
      · split at h
        · cases h;exact ihArms j _ (findArmMember (by assumption)) hr
        · cases h;exact ihElse _ (by simp_all) hr
        · cases h
      · cases h;cases hr;exact hn rfl
#print axioms casInv
#print axioms tagAvoids
end LoomE3.Invert
