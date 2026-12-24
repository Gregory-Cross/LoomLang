import Init

namespace GraphEdits

variable {V T : Type}
abbrev Edge (V : Type) := V → V → Prop
abbrev Live (V : Type) := V → Prop

def Clique (E : Edge V) (xs : List V) : Prop :=
  ∀ x ∈ xs, ∀ y ∈ xs, x ≠ y → E x y

def KSet (k : Nat) (xs : List V) : Prop :=
  xs.Nodup ∧ xs.length = k

def LiveSet (live : Live V) (xs : List V) : Prop :=
  ∀ x ∈ xs, live x

def SameMembers (xs ys : List V) : Prop :=
  ∀ x, x ∈ xs ↔ x ∈ ys

def Catalogue (reps : List (List V)) (rotate : T → V → V)
    (xs : List V) : Prop :=
  ∃ A ∈ reps, ∃ t, SameMembers xs (A.map (rotate t))

def Unremoved (B F : Edge V) (xs : List V) : Prop :=
  ∀ x ∈ xs, ∀ y ∈ xs, x ≠ y → B x y → F x y

def Added (B F : Edge V) (u v : V) : Prop :=
  u ≠ v ∧ ¬ B u v ∧ F u v

def Residual (xs : List V) (u v x : V) : Prop :=
  x ∈ xs ∧ x ≠ u ∧ x ≠ v

-- The residual pairwise test never retests an edge incident to u or v.
def AdditionRoute (B F : Edge V) (xs : List V) : Prop :=
  ∃ u ∈ xs, ∃ v ∈ xs, Added B F u v ∧
    (∀ x, Residual xs u v x → F u x ∧ F v x) ∧
    (∀ x y, Residual xs u v x → Residual xs u v y → x ≠ y → F x y)

def SurvivorRoute (B F : Edge V) (reps : List (List V))
    (rotate : T → V → V) (xs : List V) : Prop :=
  Catalogue reps rotate xs ∧ Unremoved B F xs

-- Completeness of the retained-orbit catalogue is a hypothesis; it can be
-- discharged separately by the finite anchored enumeration and translation.
-- Soundness of the catalogue is an independent hypothesis.
theorem clique_routes_iff
    (B F : Edge V) (live : Live V) (k : Nat)
    (reps : List (List V)) (rotate : T → V → V)
    (symm : ∀ x y, F x y → F y x)
    (catalogueComplete : ∀ xs, KSet k xs → Clique B xs → Catalogue reps rotate xs)
    (catalogueSound : ∀ xs, KSet k xs → Catalogue reps rotate xs → Clique B xs)
    (xs : List V) :
    (KSet k xs ∧ LiveSet live xs ∧ Clique F xs) ↔
    (KSet k xs ∧ LiveSet live xs ∧
      (SurvivorRoute B F reps rotate xs ∨ AdditionRoute B F xs)) := by
  classical
  constructor
  · rintro ⟨hk, hl, hf⟩
    refine ⟨hk, hl, ?_⟩
    by_cases hb : Clique B xs
    · exact Or.inl ⟨catalogueComplete xs hk hb,
        fun x hx y hy hxy _ => hf x hx y hy hxy⟩
    · have hnew : ∃ u ∈ xs, ∃ v ∈ xs, u ≠ v ∧ ¬ B u v := by
        apply Classical.byContradiction
        intro hn
        apply hb
        intro x hx y hy hxy
        apply Classical.byContradiction
        intro hno
        exact hn ⟨x, hx, y, hy, hxy, hno⟩
      obtain ⟨u, hu, v, hv, huv, hnot⟩ := hnew
      refine Or.inr ⟨u, hu, v, hv, ⟨huv, hnot, hf u hu v hv huv⟩, ?_, ?_⟩
      · intro x hx
        exact ⟨hf u hu x hx.1 (Ne.symm hx.2.1),
               hf v hv x hx.1 (Ne.symm hx.2.2)⟩
      · intro x y hx hy hxy
        exact hf x hx.1 y hy.1 hxy
  · rintro ⟨hk, hl, hr⟩
    refine ⟨hk, hl, ?_⟩
    rcases hr with ⟨hc, hs⟩ | ⟨u, hu, v, hv, ⟨huv, _, huvF⟩, hn, hc⟩
    · intro x hx y hy hxy
      exact hs x hx y hy hxy (catalogueSound xs hk hc x hx y hy hxy)
    · intro x hx y hy hxy
      by_cases hxu : x = u
      · subst x
        by_cases hyv : y = v
        · subst y
          exact huvF
        · exact (hn y ⟨hy, Ne.symm hxy, hyv⟩).1
      · by_cases hxv : x = v
        · subst x
          by_cases hyu : y = u
          · subst y
            exact symm u v huvF
          · exact (hn y ⟨hy, hyu, Ne.symm hxy⟩).2
        · by_cases hyu : y = u
          · subst y
            exact symm u x (hn x ⟨hx, hxu, hxv⟩).1
          · by_cases hyv : y = v
            · subst y
              exact symm v x (hn x ⟨hx, hxu, hxv⟩).2
            · exact hc x y ⟨hx, hxu, hxv⟩ ⟨hy, hyu, hyv⟩ hxy

