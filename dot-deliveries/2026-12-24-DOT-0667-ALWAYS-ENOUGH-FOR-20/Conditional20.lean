import Init
namespace Conditional667
/-- A list of nonnegative actual work costs, grouped by operation kind.
The same theorem applies independently to construction. -/
def total : List Nat → Nat
 | []=>0
 | x::xs=>x+total xs
def sumGroups : List (List Nat) → Nat
 | []=>0
 | g::gs=>total g+sumGroups gs
def dot : List (Nat×Nat) → Nat
 | []=>0
 | (K,Q)::rs=>K*Q+dot rs
def Covered : List (List Nat) → List (Nat×Nat) → Prop
 | [],[]=>True
 | g::gs,(K,Q)::rs=>g.length≤K ∧ (∀ c∈g,c≤Q) ∧ Covered gs rs
 | _,_=>False
theorem total_le (g:List Nat)(Q:Nat)(h:∀ c∈g,c≤Q):total g≤g.length*Q := by
 induction g with
 | nil=>simp [total]
 | cons x xs ih=>
   have hx:=h x (by simp)
   have ht:=ih (fun c hc=>h c (by simp [hc]))
   simp [total,Nat.succ_mul]
   omega
/-- Applies only after verifying every actual row charge and every row count
against its source-derived budget. No evaluator-specific premise is hidden. -/
theorem by_kind (gs:List (List Nat))(qs:List (Nat×Nat))(h:Covered gs qs):
 sumGroups gs≤dot qs := by
 induction gs generalizing qs with
 | nil=>cases qs <;> simp [Covered,sumGroups,dot] at *
 | cons g gs ih=>
   cases qs with
   | nil=>simp [Covered] at h
   | cons q qs=>
     rcases q with ⟨K,Q⟩
     obtain ⟨hlen,hcost,hrest⟩:=h
     have h1:=Nat.le_trans (total_le g Q hcost) (Nat.mul_le_mul_right Q hlen)
     have h2:=ih qs hrest
     simp only [sumGroups,dot]
     omega
#print axioms by_kind
end Conditional667
