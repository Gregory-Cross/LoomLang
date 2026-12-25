import SquareProof
import SquarePrice
import AgainGenerated
import LoomE3.Renamed
open LoomE3
namespace Again

-- The old program and the new one. `place` says where the old definition number 0 stands now: at 1.
theorem same : Alike { place := fun _ => 1 } Generated.program Again.program := ⟨rfl, by cbv⟩

theorem againReturnsNat {x r σ k o} (h : Runs Again.program σ x k o)
    (hr : o.result=.returned (.nat r)) : ∃ n,x=.nat n ∧ r=n*n := by
  obtain ⟨_,old,hold,_⟩ := run_before same h hr
  exact Square.squareReturnsNat old hold

theorem againPrice (n : Nat) : Returns Again.program (.nat n) (.nat (n*n)) (Square.price n) :=
  returns_after same (Square.exactPrice n)

#print axioms againReturnsNat
#print axioms againPrice
end Again
