import Construct
namespace Construct

def lastFrom (prev : Option Nat) : List Nat → Option Nat
  | [] => prev
  | x::xs => lastFrom (some x) xs

theorem maj_snoc_scan (xs : List Nat) (prev : Option Nat) (i x : Nat) :
    majScan prev i (xs ++ [x]) = majScan prev i xs + contribution (lastFrom prev xs) (i+xs.length) x := by
  induction xs generalizing prev i with
  | nil =>
    change contribution prev i x + 0 = 0 + contribution prev (i+0) x
    simp only [Nat.add_zero,Nat.zero_add]
  | cons a xs ih =>
    change contribution prev i a + majScan (some a) (i+1) (xs ++ [x]) =
     (contribution prev i a + majScan (some a) (i+1) xs) + contribution (lastFrom (some a) xs) (i+(xs.length+1)) x
    rw [ih (some a) (i+1)]
    rw [Nat.add_assoc i 1 xs.length, Nat.add_comm 1 xs.length]
    exact (Nat.add_assoc _ _ _).symm
#print axioms maj_snoc_scan
end Construct
