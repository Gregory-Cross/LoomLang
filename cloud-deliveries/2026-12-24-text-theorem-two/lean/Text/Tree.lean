import Text.Assumed
/-
What the proof needs to know of the layout: numbers, rows, arrays, and what an operation does with its operands.
-/
namespace LoomText
open LoomE3

/-! ## Parts of lists -/

/-- `part` stands in the list from place n on. -/
def Stands {α} (whole part : List α) (n : Nat) : Prop := ∀ j r, part[j]? = some r → whole[n + j]? = some r

theorem Stands.left {α} {w a b : List α} {n} (h : Stands w (a ++ b) n) : Stands w a n := by
  intro j r hj
  have : j < a.length := (List.getElem?_eq_some_iff.1 hj).1
  exact h j r (by rw [List.getElem?_append_left this]; exact hj)

theorem Stands.right {α} {w a b : List α} {n m} (h : Stands w (a ++ b) n) (hm : a.length = m) : Stands w b (n + m) := by
  intro j r hj
  have := h (a.length + j) r (by rw [List.getElem?_append_right (by omega)]; simpa using hj)
  rwa [← Nat.add_assoc, hm] at this

theorem Stands.one {α} {w : List α} {r : α} {n} (h : Stands w [r] n) : w[n]? = some r := h 0 r rfl

theorem lookup_mem : ∀ {l : List (Nat × List Nat)}, l.Pairwise (·.1 ≠ ·.1) → ∀ p ∈ l, l.lookup p.1 = some p.2
  | [], _, p, h => by simp at h
  | q :: l, hl, p, h => by
    rw [List.pairwise_cons] at hl
    rcases List.mem_cons.1 h with rfl | h
    · simp [List.lookup]
    · have : (p.1 == q.1) = false := by simpa using (hl.1 p h).symm
      simp only [List.lookup, this]
      exact lookup_mem hl.2 p h

/-! ## Numbers -/

mutual
theorem Form.size_pos : ∀ e : Form, 0 < e.size
  | .loc _ _ | .lit _ _ => by simp [Form.size]
  | .letIn _ _ _ | .op _ _ _ => by simp [Form.size]
theorem Form.temps_pos : ∀ e : Form, 0 < e.temps
  | .loc _ _ | .lit _ _ => by simp [Form.temps]
  | .letIn _ a _ => by have := a.temps_pos; simp only [Form.temps]; omega
  | .op _ _ _ => by simp [Form.temps]
end

mutual
theorem Form.rows_length (d ch) : ∀ (e : Form) sc n v b up k, (e.rows d ch sc n v b up k).length = e.size
  | .loc _ _, _, _, _, _, _, _ | .lit _ _, _, _, _, _, _, _ => rfl
  | .letIn _ a e, sc, n, v, b, up, k => by
    simp only [Form.rows, List.length_append, List.length_singleton, a.rows_length, e.rows_length, Form.size]; omega
  | .op _ _ es, sc, n, v, b, up, k => by simp only [Form.rows, List.length_append, List.length_singleton, es.rows_length, Form.size]
theorem Forms.rows_length (d ch) : ∀ (es : Forms) sc n v b up k, (es.rows d ch sc n v b up k).length = es.size
  | .nil, _, _, _, _, _, _ => rfl
  | .cons e es, sc, n, v, b, up, k => by simp only [Forms.rows, List.length_append, e.rows_length, es.rows_length, Forms.size]
end

