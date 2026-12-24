import Text.Tree
/-
The theorem: a text that `accepts` takes for a program writes the record of this program's run.
-/
namespace LoomText
open LoomE3

variable {M : Machine} {text : String} {o : Offer} {t : CText}

/-! ## One payment, whatever comes after it -/

/-- What a payment does to the balances and the trace doesn't depend on what is done next. -/
theorem pay_any (σ : Schedule) (s : Site) (q : Quote) (c c' : Control) (k k' : List Frame) (b : Pair) (tr : List Event) :
    match pay σ s q c k b tr with
    | .go x => pay σ s q c' k' b tr = .go ⟨c', k', x.bal, x.trace⟩
    | .stop e => pay σ s q c' k' b tr = .stop e := by
  unfold pay
  by_cases h1 : σ.hits s (visitOf s tr) .beforeQuote = true
  · cases σ <;> simp only [h1, ite_true]
  by_cases h2 : b.W < q.work
  · simp only [h1, h2, ite_true, ite_false, Bool.false_eq_true]
  by_cases h3 : b.C < q.cons
  · simp only [h1, h2, h3, ite_true, ite_false, Bool.false_eq_true]
  by_cases h4 : σ.hits s (visitOf s tr) .hold = true
  · cases σ <;> simp only [h1, h2, h3, h4, ite_true, ite_false, Bool.false_eq_true]
  by_cases h5 : σ.hits s (visitOf s tr) .commit = true
  · cases σ <;> simp only [h1, h2, h3, h4, h5, ite_true, ite_false, Bool.false_eq_true]
  · simp only [h1, h2, h3, h4, h5, ite_false, Bool.false_eq_true]

/-! ## The lines, one at a time -/

/-- The text has come to a stop: it goes on behind the label, after a limit or after the line that says this end. -/
def Halted (M : Machine) (text : String) (o : Offer) (t : CText) (r : Outcome) : Prop :=
  ∃ s, M.At text o t (behind t.body) s ∧ ((M.view s).limit = true ∨ (M.view s).Stopped r)

theorem at_orStop {c l s} (h : M.At text o t (.orStop c :: l) s) :
    if (M.call text o c s).2 then M.At text o t l (M.call text o c s).1 else M.At text o t (behind t.body) (M.call text o c s).1 := by
  split <;> next hc => exact h.next (by simp [Machine.line, hc])

theorem at_orInvalid {c l s} (h : M.At text o t (.orInvalid c :: l) s) (hc : (M.call text o c s).2 = true) :
    M.At text o t l (M.call text o c s).1 := h.next (by simp [Machine.line, hc])

/-- One call of `a1_step` beside one paid step of the run: both go on, or both end in the same way, or a limit is met. -/
theorem step_beside (A : Assumed M) (T : M.Taken text o t) {i : Nat} {s : M.State} {d : Due} {l : List Stmt}
    (here : M.At text o t (.orStop (.step i) :: l) s)
    (ready : (M.view s).Ready) (due : t.due o (M.view s).cells i = some d) (empty : (M.view s).cells d.dest = none)
    {P : Program} {c c' : Control} {k k' : List Frame} (hp : plan P c k = .pay d.site d.quote c' k') :
    (∃ s' b tr, M.At text o t l s' ∧
      M.view s' = { M.view s with cells := put (M.view s).cells d.dest (some d.value), bal := b, trace := tr } ∧
      run P o.schedule ⟨c, k, (M.view s).bal, (M.view s).trace⟩ = run P o.schedule ⟨c', k', b, tr⟩) ∨
    Halted M text o t (run P o.schedule ⟨c, k, (M.view s).bal, (M.view s).trace⟩) := by
  have hs : step P o.schedule ⟨c, k, (M.view s).bal, (M.view s).trace⟩ =
      pay o.schedule d.site d.quote c' k' (M.view s).bal (M.view s).trace := by simp [step, hp]
  have any := pay_any o.schedule d.site d.quote (.ret d.value) c' [] k' (M.view s).bal (M.view s).trace
  have on := at_orStop here
  rcases A.r_step T here d ready due empty with ⟨h, hl⟩ | h
  · exact .inr ⟨_, by simpa [h] using on, .inl hl⟩
  · split at h
    · next x hx =>
      rw [hx] at any
      exact .inl ⟨_, x.bal, x.trace, by simpa [h.1] using on, h.2, run_go (hs.trans any)⟩
    · next e he =>
      rw [he] at any
      refine .inr ⟨_, by simpa [h.1] using on, .inr ?_⟩
      rw [run_stop (hs.trans any)]
      exact h.2

/-- Full cells are emptied one after another. -/
theorem releases_beside (A : Assumed M) (T : M.Taken text o t) : ∀ (ds : List Nat) (l : List Stmt) (s : M.State), ds.Nodup →
    M.At text o t (ds.map (fun i => .orInvalid (.release i)) ++ l) s → (M.view s).fault = false → (∀ j ∈ ds, ∃ v, (M.view s).cells j = some v) →
    ∃ s', M.At text o t l s' ∧ M.view s' = { M.view s with cells := fun j => if j ∈ ds then none else (M.view s).cells j }
  | [], l, s, _, here, _, _ => ⟨s, here, by simp⟩
  | d :: ds, l, s, hn, here, ok, full => by
    rw [List.nodup_cons] at hn
    obtain ⟨v, hv⟩ := full d (by simp)
    have rel := A.r_release T here v ok hv
    obtain ⟨s', h1, h2⟩ := releases_beside A T ds l _ hn.2 (at_orInvalid here rel.1) (by rw [rel.2]; exact ok) (fun j hj => by
      obtain ⟨w, hw⟩ := full j (by simp [hj])
      refine ⟨w, ?_⟩
      rw [rel.2]; simp only [put]; rw [ite_eq_right (by rintro rfl; exact hn.1 hj)]; exact hw)
    refine ⟨s', h1, ?_⟩
    rw [h2, rel.2]
    simp only [Memory.mk.injEq, and_true]
    funext j
    by_cases h : j = d <;> by_cases h' : j ∈ ds <;> simp [put, h, h']

