import Init
import Init.Data.Nat.Bitwise.Lemmas

namespace Refutation660

abbrev Literal := Nat
abbrev Clause := List Literal
abbrev Formula := List Clause
abbrev Assignment := Nat → Bool

def MakesTrue (a : Assignment) (l : Literal) : Prop :=
  (a (l / 2) == (l % 2 == 0)) = true

def Extends (a : Assignment) (mask : Nat) : Prop :=
  ∀ l, mask.testBit l = true → MakesTrue a l

def Satisfied (a : Assignment) (c : Clause) : Prop :=
  ∃ l ∈ c, MakesTrue a l

def Model (a : Assignment) (cs : Formula) : Prop :=
  ∀ c ∈ cs, Satisfied a c

def setBit (mask l : Nat) : Nat := mask ||| (1 <<< l)

def seed (target : Clause) : Nat :=
  target.foldl (fun m l => setBit m (l ^^^ 1)) 0

def FalseUnder (m : Nat) (c : Clause) : Prop :=
  ∀ l ∈ c, m.testBit (l ^^^ 1) = true

-- The actual checker is stricter: one unassigned *occurrence*, no true literals.
-- This semantic condition suffices even if the same literal occurs more than once.
def UnitUnder (m : Nat) (c : Clause) (u : Nat) : Prop :=
  u ∈ c ∧ ∀ l ∈ c, l ≠ u → m.testBit (l ^^^ 1) = true

