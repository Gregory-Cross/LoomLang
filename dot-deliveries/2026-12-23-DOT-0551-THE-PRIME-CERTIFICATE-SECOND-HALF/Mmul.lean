import Mmstep
import MmulEarly
import MmulRec
namespace LoomE3.ShelfPrime
theorem mmulCorrect (a b n : Nat) (ha : a<n) (hb : b<n) (hn : 1<n) :
    ∃ c, Computes program [.nat a,.nat b,.nat n] mmulBody (.nat (a*b%n)) c := by
  by_cases ha0 : a=0
  · simpa [ha0] using mmul_branch0 a b n ha0
  · by_cases hb0 : b=0
    · simpa [hb0] using mmul_branch1 a b n (by omega) hb0
    · by_cases ha1 : a=1
      · simpa [ha1,Nat.mod_eq_of_lt hb] using mmul_branch2 a b n ha1 (by omega)
      · by_cases hb1 : b=1
        · simpa [hb1,Nat.mod_eq_of_lt ha] using mmul_branch3 a b n (by omega) hb1
        · by_cases hab : a<b
          · obtain ⟨c,h⟩ := mmstepCorrect b a 1 n (by decide) (by omega) hb hn
            simp [Nat.mod_one,Nat.mul_comm b a] at h
            exact mmul_branch4 a b n (by omega) (by omega) hab (a*b%n) c h
          · obtain ⟨c,h⟩ := mmstepCorrect a b 1 n (by decide) (by omega) ha hn
            simp [Nat.mod_one] at h
            by_cases heq : a=b
            · exact mmul_branch5 a b n (by omega) (by omega) heq (a*b%n) c h
            · exact mmul_branch6 a b n (by omega) (by omega) (by omega) (a*b%n) c h
#print axioms mmulCorrect
end LoomE3.ShelfPrime
