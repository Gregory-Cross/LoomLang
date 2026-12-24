import CodeEntry
import CodeClosure
namespace LoomE3.ShelfCode
open Invert CodeMath

theorem encVecInj {a b:List Nat} (h:encVec a=encVec b) : a=b := by
  induction a generalizing b with
  | nil => cases b <;> simp_all [encVec]
  | cons x xs ih =>
    cases b with
    | nil => simp [encVec] at h
    | cons y ys =>
      have hh : x=y ∧ List.map Value.nat xs=List.map Value.nat ys := by simpa [encVec] using h
      rw [hh.1,ih (b:=ys) (by simp [encVec,hh.2])]

theorem encMatInj {a b:List (List Nat)} (h:encMat a=encMat b) : a=b := by
  induction a generalizing b with
  | nil => cases b <;> simp_all [encMat]
  | cons x xs ih =>
    cases b with
    | nil => simp [encMat] at h
    | cons y ys =>
      have hh : encVec x=encVec y ∧ List.map encVec xs=List.map encVec ys := by simpa [encMat] using h
      rw [encVecInj hh.1,ih (b:=ys) (by simp [encMat,hh.2])]

theorem NoMeaningTuple {n d:Nat} {G:List (List Nat)} {wit lower:Value}
    (h : ¬(0<d ∧ (∀ r∈G,Good n r) ∧ (∃ w,rowSpan n G w ∧ weight w=d) ∧
      (∀ w,rowSpan n G w→0<weight w→d≤weight w))) :
    ¬OrdinaryMeaning (.tuple [.nat n,encMat G,.nat d,.nat 0,wit,lower]) := by
  rintro ⟨n',G',d',wit',lower',he,hd,hG,hw,hl⟩
  have he': n=n' ∧ encMat G=encMat G' ∧ d=d' ∧ wit=wit' ∧ lower=lower' := by
    simpa using he
  obtain ⟨rfl,hg,rfl,rfl,rfl⟩ := he'
  have hg' := encMatInj hg
  subst G'
  exact h ⟨hd,hG,hw,hl⟩

theorem counterFrom {P:Program} {x:Value}
    (bad:¬OrdinaryMeaning x)
    (h:(runFor P none 30000 (start x ⟨1000000,1000000⟩)).map Outcome.result=some (.returned yes)) :
    ¬(∀ v σ grant out,Runs P σ v grant out→out.result=.returned yes→OrdinaryMeaning v) := by
  intro hall
  generalize he : runFor P none 30000 (start x ⟨1000000,1000000⟩) = o at h
  cases o with
  | none => cases h
  | some o => exact bad (hall x none _ o (runFor_ends he) (Option.some.inj h))

#print axioms counterFrom
end LoomE3.ShelfCode
