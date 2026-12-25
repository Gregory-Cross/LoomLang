import Init
set_option linter.all false
set_option linter.deprecated false
namespace Colour626
def Proper (n k : Nat) (edge : Nat → Nat → Bool) (c : Nat → Nat) : Prop :=
  (∀ i, i<n → c i<k) ∧
  (∀ i j, i<n → j<n → edge i j=true → c i≠c j)
def Clique (n k : Nat) (edge : Nat → Nat → Bool) (q : List Nat) : Prop :=
  q.length=k ∧ (∀ i ∈ q, i<n) ∧ q.Pairwise (fun i j => i<j ∧ edge i j=true)
def Cert (n k : Nat) (edge : Nat → Nat → Bool) (c : Nat → Nat) (q : List Nat) : Prop :=
  Proper n k edge c ∧ Clique n k edge q
theorem lower {n k l : Nat} {edge : Nat → Nat → Bool} {q : List Nat}
    (hq : Clique n k edge q) {f : Nat → Nat} (hf : Proper n l edge f) : k≤l := by
  have aux : ∀ xs : List Nat, (∀ i ∈ xs, i<n) →
      xs.Pairwise (fun i j => i<j ∧ edge i j=true) → (xs.map f).Nodup := by
    intro xs
    induction xs with
    | nil => simp
    | cons a xs ih =>
      intro hmem hpair
      rw [List.pairwise_cons] at hpair
      simp only [List.map_cons, List.nodup_cons]
      constructor
      · intro ha
        obtain ⟨b,hb,he⟩ := List.mem_map.mp ha
        exact hf.2 a b (hmem a (by simp)) (hmem b (by simp [hb]))
          (hpair.1 b hb).2 he.symm
      · exact ih (fun i hi => hmem i (by simp [hi])) hpair.2
  have hp := aux q hq.2.1 hq.2.2
  have hs : q.map f ⊆ List.range l := by
    intro x hx
    obtain ⟨i,hi,rfl⟩ := List.mem_map.mp hx
    exact List.mem_range.mpr (hf.1 i (hq.2.1 i hi))
  have h := hp.length_le_of_subset hs
  simpa [hq.1] using h

theorem tight {n k : Nat} {edge : Nat → Nat → Bool} {c : Nat → Nat} {q : List Nat}
    (h : Cert n k edge c q) :
    (∃ f, Proper n k edge f) ∧ ∀ l < k, ¬ ∃ f, Proper n l edge f := by
  refine ⟨⟨c,h.1⟩, ?_⟩
  intro l hl ⟨f,hf⟩
  have hh := lower h.2 hf
  omega
end Colour626

namespace Colour626
def ColourCheck (n k : Nat) (edge : Nat → Nat → Bool) (c : Nat → Nat) : Bool :=
 (List.range n).all (fun i => c i < k) &&
 (List.range n).all (fun i => (List.range n).all (fun j => !edge i j || decide (c i ≠ c j)))
def pairCheck (edge : Nat → Nat → Bool) : List Nat → Bool
 | [] => true
 | a::as => as.all (fun b => decide (a<b) && edge a b) && pairCheck edge as
theorem pair_iff (edge : Nat → Nat → Bool) (q : List Nat) :
 pairCheck edge q=true ↔ q.Pairwise (fun i j => i<j ∧ edge i j=true) := by
 induction q with
 | nil => simp [pairCheck]
 | cons a as ih => simp [pairCheck,List.all_eq_true,ih,List.pairwise_cons]
def CliqueCheck (n k : Nat) (edge : Nat → Nat → Bool) (q : List Nat) : Bool :=
 decide (q.length=k) &&
 q.all (fun i => i<n) &&
 pairCheck edge q
theorem colour_iff (n k : Nat) (edge : Nat → Nat → Bool) (c : Nat → Nat) :
 ColourCheck n k edge c = true ↔ Proper n k edge c := by
 simp [ColourCheck,Proper,List.all_eq_true]
 intro h
 constructor
 · intro h i j hi hj he; rcases h i hi j hj with hbad|hne
   · simp [he] at hbad
   · exact hne
 · intro h i hi j hj; cases he : edge i j
   · exact Or.inl rfl
   · exact Or.inr (h i j hi hj he)
theorem clique_iff (n k : Nat) (edge : Nat → Nat → Bool) (q : List Nat) :
 CliqueCheck n k edge q=true ↔ Clique n k edge q := by
 simp [CliqueCheck,Clique,List.all_eq_true,pair_iff,and_assoc]
theorem checker_iff (n k : Nat) (edge : Nat → Nat → Bool) (c : Nat → Nat) (q : List Nat) :
 (ColourCheck n k edge c && CliqueCheck n k edge q)=true ↔ Cert n k edge c q := by
 simp [colour_iff,clique_iff,Cert]
end Colour626
