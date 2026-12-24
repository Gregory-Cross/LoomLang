import Mulstep
import MulEarly
import MulRec
namespace LoomE3.ShelfPrime
theorem mulCorrect (a b : Nat) :
    ∃ c, Computes program [.nat a,.nat b] mulBody (.nat (a*b)) c := by
  by_cases ha0 : a=0
  · simpa [ha0] using mul_branch0 a b ha0
  · by_cases hb0 : b=0
    · simpa [hb0] using mul_branch1 a b (by omega) hb0
    · by_cases ha1 : a=1
      · simpa [ha1] using mul_branch2 a b ha1 (by omega)
      · by_cases hb1 : b=1
        · simpa [hb1] using mul_branch3 a b (by omega) hb1
        · by_cases hab : a<b
          · obtain ⟨c,h⟩ := mulstepCorrect b a 1 (by decide) (by omega)
            simp [Nat.mod_one,Nat.mul_comm b a] at h
            exact mul_branch4 a b (by omega) (by omega) hab (a*b) c h
          · obtain ⟨c,h⟩ := mulstepCorrect a b 1 (by decide) (by omega)
            simp [Nat.mod_one] at h
            by_cases heq : a=b
            · exact mul_branch5 a b (by omega) (by omega) heq (a*b) c h
            · exact mul_branch6 a b (by omega) (by omega) (by omega) (a*b) c h
#print axioms mulCorrect
end LoomE3.ShelfPrime
