import EvenGenerated
import Shelf.Reading
open LoomE3 Generated
namespace EvenReader
set_option linter.unusedSimpArgs false

def expected : Value → Value
  | .nat n => .nat (n*(n+1))
  | _ => .none

theorem zeroEquation : program.value 0 [.nat 0] = some (.nat 0) := by
  rw [square_value,body_square]
  rfl

theorem successorEquation (n : Nat) :
    program.value 0 [.nat (n+1)] =
      (program.value 0 [.nat n]).map (fun v => (primEvent .add v (.nat ((n+1)+(n+1)))).2) := by
  rw [square_value,body_square]
  simp [ev,evs,evArms,evElse,primEvent,orderOf,order,show ¬ n+1<0 by omega,show n+1≠0 by omega]
  cases program.value 0 [.nat n] <;> rfl

theorem naturalAnswer (n : Nat) : program.value 0 [.nat n] = some (.nat (n*(n+1))) := by
  induction n with
  | zero => exact zeroEquation
  | succ n ih =>
    rw [successorEquation,ih]
    simp [primEvent,Nat.add_mul,Nat.mul_add]
    omega

theorem anyValue (v : Value) : program.value 0 [v] = some (expected v) := by
  cases v with
  | nat n => exact naturalAnswer n
  | tuple _ => rw [square_value,body_square];rfl
  | case _ _ _ => rw [square_value,body_square];rfl

theorem anyReturn {x v σ k o} (h : Runs program σ x k o)
    (hr : o.result=.returned v) : v = expected x := by
  have hv := value_of_run h hr
  rw [show program.entry=0 from rfl,anyValue] at hv
  exact (Option.some.inj hv).symm

theorem naturalReturn {x r σ k o} (h : Runs program σ x k o)
    (hr : o.result=.returned (.nat r)) : ∃ n,x=.nat n ∧ r=n*(n+1) := by
  have hv := anyReturn h hr
  cases x with
  | nat n => exact ⟨n,rfl,Value.nat.inj hv⟩
  | tuple _ => cases hv
  | case _ _ _ => cases hv

theorem enough (x : Value) : ∃ p, Returns program x (expected x) p :=
  returns_of_value (P:=program) (anyValue x)

#print axioms anyReturn
#print axioms naturalReturn
#print axioms enough
end EvenReader
