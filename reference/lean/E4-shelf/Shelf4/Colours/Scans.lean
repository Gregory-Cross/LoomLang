import Shelf4.Colours.Program
import Shelf4.Colours.Meaning
import Shelf4.Network.Input
/-
What the definitions 0 to 11 return. Every scan returns a number from 1 to 5, and 1 exactly if what it looks for holds (`Says`).
-/
namespace LoomE4.Colours
open Network (ebit lbit onOrder ev_loc ev_lit ev_let ev_call ev_prim ev_len ev_get ev_order sub_nat shr_nat band_nat ebit_nat lbit_nat
  ebit_self_one ebit_one lbit_one get_nat length_nat)

/-- The definition returned a number from 1 to 5, and 1 exactly if P holds. -/
def Says (r : Option Value) (P : Prop) : Prop := ∃ c, r = some (.nat c) ∧ 1 ≤ c ∧ c ≤ 5 ∧ (c = 1 ↔ P)

theorem Says.yes {P : Prop} (h : P) : Says (some (.nat 1)) P := ⟨1, rfl, by omega, by omega, by simp [h]⟩
theorem Says.no {P : Prop} {c : Nat} (h : ¬ P) (h2 : 2 ≤ c) (h5 : c ≤ 5) : Says (some (.nat c)) P :=
  ⟨c, rfl, by omega, h5, ⟨fun hc => by omega, fun hp => absurd hp h⟩⟩
theorem Says.same {r : Option Value} {P Q : Prop} (h : Says r P) (e : P ↔ Q) : Says r Q := by
  obtain ⟨c, h1, h2, h3, h4⟩ := h
  exact ⟨c, h1, h2, h3, h4.trans e⟩

/-- One scan, and the next one only if the first said 1. -/
theorem Says.next {r s : Option Value} {P Q : Prop} (hr : Says r P) (hs : P → Says s Q) :
    Says (r.bind fun w => if ebit w (.nat 1) = 1 then s else some w) (P ∧ Q) := by
  obtain ⟨c, rfl, h1, h5, hc⟩ := hr
  simp only [Option.bind_some, ebit_nat]
  by_cases h : c = 1
  · subst h
    have hp := hc.1 rfl
    simpa using (hs hp).same (by simp [hp])
  · simp only [h, ite_false, Nat.reduceEqDiff]
    exact .no (fun hp => h (hc.2 hp.1)) (by omega) h5

theorem guard_eq (a b : Nat) (y n : Option Value) :
    onOrder (primEvent .compare (.nat a) (.nat b)).2 (fun _ => y) n = if a = b then y else n := by
  by_cases h : a < b
  · simp [primEvent, orderOf, order, onOrder, h, Nat.ne_of_lt h]
  · by_cases he : a = b <;> simp [primEvent, orderOf, order, onOrder, h, he]

theorem eq_sem (x y : Value) : program.value 0 [(primEvent .compare x y).2] = some (.nat (ebit x y)) := by
  rw [val_eqResult, rules_eqResult]
  cases x <;> cases y <;> try rfl
  rename_i a b
  by_cases h : a < b
  · simp [primEvent, orderOf, order, Value.empty, firstMatch, fitHead, Pattern.fit, ev, ebit, h, Nat.ne_of_lt h]
  · by_cases he : a = b <;> simp [primEvent, orderOf, order, Value.empty, firstMatch, fitHead, Pattern.fit, ev, ebit, h, he]

theorem lt_sem (x y : Value) : program.value 1 [(primEvent .compare x y).2] = some (.nat (lbit x y)) := by
  rw [val_ltResult, rules_ltResult]
  cases x <;> cases y <;> try rfl
  rename_i a b
  by_cases h : a < b
  · simp [primEvent, orderOf, order, Value.empty, firstMatch, fitHead, Pattern.fit, ev, lbit, h]
  · by_cases he : a = b <;> simp [primEvent, orderOf, order, Value.empty, firstMatch, fitHead, Pattern.fit, ev, lbit, h, he]

