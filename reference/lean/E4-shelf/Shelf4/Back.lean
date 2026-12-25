import Shelf4.Shared
/-
From an answer back to the input: what must have been there, whatever kind of value came in. For programs 23 and 25.
-/
namespace LoomE4.Back

/-- truth.1(⟨⟩) and truth.0(⟨⟩) -/
def yes : Value := .case ⟨"truth", 2⟩ 1 (.tuple [])
def no : Value := .case ⟨"truth", 2⟩ 0 (.tuple [])
/-- Field i of v, none if there is no such field. -/
def fld (v : Value) (i : Nat) : Value := (getEvent v (.nat i)).2
theorem fld_def (v : Value) (i : Nat) : (getEvent v (.nat i)).2 = fld v i := rfl

/-- A comparison with a branch a for "equal", b for the rest; and with a branch for "less". -/
def same (x y : Value) (a b : Option Value) : Option Value :=
  match x, y with | .nat m, .nat n => if m = n then a else b | _, _ => some .none
def less (x y : Value) (a b : Option Value) : Option Value :=
  match x, y with | .nat m, .nat n => if m < n then a else b | _, _ => some .none

section
variable {call : Nat → List Value → Option Value} {env : List Value} {s s' : Site}
theorem ev_same {l r a b} : ev call env (.caseOf s (.prim s' .compare l r) ⟨"order", 3⟩ [(1, a)] (some b)) =
    (ev call env l).bind fun x => (ev call env r).bind fun y => same x y (ev call (.tuple [] :: env) a) (ev call env b) := by
  rw [show ev call env (.caseOf s (.prim s' .compare l r) ⟨"order", 3⟩ [(1, a)] (some b)) =
    (ev call env (.prim s' .compare l r)).bind fun w => match w with
      | .case c j p => if c = ⟨"order", 3⟩ then if 1 = j then ev call (p :: env) a else ev call env b else some .none
      | _ => some .none by rw [ev]; rfl, ev_prim]
  cases ev call env l <;> cases ev call env r <;> try rfl
  rename_i x y
  cases x <;> cases y <;> try rfl
  rename_i m n
  by_cases h : m < n
  · simp [primEvent, orderOf, order, same, h, Nat.ne_of_lt h]
  · by_cases he : m = n <;> simp [primEvent, orderOf, order, same, h, he, Value.empty]
theorem ev_less {l r a b} : ev call env (.caseOf s (.prim s' .compare l r) ⟨"order", 3⟩ [(0, a)] (some b)) =
    (ev call env l).bind fun x => (ev call env r).bind fun y => less x y (ev call (.tuple [] :: env) a) (ev call env b) := by
  rw [show ev call env (.caseOf s (.prim s' .compare l r) ⟨"order", 3⟩ [(0, a)] (some b)) =
    (ev call env (.prim s' .compare l r)).bind fun w => match w with
      | .case c j p => if c = ⟨"order", 3⟩ then if 0 = j then ev call (p :: env) a else ev call env b else some .none
      | _ => some .none by rw [ev]; rfl, ev_prim]
  cases ev call env l <;> cases ev call env r <;> try rfl
  rename_i x y
  cases x <;> cases y <;> try rfl
  rename_i m n
  by_cases h : m < n
  · simp [primEvent, orderOf, order, less, h, Value.empty]
  · by_cases he : m = n <;> simp [primEvent, orderOf, order, less, h, he]
end

/-- Writes down what a body returns, in comparisons and calls, without sites. -/
macro "body " value:ident text:ident h:ident : tactic => `(tactic|
  (rw [$value:ident, $text:ident] at $h:ident
   simp only [ev_loc, ev_lit, ev_let, ev_call, ev_prim, ev_len, ev_get, ev_tup, ev_same, ev_less, evs, List.getElem?_cons_zero,
     List.getElem?_cons_succ, Option.bind_some, Option.bind_assoc, sub_nat, add_nat, fld_def, Nat.add_sub_cancel] at $h:ident))

section
variable {x y v : Value} {a b : Option Value}
theorem of_same (h : same x y a b = some v) (hv : v ≠ .none) : ∃ m n, x = .nat m ∧ y = .nat n ∧ (m = n ∧ a = some v ∨ m ≠ n ∧ b = some v) := by
  cases x <;> cases y <;> simp only [same] at h <;> try exact absurd (Option.some.inj h).symm hv
  rename_i m n
  refine ⟨m, n, rfl, rfl, ?_⟩
  by_cases e : m = n
  · rw [ite_eq_left e] at h; exact .inl ⟨e, h⟩
  · rw [ite_eq_right e] at h; exact .inr ⟨e, h⟩
theorem of_less (h : less x y a b = some v) (hv : v ≠ .none) : ∃ m n, x = .nat m ∧ y = .nat n ∧ (m < n ∧ a = some v ∨ n ≤ m ∧ b = some v) := by
  cases x <;> cases y <;> simp only [less] at h <;> try exact absurd (Option.some.inj h).symm hv
  rename_i m n
  refine ⟨m, n, rfl, rfl, ?_⟩
  by_cases e : m < n
  · rw [ite_eq_left e] at h; exact .inl ⟨e, h⟩
  · rw [ite_eq_right e] at h; exact .inr ⟨by omega, h⟩
theorem yes_ne : yes ≠ .none := by simp [yes, Value.none, option]
theorem yes_ne_no : yes ≠ no := by simp [yes, no]
theorem nat_ne {n : Nat} : Value.nat n ≠ .none := by simp [Value.none, option]
theorem case_ne {n : Nat} {c j w} : Value.nat n ≠ .case c j w := by simp

/-- An operation that gives a number got two. -/
theorem of_op {op : LoomE4.PrimOp} (ho : op ≠ .divmod) (hc : op ≠ .compare) {n : Nat} (h : (primEvent op x y).2 = .nat n) :
    ∃ a b, x = .nat a ∧ y = .nat b := by
  cases x <;> cases y <;> first | exact ⟨_, _, rfl, rfl⟩ | (cases op <;> simp [primEvent, Value.none, option] at h ho hc)
end

/-- Beyond some place a value has no field. -/
theorem ends (v : Value) : ∃ n, ∀ i, n ≤ i → fld v i = .none := by
  cases v with
  | tuple vs => exact ⟨vs.length, fun i h => by rw [fld, get_nat, List.getElem?_eq_none h]; rfl⟩
  | nat _ => exact ⟨0, fun _ _ => rfl⟩
  | case _ _ _ => exact ⟨0, fun _ _ => rfl⟩
theorem fld_none (i : Nat) : fld .none i = .none := rfl

/-- If the first m fields of v are values of f, then v is a tuple that begins with them. -/
theorem first_fields {α : Type} {f : α → Value} (hf : ∀ x, f x ≠ .none) {v : Value} {vs : List Value} (hv : v = .tuple vs) :
    ∀ {m : Nat}, (∀ i, i < m → ∃ x, fld v i = f x) → ∃ (xs : List α) (rest : List Value), vs = xs.map f ++ rest ∧ xs.length = m := by
  subst hv
  induction vs with
  | nil =>
    intro m h
    cases m with
    | zero => exact ⟨[], [], rfl, rfl⟩
    | succ m => obtain ⟨x, hx⟩ := h 0 (by omega); exact absurd hx.symm (hf x)
  | cons v vs ih =>
    intro m h
    cases m with
    | zero => exact ⟨[], v :: vs, rfl, rfl⟩
    | succ m =>
      obtain ⟨x, hx⟩ := h 0 (by omega)
      obtain ⟨xs, rest, h1, h2⟩ := ih (m := m) fun i hi => by
        obtain ⟨y, hy⟩ := h (i + 1) (by omega)
        exact ⟨y, by simpa [fld, get_nat] using hy⟩
      refine ⟨x :: xs, rest, ?_, by simp [h2]⟩
      have : v = f x := by simpa [fld, get_nat] using hx
      rw [this, h1]; rfl
theorem same_nat (m n : Nat) (a b : Option Value) : same (.nat m) (.nat n) a b = if m = n then a else b := rfl
theorem less_nat (m n : Nat) (a b : Option Value) : less (.nat m) (.nat n) a b = if m < n then a else b := rfl
/-- As `body`, for the goal. -/
macro "goes " value:ident text:ident : tactic => `(tactic|
  (rw [$value:ident, $text:ident]
   simp only [ev_loc, ev_lit, ev_let, ev_call, ev_prim, ev_len, ev_get, ev_tup, ev_same, ev_less, evs, List.getElem?_cons_zero,
     List.getElem?_cons_succ, Option.bind_some, Option.bind_assoc, sub_nat, add_nat, fld_def, Nat.add_sub_cancel]))

theorem ok_nats (P : Program) (xs : List Nat) : Value.allOk P (xs.map .nat) = true := by
  rw [Value.allOk_iff]; intro v hv
  obtain ⟨r, _, rfl⟩ := List.mem_map.1 hv; rfl

/-- A tuple whose fields are the values f x, for the x of a list as long as it. -/
theorem all_fields {α : Type} {f : α → Value} {vs : List Value} {xs : List α} (hl : xs.length = vs.length)
    (h : ∀ i x, xs[i]? = some x → fld (.tuple vs) i = f x) : vs = xs.map f := by
  apply List.ext_getElem (by simp [hl])
  intro i h1 h2
  have h3 : i < xs.length := by omega
  have := h i (xs[i]) (List.getElem?_eq_getElem h3)
  rw [fld, get_nat, List.getElem?_eq_getElem h1] at this
  simpa using this
theorem fld_field {α : Type} {f : α → Value} {xs : List α} {i : Nat} {x : α} (h : xs[i]? = some x) : fld (.tuple (xs.map f)) i = f x := by
  rw [fld, get_nat, List.getElem?_map, h]; rfl
end LoomE4.Back
