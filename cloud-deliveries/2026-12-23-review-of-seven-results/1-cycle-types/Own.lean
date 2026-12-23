import FullProof
/-! The theorem restated with independent definitions, and derived from the delivered one.
A permutation is a function on {1..n}. Nothing below mentions the delivered `witness`. -/
namespace Own

def Perm (n : Nat) (p : Nat → Nat) : Prop :=
  (∀ i, 1 ≤ i → i ≤ n → 1 ≤ p i ∧ p i ≤ n) ∧
  (∀ i j, 1 ≤ i → i ≤ n → 1 ≤ j → j ≤ n → p i = p j → i = j)

/-- The numbers 1..n. -/
def upto (n : Nat) : List Nat := List.range' 1 n

/-- Number of pairs i < j in 1..n with p i > p j. -/
def inv (n : Nat) (p : Nat → Nat) : Nat :=
  ((upto n).map fun i => ((upto n).filter fun j => decide (i < j ∧ p i > p j)).length).sum

/-- Sum of the i with 1 <= i < n and p i > p (i+1). -/
def maj (n : Nat) (p : Nat → Nat) : Nat :=
  ((upto (n-1)).map fun i => if p i > p (i+1) then i else 0).sum

def pow (p : Nat → Nat) : Nat → Nat → Nat
  | 0, i => i
  | k+1, i => p (pow p k i)

/-- i lies on a cycle of length m. -/
def OnCycle (p : Nat → Nat) (m i : Nat) : Prop :=
  0 < m ∧ pow p m i = i ∧ ∀ k, k < m → 0 < k → pow p k i ≠ i

instance (p m i) : Decidable (OnCycle p m i) := by unfold OnCycle; infer_instance

/-- p has, for every m > 0, exactly (multiplicity of m in parts) cycles of length m:
the number of places on such cycles is m times that. -/
def HasCycleType (n : Nat) (p : Nat → Nat) (parts : List Nat) : Prop :=
  ∀ m, 0 < m → ((upto n).filter fun i => decide (OnCycle p m i)).length = m * parts.count m

def Statement : Prop := ∀ (n : Nat) (parts : List Nat), (∀ m ∈ parts, 0 < m) → parts.sum = n →
  ∃ p : Nat → Nat, Perm n p ∧ HasCycleType n p parts ∧ inv n p = maj n p

/-! ## The delivered inversion number and major index are these, for every list -/

