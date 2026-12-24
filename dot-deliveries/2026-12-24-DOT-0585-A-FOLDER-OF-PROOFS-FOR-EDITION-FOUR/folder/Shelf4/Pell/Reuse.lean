import Shelf4.Pell.Controls
import Shelf4.Prime.Program
namespace LoomE4.Pell576
-- Re-derive the existing program08 multiplication theorem with exactly the same general library
-- helper invoked in Helpers.mul_value for program10.
theorem prime08_mul (a b:Nat) : Generated.program.value 0 [.nat a,.nat b]=some (.nat (a*b)) :=
  value_mul_body a b (by rw [Generated.mul_value,Generated.body_mul])
theorem prime08_call (a b:Nat) :
    ev Generated.program.value [] (.call ⟨"test","site"⟩ 0 [.lit ⟨"test","a"⟩ (.nat a),.lit ⟨"test","b"⟩ (.nat b)]) =
      some (.nat (a*b)) := call_value_nat (prime08_mul a b)
theorem pell10_call (a b:Nat) :
    ev program.value [] (.call ⟨"test","site"⟩ 1 [.lit ⟨"test","a"⟩ (.nat a),.lit ⟨"test","b"⟩ (.nat b)]) =
      some (.nat (a*b)) := call_value_nat (mul_value a b)
#print axioms prime08_mul
#print axioms prime08_call
#print axioms pell10_call
end LoomE4.Pell576
