import Mul
import Mmstep
import ProdBranches
namespace LoomE3.ShelfPrime
def capped (lim acc q k : Nat) : Nat := if acc*q^k≤lim then acc*q^k else 0
def prodGood (a : MMArgs) : Prop := a.2.1≤a.1 ∧ 0<a.2.2.1
def prodRank (a : MMArgs) : Nat := a.2.2.2
def prodContract (a : MMArgs) (c : Pair) : Prop :=
  Computes program [.nat a.1,.nat a.2.1,.nat a.2.2.1,.nat a.2.2.2] prodBody
    (.nat (capped a.1 a.2.1 a.2.2.1 a.2.2.2)) c
theorem prodCorrect (lim acc q k : Nat) (ha:acc≤lim) (hq:0<q) :
    ∃ c, Computes program [.nat lim,.nat acc,.nat q,.nat k] prodBody (.nat (capped lim acc q k)) c := by
  have hall : ∀ a, prodGood a → ∃ c, prodContract a c := by
    apply paidRecursive prodRank prodGood prodContract
    intro a h ih
    rcases a with ⟨lim,acc,q,k⟩
    unfold prodGood at h
    dsimp at h
    obtain ⟨ha,hq⟩ := h
    unfold prodContract
    dsimp
    by_cases hk : k=0
    · simpa [capped,hk,ha] using prod_base lim acc q k hk
    · obtain ⟨c1,h1⟩ := mulCorrect acc q
      have he : acc*q^k = (acc*q)*q^(k-1) := by
        calc
          acc*q^k = acc*q^(k-1+1) := congrArg (fun j=>acc*q^j) (by omega)
          _ = acc*(q^(k-1)*q) := by rw [Nat.pow_succ]
          _ = (acc*q)*q^(k-1) := by ac_rfl
      by_cases hgt : lim<acc*q
      · have hle : acc*q≤(acc*q)*q^(k-1) := by
          have hp : 0<q^(k-1) := Nat.pow_pos hq
          calc
            acc*q = (acc*q)*1 := by simp
            _ ≤ (acc*q)*q^(k-1) := Nat.mul_le_mul_left _ (by omega)
        have hbad : ¬ acc*q^k≤lim := by rw [he]; omega
        rw [capped,ite_eq_right hbad]
        exact prod_branch2 lim acc q k (acc*q) (by omega) hgt c1 h1
      · obtain ⟨c2,h2⟩ := ih (lim,acc*q,q,k-1) (by unfold prodGood; dsimp; omega) (by unfold prodRank; dsimp; omega)
        change Computes program [.nat lim,.nat (acc*q),.nat q,.nat (k-1)] prodBody (.nat (capped lim (acc*q) q (k-1))) c2 at h2
        have hh : capped lim acc q k = capped lim (acc*q) q (k-1) := by unfold capped; rw [he]
        rw [hh]
        by_cases hlt : acc*q<lim
        · exact prod_branch0 lim acc q k _ (by omega) hlt c1 h1 _ c2 h2
        · exact prod_branch1 lim acc q k _ (by omega) (by omega) c1 h1 _ c2 h2
  exact hall (lim,acc,q,k) ⟨ha,hq⟩
#print axioms prodCorrect
end LoomE3.ShelfPrime
