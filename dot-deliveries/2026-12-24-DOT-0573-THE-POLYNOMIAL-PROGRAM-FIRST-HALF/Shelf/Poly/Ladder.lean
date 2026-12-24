import Shelf.Poly.Program
import Shelf.Reading
namespace LoomE3.Poly12
open Generated
set_option maxRecDepth 10000
set_option maxHeartbeats 12000000

/-- Totalized model only at step=0, no Loom source claim there. -/
def ladderN (n step w : Nat) : Nat × Nat :=
  if h0 : step = 0 then (0,n)
  else if h : step ≤ n then
    let v := ladderN n (step+step) (w+w)
    if step ≤ v.2 then (v.1+w,v.2-step) else v
  else (0,n)
termination_by n+1-step
decreasing_by omega

/-- The weighting and remainder invariants prove the doubling algorithm
    without relying on machine overflow or actual execution fuel. -/
theorem ladder_invariant (n step w : Nat) (hs : 0 < step) :
    ∃ q, n = q*step + (ladderN n step w).2 ∧
      (ladderN n step w).1 = q*w ∧ (ladderN n step w).2 < step := by
  rw [ladderN]
  simp only [show step ≠ 0 by omega, dite_false]
  split
  · rename_i h
    rcases ladder_invariant n (step+step) (w+w) (by omega) with ⟨q,hq,hv,hr⟩
    split
    · rename_i htake
      refine ⟨q+q+1, ?_, ?_, ?_⟩
      · simp only [Nat.add_mul, Nat.one_mul]
        rw [Nat.mul_add] at hq
        omega
      · simp only [Nat.add_mul, Nat.one_mul]
        rw [hv, Nat.mul_add]
      · simp only []; omega
    · rename_i htake
      refine ⟨q+q, ?_, ?_, ?_⟩
      · simpa [Nat.mul_add, Nat.add_mul] using hq
      · simpa [Nat.mul_add, Nat.add_mul] using hv
      · omega
  · rename_i h
    exact ⟨0,by simp,by simp,by simpa using Nat.lt_of_not_ge h⟩
termination_by n+1-step
decreasing_by omega

theorem ladder_remainder (n step w : Nat) (hs : 0 < step) :
    (ladderN n step w).2 = n%step := by
  rcases ladder_invariant n step w hs with ⟨q,hq,_,hr⟩
  calc
    _ = (ladderN n step w).2 % step := (Nat.mod_eq_of_lt hr).symm
    _ = n%step := by
      have he : n%step = (q*step + (ladderN n step w).2)%step := congrArg (fun x => x % step) hq
      rw [he]
      simp [Nat.add_mod,Nat.mul_mod]

theorem ladder_product (n w : Nat) : (ladderN n 1 w).1 = n*w := by
  rcases ladder_invariant n 1 w (by decide) with ⟨q,hq,hv,hr⟩
  have h : q=n := by simp at hq; omega
  simpa [h] using hv

def pairVal (v : Nat × Nat) : Value := .tuple [.nat v.1,.nat v.2]

theorem ladderVal (n step w : Nat) (hs : 0<step) :
    program.value 4 [.nat n,.nat step,.nat w] = some (pairVal (ladderN n step w)) := by
  have unfold : ladderN n step w =
      if step ≤ n then
        let v := ladderN n (step+step) (w+w)
        if step ≤ v.2 then (v.1+w,v.2-step) else v
      else (0,n) := by
    rw [ladderN]
    simp [show step ≠ 0 by omega]
  rw [ladder_value,body_ladder]
  read
  simp only [cmp_nat,add_nat]
  rw [unfold]
  by_cases h : step ≤ n
  · have r := ladderVal n (step+step) (w+w) (by omega)
    simp only [r,Option.bind_some,pairVal,get_first,get_second,sub_nat,add_nat,cmp_nat,h,if_true]
    have ho : step < n ∨ step = n := by omega
    rcases ho with hlt | heq <;>
      first | rw [if_pos hlt] | rw [if_neg (show ¬step<n by omega),if_pos heq]
    all_goals
      by_cases a : step < (ladderN n (step+step) (w+w)).2
      · simp only [if_pos a,if_pos (Nat.le_of_lt a)] <;> rfl
      · by_cases b : step = (ladderN n (step+step) (w+w)).2
        · simp only [if_neg a,if_pos b,if_pos (Nat.le_of_eq b)] <;> rfl
        · have c : ¬step ≤ (ladderN n (step+step) (w+w)).2 := by omega
          simp only [if_neg a,if_neg b,if_neg c] <;> rfl
  · have hh : ¬ step<n := by omega
    have he : ¬ step=n := by omega
    simp [hh,he,h,pairVal]
termination_by n+1-step
decreasing_by omega

theorem nmulVal (a b : Nat) : program.value 5 [.nat a,.nat b] = some (.nat (a*b)) := by
  rw [nmul_value,body_nmul]
  read
  simp only [cmp_nat]
  by_cases ha : a=0
  · simp [ha]
  · by_cases hb : b=0
    · simp [ha,hb]
    · have r := ladderVal b 1 a (by decide)
      simp [ha,hb,r,pairVal,get_first,Nat.mul_comm,ladder_product]

end LoomE3.Poly12