/-- The value of a call becomes what the body writes down, in numbers and calls. -/
macro "body " value:ident text:ident : tactic => `(tactic|
  (rw [$value:ident, $text:ident]
   simp only [ev_loc, ev_lit, ev_let, ev_call, ev_prim, ev_len, ev_get, ev_order, evs, List.getElem?_cons_zero,
     List.getElem?_cons_succ, Option.bind_some, eq_sem, lt_sem, guard_eq, sub_nat, Nat.add_sub_cancel, ite_true,
     Nat.succ_ne_zero, ite_false]))

/-- What `get` finds in place i of any value. -/
def at_ (v : Value) (i : Nat) : Value := (getEvent v (.nat i)).2
theorem at_def (v : Value) (i : Nat) : (getEvent v (.nat i)).2 = at_ v i := rfl

theorem below_succ {p : Nat → Prop} {i : Nat} : (∀ j, j < i + 1 → p j) ↔ p i ∧ ∀ j, j < i → p j := by
  constructor
  · intro h; exact ⟨h i (by omega), fun j hj => h j (by omega)⟩
  · rintro ⟨h, hs⟩ j hj
    rcases Nat.lt_succ_iff_lt_or_eq.1 hj with hj | rfl
    · exact hs j hj
    · exact h

theorem Says.below {r : Option Value} {p : Nat → Prop} {i : Nat} (h : Says r (p i ∧ ∀ j, j < i → p j)) : Says r (∀ j, j < i + 1 → p j) :=
  h.same below_succ.symm

theorem shr_zero (r n : Nat) : r >>> n = 0 ↔ r < 2 ^ n := by
  rw [Nat.shiftRight_eq_div_pow, Nat.div_eq_zero_iff]
  have := Nat.two_pow_pos n
  omega

/-! ## The three scans that look at values of any kind -/

theorem rows_says (g : Value) (n i : Nat) :
    Says (program.value 3 [g, .nat n, .nat i]) (∀ j, j < i → ∃ r, at_ g j = .nat r ∧ r < 2 ^ n) := by
  induction i with
  | zero => body val_rows body_rows; exact .yes (by simp)
  | succ i ih =>
    body val_rows body_rows
    simp only [at_def]
    refine Says.below (Says.next ?_ fun _ => ih)
    by_cases hv : ∃ r, at_ g i = .nat r
    · obtain ⟨r, hr⟩ := hv
      simp only [hr, ebit_nat, ite_true, shr_nat]
      by_cases h : r < 2 ^ n
      · simp only [(shr_zero r n).2 h, ite_true]
        exact .yes ⟨r, by simp, h⟩
      · have : r >>> n ≠ 0 := fun e => h ((shr_zero r n).1 e)
        simp only [this, ite_false, Nat.reduceEqDiff]
        exact .no (by simpa using h) (by omega) (by omega)
    · have : ebit (at_ g i) (at_ g i) ≠ 1 := fun e => hv ((ebit_self_one _).1 e)
      simp only [this, ite_false]
      exact .no (fun h => hv ⟨_, h.choose_spec.1⟩) (by omega) (by omega)

theorem colours_says (c : Value) (k i : Nat) :
    Says (program.value 6 [c, .nat k, .nat i]) (∀ j, j < i → ∃ r, at_ c j = .nat r ∧ r < k) := by
  induction i with
  | zero => body val_colours body_colours; exact .yes (by simp)
  | succ i ih =>
    body val_colours body_colours
    simp only [at_def]
    refine Says.below ?_
    by_cases hv : ∃ r, at_ c i = .nat r
    · obtain ⟨r, hr⟩ := hv
      simp only [hr, ebit_nat, lbit_nat, ite_true]
      by_cases h : r < k
      · simp only [h, ite_true]
        exact ih.same (by simp [h])
      · simp only [h, ite_false, Nat.reduceEqDiff]
        exact .no (by simp [h]) (by omega) (by omega)
    · have : ebit (at_ c i) (at_ c i) ≠ 1 := fun e => hv ((ebit_self_one _).1 e)
      simp only [this, ite_false]
      exact .no (fun h => hv ⟨_, h.1.choose_spec.1⟩) (by omega) (by omega)

theorem members_says (q : Value) (n i : Nat) :
    Says (program.value 9 [q, .nat n, .nat i]) (∀ j, j < i → ∃ r, at_ q j = .nat r ∧ r < n) := by
  induction i with
  | zero => body val_cliqueMembers body_cliqueMembers; exact .yes (by simp)
  | succ i ih =>
    body val_cliqueMembers body_cliqueMembers
    simp only [at_def]
    refine Says.below ?_
    by_cases hv : ∃ r, at_ q i = .nat r
    · obtain ⟨r, hr⟩ := hv
      simp only [hr, ebit_nat, lbit_nat, ite_true]
      by_cases h : r < n
      · simp only [h, ite_true]
        exact ih.same (by simp [h])
      · simp only [h, ite_false, Nat.reduceEqDiff]
        exact .no (by simp [h]) (by omega) (by omega)
    · have : ebit (at_ q i) (at_ q i) ≠ 1 := fun e => hv ((ebit_self_one _).1 e)
      simp only [this, ite_false]
      exact .no (fun h => hv ⟨_, h.1.choose_spec.1⟩) (by omega) (by omega)

/-! ## The scans of lists of numbers -/

/-- A list of numbers as a value. -/
def nats (xs : List Nat) : Value := .tuple (xs.map .nat)

/-- The number at place i, and 0 beyond the end. -/
def num (xs : List Nat) (i : Nat) : Nat := xs[i]?.getD 0

theorem at_nats {xs : List Nat} {i : Nat} (h : i < xs.length) : at_ (nats xs) i = .nat (num xs i) := by
  simp [at_, nats, num, get_nat, h]

theorem nats_of {vs : List Value} {b : Nat} (h : ∀ j, j < vs.length → ∃ r, at_ (.tuple vs) j = .nat r ∧ r < b) :
    ∃ xs, .tuple vs = nats xs ∧ xs.length = vs.length ∧ ∀ x, x ∈ xs → x < b := by
  induction vs with
  | nil => exact ⟨[], rfl, rfl, by simp⟩
  | cons v vs ih =>
    obtain ⟨r, hr, hb⟩ := h 0 (by simp)
    obtain ⟨xs, e, hl, hx⟩ := ih fun j hj => by
      obtain ⟨s, hs, hsb⟩ := h (j + 1) (by simp; omega)
      exact ⟨s, by simpa [at_, get_nat] using hs, hsb⟩
    refine ⟨r :: xs, ?_, by simp [hl], ?_⟩
    · have hv : v = .nat r := by simpa [at_, get_nat] using hr
      simp only [nats, Value.tuple.injEq] at e
      simp [nats, hv, e]
    · intro x hm
      rcases List.mem_cons.1 hm with rfl | hm
      · exact hb
      · exact hx x hm

instance (rows : List Nat) (i j : Nat) : Decidable (Joined rows i j) := inferInstanceAs (Decidable (_ = true))

theorem digit (r j : Nat) : (r >>> j) &&& 1 = if r.testBit j = true then 1 else 0 := by
  rw [Nat.and_one_is_mod, Nat.shiftRight_eq_div_pow, ← Nat.toNat_testBit]
  cases r.testBit j <;> rfl

theorem edge_sem {rows : List Nat} {i : Nat} (j : Nat) (hi : i < rows.length) :
    program.value 2 [nats rows, .nat i, .nat j] = some (.nat (if Joined rows i j then 1 else 0)) := by
  body val_edge body_edge
  rw [at_def, at_nats hi, shr_nat, band_nat, digit]
  rfl

theorem bits_eq (p q : Prop) [Decidable p] [Decidable q] : ((if p then 1 else 0 : Nat) = if q then 1 else 0) ↔ (p ↔ q) := by
  by_cases hp : p <;> by_cases hq : q <;> simp [hp, hq]

theorem sym_says {rows : List Nat} {i : Nat} (hi : i < rows.length) (j : Nat) (hj : j ≤ rows.length) :
    Says (program.value 4 [nats rows, .nat i, .nat j]) (∀ m, m < j → (Joined rows i m ↔ Joined rows m i)) := by
  induction j with
  | zero => body val_sym body_sym; exact .yes (by simp)
  | succ j ih =>
    body val_sym body_sym
    simp only [edge_sem j hi, edge_sem i (show j < rows.length by omega), Option.bind_some, eq_sem, guard_eq, ebit_nat, bits_eq]
    refine Says.below ?_
    by_cases h : Joined rows i j ↔ Joined rows j i
    · simp only [h, ite_true]
      exact (ih (by omega)).same (by simp)
    · simp only [h, ite_false, Nat.reduceEqDiff]
      exact .no (by simp) (by omega) (by omega)

theorem graph_says {rows : List Nat} (i : Nat) (hi : i ≤ rows.length) :
    Says (program.value 5 [nats rows, .nat i])
      (∀ a, a < i → ¬ Joined rows a a ∧ ∀ b, b < a → (Joined rows a b ↔ Joined rows b a)) := by
  induction i with
  | zero => body val_graph body_graph; exact .yes (by simp)
  | succ i ih =>
    body val_graph body_graph
    simp only [edge_sem i (show i < rows.length by omega), Option.bind_some, eq_sem, guard_eq, ebit_nat]
    refine Says.below ?_
    by_cases h : Joined rows i i
    · simp only [h, ite_true, Nat.reduceEqDiff, ite_false, Nat.succ_ne_zero]
      exact .no (by simp) (by omega) (by omega)
    · simp only [h, ite_true, ite_false]
      exact (Says.next (sym_says (by omega) i (by omega)) fun _ => ih (by omega)).same (by simp)

theorem edges_says {rows cs : List Nat} {i : Nat} (hi : i < rows.length) (hc : cs.length = rows.length) (j : Nat) (hj : j ≤ rows.length) :
    Says (program.value 7 [nats rows, nats cs, .nat i, .nat j]) (∀ m, m < j → Joined rows i m → num cs i ≠ num cs m) := by
  induction j with
  | zero => body val_edges body_edges; exact .yes (by simp)
  | succ j ih =>
    body val_edges body_edges
    simp only [edge_sem j hi, at_def, at_nats (show i < cs.length by omega), at_nats (show j < cs.length by omega),
      Option.bind_some, eq_sem, guard_eq, ebit_nat]
    refine Says.below ?_
    have next := ih (by omega)
    by_cases h : Joined rows i j
    · by_cases he : num cs i = num cs j
      · simp only [h, he, ite_true, ite_false, Nat.reduceEqDiff, Nat.succ_ne_zero]
        exact .no (by simp) (by omega) (by omega)
      · simp only [h, he, ite_true, ite_false, Nat.reduceEqDiff, Nat.succ_ne_zero]
        exact next.same ⟨fun a => ⟨fun _ => he, a⟩, fun a => a.2⟩
    · simp only [h, ite_true, ite_false]
      exact next.same (by simp)

theorem colouring_says {rows cs : List Nat} (hc : cs.length = rows.length) (i : Nat) (hi : i ≤ rows.length) :
    Says (program.value 8 [nats rows, nats cs, .nat i])
      (∀ a, a < i → ∀ b, b < a → Joined rows a b → num cs a ≠ num cs b) := by
  induction i with
  | zero => body val_colourGraph body_colourGraph; exact .yes (by simp)
  | succ i ih =>
    body val_colourGraph body_colourGraph
    exact Says.below (Says.next (edges_says (by omega) hc i (by omega)) fun _ => ih (by omega))

theorem pairs_says {rows qs : List Nat} (hq : ∀ x, x ∈ qs → x < rows.length) {i : Nat} (hi : i < qs.length) (j : Nat) (hj : j ≤ qs.length) :
    Says (program.value 10 [nats rows, nats qs, .nat i, .nat j])
      (∀ m, m < j → num qs m < num qs i ∧ Joined rows (num qs m) (num qs i)) := by
  induction j with
  | zero => body val_cliquePairs body_cliquePairs; exact .yes (by simp)
  | succ j ih =>
    body val_cliquePairs body_cliquePairs
    have hjl : j < qs.length := by omega
    have hin : num qs j < rows.length := hq _ (by simp [num, hjl])
    simp only [at_def, at_nats hjl, at_nats hi, edge_sem _ hin, Option.bind_some, eq_sem, guard_eq, ebit_nat, lbit_nat]
    refine Says.below ?_
    by_cases h : num qs j < num qs i
    · by_cases he : Joined rows (num qs j) (num qs i)
      · simp only [h, he, ite_true]
        exact (ih (by omega)).same (by simp)
      · simp only [h, he, ite_true, ite_false, Nat.reduceEqDiff]
        exact .no (by simp) (by omega) (by omega)
    · simp only [h, ite_false, Nat.reduceEqDiff]
      exact .no (by simp) (by omega) (by omega)

theorem clique_says {rows qs : List Nat} (hq : ∀ x, x ∈ qs → x < rows.length) (i : Nat) (hi : i ≤ qs.length) :
    Says (program.value 11 [nats rows, nats qs, .nat i])
      (∀ a, a < i → ∀ b, b < a → num qs b < num qs a ∧ Joined rows (num qs b) (num qs a)) := by
  induction i with
  | zero => body val_cliqueGraph body_cliqueGraph; exact .yes (by simp)
  | succ i ih =>
    body val_cliqueGraph body_cliqueGraph
    exact Says.below (Says.next (pairs_says hq (by omega) i (by omega)) fun _ => ih (by omega))

end LoomE4.Colours
