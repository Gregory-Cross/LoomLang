import PatternComplete652
namespace LoomE4.Document652
open LoomE4.Decode
set_option maxHeartbeats 5000000

theorem forM_walk661 {α : Type} (g : α → M Unit)
    (hg : ∀ a st sf, (g a).run st = .ok ((), sf) → st.walked ≤ sf.walked ∧ sf.walked ≤ walkBound)
    (xs : List α) (st sf : St) (hb : st.walked ≤ walkBound)
    (h : (xs.forM g).run st = .ok ((), sf)) :
    st.walked ≤ sf.walked ∧ sf.walked ≤ walkBound := by
  induction xs generalizing st sf with
  | nil =>
    simp [List.forM_nil] at h
    cases h
    exact ⟨Nat.le_refl _, hb⟩
  | cons a xs ih =>
    cases ha : (g a).run st with
    | error msg => simp [List.forM_cons, ha] at h
    | ok pair =>
      rcases pair with ⟨u,s1⟩
      cases u
      simp [List.forM_cons, ha] at h
      obtain ⟨h1,h2⟩ := hg a st s1 ha
      obtain ⟨h3,h4⟩ := ih s1 sf h2 h
      exact ⟨Nat.le_trans h1 h3,h4⟩

theorem forM_ground_walk661 (xs : List String) (st sf : St)
    (h : (xs.forM ground).run st = .ok ((),sf)) : sf.walked = st.walked := by
  induction xs generalizing st sf with
  | nil => simp [List.forM_nil] at h; cases h; rfl
  | cons a xs ih =>
    simp [List.forM_cons,ground] at h
    exact ih {st with grounds:=a::st.grounds} sf h

theorem roots_walk661 (fuel : Nat) (cx : Ctx) (root : String) (st sf : St)
    (h : (rootGroundsFuel fuel cx root).run st = .ok ((),sf)) :
    st.walked < sf.walked ∧ sf.walked ≤ walkBound := by
  induction fuel generalizing root st sf with
  | zero => simp [rootGroundsFuel,bad] at h
  | succ n ih =>
    simp [rootGroundsFuel] at h
    split at h
    · simp [bad] at h
    · rename_i hb
      have hbd : st.walked + 1 ≤ walkBound := by omega
      split at h
      · rename_i rs eq
        have h' : ({st with walked := st.walked+1} : St).walked ≤ sf.walked ∧ sf.walked ≤ walkBound :=
          forM_walk661 (rootGroundsFuel n cx) (fun a s t ha => let H := ih a s t ha; ⟨Nat.le_of_lt H.1,H.2⟩) rs _ _ hbd h
        change st.walked + 1 ≤ sf.walked ∧ sf.walked ≤ walkBound at h'
        exact ⟨by omega,h'.2⟩
      · rename_i c j p eq
        cases hgs : (forM (caseGrounds cx c j) ground).run {st with walked:=st.walked+1} with
        | error msg => simp [hgs] at h
        | ok pair =>
          rcases pair with ⟨u,s1⟩
          cases u
          simp [hgs] at h
          have h1 := forM_ground_walk661 (caseGrounds cx c j) {st with walked:=st.walked+1} s1 hgs
          change s1.walked = st.walked+1 at h1
          obtain ⟨h2,h3⟩ := ih p s1 sf h
          exact ⟨by omega,h3⟩
      · simp at h
        cases h
        exact ⟨by simp,hbd⟩

#print axioms forM_walk661
#print axioms forM_ground_walk661
#print axioms roots_walk661
end LoomE4.Document652
