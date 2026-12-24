import Text.Assumed
/-
What the proof needs to know of the layout: numbers, rows, arrays, and what an operation does with its operands.
-/
namespace LoomText4
open LoomE4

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

theorem lookup_mem {α} : ∀ {l : List (Nat × α)}, l.Pairwise (·.1 ≠ ·.1) → ∀ p ∈ l, l.lookup p.1 = some p.2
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
  | .letIn _ _ _ | .op _ _ _ | .caseOf _ _ _ _ => by simp [Form.size]
end

mutual
theorem Form.rows_length (d ch fs) : ∀ (e : Form) sc n v b w up k, (e.rows d ch fs sc n v b w up k).length = e.size
  | .loc _ _, _, _, _, _, _, _, _ | .lit _ _, _, _, _, _, _, _, _ => rfl
  | .letIn _ a e, sc, n, v, b, w, up, k => by
    simp only [Form.rows, List.length_append, List.length_singleton, a.rows_length, e.rows_length, Form.size]; omega
  | .op _ _ es, sc, n, v, b, w, up, k => by simp only [Form.rows, List.length_append, List.length_singleton, es.rows_length, Form.size]
  | .caseOf _ e _ ps, sc, n, v, b, w, up, k => by
    simp only [Form.rows, List.length_append, List.length_singleton, e.rows_length, ps.rows_length, Form.size]; omega
theorem Forms.rows_length (d ch fs) : ∀ (es : Forms) sc n v b up k, (es.rows d ch fs sc n v b up k).length = es.size
  | .nil, _, _, _, _, _, _ => rfl
  | .cons e es, sc, n, v, b, up, k => by simp only [Forms.rows, List.length_append, e.rows_length, es.rows_length, Forms.size]
theorem Paths.rows_length (d ch i) : ∀ (ps : Paths) sc n v b w k, (ps.rows d ch fs i sc n v b w k).length = ps.size
  | .nil, _, _, _, _, _, _ => rfl
  | .els e, sc, n, v, b, w, k => by simp only [Paths.rows, e.rows_length, Paths.size]
  | .arm _ e ps, sc, n, v, b, w, k => by simp only [Paths.rows, List.length_append, e.rows_length, ps.rows_length, Paths.size]
end

/-- The last row of a form is its own, and names the cell of its value. -/
theorem root_row {rs : List Row} {d ch fs} (e : Form) {sc n v b w up k} (h : Stands rs (e.rows d ch fs sc n v b w up k) n) :
    ∃ r, rs[n + e.size - 1]? = some r ∧ r.dest = w := by
  cases e with
  | loc s i => exact ⟨_, Stands.one h, rfl⟩
  | lit s l => exact ⟨_, Stands.one h, rfl⟩
  | letIn s a e =>
    have := Stands.one ((h.right (a.rows_length ..)).right (e.rows_length ..))
    have hn : n + (Form.letIn s a e).size - 1 = n + a.size + e.size := by simp only [Form.size]; omega
    exact ⟨_, by rw [hn]; exact this, rfl⟩
  | op s o es =>
    have := Stands.one (h.right (es.rows_length ..))
    have hn : n + (Form.op s o es).size - 1 = n + es.size := by simp only [Form.size]; omega
    exact ⟨_, by rw [hn]; exact this, rfl⟩
  | caseOf s e c ps =>
    have := Stands.one ((h.right (e.rows_length ..)).right (ps.rows_length ..))
    have hn : n + (Form.caseOf s e c ps).size - 1 = n + e.size + ps.size := by simp only [Form.size]; omega
    exact ⟨_, by rw [hn]; exact this, rfl⟩

/-- Arrays with the numbers of rows from n on, m of them, each number once. -/
def Within {α} (l : List (Nat × α)) (n m : Nat) : Prop := (∀ p ∈ l, n ≤ p.1 ∧ p.1 < n + m) ∧ l.Pairwise (·.1 ≠ ·.1)

