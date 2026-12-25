import Shelf4.Meaning
/-
Reading a body. `read` turns `ev` of a body into comparisons of values and calls, without sites; the lemmas on `Is`
turn "the value is a yes" into a statement of ordinary logic. Both work on inputs of any kind, right or wrong.
`read` covers the forms that program 08 uses. It has no rule for `cas` and none for a case analysis with an else.
-/
namespace LoomE4

/-! ## Three words for the three uses of case analysis -/

/-- What a comparison of x and y with one branch for each answer returns: a, b or c; none if one of them is no natural. -/
def cmp (x y : Value) (a b c : Option Value) : Option Value :=
  match x, y with
  | .nat x, .nat y => if x < y then a else if x = y then b else c
  | _, _ => some .none

/-- The answer of a comparison put into numbers: i for less, j for equal, k for greater. -/
def tag (i j k x y : Nat) : Nat := if x < y then i else if x = y then j else k

/-- A comparison whose answers mean false (0) or true (1), and then a branch for false and one for true. -/
def test (i j k : Nat) (x y : Value) (a b : Option Value) : Option Value :=
  match x, y with
  | .nat x, .nat y => if tag i j k x y = 1 then b else a
  | _, _ => some .none

/-- What a case analysis of w over the choice c returns, if case j with payload v goes on with `b v j`. -/
def onCase (c : Choice) (w : Value) (b : Value → Nat → Option Value) : Option Value :=
  match w with
  | .case c' j v => if c' = c then b v j else some .none
  | _ => some .none

/-! ## Reading -/

