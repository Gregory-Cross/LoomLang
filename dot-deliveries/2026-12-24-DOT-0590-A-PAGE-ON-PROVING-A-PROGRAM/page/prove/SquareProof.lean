import SquareGenerated
import Shelf.Reading
open LoomE3 Generated
namespace Square
set_option linter.unusedSimpArgs false

def answer : Value → Value
  | .nat n => .nat (n*n)
  | _ => .none

-- First turn the written definition into an ordinary equation on values.
theorem atZero : program.value 0 [.nat 0] = some (.nat 0) := by
  rw [square_value,body_square]
  rfl

theorem atSucc (n : Nat) :
    program.value 0 [.nat (n+1)] =
      (program.value 0 [.nat n]).map (fun v => (primEvent .add v (.nat (2*n+1))).2) := by
  rw [square_value,body_square]
  simp [ev,evs,evArms,evElse,primEvent,orderOf,order,show ¬ n+1<0 by omega,show n+1≠0 by omega]
  have h : n+1+n=2*n+1 := by omega
  rw [h]
  cases program.value 0 [.nat n] <;> rfl

-- The induction is the mathematics: (n+1)^2 = n^2 + (2*n+1).
theorem valueNat (n : Nat) : program.value 0 [.nat n] = some (.nat (n*n)) := by
  induction n with
  | zero => exact atZero
  | succ n ih =>
    rw [atSucc,ih]
    simp [primEvent,Nat.add_mul,Nat.mul_add]
    omega

-- The other two kinds of input do not enter the recursion.
theorem valueAll (x : Value) : program.value 0 [x] = some (answer x) := by
  cases x with
  | nat n => exact valueNat n
  | tuple vs => rw [square_value,body_square];rfl
  | case c j v => rw [square_value,body_square];rfl

-- Now use the existing theorem connecting a returned execution to its value.
theorem everyReturn {x v σ k o} (h : Runs program σ x k o)
    (hr : o.result=.returned v) : v = answer x := by
  have hv := value_of_run h hr
  rw [show program.entry=0 from rfl,valueAll] at hv
  exact (Option.some.inj hv).symm

theorem squareReturnsNat {x r σ k o} (h : Runs program σ x k o)
    (hr : o.result=.returned (.nat r)) : ∃ n,x=.nat n ∧ r=n*n := by
  have hv := everyReturn h hr
  cases x with
  | nat n => exact ⟨n,rfl,Value.nat.inj hv⟩
  | tuple vs => cases hv
  | case c j v => cases hv

-- A return is genuinely possible: there is enough allowance without interruption.
theorem enough (x : Value) : ∃ p, Returns program x (answer x) p :=
  returns_of_value (P:=program) (valueAll x)

-- This looks similar but requires the conclusion as an assumption.
theorem emptyClaim {x v σ k o} (_ : Runs program σ x k o)
    (_ : o.result=.returned v) (already : v=answer x) : v=answer x := already

#print axioms everyReturn
#print axioms squareReturnsNat
#print axioms enough
end Square