theorem inv_from (f : Nat → Nat) (n s : Nat) :
    Construct.inversionNumber ((List.range' s n).map f) =
    ((List.range' s n).map fun i =>
      ((List.range' s n).filter fun j => decide (i < j ∧ f i > f j)).length).sum := by
  induction n generalizing s with
  | zero => rfl
  | succ n ih =>
    rw [List.range'_succ, List.map_cons, Construct.inversionNumber, ih (s+1), List.map_cons,
      List.sum_cons]
    congr 1
    · rw [List.filter_map, List.length_map, List.filter_cons_of_neg (by simp)]
      congr 1
      apply List.filter_congr
      intro j hj
      have := (List.mem_range'_1.mp hj).1
      simp only [Function.comp]
      apply decide_eq_decide.mpr
      constructor
      · intro h; exact ⟨by omega, h⟩
      · intro h; exact h.2
    · congr 1
      apply List.map_congr_left
      intro i hi
      have := (List.mem_range'_1.mp hi).1
      rw [List.filter_cons_of_neg]
      simp; omega

theorem maj_from (f : Nat → Nat) (n s : Nat) :
    Construct.majScan (some (f s)) s ((List.range' (s+1) n).map f) =
    ((List.range' s n).map fun i => if f i > f (i+1) then i else 0).sum := by
  induction n generalizing s with
  | zero => rfl
  | succ n ih =>
    rw [List.range'_succ, List.map_cons, Construct.majScan, ih (s+1), List.range'_succ,
      List.map_cons, List.sum_cons]
    rfl

/-- A list of length n is the table of `value` on 1..n. -/
theorem table (w : List Nat) : w = (List.range' 1 w.length).map (Construct.value w) := by
  apply List.ext_getElem
  · simp
  · intro i h1 h2
    simp [Construct.value, Nat.add_sub_cancel_left, h1]

theorem inv_eq (w : List Nat) : Construct.inversionNumber w = inv w.length (Construct.value w) := by
  conv => lhs; rw [table w]
  exact inv_from _ _ _

theorem maj_eq (w : List Nat) : Construct.majorIndex w = maj w.length (Construct.value w) := by
  conv => lhs; rw [table w]
  unfold maj Construct.majorIndex upto
  cases w.length with
  | zero => rfl
  | succ n =>
    rw [List.range'_succ, List.map_cons, Construct.majScan]
    show 0 + _ = _
    rw [Nat.zero_add]
    exact maj_from _ n 1

theorem pow_eq (w : List Nat) (k i : Nat) : pow (Construct.value w) k i = Construct.iter w k i := by
  induction k with
  | zero => rfl
  | succ k ih => show Construct.value w _ = Construct.value w _; rw [ih]

theorem perm_of (n : Nat) (w : List Nat) (h : Construct.IsPermutation n w) :
    Perm n (Construct.value w) :=
  ⟨fun i a b => Construct.value_closed w n i h ⟨a,b⟩,
   fun i j a b c d e => Construct.value_inj w n i j h ⟨a,b⟩ ⟨c,d⟩ e⟩

theorem upto_eq (n : Nat) : upto n = Construct.labels n := by
  unfold upto Construct.labels
  rw [List.range_eq_range', ← List.range'_succ_left]

/-- Where the delivered cycle length is not 0, it is the ordinary one. -/
theorem onCycle_iff (w : List Nat) (m i : Nat) (h0 : 0 < Construct.cycleLen w i) (hm : 0 < m) :
    OnCycle (Construct.value w) m i ↔ Construct.cycleLen w i = m := by
  have d := Construct.cycleLen_data w i _ h0 rfl
  constructor
  · rintro ⟨_, a, b⟩
    simp only [pow_eq] at a b
    rcases Nat.lt_trichotomy (Construct.cycleLen w i) m with l | l | l
    · exact absurd d.2.1 (b _ l h0)
    · exact l
    · exact absurd a (d.2.2 m hm l)
  · intro e
    rw [e] at d
    refine ⟨hm, ?_, ?_⟩
    · rw [pow_eq]; exact d.2.1
    · intro k a b; rw [pow_eq]; exact d.2.2 k b a

theorem statement : Statement := by
  intro n parts hpos hsum
  rcases Nat.eq_zero_or_pos n with rfl | hn
  · have : parts = [] := by
      cases parts with
      | nil => rfl
      | cons a t => have := hpos a (by simp); simp at hsum; omega
    subst this
    exact ⟨id, ⟨by intro i a b; exact ⟨a,b⟩, by intro i j _ _ _ _ e; exact e⟩,
      by intro m _; simp [upto], rfl⟩
  · obtain ⟨hp, hc, he⟩ := Construct.cycle_type_equal_stat n parts hn ⟨hpos, hsum⟩
    refine ⟨Construct.value (Construct.witness parts), perm_of n _ hp, ?_, ?_⟩
    · intro m hm
      have law := Construct.orbit_count_law n _ hp m hm
      rw [hc.count_eq, Construct.mapped_count_filter] at law
      rw [← law, upto_eq]
      congr 1
      apply List.filter_congr
      intro i hi
      have hr := (Construct.label_mem n i).mp hi
      subst hsum
      obtain ⟨j, q, hj, hq⟩ := Construct.witness_every_label_period parts i hr
      have h0 : 0 < Construct.cycleLen (Construct.witness parts) i := by
        rw [hq]; exact hpos _ (List.mem_of_getElem? hj)
      exact (Bool.eq_iff_iff).mpr (by simp [onCycle_iff _ m i h0 hm])
    · have := he
      rw [inv_eq, maj_eq, hp.1] at this
      exact this

#print axioms Construct.cycle_type_equal_stat
#print axioms inv_eq
#print axioms maj_eq
#print axioms statement
end Own
