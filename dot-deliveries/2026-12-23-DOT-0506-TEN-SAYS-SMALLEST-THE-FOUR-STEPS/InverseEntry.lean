import JoinRows
import BadEntry
open LoomE3 Shelf10 Pell495 Pell501 BadEntry506 JoinRows506
namespace InverseEntry506

theorem positiveEntryNecessary (d a0 x y : Nat) (rs : List Pell501.Row) (actualPrice : Pair)
    (observed : Returns shelf (inputV d a0 x y rs) (.case ⟨"pell",3⟩ 0 .empty) actualPrice) :
    floorBound d a0 ∧ 0<a0 ∧ 0<rs.length := by
  by_cases hbad : a0=0 ∨ d≤a0*a0 ∨ (a0+1)*(a0+1)≤d ∨ rs.length=0
  · have hb : a0=0 ∨ d≤a0*a0 ∨ (a0+1)*(a0+1)≤d ∨ (rs.map pv).length=0 := by simpa using hbad
    obtain ⟨p,hp⟩ := badEntry d x y a0 (rs.map pv) hb
    have hret := program_returns_whole (d:=mainDef) rfl rfl hp
    have hret' : Returns shelf (inputV d a0 x y rs) (.case truth 0 .empty) (entryQuote.price+p) := hret
    have hv := (Returns.unique hret' observed).1
    exact False.elim (by simp [truth] at hv)
  · exact ⟨⟨by omega,by omega⟩,by omega,by omega⟩

theorem smallestFromObservedRows (d a0 x y : Nat) (rs : List Pell501.Row) (actualPrice : Pair)
    (observed : Returns shelf (inputV d a0 x y rs) (.case ⟨"pell",3⟩ 0 .empty) actualPrice)
    (rowInversion : Returns shelf (inputV d a0 x y rs) (.case ⟨"pell",3⟩ 0 .empty) actualPrice →
      checkedRows d a0 (Pell495.start a0) rs) :
    0<x ∧ 0<y ∧ x*x=d*y*y+1 ∧
      ∀ X Y : Nat, 0<Y → X*X=d*Y*Y+1 → y≤Y ∧ x≤X := by
  have h := positiveEntryNecessary d a0 x y rs actualPrice observed
  exact smallestFromObserved d a0 x y rs actualPrice observed (fun ho=>⟨h.1,rowInversion ho⟩)

#print axioms positiveEntryNecessary
#print axioms smallestFromObservedRows
end InverseEntry506
