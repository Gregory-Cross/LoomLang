import Powstep
import PowBranches
namespace LoomE3.ShelfPrime
theorem powCorrect (g e n : Nat) (hg:g<n) (hn:1<n) :
    ∃ c, Computes program [.nat g,.nat e,.nat n] powBody (.nat (g^e%n)) c := by
  by_cases h0 : e=0
  · simpa [h0,Nat.mod_eq_of_lt hn] using pow_branch0 g e n h0
  · by_cases h1 : e=1
    · simpa [h1,Nat.mod_eq_of_lt hg] using pow_branch1 g e n h1
    · by_cases h2 : e=2
      · obtain ⟨c,h⟩ := mmulCorrect g g n hg hg hn
        rw [show g^e = g*g from by rw [h2,Nat.pow_two]]
        exact pow_branch2 g e n h2 _ c h
      · obtain ⟨c,h⟩ := powstepCorrect g e 1 n (by decide) (by omega) hg hn
        simp [Nat.mod_one] at h
        exact pow_branch3 g e n (by omega) _ c h
#print axioms powCorrect
end LoomE3.ShelfPrime
