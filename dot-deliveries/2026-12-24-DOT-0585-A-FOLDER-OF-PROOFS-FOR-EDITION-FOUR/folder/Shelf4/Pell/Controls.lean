import Shelf4.Pell.Bridge
namespace LoomE4.Pell576
open LoomE3.Pell LoomE3.Pell501
set_option maxRecDepth 100000
set_option maxHeartbeats 2000000
set_option linter.unusedSimpArgs false
theorem pv_inj : Function.Injective pv := by
  intro r s h
  rcases r with ⟨m,z,a⟩
  rcases s with ⟨M,Z,A⟩
  simpa [pv] using h
theorem typed_iff (d a0 x y:Nat) (rs:List LoomE3.Pell501.Row) :
    program.value program.entry [inputV d a0 x y rs]=some yes ↔
    0<a0 ∧ floorBound d a0 ∧ checkedRows d a0 (LoomE3.Pell.start a0) rs ∧ answer d a0 rs.length=(x,y) := by
  rw [positive_iff]
  constructor
  · rintro ⟨D,A,X,Y,RS,hv,h₁,h₂,h₃,h₄⟩
    simp only [inputV,Value.tuple.injEq,List.cons.injEq,Value.nat.injEq,true_and] at hv
    obtain ⟨rfl,rfl,rfl,rfl,he⟩:=hv
    have hh : rs=RS := by
      have inj : ∀ (u v:List LoomE3.Pell501.Row), u.map pv=v.map pv → u=v := by
        intro u
        induction u with
        | nil => intro v hv; cases v <;> simp_all
        | cons r u ih =>
          intro v hv
          cases v with
          | nil => simp at hv
          | cons s v =>
            simp only [List.map_cons,List.cons.injEq] at hv ⊢
            exact ⟨pv_inj hv.1,ih _ hv.2⟩
      exact inj rs RS he.1
    subst RS
    exact ⟨h₁,h₂,h₃,h₄⟩
  · rintro ⟨h₁,h₂,h₃,h₄⟩
    exact ⟨d,a0,x,y,rs,rfl,h₁,h₂,h₃,h₄⟩
-- Healthy, strict arithmetic controls and false statement controls.
example : program.value program.entry [inputV 2 1 3 2 [(1,1,2)]]=some yes := by
  rw [typed_iff]
  simp [floorBound,checkedRows,rowOK,answer,state,LoomE3.Pell.start,next] <;> decide +kernel
example : program.value program.entry [inputV 2 1 17 12 [(1,1,2)]]≠some yes := by
  rw [ne_eq,typed_iff]
  simp [floorBound,checkedRows,rowOK,answer,state,LoomE3.Pell.start,next] <;> decide +kernel
example : program.value program.entry [inputV 4 2 0 0 [(2,1,4)]]≠some yes := by
  rw [ne_eq,typed_iff]
  simp [floorBound,checkedRows,rowOK,answer,state,LoomE3.Pell.start,next] <;> decide +kernel
example : program.value program.entry [inputV 0 0 1 1 [(0,1,0)]]≠some yes := by
  rw [ne_eq,typed_iff]
  simp [floorBound,checkedRows,rowOK,answer,state,LoomE3.Pell.start,next] <;> decide +kernel
example : program.value program.entry [inputV 2 1 3 2 [(1,1,2),(1,1,2)]]≠some yes := by
  rw [ne_eq,typed_iff]
  simp [floorBound,checkedRows,rowOK,answer,state,LoomE3.Pell.start,next] <;> decide +kernel
-- Odd period must be doubled: (1,1) gives -1 Pell, not the plus solution.
example : program.value program.entry [inputV 2 1 1 1 [(1,1,2)]]≠some yes := by
  rw [ne_eq,typed_iff]
  simp [floorBound,checkedRows,rowOK,answer,state,LoomE3.Pell.start,next] <;> decide +kernel
-- Statement mutation: allowing zero Y destroys minimality even for a proved yes.
example : ¬ (∀ X Y:Nat, X*X=2*Y*Y+1 → 2≤Y ∧ 3≤X) := by
  intro h
  have hp:=h 1 0 (by decide)
  omega
-- Nonempty certificate and strict root are both necessary for the stated domain.
example : ¬ checkedRows 2 1 (LoomE3.Pell.start 1) [] := by simp [checkedRows]
example : ¬ floorBound 1 1 := by simp [floorBound]
-- An arbitrary content input with malformed row is not positive.
example : program.value program.entry [.tuple [.nat 2,.nat 3,.nat 2,.nat 0,.nat 1,.tuple [.nat 1]]]≠some yes := by
  intro h
  obtain ⟨d,a0,x,y,rs,hv,_,_,_,_⟩:=(positive_iff _).1 h
  cases rs <;> simp [inputV,pv] at hv
-- Mode 1 returns a different tag, never positive.
example : program.value program.entry [.tuple [.nat 2,.nat 1,.nat 1,.nat 1,.nat 1,.tuple [pv (1,1,2)]]]≠some yes := by
  intro h
  obtain ⟨d,a0,x,y,rs,hv,_,_,_,_⟩:=(positive_iff _).1 h
  simp [inputV] at hv
#print axioms typed_iff
end LoomE4.Pell576
