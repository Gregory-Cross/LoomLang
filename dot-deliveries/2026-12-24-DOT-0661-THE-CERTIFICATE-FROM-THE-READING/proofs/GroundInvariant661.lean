import PatternComplete652
namespace LoomE4.Document652
open LoomE4.Decode
set_option maxHeartbeats 4000000
theorem forM_seen661 {α:Type} (g:α→M Unit)
  (hg:∀ a st sf,(g a).run st=.ok ((),sf) → sf.seen=st.seen)
  (xs:List α)(st sf:St)(h:(xs.forM g).run st=.ok ((),sf)) : sf.seen=st.seen := by
  induction xs generalizing st sf with
  | nil=>simp [List.forM_nil] at h; rcases h with rfl; rfl
  | cons a xs ih=>
    cases ha:(g a).run st with
    | error msg=>simp [List.forM_cons,ha] at h
    | ok pair=>
      rcases pair with ⟨u,s1⟩
      cases u
      simp [List.forM_cons,ha] at h
      exact (ih s1 sf h).trans (hg a st s1 ha)

theorem ground_seen661 (cause:String)(st sf:St)(h:(ground cause).run st=.ok ((),sf)) : sf.seen=st.seen := by
  simp [ground] at h
  cases h;rfl
theorem tag_seen661 (cx:Ctx)(n:String)(j:Nat)(u r:String)(st sf:St)(c:Choice)
  (h:(tag cx n j u r).run st=.ok (c,sf)):sf.seen=st.seen:=by
  simp only [tag] at h
  split at h
  · simp [ground] at h; rcases h with ⟨_,rfl⟩;rfl
  · simp at h; rcases h with ⟨_,rfl⟩;rfl
  · split at h
    · simp [ground] at h;rcases h with ⟨_,rfl⟩;rfl
    · simp at h;rcases h with ⟨_,rfl⟩;rfl

theorem roots_seen661 (fuel:Nat)(cx:Ctx)(root:String)(st sf:St)
  (h:(rootGroundsFuel fuel cx root).run st=.ok ((),sf)):sf.seen=st.seen:=by
  induction fuel generalizing root st sf with
  | zero=>simp [rootGroundsFuel,bad] at h
  | succ n ih=>
    simp [rootGroundsFuel] at h
    split at h
    · simp [bad] at h
    · split at h
      · rename_i rs eq
        exact forM_seen661 (rootGroundsFuel n cx) ih rs {st with walked:=st.walked+1} sf h
      · rename_i c j p eq
        cases hgs:(forM (caseGrounds cx c j) ground).run {st with walked:=st.walked+1} with
        | error msg=>simp [hgs] at h
        | ok pair=>
          rcases pair with ⟨u,s1⟩
          cases u
          simp [hgs] at h
          exact (ih p s1 sf h).trans (forM_seen661 ground ground_seen661 (caseGrounds cx c j) {st with walked:=st.walked+1} s1 hgs)
      · simp at h;cases h;rfl
#print axioms forM_seen661
#print axioms tag_seen661
#print axioms roots_seen661
end LoomE4.Document652