theorem complement_truth (a : Assignment) (l : Nat) :
    MakesTrue a (l ^^^ 1) ↔ ¬ MakesTrue a l := by
  unfold MakesTrue
  have hd : (l ^^^ 1) / 2 = l / 2 := by simp [Nat.xor_div_two]
  have hp : (l ^^^ 1) % 2 = 1 ↔ l % 2 = 0 := by
    rw [Nat.xor_mod_two_eq_one]
    omega
  have hq : (l ^^^ 1) % 2 = 0 ↔ l % 2 = 1 := by omega
  rw [hd]
  by_cases h : l % 2 = 0
  · have h' : (l ^^^ 1) % 2 = 1 := hp.mpr h
    simp [h,h']
  · have hl : l % 2 = 1 := by omega
    have h' : (l ^^^ 1) % 2 = 0 := hq.mpr hl
    simp [hl,h']

theorem setBit_test (m l k : Nat) :
    (setBit m l).testBit k = (m.testBit k || decide (l = k)) := by
  simp only [setBit, Nat.testBit_or, Nat.shiftLeft_eq]
  simp [Nat.testBit_two_pow]

theorem extends_setBit {a : Assignment} {m l : Nat}
    (hm : Extends a m) (hl : MakesTrue a l) : Extends a (setBit m l) := by
  intro k hk
  rw [setBit_test, Bool.or_eq_true] at hk
  rcases hk with hk | hk
  · exact hm k hk
  · have he : l = k := by simpa using hk
    exact he ▸ hl

theorem extends_zero (a : Assignment) : Extends a 0 := by
  intro l hl
  simp at hl

theorem extends_seed_acc (a : Assignment) (target : Clause) (m : Nat)
    (hm : Extends a m) (ht : ∀ l ∈ target, ¬ MakesTrue a l) :
    Extends a (target.foldl (fun m l => setBit m (l ^^^ 1)) m) := by
  induction target generalizing m with
  | nil => exact hm
  | cons l ls ih =>
    simp only [List.foldl_cons]
    exact ih _ (extends_setBit hm ((complement_truth a l).mpr (ht l (by simp))))
      (fun k hk => ht k (by simp [hk]))

theorem extends_seed {a : Assignment} {target : Clause}
    (h : ¬ Satisfied a target) : Extends a (seed target) := by
  exact extends_seed_acc a target 0 (extends_zero a)
    (fun l hl htrue => h ⟨l,hl,htrue⟩)

theorem falseUnder_no_model {a : Assignment} {m : Nat} {c : Clause}
    (hm : Extends a m) (hf : FalseUnder m c) (hc : Satisfied a c) : False := by
  obtain ⟨l,hl,htrue⟩ := hc
  exact (complement_truth a l).mp (hm _ (hf l hl)) htrue

theorem unitUnder_forced {a : Assignment} {m : Nat} {c : Clause} {u : Nat}
    (hm : Extends a m) (hu : UnitUnder m c u) (hc : Satisfied a c) :
    MakesTrue a u := by
  obtain ⟨l,hl,ht⟩ := hc
  by_cases he : l = u
  · exact he ▸ ht
  · exact False.elim ((complement_truth a l).mp (hm _ (hu.2 l hl he)) ht)

-- Concrete scan characterization using exact list filtering; the singleton
-- condition is on occurrences rather than a set of distinct literals.
def NotFalse (m : Nat) (c : Clause) : Clause :=
  c.filter (fun l => !(m.testBit (l ^^^ 1)))

theorem empty_scan_false {m : Nat} {c : Clause} (h : NotFalse m c = []) :
    FalseUnder m c := by
  intro l hl
  by_cases hf : m.testBit (l ^^^ 1) = true
  · exact hf
  · have hff : m.testBit (l ^^^ 1) = false := Bool.eq_false_iff.mpr hf
    have hh : l ∈ NotFalse m c := by simp [NotFalse, hl, hff]
    simp [h] at hh

theorem singleton_scan_unit {m : Nat} {c : Clause} {u : Nat}
    (h : NotFalse m c = [u]) : UnitUnder m c u := by
  constructor
  · have hh : u ∈ NotFalse m c := by simp [h]
    exact (List.mem_filter.mp hh).1
  · intro l hl hne
    by_cases hf : m.testBit (l ^^^ 1) = true
    · exact hf
    · have hff : m.testBit (l ^^^ 1) = false := Bool.eq_false_iff.mpr hf
      have hh : l ∈ NotFalse m c := by simp [NotFalse, hl, hff]
      simp [h] at hh
      contradiction

-- No search: this is an explicit finite evidence chain.
inductive Chain (cs : Formula) : Nat → Prop where
  | conflict {m c} (hc : c ∈ cs) (hf : FalseUnder m c) : Chain cs m
  | unit {m c u} (hc : c ∈ cs) (hu : UnitUnder m c u)
      (next : Chain cs (setBit m u)) : Chain cs m

theorem chain_no_model {cs : Formula} {m : Nat} (h : Chain cs m)
    (a : Assignment) (ha : Model a cs) (hm : Extends a m) : False := by
  induction h with
  | conflict hc hf => exact falseUnder_no_model hm hf (ha _ hc)
  | unit hc hu _ ih =>
    exact ih (extends_setBit hm (unitUnder_forced hm hu (ha _ hc)))

theorem rup_sound {cs : Formula} {target : Clause} (h : Chain cs (seed target))
    (a : Assignment) (ha : Model a cs) : Satisfied a target := by
  apply Classical.byContradiction
  intro hn
  exact chain_no_model h a ha (extends_seed hn)

-- Seed order may vary, but all set bits must be justified by a complement.
-- Requiring only that the target complements are present would allow unrelated
-- contradictory assumptions and is not sufficient for implication.
theorem setBit_has (m l : Nat) : (setBit m l).testBit l = true := by
  rw [setBit_test]
  simp

theorem setBit_old {m l k : Nat} (h : m.testBit k = true) :
    (setBit m l).testBit k = true := by rw [setBit_test,h]; simp

theorem mask_supported_setBit {c : Clause} {m l : Nat}
    (hm : ∀ k, m.testBit k = true → ∃ j ∈ c, k = j ^^^ 1)
    (hl : ∃ j ∈ c, l = j ^^^ 1) :
    ∀ k, (setBit m l).testBit k = true → ∃ j ∈ c, k = j ^^^ 1 := by
  intro k hk
  rw [setBit_test, Bool.or_eq_true] at hk
  rcases hk with hk | hk
  · exact hm k hk
  · have he : l = k := of_decide_eq_true hk
    exact he ▸ hl

theorem extends_supported_mask {a : Assignment} {c : Clause} {m : Nat}
    (h : ¬ Satisfied a c)
    (hm : ∀ k, m.testBit k = true → ∃ l ∈ c, k = l ^^^ 1) :
    Extends a m := by
  intro k hk
  obtain ⟨l,hl,he⟩ := hm k hk
  rw [he]
  exact (complement_truth a l).mpr (fun ht => h ⟨l,hl,ht⟩)

theorem rup_sound_mask {cs : Formula} {target : Clause} {m : Nat}
    (h : Chain cs m)
    (hm : ∀ k, m.testBit k = true → ∃ l ∈ target, k = l ^^^ 1)
    (a : Assignment) (ha : Model a cs) : Satisfied a target := by
  apply Classical.byContradiction
  intro hn
  exact chain_no_model h a ha (extends_supported_mask hn hm)

-- Exact ordered clause IDs, with no inference step referring to an unavailable clause.
inductive Hints (cs : Formula) : Nat → List Nat → Prop where
  | conflict {m c i} (hc : cs[i]? = some c) (hf : FalseUnder m c) :
      Hints cs m [i]
  | unit {m c i u is} (hc : cs[i]? = some c) (hu : UnitUnder m c u)
      (next : Hints cs (setBit m u) is) : Hints cs m (i::is)

theorem hints_chain {cs : Formula} {m : Nat} {ids : List Nat}
    (h : Hints cs m ids) : Chain cs m := by
  induction h with
  | conflict hc hf => exact Chain.conflict (List.mem_of_getElem? hc) hf
  | unit hc hu _ ih => exact Chain.unit (List.mem_of_getElem? hc) hu ih

theorem ordered_rup_sound {cs : Formula} {target : Clause} {ids : List Nat}
    (h : Hints cs (seed target) ids) (a : Assignment) (ha : Model a cs) :
    Satisfied a target := rup_sound (hints_chain h) a ha

-- Every addition is justified by ordered earlier IDs; accepted prefixes grow.
inductive Extended (initial : Formula) : Formula → Prop where
  | base : Extended initial initial
  | add {cs : Formula} {c : Clause} {ids : List Nat}
      (prior : Extended initial cs) (h : Hints cs (seed c) ids) :
      Extended initial (cs ++ [c])

theorem extended_model {initial cs : Formula}
    (h : Extended initial cs) (a : Assignment) (ha : Model a initial) :
    Model a cs := by
  induction h with
  | base => exact ha
  | add _ h ih =>
    intro c hc
    rcases List.mem_append.mp hc with hc | hc
    · exact ih c hc
    · have he := List.mem_singleton.mp hc
      subst c
      exact ordered_rup_sound h a ih

theorem refutation_sound {initial cs : Formula}
    (h : Extended initial cs) (hempty : [] ∈ cs) :
    ¬ ∃ a : Assignment, Model a initial := by
  intro hmodel
  obtain ⟨a,ha⟩ := hmodel
  obtain ⟨l,hl,_⟩ := extended_model h a ha [] hempty
  simp at hl

#print axioms complement_truth
#print axioms setBit_test
#print axioms ordered_rup_sound
#print axioms rup_sound_mask
#print axioms refutation_sound
end Refutation660
