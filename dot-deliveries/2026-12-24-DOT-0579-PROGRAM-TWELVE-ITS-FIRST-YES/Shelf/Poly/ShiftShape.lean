import Shelf.Poly.EisenDiv
namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12
set_option linter.unusedSimpArgs false

theorem scaleOne (as : List Int) : scaleP 1 as=as := by
  induction as with
  | nil => rfl
  | cons a as ih => simp [scaleP,ih]

theorem consP_zero_nil : consP 0 []=[] := rfl

theorem addLonger (a b : List Int) (h : a.length < b.length) :
    (addP a b).length=b.length ∧ (addP a b).getLastD 0=b.getLastD 0 := by
  induction a generalizing b with
  | nil => simp [addP]
  | cons x xs ih =>
    cases b with
    | nil => simp at h
    | cons y ys =>
      have hl : xs.length < ys.length := by simpa using h
      obtain ⟨h1,h2⟩ := ih ys hl
      have hne : addP xs ys ≠ [] := by intro hh; rw [hh] at h1; simp at h1; omega
      have hys : ys ≠ [] := by intro hh; simp [hh] at hl
      cases hb : addP xs ys with
      | nil => contradiction
      | cons z zs =>
        cases ys with
        | nil => contradiction
        | cons t ts =>
          simp [addP,consP,hb] at *
          exact ⟨h1,h2⟩

theorem mulOne (as : List Int) : mulP [1] as=as := by
  cases as with
  | nil => rfl
  | cons a as => simp [mulP,scaleOne,consP,addP]

theorem mulXOne (as : List Int) (h : as ≠ []) : mulP [1,1] as=addP as (0::as) := by
  cases as with
  | nil => contradiction
  | cons a as =>
    change addP (scaleP 1 (a::as)) (consP 0 (mulP [1] (a::as)))=_
    simp [scaleOne,mulOne,consP]

theorem shiftShape (as : List Int) (h : as.getLastD 0=1) :
    (shiftP as).length=as.length ∧ (shiftP as).getLastD 0=1 := by
  induction as with
  | nil => simp at h
  | cons a as ih =>
    cases as with
    | nil =>
      have ha : a=1 := by simpa using h
      subst a
      decide
    | cons b bs =>
      have ht : (b::bs).getLastD 0=1 := by simpa using h
      obtain ⟨hl,hm⟩ := ih ht
      have hn : shiftP (b::bs) ≠ [] := by intro he; simp [he] at hl
      rw [shiftP,mulXOne _ hn]
      obtain ⟨l1,m1⟩ := addLonger (shiftP (b::bs)) (0::shiftP (b::bs)) (by simp)
      have hcons : (consP a []).length < (addP (shiftP (b::bs)) (0 :: shiftP (b::bs))).length := by
        rw [l1]; simp only [List.length_cons,hl]
        by_cases ha:a=0 <;> simp [consP,ha]
      obtain ⟨l2,m2⟩ := addLonger (consP a []) _ hcons
      rw [l2,l1,m2,m1]
      cases hs:shiftP (b::bs) with
      | nil => contradiction
      | cons x xs =>
        simp [hs] at *
        exact ⟨hl,hm⟩

theorem shiftedShape (as : List Int) (s : Nat) (h : as.getLastD 0=1) :
    (shifted as s).length=as.length ∧ (shifted as s).getLastD 0=1 := by
  unfold shifted
  split
  · exact ⟨rfl,h⟩
  · exact shiftShape as h

#print axioms shiftShape
end LoomE3.Poly12.IntList