section
variable {call : Nat → List Value → Option Value} {env : List Value} {s s' s₂ s₃ s₄ s₅ : Site}

theorem ev_loc {i} : ev call env (.loc s i) = env[i]? := by rw [ev]
theorem ev_lit {v} : ev call env (.lit s v) = some v := by rw [ev]
theorem ev_let {a b} : ev call env (.letIn s a b) = (ev call env a).bind fun v => ev call (v :: env) b := by rw [ev]
theorem ev_call {f es} : ev call env (.call s f es) = (evs call env es).bind (call f) := by rw [ev]
theorem ev_tup {es} : ev call env (.tup s es) = (evs call env es).bind fun vs => some (.tuple vs) := by rw [ev]
theorem ev_prim {op l r} : ev call env (.prim s op l r) =
    (ev call env l).bind fun x => (ev call env r).bind fun y => some (primEvent op x y).2 := by rw [ev]
theorem ev_len {t} : ev call env (.len s t) = (ev call env t).bind fun v => some (lengthEvent v).2 := by rw [ev]
theorem ev_get {t i} : ev call env (.get s t i) =
    (ev call env t).bind fun x => (ev call env i).bind fun y => some (getEvent x y).2 := by rw [ev]

theorem ev_on {e c arms} : ev call env (.caseOf s e c arms none) =
    (ev call env e).bind fun w => onCase c w fun v j => evArms call env v j none arms := by
  rw [ev]; rfl
theorem ev_onLoc {i c arms} : ev call env (.caseOf s (.loc s' i) c arms none) =
    env[i]?.bind fun w => onCase c w fun v j => evArms call env v j none arms := by rw [ev_on, ev_loc]
theorem ev_onCall {f es c arms} : ev call env (.caseOf s (.call s' f es) c arms none) =
    ((evs call env es).bind (call f)).bind fun w => onCase c w fun v j => evArms call env v j none arms := by rw [ev_on, ev_call]

theorem ev_cmp {l r a b c} : ev call env (.caseOf s (.prim s' .compare l r) ⟨"order", 3⟩ [(0, a), (1, b), (2, c)] none) =
    (ev call env l).bind fun x => (ev call env r).bind fun y =>
      cmp x y (ev call (.tuple [] :: env) a) (ev call (.tuple [] :: env) b) (ev call (.tuple [] :: env) c) := by
  rw [ev_on, ev_prim]
  cases ev call env l <;> cases ev call env r <;> try rfl
  rename_i x y
  cases x <;> cases y <;> try rfl
  simp only [Option.bind_some, primEvent, orderOf, order, onCase, ite_true, cmp]
  split
  · rfl
  · split <;> rfl

/-- The form in which the shelf's programs write a guard. -/
theorem ev_test {l r e₀ e₁} {i j k : Nat} (hi : i < 2) (hj : j < 2) (hk : k < 2) :
    ev call env (.caseOf s (.caseOf s' (.prim s₂ .compare l r) ⟨"order", 3⟩ [(0, .lit s₃ (.case ⟨"truth", 2⟩ i (.tuple []))),
        (1, .lit s₄ (.case ⟨"truth", 2⟩ j (.tuple []))), (2, .lit s₅ (.case ⟨"truth", 2⟩ k (.tuple [])))] none)
        ⟨"truth", 2⟩ [(0, e₀), (1, e₁)] none) =
      (ev call env l).bind fun x => (ev call env r).bind fun y =>
        test i j k x y (ev call (.tuple [] :: env) e₀) (ev call (.tuple [] :: env) e₁) := by
  rw [ev_on, ev_cmp]
  cases ev call env l <;> cases ev call env r <;> try rfl
  rename_i x y
  cases x <;> cases y <;> try rfl
  rename_i x y
  have h {i} (h : i < 2) : (onCase ⟨"truth", 2⟩ (.case ⟨"truth", 2⟩ i (.tuple [])) fun v j => evArms call env v j none [(0, e₀), (1, e₁)]) =
      if i = 1 then ev call (.tuple [] :: env) e₁ else ev call (.tuple [] :: env) e₀ := by
    have : i = 0 ∨ i = 1 := by omega
    rcases this with rfl | rfl <;> simp [onCase, evArms]
  simp only [Option.bind_some, cmp, test, tag, ev_lit]
  split
  · exact h hi
  · split
    · exact h hj
    · exact h hk
end

/-- Turns the value of a body into an expression without sites. -/
macro "read" : tactic => `(tactic| simp (disch := decide) only [ev_loc, ev_lit, ev_let, ev_call, ev_tup, ev_prim, ev_len, ev_get,
  ev_onLoc, ev_onCall, ev_cmp, ev_test, evs, evArms, Option.bind_some, List.getElem?_cons_zero, List.getElem?_cons_succ])

/-! ## On naturals -/

section
variable {x y m n : Nat} {a b c : Option Value} {i j k : Nat}
theorem cmp_nat : cmp (.nat x) (.nat y) a b c = if x < y then a else if x = y then b else c := rfl
theorem test_nat : test i j k (.nat x) (.nat y) a b = if tag i j k x y = 1 then b else a := rfl
theorem tag_lt : tag 1 0 0 x y = 1 ↔ x < y := by grind [tag]
theorem tag_eq : tag 0 1 0 x y = 1 ↔ x = y := by grind [tag]
theorem tag_gt : tag 0 0 1 x y = 1 ↔ y < x := by grind [tag]
theorem tag_le : tag 1 1 0 x y = 1 ↔ x ≤ y := by grind [tag]
theorem tag_ne : tag 1 0 1 x y = 1 ↔ x ≠ y := by grind [tag]
theorem tag_ge : tag 0 1 1 x y = 1 ↔ y ≤ x := by grind [tag]
theorem add_nat : (primEvent .add (.nat x) (.nat y)).2 = .nat (x + y) := rfl
theorem sub_nat : (primEvent .sub (.nat x) (.nat y)).2 = .nat (x - y) := rfl
end

/-! ## Which answers are possible -/

/-- There is a value, and it is one of S. -/
def Is (S : Value → Prop) (o : Option Value) : Prop := ∃ w, o = some w ∧ S w

section
variable {S : Value → Prop} {a b c : Option Value}
theorem is_some {w} : Is S (some w) ↔ S w := by simp [Is]
theorem is_none : ¬ Is S none := by simp [Is]
theorem is_bind {o : Option Value} {f} : Is S (o.bind f) ↔ ∃ w, o = some w ∧ Is S (f w) := by
  cases o <;> simp [Is]
theorem is_cmp (hS : ¬ S .none) {x y} : Is S (cmp x y a b c) ↔ ∃ m n, x = .nat m ∧ y = .nat n ∧
    (m < n ∧ Is S a ∨ m = n ∧ Is S b ∨ n < m ∧ Is S c) := by
  cases x <;> cases y <;> simp [cmp, is_some, hS]
  rename_i m n
  rcases Nat.lt_trichotomy m n with h | h | h
  · simp [h, Nat.not_lt.2 (Nat.le_of_lt h), Nat.ne_of_lt h]
  · simp [h]
  · simp [h, Nat.not_lt.2 (Nat.le_of_lt h), Nat.ne_of_gt h]
theorem is_test (hS : ¬ S .none) {i j k x y} (ha : ¬ Is S a) : Is S (test i j k x y a b) ↔
    ∃ m n, x = .nat m ∧ y = .nat n ∧ tag i j k m n = 1 ∧ Is S b := by
  cases x <;> cases y <;> simp [test, is_some, hS]
  split <;> simp [*]
theorem is_onCase (hS : ¬ S .none) {c w b} : Is S (onCase c w b) ↔ ∃ j v, w = .case c j v ∧ Is S (b v j) := by
  cases w <;> simp [onCase, is_some, hS]
  rename_i c' j v
  by_cases h : c' = c
  · simp only [h, ite_true]
    exact ⟨fun h => ⟨j, v, ⟨trivial, rfl, rfl⟩, h⟩, fun ⟨_, _, ⟨_, rfl, rfl⟩, h⟩ => h⟩
  · simp [h, is_some, hS]
end

/-- truth.1 with any payload: what a guard takes for true. -/
def Yes (w : Value) : Prop := ∃ v, w = .case ⟨"truth", 2⟩ 1 v
theorem not_yes_none : ¬ Yes .none := by simp [Yes, Value.none, option]
theorem not_yes_no {v} : ¬ Yes (.case ⟨"truth", 2⟩ 0 v) := by simp [Yes]
theorem yes_yes {v} : Yes (.case ⟨"truth", 2⟩ 1 v) := ⟨v, rfl⟩

/-- A guard on the answer of a call. -/
theorem is_guard {S : Value → Prop} (hS : ¬ S .none) {o a b : Option Value} (ha : ¬ Is S a) :
    Is S (o.bind fun w => onCase ⟨"truth", 2⟩ w fun _ j => if 0 = j then a else if 1 = j then b else none) ↔ Is Yes o ∧ Is S b := by
  simp only [is_bind, is_onCase hS]
  constructor
  · rintro ⟨_, h, j, v, rfl, h'⟩
    split at h'
    · exact absurd h' ha
    · split at h'
      · subst_vars; exact ⟨⟨_, rfl, v, rfl⟩, h'⟩
      · exact absurd h' is_none
  · rintro ⟨⟨_, h, v, rfl⟩, h'⟩; exact ⟨_, h, 1, v, rfl, h'⟩

/-- A length is known only of a tuple. -/
theorem length_nat {w m} : (lengthEvent w).2 = .nat m ↔ ∃ vs, w = .tuple vs ∧ vs.length = m := by
  cases w <;> simp [lengthEvent, Value.none]
theorem get_nat {vs i} : (getEvent (.tuple vs) (.nat i)).2 = (vs[i]?).getD .none := by
  simp only [getEvent]; cases vs[i]? <;> rfl
theorem get_first {v vs} : (getEvent (.tuple (v :: vs)) (.nat 0)).2 = v := rfl
theorem get_second {u v vs} : (getEvent (.tuple (u :: v :: vs)) (.nat 1)).2 = v := rfl

end LoomE4
