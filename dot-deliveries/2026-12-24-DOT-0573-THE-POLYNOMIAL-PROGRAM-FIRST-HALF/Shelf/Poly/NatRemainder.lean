import Shelf.Poly.Ladder
import Shelf.Reading
namespace LoomE3.Poly12
open Generated
set_option maxRecDepth 10000
set_option maxHeartbeats 12000000
theorem qRemLadder (n d : Nat) (hd:0<d) :
    program.value 10 [.nat n,.nat d] = some (.nat (ladderN n d 0).2) := by
  have unfold : ladderN n d 0 =
      if d ≤ n then
        let v := ladderN n (d+d) (0+0)
        if d ≤ v.2 then (v.1+0,v.2-d) else v
      else (0,n) := by
    rw [ladderN]
    simp [show d ≠ 0 by omega]
  rw [q_rem_value,body_q_rem]
  read
  simp only [cmp_nat,add_nat]
  rw [unfold]
  by_cases h:d≤n
  · have r := qRemLadder n (d+d) (by omega)
    simp only [r,Option.bind_some,sub_nat,cmp_nat,h,if_true,Nat.zero_add,Nat.add_zero]
    have ho : d<n ∨ d=n := by omega
    rcases ho with hlt|heq <;> first | rw [if_pos hlt] | rw [if_neg (show ¬d<n by omega),if_pos heq]
    all_goals
      by_cases a:d<(ladderN n (d+d) 0).2
      · simp only [if_pos a,if_pos (Nat.le_of_lt a)] <;> rfl
      · by_cases b:d=(ladderN n (d+d) 0).2
        · simp only [if_neg a,if_pos b,if_pos (Nat.le_of_eq b)] <;> rfl
        · have c:¬d≤(ladderN n (d+d) 0).2 := by omega
          simp only [if_neg a,if_neg b,if_neg c] <;> rfl
  · have hh:¬d<n := by omega
    have he:¬d=n := by omega
    simp [hh,he,h]
termination_by n+1-d
decreasing_by omega

theorem qRemVal (n d : Nat) (hd:0<d) : program.value 10 [.nat n,.nat d] = some (.nat (n%d)) := by
  rw [qRemLadder n d hd,ladder_remainder n d 0 hd]
#print axioms qRemVal
end LoomE3.Poly12
