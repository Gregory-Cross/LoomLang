import IterMultiple
import IterEq
namespace Construct
-- Periodic points with coincident first image are the same point.
theorem periodic_injective (p : List Nat) (x y m n : Nat) (hm:0<m) (hn:0<n)
    (hx:iter p m x=x) (hy:iter p n y=y) (h:value p x=value p y) : x=y := by
  have e := iter_eq_after_one p (m*n) x y (Nat.mul_pos hm hn) h
  have ex : iter p (m*n) x=x := by rw [Nat.mul_comm]; exact iter_multiple p m n x hx
  have ey : iter p (m*n) y=y := iter_multiple p n m y hy
  rw [ex,ey] at e
  exact e

#print axioms periodic_injective
end Construct
