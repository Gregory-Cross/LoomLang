import RootBudget661
namespace LoomE4.Document652
open LoomE4.Decode
set_option maxHeartbeats 5000000

theorem forM_recover661 {α : Type} (g g' : α → M Unit)
    (hg : ∀ a st sf, (g a).run st = .ok ((), sf) → st.walked ≤ sf.walked ∧ sf.walked ≤ walkBound)
    (k : Nat)
    (hr : ∀ a st sf, (g a).run st = .ok ((), sf) → sf.walked - st.walked ≤ k → (g' a).run st = .ok ((),sf))
    (xs : List α) (st sf : St) (hb : st.walked ≤ walkBound)
    (h : (xs.forM g).run st = .ok ((),sf)) (hd : sf.walked - st.walked ≤ k) :
    (xs.forM g').run st = .ok ((),sf) := by
  induction xs generalizing st sf with
  | nil => simp [List.forM_nil] at h ⊢; exact h
  | cons a xs ih =>
    cases ha : (g a).run st with
    | error msg => simp [List.forM_cons,ha] at h
    | ok pair =>
      rcases pair with ⟨u,s1⟩; cases u
      simp [List.forM_cons,ha] at h
      obtain ⟨h1,h2⟩ := hg a st s1 ha
      obtain ⟨h3,h4⟩ := forM_walk661 g hg xs s1 sf h2 h
      have ha' := hr a st s1 ha (by omega)
      have ht := ih s1 sf h2 h (by omega)
      simpa [List.forM_cons,ha'] using ht

theorem roots_recover661 (fuel : Nat) (cx : Ctx) (root : String) (st sf : St)
    (h : (rootGroundsFuel fuel cx root).run st = .ok ((),sf))
    (f' : Nat) (hd : sf.walked - st.walked ≤ f') :
    (rootGroundsFuel f' cx root).run st = .ok ((),sf) := by
  induction fuel generalizing root st sf f' with
  | zero => simp [rootGroundsFuel,bad] at h
  | succ n ih =>
    have hw := roots_walk661 (n+1) cx root st sf h
    cases f' with
    | zero => omega
    | succ f =>
      have hbd : st.walked + 1 ≤ walkBound := by omega
      have hb : ¬walkBound < st.walked + 1 := by omega
      have hdelta : sf.walked - (st.walked+1) ≤ f := by omega
      cases hlook : cx.pool.lookup root with
      | none =>
        simp [rootGroundsFuel,hb,hlook] at h ⊢
        exact h
      | some ent =>
        cases ent with
        | nat m =>
          simp [rootGroundsFuel,hb,hlook] at h ⊢
          exact h
        | tuple rs =>
          simp [rootGroundsFuel,hb,hlook] at h ⊢
          exact forM_recover661 (rootGroundsFuel n cx) (rootGroundsFuel f cx)
            (fun a s t ha => let H := roots_walk661 n cx a s t ha; ⟨Nat.le_of_lt H.1,H.2⟩) f
            (fun a s t ha hdiff => ih a s t ha f hdiff)
            rs {st with walked:=st.walked+1} sf hbd h hdelta
        | case c j p =>
          simp [rootGroundsFuel,hb,hlook] at h ⊢
          cases hgs : (forM (caseGrounds cx c j) ground).run {st with walked:=st.walked+1} with
          | error msg => simp [hgs] at h
          | ok pair =>
            rcases pair with ⟨u,s1⟩; cases u
            simp [hgs] at h ⊢
            have h1 := forM_ground_walk661 (caseGrounds cx c j) {st with walked:=st.walked+1} s1 hgs
            change s1.walked = st.walked+1 at h1
            exact ih p s1 sf h f (by omega)

#print axioms forM_recover661
#print axioms roots_recover661
end LoomE4.Document652