/-- The last row of a form is its own, and names the form's last cell. -/
theorem root_row {w : List Row} {d ch} (e : Form) {sc n v b up k} (h : Stands w (e.rows d ch sc n v b up k) n) :
    ∃ r, w[n + e.size - 1]? = some r ∧ r.dest = b + e.temps - 1 := by
  cases e with
  | loc s i => exact ⟨_, Stands.one h, rfl⟩
  | lit s l => exact ⟨_, Stands.one h, rfl⟩
  | letIn s a e =>
    have := Stands.one ((h.right (a.rows_length ..)).right (e.rows_length ..))
    have hn : n + (Form.letIn s a e).size - 1 = n + a.size + e.size := by simp only [Form.size]; omega
    exact ⟨_, by rw [hn]; exact this, by simp only [rowOf, Form.temps]; omega⟩
  | op s o es =>
    have := Stands.one (h.right (es.rows_length ..))
    have hn : n + (Form.op s o es).size - 1 = n + es.size := by simp only [Form.size]; omega
    exact ⟨_, by rw [hn]; exact this, by simp only [rowOf, Form.temps]; omega⟩

mutual
theorem Form.tables_ok : ∀ (e : Form) (n : Nat), (∀ p ∈ e.tables n, n ≤ p.1 ∧ p.1 < n + e.size) ∧ (e.tables n).Pairwise (·.1 ≠ ·.1)
  | .loc _ _, _ | .lit _ _, _ => by simp [Form.tables]
  | .letIn _ a e, n => by
    have ⟨a1, a2⟩ := a.tables_ok n
    have ⟨e1, e2⟩ := e.tables_ok (n + a.size)
    simp only [Form.tables, Form.size, List.pairwise_append, List.mem_append, List.mem_singleton, List.pairwise_singleton]
    refine ⟨?_, a2, ⟨e2, trivial, ?_⟩, ?_⟩
    · rintro p (h | h | rfl)
      · have := a1 p h; omega
      · have := e1 p h; omega
      · simp only; omega
    · rintro p hp q rfl; have := e1 p hp; simp only; omega
    · rintro p hp q (hq | rfl)
      · have := a1 p hp; have := e1 q hq; omega
      · have := a1 p hp; simp only; omega
  | .op _ _ es, n => by
    have ⟨a1, a2⟩ := es.tables_ok n
    simp only [Form.tables, Form.size]
    split
    · exact ⟨fun p h => by have := a1 p (by simpa using h); omega, by simpa using a2⟩
    · simp only [List.pairwise_append, List.mem_append, List.mem_singleton, List.pairwise_singleton]
      refine ⟨?_, a2, trivial, ?_⟩
      · rintro p (h | rfl)
        · have := a1 p h; omega
        · simp only; omega
      · rintro p hp q rfl; have := a1 p hp; simp only; omega
theorem Forms.tables_ok : ∀ (es : Forms) (n : Nat), (∀ p ∈ es.tables n, n ≤ p.1 ∧ p.1 < n + es.size) ∧ (es.tables n).Pairwise (·.1 ≠ ·.1)
  | .nil, _ => by simp [Forms.tables]
  | .cons e es, n => by
    have ⟨a1, a2⟩ := e.tables_ok n
    have ⟨e1, e2⟩ := es.tables_ok (n + e.size)
    simp only [Forms.tables, Forms.size, List.pairwise_append, List.mem_append]
    refine ⟨?_, a2, e2, ?_⟩
    · rintro p (h | h)
      · have := a1 p h; omega
      · have := e1 p h; omega
    · intro p hp q hq; have := a1 p hp; have := e1 q hq; omega
end

theorem Forms.exprs_length (d pool) : ∀ es : Forms, (es.exprs d pool).length = es.count
  | .nil => rfl
  | .cons e es => by simp [Forms.exprs, Forms.count, es.exprs_length d pool]

theorem Forms.dests_length : ∀ (es : Forms) b, (es.dests b).length = es.count
  | .nil, _ => rfl
  | .cons e es, b => by simp [Forms.dests, Forms.count, es.dests_length]

theorem Forms.dests_range : ∀ (es : Forms) (b j : Nat), j ∈ es.dests b → b ≤ j ∧ j < b + es.temps
  | .nil, _, _, h => by simp [Forms.dests] at h
  | .cons e es, b, j, h => by
    have := e.temps_pos
    simp only [Forms.dests, List.mem_cons, Forms.temps] at h ⊢
    rcases h with rfl | h
    · omega
    · have := es.dests_range _ _ h; omega