/-! ## The table of a program gives each event what it needs -/

theorem site_row (d s : String) (l op up k a b e x y z) : (rowOf d s l op up k a b e x y z).site = some ⟨d, s⟩ := by
  simp [Row.site, rowOf]

/-- Each variable in scope has its value in its cell, below cell v. -/
def Holds (cells : Nat → Option Value) (sc : Scope) (env : List Value) (v : Nat) : Prop :=
  sc.length = env.length ∧ ∀ i c r : Nat, sc[i]? = some (c, r) → c < v ∧ cells c = env[i]?

/-- Nothing lies in the cells that a form will use: its variables' from v, and all from b on. -/
def Free (cells : Nat → Option Value) (v lets b : Nat) : Prop := ∀ j, (v ≤ j ∧ j < v + lets) ∨ b ≤ j → cells j = none

/-- What the calls of a form leave: a value in the cell j, the other cells as before; and the run has come to hand on this value. -/
def Did (M : Machine) (text : String) (o : Offer) (t : CText) (P : Program) (l : List Stmt) (s : M.State) (j : Nat) (r : Outcome) (k : List Frame) : Prop :=
  ∃ s' v b tr, M.At text o t l s' ∧ M.view s' = { M.view s with cells := put (M.view s).cells j (some v), bal := b, trace := tr } ∧
    r = run P o.schedule ⟨.ret v, k, b, tr⟩

