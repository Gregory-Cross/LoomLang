import LoomE3.Value
namespace LoomE3.WeightedChains531

def triangular : Nat → Nat
 | 0 => 0
 | n+1 => triangular n + (n+1)

theorem triFormula (n : Nat) : 2 * triangular n = n*(n+1) := by
 induction n with
 | zero => rfl
 | succ n ih =>
   change 2 * (triangular n + (n+1)) = (n+1)*(n+1+1)
   rw [Nat.mul_add, ih]
   simp only [Nat.mul_add, Nat.add_mul, Nat.mul_one, Nat.one_mul]
   omega

/-- Width of a new result cannot be more than old maximum plus one.
    Each step pays its own width.  The maximum retains prior values. -/
inductive WidthRun : Nat → List Nat → Nat → Prop
 | nil (w) : WidthRun w [] w
 | cons {w u ws z} : u ≤ w+1 → WidthRun (max w u) ws z → WidthRun w (u::ws) z

theorem oneStep (w u : Nat) (h : u ≤ w+1) :
 triangular (max w u) ≤ triangular w + u := by
 by_cases h' : u ≤ w
 · rw [Nat.max_eq_left h']; omega
 · have he : u=w+1 := by omega
   subst u
   rw [Nat.max_eq_right (by omega)]
   exact Nat.le_refl _

theorem totalBound {w ws z} (h : WidthRun w ws z) :
 triangular z ≤ triangular w + ws.sum := by
 induction h with
 | nil => simp
 | @cons w u ws z hu hr ih =>
   have hstep := oneStep w u hu
   simp only [List.sum_cons]
   omega

theorem lowerBound {ws z} (h : WidthRun 1 ws z) :
 triangular z - 1 ≤ ws.sum := by
 have := totalBound h
 simp [triangular] at this
 omega

/-- For the width sequence 2,...,L of repeated doubling, the lower bound is attained. -/
def doubles : Nat → Nat → List Nat
 | _,0 => []
 | w,k+1 => (w+1)::doubles (w+1) k

theorem doublesRun (w k : Nat) : WidthRun w (doubles w k) (w+k) := by
 induction k generalizing w with
 | zero => simpa [doubles] using WidthRun.nil w
 | succ k ih =>
   simp only [doubles]
   have h := ih (w+1)
   have e : max w (w+1) = w+1 := by omega
   rw [← e] at h
   have r := WidthRun.cons (u:=w+1) (Nat.le_refl _) h
   simpa [Nat.add_assoc,Nat.add_comm,Nat.add_left_comm] using r

theorem doublesCost (w k : Nat) : (doubles w k).sum + triangular w = triangular (w+k) := by
 induction k generalizing w with
 | zero => simp [doubles]
 | succ k ih =>
   have h := ih (w+1)
   change (w+1) + (doubles (w+1) k).sum + triangular w = triangular (w+(k+1))
   rw [show w+(k+1)=w+1+k by omega, ← h]
   simp only [triangular]
   omega

#print axioms lowerBound
#print axioms triFormula
#print axioms doublesRun
#print axioms doublesCost
end LoomE3.WeightedChains531
