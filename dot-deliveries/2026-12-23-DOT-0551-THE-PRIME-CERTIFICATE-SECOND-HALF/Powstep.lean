import Mmul
import PowstepBase
import PowstepBranch0
import PowstepBranch1
namespace LoomE3.ShelfPrime
def pwContract (a : MMArgs) (c : Pair) : Prop :=
  Computes program [.nat a.1,.nat a.2.1,.nat a.2.2.1,.nat a.2.2.2] powstepBody
    (.tuple [.nat (a.2.1%a.2.2.1),.nat (a.1^(a.2.1/a.2.2.1)%a.2.2.2)]) c

theorem powChunk (g e p : Nat) (hp : 0<p) :
    let r := e%(p+p)
    let z := (g*g)^(e/(p+p))
    (if r<p then r else r-p)=e%p ∧
    (if r<p then z else z*g)=g^(e/p) := by
  dsimp
  have hpp : p+p=p*2 := by omega
  rw [hpp]
  have hr : e%(p*2)=e%p+p*(e/p%2) := Nat.mod_mul
  have hl := Nat.mod_lt e hp
  have hq : e/(p*2)=e/p/2 := (Nat.div_div_eq_div_mul ..).symm
  have he := Nat.div_add_mod (e/p) 2
  rw [hr,hq]
  by_cases h : e/p%2=0
  · rw [h,Nat.mul_zero,Nat.add_zero,ite_eq_left hl,ite_eq_left hl]
    constructor
    · rfl
    · have e' : e/p=2*(e/p/2) := by omega
      rw [←Nat.pow_two,←Nat.pow_mul,←e']
  · have h1 : e/p%2=1 := by omega
    rw [h1,Nat.mul_one,ite_eq_right (by omega),ite_eq_right (by omega)]
    constructor
    · omega
    · have e' : e/p=2*(e/p/2)+1 := by omega
      rw [←Nat.pow_two,←Nat.pow_mul,←Nat.pow_succ,Nat.succ_eq_add_one,←e']

theorem powstepCorrect (g e p n : Nat) (hp : 0<p) (hep : p≤e) (hg : g<n) (hn : 1<n) :
    ∃ c, Computes program [.nat g,.nat e,.nat p,.nat n] powstepBody
      (.tuple [.nat (e%p),.nat (g^(e/p)%n)]) c := by
  have all : ∀ a, mmGood a → ∃ c, pwContract a c := by
    apply paidRecursive mmRank mmGood pwContract
    intro a ha ih
    rcases a with ⟨g,e,p,n⟩
    unfold mmGood at ha
    dsimp at ha
    obtain ⟨hp,hep,hg,hn⟩ := ha
    unfold pwContract
    dsimp
    by_cases h : e<p+p
    · obtain ⟨hq,hr⟩ := baseChunk e p hp hep h
      rw [hq,hr,Nat.pow_one,Nat.mod_eq_of_lt hg]
      exact powstep_base g e p n h
    · let a2 := (g*g)%n
      let r := e%(p+p)
      let z0 := (g*g)^(e/(p+p))
      let z := z0%n
      obtain ⟨c1,h1⟩ := mmulCorrect g g n hg hg hn
      have ha2 : a2<n := Nat.mod_lt _ (by omega)
      obtain ⟨c2,h2⟩ := ih (a2,e,p+p,n) (by unfold mmGood; dsimp; omega) (by unfold mmRank; dsimp; omega)
      change Computes program [.nat a2,.nat e,.nat (p+p),.nat n] powstepBody
        (.tuple [.nat r,.nat (a2^(e/(p+p))%n)]) c2 at h2
      have hz : a2^(e/(p+p))%n=z := by rw [show a2=(g*g)%n by rfl,←Nat.pow_mod]
      rw [hz] at h2
      obtain ⟨hr,hz0⟩ := powChunk g e p hp
      change (if r<p then r else r-p)=e%p at hr
      change (if r<p then z0 else z0*g)=g^(e/p) at hz0
      by_cases hrp : r<p
      · simp only [ite_eq_left hrp] at hr hz0
        rw [←hr,←hz0]
        by_cases he : p+p<e
        · exact powstep_0_0 g e p n a2 r z c1 c2 he hrp h1 h2
        · exact powstep_1_0 g e p n a2 r z c1 c2 (by omega) hrp h1 h2
      · simp only [ite_eq_right hrp] at hr hz0
        obtain ⟨c3,h3⟩ := mmulCorrect z g n (Nat.mod_lt _ (by omega)) hg hn
        let w := (z*g)%n
        have hw : w=(z0*g)%n := by simp [w,z,Nat.mod_mul_mod]
        rw [←hr,←hz0,←hw]
        by_cases hre : r=p
        · by_cases he : p+p<e
          · exact powstep_0_1 g e p n a2 r z c1 c2 he hre h1 h2 w c3 h3
          · exact powstep_1_1 g e p n a2 r z c1 c2 (by omega) hre h1 h2 w c3 h3
        · by_cases he : p+p<e
          · exact powstep_0_2 g e p n a2 r z c1 c2 he (by omega) h1 h2 w c3 h3
          · exact powstep_1_2 g e p n a2 r z c1 c2 (by omega) (by omega) h1 h2 w c3 h3
  exact all (g,e,p,n) ⟨hp,hep,hg,hn⟩
#print axioms powstepCorrect
end LoomE3.ShelfPrime
