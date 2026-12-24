import Shelf.Poly.ListChecks
namespace LoomE3.Poly12
open Generated

def isEqOrder : Value → Bool
  | .case c j (.tuple []) => decide (c=order ∧ j=1)
  | _ => false

def natBoolEq (b : Bool) : Value := .nat (if b then 1 else 0)

theorem qOrderEq (v : Value) :
    program.value 51 [v] = some (natBoolEq (isEqOrder v)) := by
  rw [q_order_eq_value,body_q_order_eq]
  cases v with
  | nat n => rfl
  | tuple vs => rfl
  | case c j w =>
    cases w with
    | nat n => rfl
    | case c' j' w' => rfl
    | tuple vs =>
      cases vs with
      | cons x xs => rfl
      | nil =>
        by_cases hc : c=order
        · subst c
          by_cases hj:j=1
          · subst j; rfl
          · simp [firstMatch,fitHead,Pattern.fit,order,ev,isEqOrder,natBoolEq,Ne.symm hj,hj]
        · have hn : (⟨"order",3⟩ : Choice) ≠ c := by simpa [order] using Ne.symm hc
          simp [firstMatch,fitHead,Pattern.fit,ev,isEqOrder,natBoolEq,hc,hn]

end LoomE3.Poly12
