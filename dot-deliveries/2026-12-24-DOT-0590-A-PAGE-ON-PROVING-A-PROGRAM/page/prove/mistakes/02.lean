import SquareProof
open LoomE3 Generated Square
example (n : Nat) (ih : program.value 0 [.nat n] = some (.nat (n*n))) :
    program.value 0 [.nat (n+1)] = some (.nat ((n+1)*(n+1))) := by
  rw [atSucc]
  rfl