theorem Forms.dests_nodup : ∀ (es : Forms) (b : Nat), (es.dests b).Nodup
  | .nil, _ => by simp [Forms.dests]
  | .cons e es, b => by
    have := e.temps_pos
    simp only [Forms.dests, List.nodup_cons]
    exact ⟨fun h => by have := es.dests_range _ _ h; omega, es.dests_nodup _⟩

/-! ## Cells -/

/-- The values vs, one after another, in the cells ds. -/
def fill (c : Nat → Option Value) : List Nat → List Value → Nat → Option Value
  | d :: ds, v :: vs => fill (put c d (some v)) ds vs
  | _, _ => c

theorem fill_other : ∀ {ds : List Nat} {vs : List Value} {c : Nat → Option Value} {j : Nat}, j ∉ ds → fill c ds vs j = c j
  | [], _, _, _, _ => rfl
  | _ :: _, [], _, _, _ => rfl
  | d :: ds, v :: vs, c, j, h => by
    simp only [List.mem_cons, not_or] at h
    simp only [fill]; rw [fill_other h.2]; simp [put, h.1]

theorem fill_full : ∀ {ds : List Nat} {vs : List Value} {c : Nat → Option Value} {j : Nat}, ds.Nodup → vs.length = ds.length → j ∈ ds →
    ∃ v, fill c ds vs j = some v
  | [], _, _, _, _, _, h => by simp at h
  | _ :: _, [], _, _, _, h, _ => by simp at h
  | d :: ds, v :: vs, c, j, hn, hl, h => by
    rw [List.nodup_cons] at hn
    by_cases hj : j ∈ ds
    · simp only [fill]; exact fill_full hn.2 (by simpa using hl) hj
    · have : j = d := by simpa [hj] using h
      exact ⟨v, by simp only [fill]; rw [fill_other hj]; simp [put, this]⟩

/-! ## Operations -/

/-- A form with children first obtains them. -/
theorem plan_op (P : Program) (s : Site) (o : LoomE3.Op) (es : List Expr) (env : List Value) (k : List Frame) (h : takes o es.length = true) :
    plan P (.eval env (exprOf s o es)) k = .move (.obtain env s o [] es) k := by
  cases o with
  | prim o => match es, h with | [a, b], _ => rfl
  | tup => rfl
  | cas c j => match es, h with | [a], _ => rfl
  | len => match es, h with | [a], _ => rfl
  | get => match es, h with | [a, b], _ => rfl
  | call f => simp [takes] at h

/-- With its number of operands every operation has an event, which gives a value. -/
theorem event_of (o : LoomE3.Op) (vs : List Value) (h : takes o vs.length = true) : ∃ q v, o.event vs = some (q, .ret v) := by
  cases o with
  | prim o => match vs, h with | [a, b], _ => exact ⟨_, _, rfl⟩
  | tup => exact ⟨_, _, rfl⟩
  | cas c j => match vs, h with | [a], _ => exact ⟨_, _, rfl⟩
  | len => match vs, h with | [a], _ => exact ⟨_, _, rfl⟩
  | get => match vs, h with | [a, b], _ => exact ⟨_, _, rfl⟩
  | call f => simp [takes] at h

theorem find_choice {ch : List (Chars × Nat)} {x : Chars × Nat} (h : ch.contains x = true) : ch[ch.findIdx (· == x)]? = some x := by
  have hx : ∃ y ∈ ch, (y == x) = true := ⟨x, by simpa using h, by simp⟩
  have hl := List.findIdx_lt_length_of_exists hx
  rw [List.getElem?_eq_getElem hl]
  have := List.findIdx_getElem (w := hl)
  simpa using this

end LoomText