theorem Within.nil {α} (n m : Nat) : Within ([] : List (Nat × α)) n m := by simp [Within]
theorem Within.one {α} {i n m : Nat} {x : α} (h : n ≤ i ∧ i < n + m) : Within [(i, x)] n m := by simpa [Within] using h
theorem Within.more {α} {l : List (Nat × α)} {n m n' m' : Nat} (h : Within l n m) (h1 : n' ≤ n) (h2 : n + m ≤ n' + m') : Within l n' m' :=
  ⟨fun p hp => by have := h.1 p hp; omega, h.2⟩
theorem Within.append {α} {l l' : List (Nat × α)} {n m m' : Nat} (h : Within l n m) (h' : Within l' (n + m) m') : Within (l ++ l') n (m + m') := by
  refine ⟨fun p hp => ?_, List.pairwise_append.2 ⟨h.2, h'.2, fun p hp q hq => ?_⟩⟩
  · rcases List.mem_append.1 hp with hp | hp
    · have := h.1 p hp; omega
    · have := h'.1 p hp; omega
  · have := h.1 p hp; have := h'.1 q hq; omega

mutual
theorem Form.tables_ok : ∀ (e : Form) (n : Nat), Within (e.tables n) n e.size
  | .loc _ _, _ | .lit _ _, _ => .nil _ _
  | .letIn _ a e, n => by
    simp only [Form.tables, Form.size, Nat.add_assoc a.size]
    exact (a.tables_ok n).append ((e.tables_ok (n + a.size)).append (.one ⟨Nat.le_refl _, by omega⟩))
  | .op _ _ es, n => by
    simp only [Form.tables, Form.size]
    split
    · exact ((es.tables_ok n).append (.nil _ 1))
    · exact (es.tables_ok n).append (.one ⟨Nat.le_refl _, by omega⟩)
  | .caseOf _ e _ ps, n => by
    simp only [Form.tables, Form.size, Nat.add_assoc e.size]
    exact (e.tables_ok n).append ((ps.tables_ok (n + e.size)).append (.one ⟨Nat.le_refl _, by omega⟩))
theorem Forms.tables_ok : ∀ (es : Forms) (n : Nat), Within (es.tables n) n es.size
  | .nil, _ => .nil _ _
  | .cons e es, n => (e.tables_ok n).append (es.tables_ok (n + e.size))
theorem Paths.tables_ok : ∀ (ps : Paths) (n : Nat), Within (ps.tables n) n ps.size
  | .nil, _ => .nil _ _
  | .els e, n => e.tables_ok n
  | .arm _ e ps, n => (e.tables_ok n).append (ps.tables_ok (n + e.size))
end

mutual
theorem Form.armsOf_ok (d) : ∀ (e : Form) (n v : Nat), Within (e.armsOf d n v) n e.size
  | .loc _ _, _, _ | .lit _ _, _, _ => .nil _ _
  | .letIn _ a e, n, v => ((a.armsOf_ok d n v).append (e.armsOf_ok d (n + a.size) _)).more (Nat.le_refl _) (by simp only [Form.size]; omega)
  | .op _ _ es, n, v => (es.armsOf_ok d n v).more (Nat.le_refl _) (by simp only [Form.size]; omega)
  | .caseOf _ e _ ps, n, v => by
    simp only [Form.armsOf, Form.size, Nat.add_assoc]
    refine (e.armsOf_ok d n v).append ((ps.armsOf_ok d (n + e.size) _).append ?_)
    split
    · exact .nil _ 1
    · exact .one ⟨by omega, by omega⟩
theorem Forms.armsOf_ok (d) : ∀ (es : Forms) (n v : Nat), Within (es.armsOf d n v) n es.size
  | .nil, _, _ => .nil _ _
  | .cons e es, n, v => (e.armsOf_ok d n v).append (es.armsOf_ok d (n + e.size) _)
theorem Paths.armsOf_ok (d) : ∀ (ps : Paths) (n v : Nat), Within (ps.armsOf d n v) n ps.size
  | .nil, _, _ => .nil _ _
  | .els e, n, v => e.armsOf_ok d n v
  | .arm _ e ps, n, v => (e.armsOf_ok d n _).append (ps.armsOf_ok d (n + e.size) v)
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
    simp only [Forms.dests, List.mem_cons, Forms.temps] at h ⊢
    rcases h with rfl | h
    · omega
    · have := es.dests_range _ _ h; omega

theorem Forms.dests_nodup : ∀ (es : Forms) (b : Nat), (es.dests b).Nodup
  | .nil, _ => by simp [Forms.dests]
  | .cons e es, b => by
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
theorem plan_op (P : Program) (s : Site) (o : LoomE4.Op) (es : List Expr) (env : List Value) (k : List Frame) (h : takes o es.length = true) :
    plan P (.eval env (exprOf s o es)) k = .move (.obtain env s o [] es) k := by
  cases o with
  | prim o => match es, h with | [a, b], _ => rfl
  | tup => rfl
  | cas c j => match es, h with | [a], _ => rfl
  | len => match es, h with | [a], _ => rfl
  | get => match es, h with | [a, b], _ => rfl
  | call f => rfl

/-- With its number of operands every operation but a call has an event, which gives a value. -/
theorem event_of (o : LoomE4.Op) (vs : List Value) (h : takes o vs.length = true) (hc : ∀ g, o ≠ .call g) : ∃ q v, o.event vs = some (q, .ret v) := by
  cases o with
  | prim o => match vs, h with | [a, b], _ => exact ⟨_, _, rfl⟩
  | tup => exact ⟨_, _, rfl⟩
  | cas c j => match vs, h with | [a], _ => exact ⟨_, _, rfl⟩
  | len => match vs, h with | [a], _ => exact ⟨_, _, rfl⟩
  | get => match vs, h with | [a, b], _ => exact ⟨_, _, rfl⟩
  | call f => exact absurd rfl (hc f)

theorem find_choice {ch : List (Chars × Nat)} {x : Chars × Nat} (h : ch.contains x = true) : ch[ch.findIdx (· == x)]? = some x := by
  have hx : ∃ y ∈ ch, (y == x) = true := ⟨x, by simpa using h, by simp⟩
  have hl := List.findIdx_lt_length_of_exists hx
  rw [List.getElem?_eq_getElem hl]
  have := List.findIdx_getElem (w := hl)
  simpa using this

/-! ## Paths -/

theorem Paths.arms_length (d pool) : ∀ ps : Paths, (ps.arms d pool).length = ps.armed
  | .nil | .els _ => rfl
  | .arm _ _ ps => by simp [Paths.arms, Paths.armed, ps.arms_length d pool]

theorem Paths.table_length (at_ v) : ∀ (ps : Paths) k, (ps.table at_ v k).length = ps.armed
  | .nil, _ | .els _, _ => rfl
  | .arm _ _ ps, k => by simp [Paths.table, Paths.armed, ps.table_length at_ v]

/-- With an else there is one path more than arms. -/
theorem Paths.count_armed : ∀ ps : Paths, ps.count = ps.armed ∨ ps.count = ps.armed + 1
  | .nil => .inl rfl
  | .els _ => .inr rfl
  | .arm _ _ ps => by simp only [Paths.count, Paths.armed]; have := ps.count_armed; omega

/-- Which path a case with number j takes: that of the first arm with j, or the else. -/
def Paths.place (j : Nat) : Paths → Option Nat
  | .nil => none
  | .els _ => some 0
  | .arm i _ ps => if i = j then some 0 else (ps.place j).map (· + 1)

/-- In the array of the arms: the arm at that place, or none, and then the place is the one behind the arms. -/
theorem Paths.table_place (at_ v j) : ∀ (ps : Paths) k,
    match (ps.table at_ v k).findIdx? (·.1 = j) with
    | some m => ps.place j = some m ∧ (((ps.table at_ v k)[m]?).map (·.2.1)) = some v
    | none => ps.place j = if ps.count = ps.armed then none else some ps.armed
  | .nil, _ => rfl
  | .els _, _ => rfl
  | .arm i e ps, k => by
    have ih := Paths.table_place at_ v j ps (k + 1)
    simp only [Paths.table, List.findIdx?_cons, Paths.place, Paths.count, Paths.armed]
    by_cases h : i = j
    · simp [h]
    · simp only [h, decide_false, Bool.false_eq_true, ite_false]
      split at ih <;> next hx =>
        rw [hx]; simp only [Option.map_some, Option.map_none]
        first
          | exact ⟨by rw [ih.1]; rfl, by simpa using ih.2⟩
          | (rw [ih]; by_cases h' : ps.count = ps.armed <;> simp [h'])

/-- Is the path with this number an arm, not the else? -/
def Paths.isArm (ps : Paths) (m : Nat) : Bool := m < ps.armed

theorem Paths.place_count {j : Nat} : ∀ {ps : Paths} {m : Nat}, ps.place j = some m → m < ps.count
  | .nil, _, h => by simp [Paths.place] at h
  | .els _, _, h => by simp only [Paths.place, Option.some.injEq] at h; subst h; simp [Paths.count]
  | .arm i _ ps, m, h => by
    simp only [Paths.place] at h
    simp only [Paths.count]
    split at h
    · simp only [Option.some.injEq] at h; omega
    · cases hp : ps.place j with
      | none => rw [hp] at h; simp at h
      | some m' => rw [hp] at h; simp only [Option.map_some, Option.some.injEq] at h; have := Paths.place_count hp; omega

/-- A choice with an arm has a cell for its variable. -/
theorem Paths.armed_lets : ∀ {ps : Paths}, 0 < ps.armed → 0 < ps.lets
  | .nil, h | .els _, h => by simp [Paths.armed] at h
  | .arm _ _ _, _ => by simp only [Paths.lets]; omega

theorem Paths.place_none (d pool) {j : Nat} : ∀ {ps : Paths}, ps.place j = none → findArm j (ps.arms d pool) = none ∧ ps.other d pool = none
  | .nil, _ => ⟨rfl, rfl⟩
  | .els _, h => by simp [Paths.place] at h
  | .arm i _ ps, h => by
    simp only [Paths.place] at h
    split at h
    · simp at h
    · next hi =>
      have := Paths.place_none d pool (ps := ps) (by simpa using h)
      exact ⟨by simp only [Paths.arms, findArm, hi, ite_false]; exact this.1, this.2⟩

theorem Paths.place_some (d pool env ch p) {j : Nat} : ∀ {ps : Paths} {m : Nat}, ps.place j = some m →
    ∃ ctl, analyse env ch (ps.arms d pool) (ps.other d pool) (.case ch j p) = some ctl
  | .nil, _, h => by simp [Paths.place] at h
  | .els e, _, _ => ⟨.eval env (e.expr d pool), by simp only [Paths.arms, Paths.other, analyse, ite_true, findArm]⟩
  | .arm i e ps, m, h => by
    by_cases hi : i = j
    · exact ⟨.eval (p :: env) (e.expr d pool), by simp only [Paths.arms, analyse, ite_true, findArm, hi]⟩
    · simp only [Paths.place, hi, ite_false] at h
      cases hp : ps.place j with
      | none => rw [hp] at h; simp at h
      | some m' =>
        obtain ⟨ctl, hc⟩ := Paths.place_some d pool env ch p hp
        exact ⟨ctl, by simpa only [Paths.arms, Paths.other, analyse, ite_true, findArm, hi, ite_false] using hc⟩

/-- The way of a value x through a row with these numbers and arms. -/
def wayOf (source dest arity : Nat) (c : Choice) (arms : List (Nat × Nat × Chars)) (x : Value) : Option Way :=
  match x with
  | .case c' j x =>
    if c' = c then
      match arms.findIdx? (·.1 = j) with
      | some k => (arms[k]?).map fun a => ⟨source, k, some (a.2.1, x)⟩
      | none => if arms.length + 1 < arity then some ⟨source, arms.length, none⟩ else none
    else some ⟨source, arity - 1, some (dest, .none)⟩
  | _ => some ⟨source, arity - 1, some (dest, .none)⟩

theorem way_of {t : CText} {cells i a l r ra source x c arms} (hr : t.rows[i]? = some r) (op : r.op = .analysis)
    (hl : t.children r = some (a :: l)) (ha : t.rows[a]? = some ra) (hs : ra.dest = source) (hc : t.choices[r.choice]? = some (c.name.toList, c.count))
    (hm : (match r.arms with | none => some [] | some k => t.arms.lookup k) = some arms) (hx : cells source = some x) :
    t.way cells i = wayOf source r.dest r.arity c arms x := by
  subst hs
  have rest : ∀ y : Value, y = x → (match y with
      | .case c' j x => if c' = ⟨c.name, c.count⟩ then
          match arms.findIdx? (·.1 = j) with
          | some k => arms[k]?.bind fun a => some (⟨ra.dest, k, some (a.2.1, x)⟩ : Way)
          | none => if arms.length + 1 < r.arity then some ⟨ra.dest, arms.length, none⟩ else none
        else some ⟨ra.dest, r.arity - 1, some (r.dest, .none)⟩
      | _ => some ⟨ra.dest, r.arity - 1, some (r.dest, .none)⟩) = wayOf ra.dest r.dest r.arity c arms x := by
    rintro y rfl
    cases y with
    | case c' j x =>
      simp only [wayOf]
      split
      · split
        · next k _ => cases arms[k]? <;> rfl
        · rfl
      · rfl
    | _ => rfl
  rw [← rest x rfl]
  simp only [CText.way, hr, op, hl, ha, hc, hx, Option.bind_eq_bind, Option.bind_some, ne_eq, not_true_eq_false, ite_false, List.head?_cons,
    String.ofList_toList]
  cases h : r.arms with
  | none => rw [h] at hm; cases hm; rfl
  | some k => rw [h] at hm; simp only at hm; simp only [hm, Option.bind_some]; rfl

theorem wayOf_outside (source dest arity : Nat) (c : Choice) (arms) {x : Value} (h : ¬∃ j p, x = .case c j p) :
    wayOf source dest arity c arms x = some ⟨source, arity - 1, some (dest, .none)⟩ := by
  cases x with
  | case c' j p =>
    have : c' ≠ c := fun e => h ⟨j, p, by rw [e]⟩
    simp only [wayOf, this, ite_false]
  | _ => rfl

theorem wayOf_case (source dest : Nat) (c : Choice) (at_ : Chars) (v : Nat) (p : Value) {ps : Paths} {j m : Nat} (h : ps.place j = some m) :
    wayOf source dest (ps.count + 1) c (ps.table at_ v 0) (.case c j p) = some ⟨source, m, if ps.isArm m then some (v, p) else none⟩ := by
  have := ps.table_place at_ v j 0
  have len := ps.table_length at_ v 0
  simp only [wayOf, ite_true]
  split at this
  · next k hk =>
    obtain ⟨h1, h2⟩ := this
    rw [h] at h1; cases h1
    cases ha : (ps.table at_ v 0)[m]? with
    | none => rw [ha] at h2; simp at h2
    | some a =>
      have hm : m < ps.armed := by rw [← len]; exact (List.getElem?_eq_some_iff.1 ha).1
      rw [ha] at h2; simp only [Option.map_some, Option.some.injEq] at h2 ⊢
      simp [Paths.isArm, hm, h2]
  · next hk =>
    rw [h] at this
    have hc := ps.count_armed
    split at this
    · simp at this
    · simp only [Option.some.injEq] at this
      subst this
      simp only [len]
      rw [ite_eq_left (by omega)]
      simp [Paths.isArm]

/-! ## Several definitions -/

theorem holding_self (z : Option Last) (v : Nat) : (z.map (·.holding v)).map Last.key = z.map Last.key := by cases z <;> rfl

/-- The rows that the operands' roots name have the operands' cells. -/
theorem Forms.cells_of {t : CText} {d ch fs} : ∀ (es : Forms) {sc n v b up k}, Stands t.rows (es.rows d ch fs sc n v b up k) n →
    t.cellsOf (es.roots n) = some (es.dests b)
  | .nil, _, _, _, _, _, _, _ => rfl
  | .cons e es, sc, n, v, b, up, k, h => by
    simp only [Forms.rows] at h
    obtain ⟨r, hr, hd⟩ := root_row e h.left
    simp only [Forms.roots, Forms.dests, CText.cellsOf, hr, es.cells_of (h.right (e.rows_length ..)), hd]

/-- What was filled into cells is what they hand on. -/
theorem handed_fill : ∀ {ds : List Nat} {vs : List Value} {c : Nat → Option Value}, ds.Nodup → vs.length = ds.length → ∀ j,
    handed (fill c ds vs) ds j = vs[j]?
  | [], [], _, _, _, j => by simp [handed]
  | [], _ :: _, _, _, h, _ => by simp at h
  | _ :: _, [], _, _, h, _ => by simp at h
  | d :: ds, v :: vs, c, hn, hl, j => by
    rw [List.nodup_cons] at hn
    cases j with
    | zero => simp [handed, fill, fill_other hn.1, put]
    | succ j => simpa [handed, fill] using handed_fill (c := put c d (some v)) hn.2 (by simpa using hl) j

theorem Source.each_stands {α} {g : Defn → Nat → Nat → List α} (hg : ∀ d f n, (g d f n).length = d.body.size) {whole : List α} :
    ∀ {ds : List Defn} {f n i m : Nat} {d : Defn}, Stands whole (Source.each g ds f n) n → ds[i]? = some d → (firstRows ds n)[i]? = some m →
    Stands whole (g d (f + i) m) m ∧ n ≤ m
  | [], _, _, _, _, _, _, h, _ => by simp at h
  | x :: ds, f, n, 0, m, d, hs, h, hm => by
    simp only [List.getElem?_cons_zero, Option.some.injEq, firstRows] at h hm
    subst h hm
    exact ⟨hs.left, Nat.le_refl _⟩
  | x :: ds, f, n, i + 1, m, d, hs, h, hm => by
    simp only [List.getElem?_cons_succ, firstRows] at h hm
    have := Source.each_stands hg (Stands.right hs (hg ..)) h hm
    exact ⟨by rw [show f + (i + 1) = f + 1 + i by omega]; exact this.1, by omega⟩

theorem Source.each_mem {α} {g : Defn → Nat → Nat → List α} : ∀ {ds : List Defn} {f n i m : Nat} {d : Defn}, ds[i]? = some d →
    (firstRows ds n)[i]? = some m → ∀ q ∈ g d (f + i) m, q ∈ Source.each g ds f n
  | [], _, _, _, _, _, h, _, _, _ => by simp at h
  | x :: ds, f, n, 0, m, d, h, hm, q, hq => by
    simp only [List.getElem?_cons_zero, Option.some.injEq, firstRows] at h hm
    subst h hm
    exact List.mem_append_left _ hq
  | x :: ds, f, n, i + 1, m, d, h, hm, q, hq => by
    simp only [List.getElem?_cons_succ, firstRows] at h hm
    exact List.mem_append_right _ (Source.each_mem h hm q (by rwa [show f + 1 + i = f + (i + 1) by omega]))

theorem Source.each_within {α} {g : Defn → Nat → Nat → List (Nat × α)} (hg : ∀ d f n, Within (g d f n) n d.body.size) :
    ∀ (ds : List Defn) (f n : Nat), ∃ m, Within (Source.each g ds f n) n m
  | [], _, _ => ⟨0, .nil _ _⟩
  | d :: ds, f, n => by
    obtain ⟨m, h⟩ := Source.each_within hg ds (f + 1) (n + d.body.size)
    exact ⟨_, (hg d f n).append h⟩

theorem firstRows_some : ∀ {ds : List Defn} {i n : Nat} {d : Defn}, ds[i]? = some d → ∃ m, (firstRows ds n)[i]? = some m
  | [], _, _, _, h => by simp at h
  | _ :: _, 0, n, _, _ => ⟨n, rfl⟩
  | _ :: _, _ + 1, _, _, h => by simp only [List.getElem?_cons_succ, firstRows] at h ⊢; exact firstRows_some h

mutual
/-- A definition that a waiting call calls is there. -/
theorem Form.waits_fit (ch ar) : ∀ (e : Form) {m : Nat} {last} (n : Nat), e.fits ch ar m = true → ∀ f ∈ e.waits last n, (ar[f.2]?).isSome = true
  | .loc _ _, _, _, _, _, f, hf | .lit _ _, _, _, _, _, f, hf => by simp [Form.waits] at hf
  | .letIn _ a e, m, last, _, h, f, hf => by
    simp only [Form.fits, Bool.and_eq_true] at h
    simp only [Form.waits, List.mem_append] at hf
    rcases hf with hf | hf
    · exact a.waits_fit ch ar _ h.1 f hf
    · exact e.waits_fit ch ar _ h.2 f hf
  | .op _ o es, m, last, _, h, f, hf => by
    simp only [Form.fits, Bool.and_eq_true] at h
    simp only [Form.waits, List.mem_append] at hf
    rcases hf with hf | hf
    · cases o with
      | call g =>
        simp only at hf
        split at hf
        · simp at hf
        · simp only [List.mem_singleton] at hf; subst hf
          have := h.2; simp only [decide_eq_true_eq] at this; rw [this]; rfl
      | _ => simp at hf
    · exact es.waits_fit ch ar _ h.1.2 f hf
  | .caseOf _ e _ ps, m, last, _, h, f, hf => by
    simp only [Form.fits, Bool.and_eq_true] at h
    simp only [Form.waits, List.mem_append] at hf
    rcases hf with hf | hf
    · exact e.waits_fit ch ar _ h.1.2 f hf
    · exact ps.waits_fit ch ar _ h.2 f hf
theorem Forms.waits_fit (ch ar) : ∀ (es : Forms) {m : Nat} (n : Nat), es.fits ch ar m = true → ∀ f ∈ es.waits n, (ar[f.2]?).isSome = true
  | .nil, _, _, _, f, hf => by simp [Forms.waits] at hf
  | .cons e es, m, _, h, f, hf => by
    simp only [Forms.fits, Bool.and_eq_true] at h
    simp only [Forms.waits, List.mem_append] at hf
    rcases hf with hf | hf
    · exact e.waits_fit ch ar _ h.1 f hf
    · exact es.waits_fit ch ar _ h.2 f hf
theorem Paths.waits_fit (ch ar) : ∀ (ps : Paths) {m : Nat} {last} (n : Nat), ps.fits ch ar m = true → ∀ f ∈ ps.waits last n, (ar[f.2]?).isSome = true
  | .nil, _, _, _, _, f, hf => by simp [Paths.waits] at hf
  | .els e, m, last, _, h, f, hf => e.waits_fit ch ar _ h f hf
  | .arm _ e ps, m, last, _, h, f, hf => by
    simp only [Paths.fits, Bool.and_eq_true] at h
    simp only [Paths.waits, List.mem_append] at hf
    rcases hf with hf | hf
    · exact e.waits_fit ch ar _ h.1 f hf
    · exact ps.waits_fit ch ar _ h.2 f hf
end

mutual
/-- Which calls aren't jumps doesn't depend on whether the function hands calls over. -/
theorem Form.waits_key (F : Nat) (a : Bool) : ∀ (e : Form) (n : Nat), e.waits (some (F, a)) n = e.waits (some (F, true)) n
  | .loc _ _, _ | .lit _ _, _ => rfl
  | .letIn _ _ e, n => by simp only [Form.waits, e.waits_key F a]
  | .op _ o es, n => by cases o <;> rfl
  | .caseOf _ _ _ ps, n => by simp only [Form.waits, ps.waits_key F a]
theorem Paths.waits_key (F : Nat) (a : Bool) : ∀ (ps : Paths) (n : Nat), ps.waits (some (F, a)) n = ps.waits (some (F, true)) n
  | .nil, _ => rfl
  | .els e, n => by simp only [Paths.waits, e.waits_key F a]
  | .arm _ e ps, n => by simp only [Paths.waits, e.waits_key F a, ps.waits_key F a]
end

mutual
/-- Another first row changes the rows, not the definitions. -/
theorem Form.waits_shift : ∀ (e : Form) (last) (n m : Nat) (c), c ∈ e.waits last n → ∃ j, (j, c.2) ∈ e.waits last m
  | .loc _ _, _, _, _, _, h | .lit _ _, _, _, _, _, h => by simp [Form.waits] at h
  | .letIn _ a e, last, n, m, c, h => by
    simp only [Form.waits, List.mem_append] at h ⊢
    rcases h with h | h
    · exact (a.waits_shift _ _ m _ h).imp fun _ => .inl
    · exact (e.waits_shift _ _ (m + a.size) _ h).imp fun _ => .inr
  | .op _ o es, last, n, m, c, h => by
    simp only [Form.waits, List.mem_append] at h ⊢
    rcases h with h | h
    · refine ⟨m + es.size, .inl ?_⟩
      cases o with
      | call g =>
        simp only at h ⊢
        split at h
        · simp at h
        · next hj => rw [ite_eq_right hj]; simp only [List.mem_singleton] at h ⊢; rw [h]
      | _ => simp at h
    · exact (es.waits_shift _ m _ h).imp fun _ => .inr
  | .caseOf _ e _ ps, last, n, m, c, h => by
    simp only [Form.waits, List.mem_append] at h ⊢
    rcases h with h | h
    · exact (e.waits_shift _ _ m _ h).imp fun _ => .inl
    · exact (ps.waits_shift _ _ (m + e.size) _ h).imp fun _ => .inr
theorem Forms.waits_shift : ∀ (es : Forms) (n m : Nat) (c), c ∈ es.waits n → ∃ j, (j, c.2) ∈ es.waits m
  | .nil, _, _, _, h => by simp [Forms.waits] at h
  | .cons e es, n, m, c, h => by
    simp only [Forms.waits, List.mem_append] at h ⊢
    rcases h with h | h
    · exact (e.waits_shift _ _ m _ h).imp fun _ => .inl
    · exact (es.waits_shift _ (m + e.size) _ h).imp fun _ => .inr
theorem Paths.waits_shift : ∀ (ps : Paths) (last) (n m : Nat) (c), c ∈ ps.waits last n → ∃ j, (j, c.2) ∈ ps.waits last m
  | .nil, _, _, _, _, h => by simp [Paths.waits] at h
  | .els e, last, n, m, c, h => e.waits_shift _ _ m _ h
  | .arm _ e ps, last, n, m, c, h => by
    simp only [Paths.waits, List.mem_append] at h ⊢
    rcases h with h | h
    · exact (e.waits_shift _ _ m _ h).imp fun _ => .inl
    · exact (ps.waits_shift _ _ (m + e.size) _ h).imp fun _ => .inr
end

mutual
/-- `root` hands nothing over. -/
theorem Form.given_root (F : Nat) : ∀ (e : Form) (n : Nat), e.given (some (F, false)) n = []
  | .loc _ _, _ | .lit _ _, _ => rfl
  | .letIn _ _ e, n => by simp only [Form.given, e.given_root F]
  | .op _ o es, n => by cases o <;> simp [Form.given, handing]
  | .caseOf _ _ _ ps, n => by simp only [Form.given, ps.given_root F]
theorem Paths.given_root (F : Nat) : ∀ (ps : Paths) (n : Nat), ps.given (some (F, false)) n = []
  | .nil, _ => rfl
  | .els e, n => by simp only [Paths.given, e.given_root F]
  | .arm _ e ps, n => by simp only [Paths.given, e.given_root F, ps.given_root F, List.append_nil]
end

theorem firstRows_length : ∀ (ds : List Defn) (n : Nat), (firstRows ds n).length = ds.length
  | [], _ => rfl
  | _ :: ds, n => by simp [firstRows, firstRows_length ds]

/-- The entry for definition F in a list made from each definition with its number and its first row. -/
theorem zipped {α} {p : Source} {F n : Nat} {D : Defn} (f : (Defn × Nat) × Nat → α) (hD : p.defs[F]? = some D) (hn : (firstRows p.defs 1)[F]? = some n) :
    ((p.defs.zipIdx.zip (firstRows p.defs 1)).map f)[F]? = some (f ((D, F), n)) := by
  simp [List.zip, List.getElem?_zipWith, hD, hn]

theorem Source.given_at {p : Source} {F n : Nat} {D : Defn} (hD : p.defs[F]? = some D) (hn : (firstRows p.defs 1)[F]? = some n) :
    p.given.getD F [] = D.body.given (some (F, true)) n := by
  unfold Source.given
  rw [List.getD_eq_getElem?_getD, zipped _ hD hn]; rfl

end LoomText4