-- Existential consequence: no final clique iff neither route yields one.
theorem no_clique_iff_no_routes
    (B F : Edge V) (live : Live V) (k : Nat)
    (reps : List (List V)) (rotate : T → V → V)
    (symm : ∀ x y, F x y → F y x)
    (catalogueComplete : ∀ xs, KSet k xs → Clique B xs → Catalogue reps rotate xs)
    (catalogueSound : ∀ xs, KSet k xs → Catalogue reps rotate xs → Clique B xs) :
    (¬ ∃ xs, KSet k xs ∧ LiveSet live xs ∧ Clique F xs) ↔
    (¬ ∃ xs, KSet k xs ∧ LiveSet live xs ∧
      (SurvivorRoute B F reps rotate xs ∨ AdditionRoute B F xs)) := by
  constructor
  · intro h ⟨xs, hx⟩
    exact h ⟨xs, (clique_routes_iff B F live k reps rotate symm catalogueComplete catalogueSound xs).mpr hx⟩
  · intro h ⟨xs, hx⟩
    exact h ⟨xs, (clique_routes_iff B F live k reps rotate symm catalogueComplete catalogueSound xs).mp hx⟩

-- The two distinct marked endpoints can be removed, leaving exactly k-2
-- distinct vertices, with precisely the residual membership test.
theorem residual_count [BEq V] [LawfulBEq V]
    (k : Nat) (xs : List V) (hk : KSet k xs)
    (u v : V) (hu : u ∈ xs) (hv : v ∈ xs) (huv : u ≠ v) :
    KSet (k - 2) ((xs.erase u).erase v) ∧
      (∀ x, x ∈ (xs.erase u).erase v ↔ Residual xs u v x) := by
  have hnv : v ∈ xs.erase u :=
    (hk.1.mem_erase_iff).mpr ⟨Ne.symm huv, hv⟩
  have hnd : (xs.erase u).Nodup := hk.1.erase u
  refine ⟨⟨hnd.erase v, ?_⟩, ?_⟩
  · rw [List.length_erase_of_mem hnv, List.length_erase_of_mem hu, hk.2]
    omega
  · intro x
    rw [hnd.mem_erase_iff, hk.1.mem_erase_iff]
    unfold Residual
    constructor
    · intro ⟨hxv, hxu, hx⟩
      exact ⟨hx, hxu, hxv⟩
    · intro ⟨hx, hxu, hxv⟩
      exact ⟨hxv, hxu, hx⟩

-- A found residual clique can be assembled with the added edge.
theorem added_witness_assemble (B F : Edge V) (live : Live V)
    (k : Nat) (hk2 : 2 ≤ k) (u v : V) (ys : List V)
    (ha : Added B F u v)
    (hk : KSet (k - 2) ys)
    (hu : live u) (hv : live v) (hl : LiveSet live ys)
    (hnu : u ∉ ys) (hnv : v ∉ ys)
    (hn : ∀ x ∈ ys, F u x ∧ F v x)
    (hc : Clique F ys)
    (symm : ∀ x y, F x y → F y x) :
    KSet k (u :: v :: ys) ∧ LiveSet live (u :: v :: ys) ∧
      Clique F (u :: v :: ys) := by
  refine ⟨⟨?_, ?_⟩, ?_, ?_⟩
  · simp [List.nodup_cons, ha.1, hnu, hnv, hk.1]
  · simp [hk.2]
    omega
  · intro x hx
    simp only [List.mem_cons] at hx
    rcases hx with h | h | hx
    · simpa [h] using hu
    · simpa [h] using hv
    · exact hl x hx
  · intro x hx y hy hxy
    simp only [List.mem_cons] at hx hy
    rcases hx with hx | hx | hx
    · subst x
      rcases hy with hy | hy | hy
      · subst y
        exact (hxy rfl).elim
      · subst y
        exact ha.2.2
      · exact (hn y hy).1
    · subst x
      rcases hy with hy | hy | hy
      · subst y
        exact symm u v ha.2.2
      · subst y
        exact (hxy rfl).elim
      · exact (hn y hy).2
    · rcases hy with hy | hy | hy
      · subst y
        exact symm u x (hn x hx).1
      · subst y
        exact symm v x (hn x hx).2
      · exact hc x hx y hy hxy

def Killed (B F : Edge V) (live : Live V) (xs : List V) : Prop :=
  (∃ x ∈ xs, ¬ live x) ∨
  (∃ x ∈ xs, ∃ y ∈ xs, x ≠ y ∧ B x y ∧ ¬ F x y)

-- For an orbit translate, these are exactly the two reasons to kill its bit.
theorem not_killed_iff (B F : Edge V) (live : Live V) (xs : List V) :
    ¬ Killed B F live xs ↔ LiveSet live xs ∧ Unremoved B F xs := by
  classical
  constructor
  · intro hn
    constructor
    · intro x hx
      apply Classical.byContradiction
      intro hh
      exact hn (Or.inl ⟨x, hx, hh⟩)
    · intro x hx y hy hxy hb
      apply Classical.byContradiction
      intro hh
      exact hn (Or.inr ⟨x, hx, y, hy, hxy, hb, hh⟩)
  · intro ⟨hl, hu⟩ h
    rcases h with ⟨x, hx, hh⟩ | ⟨x, hx, y, hy, hxy, hb, hh⟩
    · exact hh (hl x hx)
    · exact hh (hu x hx y hy hxy hb)

#print axioms added_witness_assemble
#print axioms residual_count
#print axioms not_killed_iff
#print axioms clique_routes_iff
#print axioms no_clique_iff_no_routes

end GraphEdits
