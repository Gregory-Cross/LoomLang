import Shelf4.Graph.FortyTwo
/-! What the answers of program 20 say, with "joined" and "apart" in place of the program's modes 0 and 1. -/
namespace LoomE4.ShelfGraph
open RamseyMath

/-- `xs` names k of the points below n, in rising order, each two of them joined. -/
def Joined (n k : Nat) (rs xs : List Nat) : Prop := xs.length = k ∧ (∀ v ∈ xs, v < n) ∧ xs.Pairwise fun a b => a < b ∧ adj rs a b = true
/-- The same, and no two of them joined. -/
def Apart (n k : Nat) (rs xs : List Nat) : Prop := xs.length = k ∧ (∀ v ∈ xs, v < n) ∧ xs.Pairwise fun a b => a < b ∧ adj rs a b = false

theorem joined_iff {n k rs xs} : Spoil n rs 0 k xs ↔ Joined n k rs xs := by simp [Spoil, Joined, permitted]
theorem apart_iff {n k rs xs} : Spoil n rs 1 k xs ↔ Apart n k rs xs := by simp [Spoil, Apart, permitted]

/-- Every run, with any allowance and schedule: a yes is right, and a set of points that it names is one. -/
theorem graphRun {σ v k o a} (h : Runs program σ v k o) (hr : o.result = .returned a) (ha : IsAnswer a) :
    ∃ n s t rs, v = input n s t rs ∧ 0 < s ∧ 0 < t ∧ Graph n rs ∧
      (a = yes → (¬ ∃ xs, Joined n s rs xs) ∧ ¬ ∃ xs, Apart n t rs xs) ∧
      (∀ w, a = found 0 w → ∃ xs, Joined n s rs xs ∧ w = maskOf xs) ∧
      (∀ w, a = found 1 w → ∃ xs, Apart n t rs xs ∧ w = maskOf xs) := by
  obtain ⟨n, s, t, rs, hv, hs, ht, hg, h0, h1, h2⟩ := run_answer h hr ha
  simp only [Bad, joined_iff, apart_iff] at h0 h1 h2
  exact ⟨n, s, t, rs, hv, hs, ht, hg, fun e => (h0 e).1, h1, h2⟩

/-- A graph with neither gets the yes, at some price; every other graph gets a set of points. -/
theorem graphReturns (n s t : Nat) (rs : List Nat) (hg : Graph n rs) (hs : 0 < s) (ht : 0 < t) :
    ∃ a p, Returns program (input n s t rs) a p ∧ IsAnswer a ∧ (a = yes ↔ (¬ ∃ xs, Joined n s rs xs) ∧ ¬ ∃ xs, Apart n t rs xs) := by
  obtain ⟨p, h⟩ := typed_returns n s t rs hg hs ht
  refine ⟨_, p, h, ?_, ?_⟩
  · unfold answer; split
    · split
      · exact .inl rfl
      · exact .inr ⟨1, _, Nat.le_refl _, rfl⟩
    · exact .inr ⟨0, _, by decide, rfl⟩
  · constructor
    · intro e; simpa only [Bad, joined_iff, apart_iff] using (answer_sound n s t rs).1 e
    · rintro ⟨hj, hp⟩
      have r0 : redSearch n s rs = 0 := (no_spoiler rs n 0 s).2 (by simpa only [joined_iff] using hj)
      have b0 : blueSearch n t rs = 0 := (no_spoiler rs n 1 t).2 (by simpa only [apart_iff] using hp)
      simp [answer, r0, b0]
end LoomE4.ShelfGraph
