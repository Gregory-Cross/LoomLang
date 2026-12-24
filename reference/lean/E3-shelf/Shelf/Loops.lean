import Shelf.Reading
/-
What programs 11 and 13 need beside `Reading.lean`, and any program that is written like them: comparisons that are calls (`eq`, `le`, `lt`
return a truth), a choice between two branches that both matter, loops that count up from i to n, and sums and counts below n.
-/
namespace LoomE3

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
      (2, .lit s₆ (.case ⟨"truth", 2⟩ k (.tuple [])))] none) = ask i j k x y := by read; rfl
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

/-! ## Loops -/

/-- A loop that checks G i and goes on, and at n checks E: from i on it says yes if E n and all G k from i to n hold. -/
theorem loop_end {n : Nat} {E F G : Nat → Prop} (h : ∀ i, F i ↔ i < n ∧ G i ∧ F (i + 1) ∨ i = n ∧ E i) (i : Nat) :
    F i ↔ i ≤ n ∧ E n ∧ ∀ k, i ≤ k → k < n → G k := by
  rw [h]
  by_cases hi : i < n
  · rw [loop_end h (i + 1)]
    constructor
    · rintro (⟨_, h1, _, e, h2⟩ | h)
      · exact ⟨by omega, e, fun k hk hn => if e : i = k then e ▸ h1 else h2 k (by omega) hn⟩
      · omega
    · rintro ⟨_, e, h⟩; exact .inl ⟨hi, h i (Nat.le_refl i) hi, hi, e, fun k hk hn => h k (by omega) hn⟩
  · constructor
    · rintro (h | ⟨rfl, e⟩)
      · exact absurd h.1 hi
      · exact ⟨Nat.le_refl _, e, fun k _ _ => by omega⟩
    · rintro ⟨h, e, _⟩
      have : i = n := by omega
      exact .inr ⟨this, this ▸ e⟩
termination_by n - i

/-- The same from 0, without a check at the end. -/
theorem loop_all {n : Nat} {F G : Nat → Prop} (h : ∀ i, F i ↔ i < n ∧ G i ∧ F (i + 1) ∨ i = n) : F 0 ↔ ∀ k, k < n → G k := by
  rw [loop_end (E := fun _ => True) (F := F) (G := G) (by simpa using h) 0]; simp

/-- A loop whose state at i is `st i` returns what it returns at n. -/
theorem loop_run {α β : Type} {n : Nat} {F : Nat → α → β} {st : Nat → α} (h : ∀ i, i < n → F i (st i) = F (i + 1) (st (i + 1))) :
    F 0 (st 0) = F n (st n) := by
  suffices ∀ k, k ≤ n → F 0 (st 0) = F k (st k) from this n (Nat.le_refl n)
  intro k
  induction k with
  | zero => intro; rfl
  | succ k ih => intro hk; rw [ih (by omega), h k (by omega)]

/-! ## Sums and counts -/

/-- f 0 + … + f (n − 1) -/
def sumTo (f : Nat → Nat) (n : Nat) : Nat := ((List.range n).map f).sum
/-- How many numbers below n have the property p. -/
def count (p : Nat → Prop) [DecidablePred p] (n : Nat) : Nat := ((List.range n).filter p).length

theorem sumTo_zero {f} : sumTo f 0 = 0 := rfl
theorem sumTo_succ {f n} : sumTo f (n + 1) = sumTo f n + f n := by simp [sumTo, List.range_succ]
theorem sumTo_congr {f g : Nat → Nat} {n} (h : ∀ i, i < n → f i = g i) : sumTo f n = sumTo g n := by
  unfold sumTo; congr 1; exact List.map_congr_left fun i hi => h i (List.mem_range.1 hi)
theorem sumTo_count {p : Nat → Prop} [DecidablePred p] {n} : sumTo (fun i => if p i then 1 else 0) n = count p n := by
  induction n with
  | zero => rfl
  | succ n ih => rw [sumTo_succ, ih]; simp only [count, List.range_succ, List.filter_append, List.length_append]; congr 1; by_cases h : p n <;> simp [h]
theorem count_succ {p : Nat → Prop} [DecidablePred p] {n} : count p (n + 1) = if p n then count p n + 1 else count p n := by
  rw [← sumTo_count, sumTo_succ, sumTo_count]; split <;> rfl
