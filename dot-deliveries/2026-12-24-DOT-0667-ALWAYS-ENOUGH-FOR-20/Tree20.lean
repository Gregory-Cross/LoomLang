import Init
namespace Tree667
/-- Pascal triangle, independent of any evaluator. -/
def choose : Nat → Nat → Nat
 | 0,0=>1
 | 0,_+1=>0
 | _+1,0=>1
 | n+1,k+1=>choose n k+choose n (k+1)
def nodes : Nat → Nat → Nat
 | 0,_=>1
 | _+1,0=>1
 | r+1,k+1=>if k+1≤r+1 then 1+nodes r k+nodes r (k+1) else 1

theorem choose_zero (r:Nat):choose r 0=1:=by cases r <;> rfl
theorem choose_above (r k:Nat)(h:r<k):choose r k=0 := by
 induction r generalizing k with
 | zero => cases k <;> simp [choose] at *
 | succ r ih =>
   cases k with
   | zero => omega
   | succ k => simp [choose,ih k (by omega),ih (k+1) (by omega)]
theorem choose_self (r:Nat):choose r r=1 := by
 induction r with
 | zero=>rfl
 | succ r ih=>simp [choose,ih,choose_above r (r+1) (by omega)]
theorem choose_pos (r k:Nat)(h:k≤r):0<choose r k := by
 induction r generalizing k with
 | zero=>
    have hz:k=0:=by omega
    subst k
    decide
 | succ r ih =>
   cases k with
   | zero=>simp [choose]
   | succ k=>
     simp only [choose]
     have hp:=ih k (by omega)
     omega
theorem nodes_at_least_one (r k:Nat):1≤nodes r k := by
 cases r with
 | zero=>exact Nat.le_refl 1
 | succ r=>cases k with
   | zero=>exact Nat.le_refl 1
   | succ k=>simp only [nodes];split <;> omega
theorem nodes_above (r k:Nat)(h:r<k):nodes r k=1 := by
 cases r with
 | zero=>rfl
 | succ r=>cases k with
   | zero=>omega
   | succ k=>simp [nodes,show ¬k+1≤r+1 by omega]
/-- Mathematic upper complete binary tree with stop at k=0 or impossible r<k.
For k≤r+1 its node count is exactly twice the Pascal leaf count less one. -/
theorem nodes_eq (r k:Nat)(h:k≤r+1):nodes r k=2*choose (r+1) k-1 := by
 induction r generalizing k with
 | zero =>
   have hh:k=0 ∨ k=1:=by omega
   rcases hh with rfl|rfl <;> decide
 | succ r ih=>
   cases k with
   | zero=>simp [nodes,choose]
   | succ k=>
      by_cases hk:k+1≤r+1
      · simp only [nodes,if_pos hk]
        change 1+nodes r k+nodes r (k+1)=2*(choose (r+1) k+choose (r+1) (k+1))-1
        rw [ih k (by omega),ih (k+1) (by omega)]
        have hp:=choose_pos (r+1) k (by omega)
        have hq:=choose_pos (r+1) (k+1) hk
        omega
      · have eq:k+1=r+2:=by omega
        rw [eq,choose_self,nodes_above _ _ (by omega)]
/-- Abstract reached recursion shape. A branch can be absent because earlier
mathematical validation or a successful witness stopped the search. -/
inductive Visits : Nat → Nat → Nat → Prop
 | stop (r k):Visits r k 1
 | skip {r k z} (h:0<k) (hk:k≤r+1) (s:Visits r k z):Visits (r+1) k (1+z)
 | take {r k z} (hk:k+1≤r+1) (s:Visits r k z):Visits (r+1) (k+1) (1+z)
 | both {r k a b} (hk:k+1≤r+1) (s:Visits r k a) (t:Visits r (k+1) b):Visits (r+1) (k+1) (1+a+b)
theorem visits_le {r k z:Nat}(h:Visits r k z):z≤nodes r k := by
 induction h with
 | stop=>exact nodes_at_least_one _ _
 | skip hp hk s ih =>
    rename_i r k z
    cases k with
    | zero=>omega
    | succ k=>simp [nodes,hk];omega
 | take hk s ih =>simp [nodes,hk];omega
 | both hk s t ih1 ih2 =>simp [nodes,hk];omega
#print axioms nodes_eq
#print axioms visits_le
end Tree667
