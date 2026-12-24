import MulstepBase
import MulstepBranch0
import MulstepBranch1
import LoopRule
namespace LoomE3.ShelfPrime
def MArgs := Nat × Nat × Nat
def mGood (a : MArgs) : Prop := 0<a.2.2 ∧ a.2.2≤a.2.1
def mRank (a : MArgs) : Nat := a.2.1-a.2.2
def mContract (a : MArgs) (cost : Pair) : Prop :=
  Computes program [.nat a.1,.nat a.2.1,.nat a.2.2] mulstepBody
    (.tuple [.nat (a.2.1%a.2.2),.nat (a.1*(a.2.1/a.2.2))]) cost

theorem baseChunk (y p : Nat) (_hp : 0<p) (hpy : p≤y) (hlt : y<p+p) :
    y/p=1 ∧ y%p=y-p := by
  have h : y<2*p := by omega
  have hq : y/p=1 := Nat.div_eq_of_lt_le (by simpa using hpy) (by simpa using h)
  have e := Nat.div_add_mod y p
  rw [hq,Nat.mul_one] at e
  exact ⟨hq,by omega⟩

theorem recurseChunk (x y p : Nat) (hp : 0<p) :
    let r := y%(p+p)
    let z := (x+x)*(y/(p+p))
    (if r<p then r else r-p)=y%p ∧
    (if r<p then z else z+x)=x*(y/p) := by
  dsimp
  have hpp : p+p=p*2 := by omega
  rw [hpp]
  have hr : y%(p*2)=y%p+p*(y/p%2) := Nat.mod_mul
  have hl := Nat.mod_lt y hp
  have hq : y/(p*2)=y/p/2 := (Nat.div_div_eq_div_mul ..).symm
  have he := Nat.div_add_mod (y/p) 2
  rw [hr,hq]
  by_cases h : y/p%2=0
  · rw [h,Nat.mul_zero,Nat.add_zero,ite_eq_left hl,ite_eq_left hl]
    constructor
    · rfl
    · have e : y/p=2*(y/p/2) := by omega
      calc
        (x+x)*(y/p/2) = x*(2*(y/p/2)) := by rw [←Nat.two_mul]; ac_rfl
        _ = x*(y/p) := by rw [←e]
  · have h1 : y/p%2=1 := by omega
    rw [h1,Nat.mul_one,ite_eq_right (by omega),ite_eq_right (by omega)]
    constructor
    · omega
    · have e : y/p=2*(y/p/2)+1 := by omega
      calc
        (x+x)*(y/p/2)+x = x*(2*(y/p/2))+x := by rw [←Nat.two_mul]; ac_rfl
        _ = x*(2*(y/p/2)+1) := by rw [Nat.mul_add,Nat.mul_one]
        _ = x*(y/p) := by rw [←e]

theorem mulstepCorrect (x y p : Nat) (hp : 0<p) (hpy : p≤y) :
    ∃ cost, Computes program [.nat x,.nat y,.nat p] mulstepBody
      (.tuple [.nat (y%p),.nat (x*(y/p))]) cost := by
  have all : ∀ a, mGood a → ∃ cost, mContract a cost := by
    apply paidRecursive mRank mGood mContract
    intro a ha ih
    rcases a with ⟨x,y,p⟩
    unfold mGood at ha
    dsimp at ha
    obtain ⟨hp,hpy⟩ := ha
    unfold mContract
    dsimp
    by_cases h : y<p+p
    · obtain ⟨hq,hr⟩ := baseChunk y p hp hpy h
      rw [hq,hr,Nat.mul_one]
      exact mulstep_base x y p h
    · let r := y%(p+p)
      let z := (x+x)*(y/(p+p))
      obtain ⟨pc,hc⟩ := ih (x+x,y,p+p) (by unfold mGood; dsimp; omega) (by unfold mRank; dsimp; omega)
      change Computes program [.nat (x+x),.nat y,.nat (p+p)] mulstepBody (.tuple [.nat r,.nat z]) pc at hc
      obtain ⟨hr,hz⟩ := recurseChunk x y p hp
      change (if r<p then r else r-p)=y%p at hr
      change (if r<p then z else z+x)=x*(y/p) at hz
      by_cases hrp : r<p
      · simp only [ite_eq_left hrp] at hr hz
        rw [←hr,←hz]
        by_cases hlt : p+p<y
        · exact mulstep_0_0 x y p r z pc hlt hrp hc
        · exact mulstep_1_0 x y p r z pc (by omega) hrp hc
      · simp only [ite_eq_right hrp] at hr hz
        rw [←hr,←hz]
        by_cases hre : r=p
        · by_cases hlt : p+p<y
          · exact mulstep_0_1 x y p r z pc hlt hre hc
          · exact mulstep_1_1 x y p r z pc (by omega) hre hc
        · by_cases hlt : p+p<y
          · exact mulstep_0_2 x y p r z pc hlt (by omega) hc
          · exact mulstep_1_2 x y p r z pc (by omega) (by omega) hc
  exact all (x,y,p) ⟨hp,hpy⟩
#print axioms mulstepCorrect
end LoomE3.ShelfPrime