theorem count_congr {p q : Nat → Prop} [DecidablePred p] [DecidablePred q] {n} (h : ∀ i, i < n → (p i ↔ q i)) : count p n = count q n := by
  rw [← sumTo_count, ← sumTo_count]; exact sumTo_congr fun i hi => by simp [h i hi]
theorem count_le {p q : Nat → Prop} [DecidablePred p] [DecidablePred q] {n} (h : ∀ i, i < n → p i → q i) : count p n ≤ count q n := by
  induction n with
  | zero => exact Nat.le_refl _
  | succ n ih =>
    have := ih fun i hi => h i (by omega)
    have := h n (by omega)
    rw [count_succ, count_succ]; split <;> split <;> first | omega | (rename_i hp hq; exact absurd (this hp) hq)

theorem sumTo_eq_zero {f n} : sumTo f n = 0 ↔ ∀ i, i < n → f i = 0 := by
  induction n with
  | zero => simp [sumTo_zero]
  | succ n ih => rw [sumTo_succ, Nat.add_eq_zero_iff, ih]; exact ⟨fun ⟨h, h'⟩ i hi => if e : i = n then e ▸ h' else h i (by omega),
      fun h => ⟨fun i hi => h i (by omega), h n (by omega)⟩⟩

/-- A property that some number has, some least number has. -/
theorem exists_least {P : Nat → Prop} (d : Nat) (h : P d) : ∃ m, P m ∧ ∀ e, P e → m ≤ e := by
  induction d using Nat.strongRecOn with
  | ind d ih =>
    by_cases h' : ∃ e, e < d ∧ P e
    · obtain ⟨e, he, h'⟩ := h'; exact ih e he h'
    · exact ⟨d, h, fun e he => Nat.le_of_not_lt fun hl => h' ⟨e, hl, he⟩⟩

/-- If f takes the numbers with p one by one to all numbers with q, there are equally many. -/
theorem count_map {p q : Nat → Prop} [DecidablePred p] [DecidablePred q] {m n : Nat} {f : Nat → Nat}
    (hf : ∀ i, i < m → p i → f i < n ∧ q (f i)) (inj : ∀ i j, i < m → j < m → p i → p j → f i = f j → i = j)
    (onto : ∀ d, d < n → q d → ∃ i, i < m ∧ p i ∧ f i = d) : count p m = count q n := by
  have hm : ∀ {i}, i ∈ (List.range m).filter p ↔ i < m ∧ p i := by simp
  have hn : ∀ {i}, i ∈ (List.range n).filter q ↔ i < n ∧ q i := by simp
  have hp : (((List.range m).filter p).map f).Perm ((List.range n).filter q) := by
    refine (List.perm_ext_iff_of_nodup ?_ (List.nodup_range.filter _)).2 fun d => ?_
    · exact List.pairwise_map.2 ((List.nodup_range.filter _).imp_of_mem fun ha hb hne h =>
        hne (inj _ _ (hm.1 ha).1 (hm.1 hb).1 (hm.1 ha).2 (hm.1 hb).2 h))
    · rw [List.mem_map, hn]
      exact ⟨fun ⟨i, hi, e⟩ => e ▸ hf i (hm.1 hi).1 (hm.1 hi).2, fun ⟨hd, hq⟩ => let ⟨i, hi, hp, e⟩ := onto d hd hq; ⟨i, hm.2 ⟨hi, hp⟩, e⟩⟩
  simpa [count] using hp.length_eq

/-! ## Rows of numbers -/

/-- Field i of the tuple T, none if it has no such field. -/
scoped notation:max T:max "⟦" i "⟧" => Prod.snd (getEvent T (Value.nat i))

/-- The tuple of the numbers in w. -/
def row (w : List Nat) : Value := .tuple (w.map .nat)
/-- The tuple of such rows. -/
def rows (G : List (List Nat)) : Value := .tuple (G.map row)
/-- Field i of w, or 0 outside. -/
def at_ (w : List Nat) (i : Nat) : Nat := (w[i]?).getD 0

theorem get_inside {vs : List Value} {i : Nat} {v : Value} (h : vs[i]? = some v) : (Value.tuple vs)⟦i⟧ = v := by rw [get_nat, h]; rfl
theorem get_row {w : List Nat} {i : Nat} (h : i < w.length) : (row w)⟦i⟧ = .nat (at_ w i) := get_inside (by simp [at_, h])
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

end LoomE3
