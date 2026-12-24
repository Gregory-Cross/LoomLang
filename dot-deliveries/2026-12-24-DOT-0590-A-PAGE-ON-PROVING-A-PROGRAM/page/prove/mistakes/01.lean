import SquareProof
open LoomE3 Generated Square
example (n : Nat) : program.value 0 [.nat n] = some (.nat (n*n)) := by
  exact valueNat (Value.nat n)