theorem values_same {t : CText} {c c' : Nat → Option Value} : ∀ {l : List Nat} {vs}, t.values c l = some vs →
    (∀ a ∈ l, t.operand c' a = t.operand c a) → t.values c' l = some vs
  | [], _, h, _ => h
  | a :: l, vs, h, hs => by
    simp only [CText.values] at h ⊢
    rw [hs a (by simp)]
    split at h
    · next v ws h1 h2 => rw [h1, values_same h2 fun x hx => hs x (by simp [hx])]; exact h
    · contradiction

/-! ## The calls of a form beside its evaluation -/

mutual
/-- The calls of a form, before whatever lines l, do what its evaluation does before whatever frames k; or both end; or a limit is met. -/
theorem Form.beside (A : Assumed M) (T : M.Taken text o t) (P : Program) (d : String) :
    ∀ (e : Form) (sc : Scope) (env : List Value) (n v b up pos : Nat) (l : List Stmt) (s : M.State) (k : List Frame), 0 < n → e.Has o.pool →
    e.fits t.choices sc.length = true → Stands t.rows (e.rows d t.choices sc n v b up pos) n →
    (∀ p ∈ e.tables n, t.tables.lookup p.1 = some p.2) → (M.view s).Ready → Holds (M.view s).cells sc env v → v + e.lets ≤ b →
    Free (M.view s).cells v e.lets b → M.At text o t (e.code n v b ++ l) s →
    Did M text o t P l s (b + e.temps - 1) (run P o.schedule ⟨.eval env (e.expr d o.pool), k, (M.view s).bal, (M.view s).trace⟩) k ∨
    Halted M text o t (run P o.schedule ⟨.eval env (e.expr d o.pool), k, (M.view s).bal, (M.view s).trace⟩)
  | .loc c i, sc, env, n, v, b, up, pos, l, s, k, hn, has, fits, rows, tabs, ready, holds, hvb, free, here => by
    have row := Stands.one rows
    simp only [Form.fits, decide_eq_true_eq] at fits
    obtain ⟨⟨c', r'⟩, hsc⟩ : ∃ x : Nat × Nat, sc[i]? = some x := ⟨_, List.getElem?_eq_getElem fits⟩
    have hget : sc.getD i (0, 0) = (c', r') := by simp [List.getD, hsc]
    have hcell := (holds.2 i c' r' hsc).2
    obtain ⟨x, hx⟩ : ∃ x : Value, env[i]? = some x := ⟨_, List.getElem?_eq_getElem (holds.1 ▸ fits)⟩
    have due : t.due o (M.view s).cells n = some ⟨⟨d, c⟩, localQuote, x, b⟩ := by
      rw [hget] at row
      simp only [CText.due, row, site_row, Option.bind_eq_bind, Option.bind_some]
      simp [rowOf, hcell, hx]
    rcases step_beside A T (l := l) here ready due (free b (.inr (Nat.le_refl b))) (P := P) (c := .eval env (.loc ⟨d, c⟩ i)) (k := k)
      (c' := .ret x) (k' := k) (by simp [plan, hx]) with ⟨s', b', tr, h1, h2, h3⟩ | h
    · exact .inl ⟨s', x, b', tr, h1, h2, h3⟩
    · exact .inr h
  | .lit c lab, sc, env, n, v, b, up, pos, l, s, k, hn, has, fits, rows, tabs, ready, holds, hvb, free, here => by
    have row := Stands.one rows
    obtain ⟨x, hx⟩ := has
    have due : t.due o (M.view s).cells n = some ⟨⟨d, c⟩, literalQuote, x, b⟩ := by
      simp only [CText.due, row, site_row, Option.bind_eq_bind, Option.bind_some]
      simp [rowOf, hx]
    rcases step_beside A T (l := l) here ready due (free b (.inr (Nat.le_refl b))) (P := P) (c := .eval env (Form.expr d o.pool (.lit c lab))) (k := k)
      (c' := .ret x) (k' := k) (by simp [Form.expr, plan, hx]) with ⟨s', b', tr, h1, h2, h3⟩ | h
    · exact .inl ⟨s', x, b', tr, h1, h2, h3⟩
    · exact .inr h
  | .letIn c a e, sc, env, n, v, b, up, pos, l, s, k, hn, has, fits, rows, tabs, ready, holds, hvb, free, here => by
    have pa := a.temps_pos
    have pe := e.temps_pos
    have sa := a.size_pos
    simp only [Form.fits, Bool.and_eq_true] at fits
    simp only [Form.lets] at hvb free
    simp only [Form.rows] at rows
    have rowsA := rows.left
    have rowsE := (rows.right (a.rows_length ..)).left
    have rowI := Stands.one ((rows.right (a.rows_length ..)).right (e.rows_length ..))
    simp only [Form.tables, List.mem_append, List.mem_singleton] at tabs
    simp only [Form.code, List.append_assoc, List.cons_append, List.nil_append] at here
    have go1 : run P o.schedule ⟨.eval env (Form.expr d o.pool (.letIn c a e)), k, (M.view s).bal, (M.view s).trace⟩ =
        run P o.schedule ⟨.eval env (a.expr d o.pool), .letBody env (e.expr d o.pool) :: k, (M.view s).bal, (M.view s).trace⟩ := run_go rfl
    rw [go1]
    -- the first part
    rcases Form.beside A T P d a sc env n v b _ 1 _ s (.letBody env (e.expr d o.pool) :: k) hn has.1 fits.1 rowsA
      (fun p hp => tabs p (.inl hp)) ready holds (by omega) (fun j hj => free j (by omega)) here with ⟨s1, x, b1, tr1, h1, v1, r1⟩ | h
    case inr => exact .inr h
    rw [r1]
    have ready1 : (M.view s1).Ready := by rw [v1]; exact ready
    -- the move into the variable
    have moves : t.moves (n + a.size + e.size) = some (b + a.temps - 1, v + a.lets) := by
      obtain ⟨r, hr, hd⟩ := root_row a rowsA
      have ht := tabs _ (.inr (.inr rfl))
      simp only [CText.moves, rowI, Option.bind_eq_bind, Option.bind_some]
      simp [rowOf, CText.children, ht, hr, hd]
    have on := at_orStop h1
    rcases A.r_bind T h1 _ _ x ready1 moves (by rw [v1]; simp [put]) (by
        rw [v1]; simp only [put]; rw [ite_eq_right (by omega)]; exact free _ (by omega)) with ⟨h, hl⟩ | ⟨hyes, v2⟩
    · exact .inr ⟨_, by simpa [h] using on, .inl hl⟩
    rw [ite_eq_left hyes] at on
    generalize (M.call text o (.bind (n + a.size + e.size)) s1).1 = s2 at on v2
    have ready2 : (M.view s2).Ready := by rw [v2]; exact ready1
    have cells2 : (M.view s2).cells = put (M.view s).cells (v + a.lets) (some x) := by
      rw [v2, v1]; funext j
      simp only [put]
      by_cases h1 : j = v + a.lets
      · simp [h1]
      · by_cases h2 : j = b + a.temps - 1
        · rw [ite_eq_right h1, ite_eq_left h2, ite_eq_right h1, h2]; exact (free _ (by omega)).symm
        · rw [ite_eq_right h1, ite_eq_right h2, ite_eq_right h2, ite_eq_right h1]
    have bt2 : (M.view s2).bal = b1 ∧ (M.view s2).trace = tr1 := by rw [v2, v1]; exact ⟨rfl, rfl⟩
    have go2 : run P o.schedule ⟨.ret x, .letBody env (e.expr d o.pool) :: k, b1, tr1⟩ =
        run P o.schedule ⟨.eval (x :: env) (e.expr d o.pool), k, (M.view s2).bal, (M.view s2).trace⟩ := by
      rw [bt2.1, bt2.2]; exact run_go rfl
    rw [go2]
    -- the body
    have holds2 : Holds (M.view s2).cells ((v + a.lets, n + a.size + e.size) :: sc) (x :: env) (v + a.lets + 1) := by
      refine ⟨by simp [holds.1], fun i c r hi => ?_⟩
      rw [cells2]
      cases i with
      | zero =>
        simp only [List.getElem?_cons_zero, Option.some.injEq, Prod.mk.injEq] at hi
        exact ⟨by omega, by simp [put, hi.1]⟩
      | succ i =>
        simp only [List.getElem?_cons_succ] at hi ⊢
        have := holds.2 i c r hi
        exact ⟨by omega, by simp only [put]; rw [ite_eq_right (by omega)]; exact this.2⟩
    rcases Form.beside A T P d e _ (x :: env) (n + a.size) (v + a.lets + 1) (b + a.temps) _ 2 _ s2 k (by omega) has.2 (by simpa using fits.2) rowsE
      (fun p hp => tabs p (.inr (.inl hp))) ready2 holds2 (by omega) (fun j hj => by
        rw [cells2]; simp only [put]; rw [ite_eq_right (by omega)]; exact free j (by omega)) on with ⟨s3, y, b3, tr3, h3, v3, r3⟩ | h
    case inr => exact .inr h
    rw [r3]
    -- the variable is emptied
    have rel := A.r_release T h3 x (by rw [v3]; exact ready2.2.2.1) (by
      rw [v3]; simp only [put]; rw [ite_eq_right (by omega), cells2]; simp [put])
    refine .inl ⟨_, y, b3, tr3, at_orInvalid h3 rel.1, ?_, rfl⟩
    rw [rel.2, v3]; simp only [cells2]; rw [v2, v1]
    simp only [Form.temps, Memory.mk.injEq, and_true]
    funext j
    simp only [put]
    by_cases h1 : j = v + a.lets
    · rw [ite_eq_left h1, ite_eq_right (by omega), h1]; exact (free _ (by omega)).symm
    · by_cases h2 : j = b + (a.temps + e.temps) - 1
      · rw [ite_eq_right h1, ite_eq_left (by omega), ite_eq_left h2]
      · rw [ite_eq_right h1, ite_eq_right (by omega), ite_eq_right h1, ite_eq_right h2]
  | .op c w es, sc, env, n, v, b, up, pos, l, s, k, hn, has, fits, rows, tabs, ready, holds, hvb, free, here => by
    simp only [Form.fits, Bool.and_eq_true] at fits
    simp only [Form.lets] at hvb free
    simp only [Form.rows] at rows
    have rowsE := rows.left
    have rowI := Stands.one (rows.right (es.rows_length ..))
    simp only [Form.code, List.append_assoc, List.cons_append] at here
    have go1 : run P o.schedule ⟨.eval env (Form.expr d o.pool (.op c w es)), k, (M.view s).bal, (M.view s).trace⟩ =
        run P o.schedule ⟨.obtain env ⟨d, c⟩ w [] (es.exprs d o.pool), k, (M.view s).bal, (M.view s).trace⟩ := by
      refine run_go ?_
      simp only [step, Form.expr]
      rw [plan_op P ⟨d, c⟩ w _ env k (by rw [es.exprs_length]; exact fits.1.1)]
    rw [go1]
    -- the operands
    rcases Forms.beside A T P d ⟨d, c⟩ w es sc env [] n v b _ 1 _ s k hn has fits.1.2 rowsE
      (fun p hp => tabs p (by simp only [Form.tables, List.mem_append]; exact .inl hp)) ready holds hvb free here with
      ⟨s1, vs, b1, tr1, h1, v1, hlen, hvals, r1⟩ | h
    case inr => exact .inr h
    rw [r1, List.nil_append]
    have ready1 : (M.view s1).Ready := by rw [v1]; exact ready
    have bt1 : (M.view s1).bal = b1 ∧ (M.view s1).trace = tr1 := by rw [v1]; exact ⟨rfl, rfl⟩
    have dlen := es.dests_length b
    have range := es.dests_range b
    -- the event
    obtain ⟨q, y, hev⟩ := event_of w vs (by rw [hlen]; exact fits.1.1)
    have what : t.what (rowOf d c none (opOf w) up pos es.count 0 (b + es.temps) (if es.count = 0 then none else some (n + es.size)) 0 (tagOf t.choices w)) = some w := by
      cases w with
      | prim o => cases o <;> rfl
      | cas ch j =>
        have hf := fits.2
        simp only [Bool.and_eq_true] at hf
        simp only [CText.what, rowOf, opOf, tagOf, find_choice hf.1, Option.map_some, String.ofList_toList]
      | call f => simp [takes] at fits
      | _ => rfl
    have children : t.children (rowOf d c none (opOf w) up pos es.count 0 (b + es.temps) (if es.count = 0 then none else some (n + es.size)) 0 (tagOf t.choices w)) = some (es.roots n) := by
      by_cases h0 : es.count = 0
      · cases es with
        | nil => simp [CText.children, rowOf, h0, Forms.roots]
        | cons => simp [Forms.count] at h0
      · have := tabs (n + es.size, es.roots n) (by simp [Form.tables, h0])
        simpa [CText.children, rowOf, h0] using this
    have due : t.due o (M.view s1).cells (n + es.size) = some ⟨⟨d, c⟩, q, y, b + es.temps⟩ := by
      have hop : ∀ x, (rowOf d c none (opOf w) up pos es.count 0 (b + es.temps) x 0 (tagOf t.choices w)).op = opOf w := fun _ => rfl
      simp only [CText.due, rowI, site_row, Option.bind_eq_bind, Option.bind_some, what, children, hvals, hev, hop]
      cases w with
      | prim o => cases o <;> rfl
      | call f => simp [takes] at fits
      | _ => rfl
    have empty : (M.view s1).cells (b + es.temps) = none := by
      rw [v1]; simp only
      rw [fill_other (fun h => by have := range _ h; omega)]; exact free _ (by omega)
    rcases step_beside A T h1 ready1 due empty (P := P) (c := .obtain env ⟨d, c⟩ w vs []) (k := k) (c' := .ret y) (k' := k) (by simp [plan, hev]) with
      ⟨s2, b2, tr2, h2, v2, r2⟩ | h
    case inr => rw [bt1.1, bt1.2] at h; exact .inr h
    rw [bt1.1, bt1.2] at r2
    rw [r2]
    -- the operands' cells are emptied
    have cells2 : (M.view s2).cells = put (fill (M.view s).cells (es.dests b) vs) (b + es.temps) (some y) := by rw [v2, v1]
    rw [releases] at h2
    obtain ⟨s3, h3, v3⟩ := releases_beside A T (es.dests b).reverse l s2 ((List.reverse_perm _).nodup_iff.2 (es.dests_nodup b)) h2
      (by rw [v2]; exact ready1.2.2.1) (fun j hj => by
        have hj := List.mem_reverse.1 hj
        rw [cells2]; simp only [put]; rw [ite_eq_right (by have := range _ hj; omega)]
        exact fill_full (es.dests_nodup b) (by omega) hj)
    refine .inl ⟨s3, y, b2, tr2, h3, ?_, rfl⟩
    rw [v3]; simp only [cells2]; rw [v2, v1]
    simp only [Form.temps, Memory.mk.injEq, and_true, List.mem_reverse]
    funext j
    simp only [put]
    by_cases h1 : j ∈ es.dests b
    · have := range _ h1
      rw [ite_eq_left h1, ite_eq_right (by omega)]; exact (free _ (by omega)).symm
    · rw [ite_eq_right h1, fill_other h1]; rfl
/-- The same for the operands of a form, one after another: their values lie in their cells. -/
theorem Forms.beside (A : Assumed M) (T : M.Taken text o t) (P : Program) (d : String) (st : Site) (w : LoomE3.Op) :
    ∀ (es : Forms) (sc : Scope) (env done : List Value) (n v b up pos : Nat) (l : List Stmt) (s : M.State) (k : List Frame), 0 < n → es.Has o.pool →
    es.fits t.choices sc.length = true → Stands t.rows (es.rows d t.choices sc n v b up pos) n →
    (∀ p ∈ es.tables n, t.tables.lookup p.1 = some p.2) → (M.view s).Ready → Holds (M.view s).cells sc env v → v + es.lets ≤ b →
    Free (M.view s).cells v es.lets b → M.At text o t (es.code n v b ++ l) s →
    (∃ s' vs b' tr, M.At text o t l s' ∧ M.view s' = { M.view s with cells := fill (M.view s).cells (es.dests b) vs, bal := b', trace := tr } ∧
      vs.length = es.count ∧ t.values (M.view s').cells (es.roots n) = some vs ∧
      run P o.schedule ⟨.obtain env st w done (es.exprs d o.pool), k, (M.view s).bal, (M.view s).trace⟩ =
        run P o.schedule ⟨.obtain env st w (done ++ vs) [], k, b', tr⟩) ∨
    Halted M text o t (run P o.schedule ⟨.obtain env st w done (es.exprs d o.pool), k, (M.view s).bal, (M.view s).trace⟩)
  | .nil, sc, env, done, n, v, b, up, pos, l, s, k, hn, has, fits, rows, tabs, ready, holds, hvb, free, here =>
    .inl ⟨s, [], _, _, here, rfl, rfl, rfl, by simp [Forms.exprs]⟩
  | .cons e es, sc, env, done, n, v, b, up, pos, l, s, k, hn, has, fits, rows, tabs, ready, holds, hvb, free, here => by
    have pe := e.temps_pos
    have se := e.size_pos
    simp only [Forms.fits, Bool.and_eq_true] at fits
    simp only [Forms.lets] at hvb free
    simp only [Forms.rows] at rows
    simp only [Forms.tables, List.mem_append] at tabs
    simp only [Forms.code, List.append_assoc] at here
    have rowsE := rows.left
    have rowsF := rows.right (e.rows_length ..)
    have go1 : run P o.schedule ⟨.obtain env st w done ((Forms.cons e es).exprs d o.pool), k, (M.view s).bal, (M.view s).trace⟩ =
        run P o.schedule ⟨.eval env (e.expr d o.pool), .child env st w done (es.exprs d o.pool) :: k, (M.view s).bal, (M.view s).trace⟩ := run_go rfl
    rw [go1]
    rcases Form.beside A T P d e sc env n v b _ _ _ s (.child env st w done (es.exprs d o.pool) :: k) hn has.1 fits.1 rowsE
      (fun p hp => tabs p (.inl hp)) ready holds (by omega) (fun j hj => free j (by omega)) here with ⟨s1, x, b1, tr1, h1, v1, r1⟩ | h
    case inr => exact .inr h
    have ready1 : (M.view s1).Ready := by rw [v1]; exact ready
    have cells1 : (M.view s1).cells = put (M.view s).cells (b + e.temps - 1) (some x) := by rw [v1]
    have bt1 : (M.view s1).bal = b1 ∧ (M.view s1).trace = tr1 := by rw [v1]; exact ⟨rfl, rfl⟩
    have go2 : run P o.schedule ⟨.ret x, .child env st w done (es.exprs d o.pool) :: k, b1, tr1⟩ =
        run P o.schedule ⟨.obtain env st w (done ++ [x]) (es.exprs d o.pool), k, (M.view s1).bal, (M.view s1).trace⟩ := by
      rw [bt1.1, bt1.2]; exact run_go rfl
    rw [r1, go2]
    have holds1 : Holds (M.view s1).cells sc env (v + e.lets) := ⟨holds.1, fun i c r hi => by
      have := holds.2 i c r hi
      exact ⟨by omega, by rw [cells1]; simp only [put]; rw [ite_eq_right (by omega)]; exact this.2⟩⟩
    rcases Forms.beside A T P d st w es sc env (done ++ [x]) (n + e.size) (v + e.lets) (b + e.temps) _ _ _ s1 k (by omega) has.2 fits.2 rowsF
      (fun p hp => tabs p (.inr hp)) ready1 holds1 (by omega) (fun j hj => by
        rw [cells1]; simp only [put]; rw [ite_eq_right (by omega)]; exact free j (by omega)) h1 with
      ⟨s2, vs, b2, tr2, h2, v2, hlen, hvals, r2⟩ | h
    case inr => exact .inr h
    refine .inl ⟨s2, x :: vs, b2, tr2, h2, by rw [v2, v1]; rfl, by simp [Forms.count, hlen], ?_, by rw [r2]; simp⟩
    obtain ⟨r, hr, hd⟩ := root_row e rowsE
    have : t.operand (M.view s2).cells (n + e.size - 1) = some x := by
      simp only [CText.operand, hr, Option.bind_some, hd]
      rw [v2]; simp only
      rw [fill_other (fun h => by have := es.dests_range _ _ h; omega), cells1]; simp [put]
    simp only [Forms.roots, CText.values, this, hvals]
end

/-! ## Behind the label -/

/-- It returns a state in which a limit was met. -/
def Limited (M : Machine) (text : String) (o : Offer) (t : CText) : Prop :=
  ∃ r, M.Returns text o t r ∧ (M.view r.1).limit = true

theorem back_limited {l s s' st} (h : M.At text o t l s) (e : M.line text o (behind t.body) l s = some (.back s' st))
    (hl : (M.view s').limit = true) : Limited M text o t := ⟨(s', st), ⟨l, s, h, e⟩, hl⟩

/-- If a limit was met, the rest of the function changes nothing about that, whichever way it goes. -/
theorem ending_limit (A : Assumed M) (T : M.Taken text o t) (n : Nat) (s : M.State) (here : M.At text o t (ending n) s)
    (h : (M.view s).limit = true) : Limited M text o t := by
  have sweep : ∀ (n : Nat) (s : M.State), M.At text o t (.sweep n :: [.abandon, .ifShort, .returnProject]) s → (M.view s).limit = true →
      Limited M text o t := by
    intro n
    induction n with
    | zero =>
      intro s h0 h
      have h1 := h0.next (l' := [.abandon, .ifShort, .returnProject]) (s' := s) rfl
      have hl := (A.r_limit T h1 h).2 rfl
      have h2 := h1.next (l' := [.ifShort, .returnProject]) (s' := M.abandon text o s) rfl
      by_cases hs : (M.view (M.abandon text o s)).short = true
      · exact back_limited h2 (s' := (M.call text o .cleanResult _).1)
          (st := if (M.call text o .cleanResult (M.abandon text o s)).2 then .incomplete else .invalid)
          (by simp only [Machine.line, hs, ite_true]) ((A.r_limit T h2 hl).1 _ (by simp [callsOf]))
      · have h3 := h2.next (l' := [.returnProject]) (s' := M.abandon text o s) (by simp [Machine.line, hs])
        exact back_limited h3 rfl ((A.r_limit T h3 hl).1 _ (by simp [callsOf]))
    | succ n ih =>
      intro s h0 h
      have hl := (A.r_limit T h0 h).1 (.clean n) (by simp [callsOf])
      by_cases hc : (M.call text o (.clean n) s).2 = true
      · exact ih _ (h0.next (by simp only [Machine.line, hc, ite_true])) hl
      · exact back_limited h0 (by simp only [Machine.line, hc]; rfl) hl
  by_cases hf : (M.view s).fault = true
  · exact back_limited here (st := .invalid) (by simp only [ending, Machine.line, hf, ite_true]) h
  · exact sweep n s (here.next (by simp only [ending, Machine.line, hf]; rfl)) h

/-- After a refused event the record is closed with this end, and the status is M1_DONE. -/
theorem ending_stopped (A : Assumed M) (T : M.Taken text o t) (n : Nat) (s : M.State) (here : M.At text o t (ending n) s) (e : Outcome)
    (h : (M.view s).Stopped e) :
    Limited M text o t ∨ ∃ s', M.Returns text o t (s', .done) ∧ (M.view s').record = some e := by
  have keep : ∀ s s' : M.State, (M.view s').said = (M.view s).said → (M.view s).Stopped e → (M.view s').Stopped e := by
    intro s s' h hs
    simp only [Memory.said, Prod.mk.injEq] at h
    obtain ⟨h1, h2, h3, h4, h5, h6, h7⟩ := h
    simp only [Memory.Stopped] at hs ⊢
    rw [h1, h2, h3, h4, h5, h6, h7]; exact hs
  have sweep : ∀ (n : Nat) (s : M.State), M.At text o t (.sweep n :: [.abandon, .ifShort, .returnProject]) s → (M.view s).Stopped e →
      ∃ s', M.At text o t [.returnProject] s' ∧ (M.view s').Stopped e := by
    intro n
    induction n with
    | zero =>
      intro s h0 h
      have h1 := h0.next (l' := [.abandon, .ifShort, .returnProject]) (s' := s) rfl
      have ha := keep _ _ (A.r_abandon T h1) h
      have h2 := h1.next (l' := [.ifShort, .returnProject]) (s' := M.abandon text o s) rfl
      exact ⟨_, h2.next (by simp only [Machine.line, ha.2.2.2.2.2.1]; rfl), ha⟩
    | succ n ih =>
      intro s h0 h
      have hc := A.r_clean T h0 h.2.2.2.2.1
      exact ih _ (h0.next (by simp only [Machine.line, hc.1, ite_true])) (keep _ _ hc.2 h)
  obtain ⟨s', h', st⟩ := sweep n s (here.next (by simp only [ending, Machine.line, h.2.2.2.2.1]; rfl)) h
  rcases A.r_projectStop T h' e st with hl | ⟨h1, h2, h3⟩
  · exact .inl (back_limited h' rfl hl)
  · exact .inr ⟨_, ⟨_, _, h', by simp only [Machine.line, h1, ite_true]⟩, h2⟩

/-! ## The way through the lines is only one -/

/-- From here the lines lead to this return. -/
inductive Leads (M : Machine) (text : String) (o : Offer) (stop : List Stmt) : List Stmt → M.State → M.State × Status → Prop where
  | back {l s s' st} : M.line text o stop l s = some (.back s' st) → Leads M text o stop l s (s', st)
  | on {l s l' s' r} : M.line text o stop l s = some (.on l' s') → Leads M text o stop l' s' r → Leads M text o stop l s r

theorem Leads.one {stop l s r r'} (h : Leads M text o stop l s r) (h' : Leads M text o stop l s r') : r = r' := by
  induction h with
  | back h => cases h' with
    | back h2 => rw [h] at h2; cases h2; rfl
    | on h2 _ => rw [h] at h2; cases h2
  | on h _ ih => cases h' with
    | back h2 => rw [h] at h2; cases h2
    | on h2 h3 => rw [h] at h2; cases h2; exact ih h3

theorem Machine.At.leads {l s r} (h : M.At text o t l s) : Leads M text o (behind t.body) l s r →
    Leads M text o (behind t.body) t.body (M.atRoot text o) r := by
  induction h with
  | start => exact id
  | next _ e ih => exact fun h => ih (.on e h)

theorem Machine.Returns.one {r r'} (h : M.Returns text o t r) (h' : M.Returns text o t r') : r = r' := by
  obtain ⟨l, s, h1, h2⟩ := h
  obtain ⟨l', s', h3, h4⟩ := h'
  exact (h1.leads (.back h2)).one (h3.leads (.back h4))

/-! ## The theorem -/

theorem behind_tree (l1 l2 : List Stmt) (h : ∀ x ∈ l1, x ≠ .label) : behind (l1 ++ .label :: l2) = l2 := by
  induction l1 with
  | nil => rfl
  | cons x l ih =>
    have hx := h x (by simp)
    cases x <;> simp_all [behind]

mutual
theorem Form.no_label : ∀ (e : Form) (n v b : Nat), ∀ x ∈ e.code n v b, x ≠ .label
  | .loc _ _, _, _, _, x, h | .lit _ _, _, _, _, x, h => by simp [Form.code] at h; simp [h]
  | .letIn _ a e, n, v, b, x, h => by
    simp only [Form.code, List.mem_append, List.mem_cons, List.not_mem_nil, or_false] at h
    rcases h with h | h | h | h
    · exact a.no_label _ _ _ x h
    · simp [h]
    · exact e.no_label _ _ _ x h
    · simp [h]
  | .op _ _ es, n, v, b, x, h => by
    simp only [Form.code, releases, List.mem_append, List.mem_cons, List.mem_map] at h
    rcases h with h | h | ⟨_, _, h⟩
    · exact es.no_label _ _ _ x h
    · simp [h]
    · simp [← h]
theorem Forms.no_label : ∀ (es : Forms) (n v b : Nat), ∀ x ∈ es.code n v b, x ≠ .label
  | .nil, _, _, _, x, h => by simp [Forms.code] at h
  | .cons e es, n, v, b, x, h => by
    simp only [Forms.code, List.mem_append] at h
    rcases h with h | h
    · exact e.no_label _ _ _ x h
    · exact es.no_label _ _ _ x h
end

/-- What stands behind the label in the text of a program. -/
theorem behind_laid {p : Source} (h : t = p.tree t.subject t.profile t.written) :
    behind t.body = ending (p.body.lets + p.body.temps + 1) ∧ ∃ l, t.body = l ++ .label :: behind t.body := by
  let l : List Stmt := .orStop (.step 0) :: (p.body.code 1 1 (1 + p.body.lets) ++
    [.orStop (.move (p.body.lets + p.body.temps)), .orInvalid (.release 0), .projectOrStop, .orInvalid .releaseResult, .returnDone])
  have hl : t.body = l ++ .label :: ending (p.body.lets + p.body.temps + 1) := by rw [h]; simp [Source.tree, l]
  have : behind t.body = ending (p.body.lets + p.body.temps + 1) := by
    rw [hl]; refine behind_tree _ _ fun x hx => ?_
    simp only [l, List.mem_cons, List.mem_append, List.not_mem_nil, or_false] at hx
    rcases hx with h | h | h | h | h | h | h
    case inr.inl => exact p.body.no_label _ _ _ x h
    all_goals simp [h]
  exact ⟨this, l, by rw [this]; exact hl⟩

/-- **A text that is accepted for a program writes the record of the program's run.** For every input, allowance and schedule:
if the image ends with exit 0, the record is that of the run, in full; and unless a limit of the computer is met, it does end so. -/
theorem text_right (text : String) (p : Source) (ok : accepts text p = true) : Right text p := by
  intro M A o has taken
  obtain ⟨t, ht, laid⟩ := accepts_iff ok
  have T : M.Taken text o t := ⟨ht, ⟨p, laid⟩, taken⟩
  simp only [Source.laid, Bool.and_eq_true, decide_eq_true_eq] at laid
  obtain ⟨⟨⟨tree, fits⟩, -⟩, -⟩ := laid
  -- it is enough to follow the lines
  suffices key : Limited M text o t ∨ ∃ s', M.Returns text o t (s', .done) ∧
      (M.view s').record = some (outcome (p.program o.pool) o.schedule o.input o.allowance) by
    rw [A.r_exit T]
    unfold Machine.record
    have : (M.view (M.run text o).1).limit = true ∨ ((M.run text o).2 = .done ∧
        (M.view (M.run text o).1).record = some (outcome (p.program o.pool) o.schedule o.input o.allowance)) := by
      rcases A.c_run T with h | h
      · exact .inl h
      · rcases key with ⟨r, h1, h2⟩ | ⟨s', h1, h2⟩
        · rw [h.one h1]; exact .inl h2
        · rw [h.one h1]; exact .inr ⟨rfl, h2⟩
    rcases this with h | ⟨h1, h2⟩
    · simp [h]
    · exact ⟨fun _ => h2, fun h => ⟨h1, h⟩⟩
  -- the parts of the tree
  let e := p.body
  let root := e.lets + e.temps
  have pe := e.temps_pos
  let last : List Stmt := [.orStop (.move root), .orInvalid (.release 0), .projectOrStop, .orInvalid .releaseResult, .returnDone, .label] ++
    ending (root + 1)
  have hbody : t.body = .orStop (.step 0) :: (e.code 1 1 (1 + e.lets) ++ last) := by rw [tree]; rfl
  have hch : t.choices = p.choices := by rw [tree]; rfl
  have hbehind : behind t.body = ending (root + 1) := (behind_laid tree).1
  have row0 : t.rows[0]? = some (rowOf p.name "entry" none .entry 0 0 0 0 0 none 0 (0, 0)) := by rw [tree]; rfl
  have rows : Stands t.rows (e.rows p.name t.choices [(0, 0)] 1 1 (1 + e.lets) 0 0) 1 := by
    intro j r h
    rw [hch] at h
    rw [tree, Nat.add_comm]; exact h
  have tabs : ∀ q ∈ e.tables 1, t.tables.lookup q.1 = some q.2 := by
    have : t.tables = e.tables 1 := by rw [tree]; rfl
    rw [this]; exact lookup_mem (e.tables_ok 1).2
  -- what a stop leads to
  have stopped : Halted M text o t (outcome (p.program o.pool) o.schedule o.input o.allowance) →
      Limited M text o t ∨ ∃ s', M.Returns text o t (s', .done) ∧
        (M.view s').record = some (outcome (p.program o.pool) o.schedule o.input o.allowance) := by
    rintro ⟨s', h', h⟩
    rw [hbehind] at h'
    rcases h with h | h
    · exact .inl (ending_limit A T _ _ h' h)
    · exact ending_stopped A T _ _ h' _ h
  -- the entry
  have hb := A.r_begin T
  have h0 : M.At text o t (.orStop (.step 0) :: (e.code 1 1 (1 + e.lets) ++ last)) (M.atRoot text o) := hbody ▸ .start
  have ready : (M.view (M.atRoot text o)).Ready := by rw [hb]; exact ⟨rfl, rfl, rfl, rfl, rfl⟩
  have due : t.due o (M.view (M.atRoot text o)).cells 0 = some ⟨⟨p.name, "entry"⟩, entryQuote, o.input, 0⟩ := by
    simp only [CText.due, row0, site_row, Option.bind_eq_bind, Option.bind_some]; rfl
  have start_eq : outcome (p.program o.pool) o.schedule o.input o.allowance =
      run (p.program o.pool) o.schedule ⟨.enter o.input, [], (M.view (M.atRoot text o)).bal, (M.view (M.atRoot text o)).trace⟩ := by rw [hb]; rfl
  rw [start_eq] at stopped ⊢
  rcases step_beside A T h0 ready due (by rw [hb]) (P := p.program o.pool) (c := .enter o.input) (k := [])
      (c' := .transfer 0 [o.input]) (k' := []) rfl with ⟨s1, b1, tr1, h1, v1, r1⟩ | h
  case inr => exact stopped h
  rw [r1] at stopped ⊢
  -- the body
  have ready1 : (M.view s1).Ready := by rw [v1]; exact ready
  have go : run (p.program o.pool) o.schedule ⟨.transfer 0 [o.input], [], b1, tr1⟩ =
      run (p.program o.pool) o.schedule ⟨.eval [o.input] (e.expr p.name o.pool), [], (M.view s1).bal, (M.view s1).trace⟩ := by
    rw [v1]; exact run_go rfl
  rw [go] at stopped ⊢
  have cells1 : ∀ j, (M.view s1).cells j = if j = 0 then some o.input else none := by intro j; rw [v1, hb]; rfl
  have holds : Holds (M.view s1).cells [(0, 0)] [o.input] 1 := by
    refine ⟨rfl, fun i c r hi => ?_⟩
    cases i with
    | zero => simp only [List.getElem?_cons_zero, Option.some.injEq, Prod.mk.injEq] at hi; exact ⟨by omega, by rw [cells1]; simp [← hi.1]⟩
    | succ i => simp at hi
  rcases Form.beside A T (p.program o.pool) p.name e [(0, 0)] [o.input] 1 1 (1 + e.lets) 0 0 last s1 [] (by omega) has (by rw [hch]; exact fits)
      rows tabs ready1 holds (Nat.le_refl _) (fun j hj => by rw [cells1, ite_eq_right (by omega)]) h1 with ⟨s2, v, b2, tr2, h2, v2, r2⟩ | h
  case inr => exact stopped h
  have hroot : 1 + e.lets + e.temps - 1 = root := by simp only [root]; omega
  rw [hroot] at v2
  have final : run (p.program o.pool) o.schedule ⟨.ret v, [], b2, tr2⟩ = ⟨.returned v, b2, tr2⟩ := run_stop rfl
  rw [r2, final]
  -- the value goes out
  have ready2 : (M.view s2).Ready := by rw [v2]; exact ready1
  have res2 : (M.view s2).result = none := by rw [v2, v1, hb]
  have mv := A.r_move T h2 v ready2.2.2.1 (by rw [v2]; simp [put]) res2
  have h3 := at_orStop h2
  rw [ite_eq_left mv.1] at h3
  generalize (M.call text o (.move root) s2).1 = s3 at mv h3
  have rel := A.r_release T h3 o.input (by rw [mv.2]; exact ready2.2.2.1) (by
    rw [mv.2, v2]; simp only [put]; rw [ite_eq_right (by omega), ite_eq_right (by omega), cells1]; rfl)
  have h4 := at_orInvalid h3 rel.1
  generalize (M.call text o (.release 0) s3).1 = s4 at rel h4
  replace h4 : M.At text o t (.projectOrStop :: .orInvalid .releaseResult :: .returnDone :: .label :: ending (root + 1)) s4 := h4
  have ready4 : (M.view s4).Ready := by rw [rel.2, mv.2]; exact ready2
  have res4 : (M.view s4).result = some v := by rw [rel.2, mv.2]
  have bt4 : (M.view s4).bal = b2 ∧ (M.view s4).trace = tr2 := by rw [rel.2, mv.2, v2]; exact ⟨rfl, rfl⟩
  rcases A.r_project T h4 v ready4 res4 with hl | ⟨hy, h5⟩
  · -- the last line isn't taken
    refine .inl ?_
    by_cases hy : (M.call text o .project s4).2 = true
    · have h5 := h4.next (l' := .orInvalid .releaseResult :: .returnDone :: .label :: ending (root + 1)) (s' := (M.call text o .project s4).1) (by simp only [Machine.line, hy, ite_true])
      have hl' := (A.r_limit T h5 hl).1 .releaseResult (by simp [callsOf])
      by_cases hz : (M.call text o .releaseResult (M.call text o .project s4).1).2 = true
      · exact back_limited (at_orInvalid h5 hz) rfl hl'
      · exact back_limited h5 (by simp only [Machine.line, hz]; rfl) hl'
    · by_cases hs : (M.view (M.call text o .project s4).1).short = true
      · have h5 := h4.next (l' := behind t.body) (s' := (M.call text o .project s4).1) (by simp [Machine.line, hy, hs])
        rw [hbehind] at h5
        exact ending_limit A T _ _ h5 hl
      · exact back_limited h4 (st := .invalid) (by simp only [Machine.line, hy, hs]; rfl) hl
  · have h6 := h4.next (l' := .orInvalid .releaseResult :: .returnDone :: .label :: ending (root + 1)) (s' := (M.call text o .project s4).1) (by simp only [Machine.line, hy, ite_true])
    have out := A.r_releaseResult T h6 v (by rw [h5]; exact ready4.2.2.1) (by rw [h5]; exact res4)
    refine .inr ⟨_, ⟨_, _, at_orInvalid h6 out.1, rfl⟩, ?_⟩
    rw [out.2, h5, bt4.1, bt4.2]

end LoomText
