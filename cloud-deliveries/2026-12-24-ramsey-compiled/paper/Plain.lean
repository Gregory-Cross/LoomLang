import RamseyThreshold
import Lower42
/-! The Ramsey number as in a textbook, with no bit rows: a graph on n points is any symmetric relation on Fin n
(its diagonal is never read). `Plain s t n`: every one has s points joined pairwise or t points apart pairwise. -/
namespace Plain
def Kind (n k : Nat) (R : Fin n → Fin n → Prop) : Prop :=
  ∃ f : Fin k → Fin n, (∀ a b, a ≠ b → f a ≠ f b) ∧ ∀ a b, a ≠ b → R (f a) (f b)
def Plain (s t n : Nat) : Prop :=
  ∀ J : Fin n → Fin n → Prop, (∀ a b, J a b → J b a) → Kind n s J ∨ Kind n t (fun a b => ¬ J a b)
def Least (s t r : Nat) : Prop := Plain s t r ∧ ∀ q, q < r → ¬ Plain s t q
open Ramsey612
/-- An injective choice of k points, sorted, is one of B's increasing lists. -/
theorem sorted_list (n : Nat) (P : Nat → Prop) : ∀ (k : Nat) (l : List Nat), l.length = k → l.Nodup → (∀ v ∈ l, v < n ∧ P v) →
    ∃ xs : List Nat, xs.length = k ∧ (∀ v ∈ xs, v ∈ l) ∧ xs.Pairwise (· < ·) := by
  intro k l hl hn _
  refine ⟨l.mergeSort (fun a b => decide (a ≤ b)), by simp [hl], fun v hv => by simpa using hv, ?_⟩
  have hs : (l.mergeSort (fun a b => decide (a ≤ b))).Pairwise (fun a b => decide (a ≤ b) = true) :=
    List.pairwise_mergeSort (by intro a b c h1 h2; simp at *; omega) (by intro a b; simp; omega) l
  have hd : (l.mergeSort (fun a b => decide (a ≤ b))).Nodup := (List.mergeSort_perm l _).nodup_iff.2 hn
  exact (hs.and hd).imp (by intro a b h; have := h.1; have := h.2; simp at *; omega)
theorem spoil_of_kind (rs : List Nat) (n k mode : Nat) (R : Fin n → Fin n → Prop)
    (h : ∀ a b : Fin n, a ≠ b → R a b → permitted rs mode a b = true) (hk : Kind n k R) : ∃ xs, Spoil n rs mode k xs := by
  obtain ⟨f, hi, hR⟩ := hk
  let l := (List.finRange k).map (fun a => (f a).val)
  have hn : l.Nodup := by
    refine List.pairwise_map.2 ((List.nodup_finRange k).imp ?_)
    intro a b hab he; exact hi a b hab (Fin.ext he)
  obtain ⟨xs, hx, hm, hp⟩ := sorted_list n (fun _ => True) k l (by simp [l]) hn (by intro v hv; simp [l] at hv; obtain ⟨a, rfl⟩ := hv; exact ⟨(f a).isLt, trivial⟩)
  refine ⟨xs, hx, ?_, ?_⟩
  · intro v hv; have := hm v hv; simp [l] at this; obtain ⟨a, rfl⟩ := this; exact (f a).isLt
  · refine List.Pairwise.imp_of_mem ?_ hp
    intro a b ha hb hab
    have h1 := hm a ha; have h2 := hm b hb; simp [l] at h1 h2
    obtain ⟨i, rfl⟩ := h1; obtain ⟨j, rfl⟩ := h2
    have hij : i ≠ j := by intro e; subst e; omega
    exact ⟨hab, h _ _ (hi i j hij) (hR i j hij)⟩
/-- The textbook property gives B's, so B's lower bound holds for the textbook number. -/
theorem property (s t n : Nat) (h : Plain s t n) : RamseyProperty s t n := by
  intro rs hg
  have hsym : ∀ a b : Fin n, adj rs a b = true → adj rs b a = true := by
    intro a b hab; rw [← (hg.2 a a.isLt).2.2 b b.isLt]; exact hab
  rcases h (fun a b => adj rs a b = true) hsym with hk | hk
  · exact Or.inl (spoil_of_kind rs n s 0 _ (by intro a b _ hr; simpa [permitted] using hr) hk)
  · exact Or.inr (spoil_of_kind rs n t 1 _ (by intro a b _ hr; simpa [permitted] using hr) hk)
theorem graph42 (n : Nat) (h : Plain 5 5 n) : 43 ≤ n := lower_bound rows42 42 5 5 n valid42 pure_bad42 (property 5 5 n h)
theorem ramsey55 (r : Nat) (h : Least 5 5 r) : 43 ≤ r := graph42 r h.1
#print axioms ramsey55
end Plain
