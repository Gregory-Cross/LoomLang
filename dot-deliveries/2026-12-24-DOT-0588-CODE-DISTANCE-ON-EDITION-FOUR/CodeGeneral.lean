import Shelf4.Reading
import Shelf.Code.Distance
/-
What programs 11 and 13 need beside `Reading.lean`, and any program that is written like them: comparisons that are calls (`eq`, `le`, `lt`
return a truth), a choice between two branches that both matter, loops that count up from i to n, and sums and counts below n.
-/
namespace LoomE4

/-! ## Comparisons that are calls -/

/-- truth.j -/
def tr (j : Nat) : Value := .case ⟨"truth", 2⟩ j (.tuple [])
/-- What a definition returns that compares x and y and answers truth.i for less, truth.j for equal, truth.k for greater. -/
def ask (i j k : Nat) (x y : Value) : Option Value := cmp x y (some (tr i)) (some (tr j)) (some (tr k))

/-- truth.0 with any payload: what a guard takes for false. -/
def No (w : Value) : Prop := ∃ v, w = .case ⟨"truth", 2⟩ 0 v

section
variable {i j k : Nat} {x y : Value} {call : Nat → List Value → Option Value} {env : List Value} {s s₁ s₂ s₃ s₄ s₅ s₆ : Site}
theorem ev_ask : ev call [x, y] (.caseOf s (.prim s₁ .compare (.loc s₂ 0) (.loc s₃ 1)) ⟨"order", 3⟩
    [(0, .lit s₄ (.case ⟨"truth", 2⟩ i (.tuple []))), (1, .lit s₅ (.case ⟨"truth", 2⟩ j (.tuple []))),
      (2, .lit s₆ (.case ⟨"truth", 2⟩ k (.tuple [])))] none) = ask i j k x y := by
  rw [ev_cmp]
  simp only [ev_loc, ev_lit, List.getElem?_cons_zero, List.getElem?_cons_succ, Option.bind_some, ask, tr]
theorem ev_cas {c e} : ev call env (.cas s c j e) = (ev call env e).bind fun v => some (.case c j v) := by rw [ev]
theorem on_compare {a b c : Option Value} : (onCase ⟨"order", 3⟩ (primEvent .compare x y).2 fun _ j =>
    if 0 = j then a else if 1 = j then b else if 2 = j then c else none) = cmp x y a b c := by
  cases x <;> cases y <;> try rfl
  simp only [primEvent, orderOf, order, onCase, ite_true, cmp]
  split
  · rfl
  · split <;> rfl

end

