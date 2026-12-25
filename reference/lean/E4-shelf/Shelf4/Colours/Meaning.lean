/-
The question in ordinary words, and why its evidence settles the number of colours. Nothing here speaks of Loom.
-/
namespace LoomE4.Colours

/-- Point i is joined to point j: digit j of row i is 1. -/
def Joined (rows : List Nat) (i j : Nat) : Prop := (rows[i]?.getD 0).testBit j = true

/-- The rows are a graph on the points 0 to n − 1: nobody is joined to himself, and i is joined to j as j to i. -/
def Graph (n : Nat) (rows : List Nat) : Prop :=
  rows.length = n ∧ (∀ i j, Joined rows i j → i < n ∧ j < n) ∧ (∀ i, ¬ Joined rows i i) ∧ ∀ i j, Joined rows i j → Joined rows j i

/-- f gives each point one of l colours, and joined points different ones. -/
def Colouring (n : Nat) (rows : List Nat) (l : Nat) (f : Nat → Nat) : Prop :=
  (∀ i, i < n → f i < l) ∧ ∀ i j, Joined rows i j → f i ≠ f j

/-- k colours are enough, and fewer are not. -/
def Least (n : Nat) (rows : List Nat) (k : Nat) : Prop :=
  (∃ f, Colouring n rows k f) ∧ ∀ l, l < k → ¬ ∃ f, Colouring n rows l f

/-- The evidence: the colours c, one for each point, and k points q in rising order, each two of them joined. -/
def Right (n k : Nat) (rows c q : List Nat) : Prop :=
  Graph n rows ∧ c.length = n ∧ Colouring n rows k (fun i => c[i]?.getD 0) ∧
  q.length = k ∧ (∀ a, a ∈ q → a < n) ∧ q.Pairwise fun a b => a < b ∧ Joined rows a b

/-- Points that are all joined need as many colours as they are. -/
theorem clique_needs {n l : Nat} {rows q : List Nat} {f : Nat → Nat} (hf : Colouring n rows l f)
    (hq : ∀ a, a ∈ q → a < n) (hp : q.Pairwise fun a b => a < b ∧ Joined rows a b) : q.length ≤ l := by
  have nodup : (q.map f).Nodup := by
    rw [List.Nodup, List.pairwise_map]
    exact hp.imp fun h => hf.2 _ _ h.2
  have inside : q.map f ⊆ List.range l := by
    intro x hx
    obtain ⟨a, ha, rfl⟩ := List.mem_map.1 hx
    exact List.mem_range.2 (hf.1 a (hq a ha))
  simpa using nodup.length_le_of_subset inside

theorem right_least {n k : Nat} {rows c q : List Nat} (h : Right n k rows c q) : Least n rows k := by
  obtain ⟨_, _, hc, hk, hq, hp⟩ := h
  refine ⟨⟨_, hc⟩, fun l hl ⟨f, hf⟩ => ?_⟩
  have := clique_needs hf hq hp
  omega

/-- There is such evidence exactly if some k points are all joined and k colours are enough. -/
theorem evidence_iff {n k : Nat} {rows : List Nat} (hg : Graph n rows) :
    (∃ c q, Right n k rows c q) ↔ (∃ f, Colouring n rows k f) ∧
      ∃ q : List Nat, q.length = k ∧ (∀ a, a ∈ q → a < n) ∧ q.Pairwise fun a b => a < b ∧ Joined rows a b := by
  constructor
  · rintro ⟨c, q, _, _, hc, hq⟩
    exact ⟨⟨_, hc⟩, q, hq⟩
  · rintro ⟨⟨f, hf⟩, q, hq⟩
    have look : ∀ i, i < n → (((List.range n).map f)[i]?).getD 0 = f i := by intro i hi; simp [hi]
    refine ⟨(List.range n).map f, q, hg, by simp, ⟨fun i hi => ?_, fun i j hj => ?_⟩, hq⟩
    · show (((List.range n).map f)[i]?).getD 0 < k
      rw [look i hi]; exact hf.1 i hi
    · show (((List.range n).map f)[i]?).getD 0 ≠ (((List.range n).map f)[j]?).getD 0
      obtain ⟨hi, hj'⟩ := hg.2.1 i j hj
      rw [look i hi, look j hj']; exact hf.2 i j hj

/-- Nevada and the five states around it: California, Oregon, Idaho, Utah, Arizona. Joined are states with a common border. -/
def nevada : List Nat := [62, 37, 11, 21, 41, 19]

end LoomE4.Colours
