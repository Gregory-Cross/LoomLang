import Mulstep
import MmstepBase
import MmstepBranch0
import MmstepBranch1
import Addmod
namespace LoomE3.ShelfPrime
def MMArgs := Nat × Nat × Nat × Nat
def mmGood (a : MMArgs) : Prop :=
  0<a.2.2.1 ∧ a.2.2.1≤a.2.1 ∧ a.1<a.2.2.2 ∧ 1<a.2.2.2
def mmRank (a : MMArgs) : Nat := a.2.1-a.2.2.1
def mmContract (a : MMArgs) (c : Pair) : Prop :=
  Computes program [.nat a.1,.nat a.2.1,.nat a.2.2.1,.nat a.2.2.2] mmstepBody
    (.tuple [.nat (a.2.1%a.2.2.1),.nat (a.1*(a.2.1/a.2.2.1)%a.2.2.2)]) c

theorem mmstepCorrect (x y p n : Nat) (hp : 0<p) (hpy : p≤y) (hx : x<n) (hn : 1<n) :
    ∃ c, Computes program [.nat x,.nat y,.nat p,.nat n] mmstepBody
      (.tuple [.nat (y%p),.nat (x*(y/p)%n)]) c := by
  have all : ∀ a, mmGood a → ∃ c, mmContract a c := by
    apply paidRecursive mmRank mmGood mmContract
    intro a ha ih
    rcases a with ⟨x,y,p,n⟩
    unfold mmGood at ha
    dsimp at ha
    obtain ⟨hp,hpy,hx,hn⟩ := ha
    unfold mmContract
    dsimp
    by_cases h : y<p+p
    · obtain ⟨hq,hr⟩ := baseChunk y p hp hpy h
      rw [hq,hr,Nat.mul_one,Nat.mod_eq_of_lt hx]
      exact mmstep_base x y p n h
    · let a2 := (x+x)%n
      let r := y%(p+p)
      let z0 := (x+x)*(y/(p+p))
      let z := z0%n
      obtain ⟨c1,h1⟩ := addmodReturns x x n hx hx
      have ha2 : a2<n := Nat.mod_lt _ (by omega)
      obtain ⟨c2,h2⟩ := ih (a2,y,p+p,n) (by unfold mmGood; dsimp; omega) (by unfold mmRank; dsimp; omega)
      change Computes program [.nat a2,.nat y,.nat (p+p),.nat n] mmstepBody
        (.tuple [.nat r,.nat (a2*(y/(p+p))%n)]) c2 at h2
      have hz : a2*(y/(p+p))%n=z := by simp [a2,z,z0,Nat.mod_mul_mod]
      rw [hz] at h2
      obtain ⟨hr,hz0⟩ := recurseChunk x y p hp
      change (if r<p then r else r-p)=y%p at hr
      change (if r<p then z0 else z0+x)=x*(y/p) at hz0
      by_cases hrp : r<p
      · simp only [ite_eq_left hrp] at hr hz0
        rw [←hr,←hz0]
        by_cases he : p+p<y
        · exact mmstep_0_0 x y p n a2 r z c1 c2 he hrp h1 h2
        · exact mmstep_1_0 x y p n a2 r z c1 c2 (by omega) hrp h1 h2
      · simp only [ite_eq_right hrp] at hr hz0
        obtain ⟨c3,h3⟩ := addmodReturns z x n (Nat.mod_lt _ (by omega)) hx
        let w := (z+x)%n
        have hw : w=(z0+x)%n := by simp [w,z,Nat.mod_add_mod]
        rw [←hr,←hz0,←hw]
        by_cases hre : r=p
        · by_cases he : p+p<y
          · exact mmstep_0_1 x y p n a2 r z c1 c2 he hre h1 h2 w c3 h3
          · exact mmstep_1_1 x y p n a2 r z c1 c2 (by omega) hre h1 h2 w c3 h3
        · by_cases he : p+p<y
          · exact mmstep_0_2 x y p n a2 r z c1 c2 he (by omega) h1 h2 w c3 h3
          · exact mmstep_1_2 x y p n a2 r z c1 c2 (by omega) (by omega) h1 h2 w c3 h3
  exact all (x,y,p,n) ⟨hp,hpy,hx,hn⟩
#print axioms mmstepCorrect
end LoomE3.ShelfPrime