/-- Turns the value of a body into comparisons and calls, without sites, like `read`, but from outside to inside: for long bodies. -/
macro "reads" : tactic => `(tactic| simp only [↓ev_loc, ↓ev_lit, ↓ev_let, ↓ev_call, ↓ev_tup, ↓ev_cas, ↓ev_prim, ↓ev_len, ↓ev_get, ↓ev_on,
  evs, evArms, on_compare, Option.bind_some, List.getElem?_cons_zero, List.getElem?_cons_succ])

section
variable {i j k : Nat} {x y : Value}
theorem not_no_none : ¬ No .none := by simp [No, Value.none, option]
theorem yes_tr : Yes (tr j) ↔ j = 1 := by simp [Yes, tr]
theorem no_tr : No (tr j) ↔ j = 0 := by simp [No, tr]

theorem eq_yes : Is Yes (ask 0 1 0 x y) ↔ ∃ n, x = .nat n ∧ y = .nat n := by
  simp only [ask, is_cmp not_yes_none, is_some, yes_tr]; grind
theorem lt_yes : Is Yes (ask 1 0 0 x y) ↔ ∃ m n, x = .nat m ∧ y = .nat n ∧ m < n := by
  simp only [ask, is_cmp not_yes_none, is_some, yes_tr]; grind
theorem le_yes : Is Yes (ask 1 1 0 x y) ↔ ∃ m n, x = .nat m ∧ y = .nat n ∧ m ≤ n := by
  simp only [ask, is_cmp not_yes_none, is_some, yes_tr]; grind
theorem eq_no : Is No (ask 0 1 0 x y) ↔ ∃ m n, x = .nat m ∧ y = .nat n ∧ m ≠ n := by
  simp only [ask, is_cmp not_no_none, is_some, no_tr]; grind
theorem lt_no : Is No (ask 1 0 0 x y) ↔ ∃ m n, x = .nat m ∧ y = .nat n ∧ n ≤ m := by
  simp only [ask, is_cmp not_no_none, is_some, no_tr]; grind
theorem eq_ask {m n : Nat} : ask 0 1 0 (.nat m) (.nat n) = some (if m = n then tr 1 else tr 0) := by
  simp only [ask, cmp]; split <;> (try split) <;> first | rfl | omega
end

/-- A case analysis of a truth with a branch for each: the subject is false and the first gives an answer of S, or true and the second does. -/
theorem is_if {S : Value → Prop} (hS : ¬ S .none) {o a b : Option Value} :
    Is S (o.bind fun w => onCase ⟨"truth", 2⟩ w fun _ j => if 0 = j then a else if 1 = j then b else none) ↔
      Is No o ∧ Is S a ∨ Is Yes o ∧ Is S b := by
  simp only [is_bind, is_onCase hS]
  constructor
  · rintro ⟨_, h, j, v, rfl, h'⟩
    split at h'
    · subst_vars; exact .inl ⟨⟨_, rfl, v, rfl⟩, h'⟩
    · split at h'
      · subst_vars; exact .inr ⟨⟨_, rfl, v, rfl⟩, h'⟩
      · exact absurd h' is_none
  · rintro (⟨⟨_, h, v, rfl⟩, h'⟩ | ⟨⟨_, h, v, rfl⟩, h'⟩)
    · exact ⟨_, h, 0, v, rfl, h'⟩
    · exact ⟨_, h, 1, v, rfl, h'⟩

/-- The same when the subject is known. -/
theorem if_known {p : Prop} [Decidable p] {a b : Option Value} :
    (onCase ⟨"truth", 2⟩ (if p then tr 1 else tr 0) fun _ j => if 0 = j then a else if 1 = j then b else none) = if p then b else a := by
  split <;> rfl

/-! ## Rows of numbers -/

/-- Field i of the tuple T, none if it has no such field. -/
scoped notation:max T:max "⟦" i "⟧" => Prod.snd (getEvent T (Value.nat i))

/-- The tuple of the numbers in w. -/
def row (w : List Nat) : Value := .tuple (w.map .nat)
/-- The tuple of such rows. -/
def rows (G : List (List Nat)) : Value := .tuple (G.map row)
/-- Field i of w, or 0 outside. -/
abbrev at_ := LoomE3.at_

theorem get_inside {vs : List Value} {i : Nat} {v : Value} (h : vs[i]? = some v) : (Value.tuple vs)⟦i⟧ = v := by rw [get_nat, h]; rfl
theorem get_row {w : List Nat} {i : Nat} (h : i < w.length) : (row w)⟦i⟧ = .nat (at_ w i) := get_inside (by simp [at_, LoomE3.at_, h])
theorem get_rows {G : List (List Nat)} {j : Nat} (h : j < G.length) : (rows G)⟦j⟧ = row (G[j]?.getD []) := get_inside (by simp [h])
theorem length_tuple {vs : List Value} : (lengthEvent (.tuple vs)).2 = .nat vs.length := rfl

/-- If each field of a tuple has the form f a, with a property Q of a, the tuple is made from a list. -/
theorem list_of {α : Type} {f : α → Value} {Q : Nat → α → Prop} {vs : List Value}
    (h : ∀ i, i < vs.length → ∃ a, (Value.tuple vs)⟦i⟧ = f a ∧ Q i a) : ∃ as : List α, vs = as.map f ∧ ∀ i a, as[i]? = some a → Q i a := by
  induction vs generalizing Q with
  | nil => exact ⟨[], rfl, nofun⟩
  | cons v vs ih =>
    obtain ⟨a, ha, hq⟩ := h 0 (by simp)
    obtain ⟨as, has, hqs⟩ := ih (Q := fun i => Q (i + 1)) fun i hi => by
      have := h (i + 1) (by simpa using hi)
      simpa only [get_nat, List.getElem?_cons_succ] using this
    cases ha
    refine ⟨a :: as, by rw [has]; rfl, fun i b hb => ?_⟩
    cases i with
    | zero => cases hb; exact hq
    | succ i => exact hqs i b hb

theorem row_inj {w x : List Nat} (h : row w = row x) : w = x := by
  injection h with h; exact (List.map_inj_right fun _ _ h => Value.nat.inj h).1 h
theorem rows_inj {G H : List (List Nat)} (h : rows G = rows H) : G = H := by
  injection h with h; exact (List.map_inj_right fun _ _ h => row_inj h).1 h

theorem xor_bit_parity {a b : Nat} (ha:a<2) (hb:b<2) : a ^^^ b = (a+b)%2 := by
  have ha':a=0∨a=1:=by omega
  have hb':b=0∨b=1:=by omega
  rcases ha' with rfl|rfl <;> rcases hb' with rfl|rfl <;> decide
#print axioms xor_bit_parity
end LoomE4
