import Text.Source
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

/-- One call of `a1_step` beside one paid step of the run: both go on, or both end in the same way, or a limit is met. -/
theorem step_beside (A : Assumed M) (T : M.Taken text o t) {i : Nat} {s : M.State} {d : Due} {l : List Stmt}
    (ready : (M.view s).Ready) (due : t.due o (M.view s).cells i = some d) (empty : (M.view s).cells d.dest = none)
    {P : Program} {c c' : Control} {k k' : List Frame} (hp : plan P c k = .pay d.site d.quote c' k') :
    (∃ s' b tr, M.rest text o (.orStop (.step i) :: l) s = M.rest text o l s' ∧
      M.view s' = { M.view s with cells := put (M.view s).cells d.dest (some d.value), bal := b, trace := tr } ∧
      run P o.schedule ⟨c, k, (M.view s).bal, (M.view s).trace⟩ = run P o.schedule ⟨c', k', b, tr⟩) ∨
    (∃ s', M.rest text o (.orStop (.step i) :: l) s = M.rest text o (behind t.body) s' ∧
      ((M.view s').limit = true ∨ (M.view s').Stopped (run P o.schedule ⟨c, k, (M.view s).bal, (M.view s).trace⟩))) := by
  have hs : step P o.schedule ⟨c, k, (M.view s).bal, (M.view s).trace⟩ =
      pay o.schedule d.site d.quote c' k' (M.view s).bal (M.view s).trace := by simp [step, hp]
  have any := pay_any o.schedule d.site d.quote (.ret d.value) c' [] k' (M.view s).bal (M.view s).trace
  rw [A.c_orStop T]
  rcases A.r_step T i s d ready due empty with ⟨h, hl⟩ | h
  · exact .inr ⟨(M.call text o (.step i) s).1, by simp [h], .inl hl⟩
  · split at h
    · next x hx =>
      rw [hx] at any
      exact .inl ⟨(M.call text o (.step i) s).1, x.bal, x.trace, by simp [h.1], h.2, run_go (hs.trans any)⟩
    · next e he =>
      rw [he] at any
      refine .inr ⟨(M.call text o (.step i) s).1, by simp [h.1], .inr ?_⟩
      rw [run_stop (hs.trans any)]
      exact h.2

/-! ## The table of a program gives each event what it needs -/

theorem site_mk (d s : String) (l op up k a b e x) :
    Row.site ⟨s.toList, d.toList ++ '.' :: s.toList, l, op, up, k, d.toList, a, b, e, x⟩ = some ⟨d, s⟩ := by
  simp [Row.site]

/-- `part` stands in the list from place n on. -/
def At {α} (whole part : List α) (n : Nat) : Prop := ∀ j r, part[j]? = some r → whole[n + j]? = some r

theorem At.left {α} {w a b : List α} {n} (h : At w (a ++ b) n) : At w a n := by
  intro j r hj
  have : j < a.length := (List.getElem?_eq_some_iff.1 hj).1
  exact h j r (by rw [List.getElem?_append_left this]; exact hj)

theorem At.right {α} {w a b : List α} {n} (h : At w (a ++ b) n) : At w b (n + a.length) := by
  intro j r hj
  have := h (a.length + j) r (by rw [List.getElem?_append_right (by omega)]; simpa using hj)
  rwa [← Nat.add_assoc] at this

theorem rows_length (d : String) : ∀ (e : Form) (n up k : Nat), (e.rows d n up k).length = e.under + 1
  | .input _, _, _, _ | .lit _ _, _, _, _ => rfl
  | .prim _ _ a b, n, up, k => by simp [Form.rows, Form.under, rows_length d a, rows_length d b]; omega

/-- The last row of a form is that of its root, and its cell has the row's number. -/
theorem root_row (d : String) (e : Form) (n up k : Nat) :
    ∃ r, (e.rows d n up k)[e.under]? = some r ∧ r.dest = n + e.under := by
  cases e with
  | input s => exact ⟨_, rfl, by simp [Form.under]⟩
  | lit s l => exact ⟨_, rfl, by simp [Form.under]⟩
  | prim s op a b =>
    refine ⟨⟨s.toList, d.toList ++ '.' :: s.toList, none, opOf op, up, k, d.toList, 2, 0,
      n + (a.under + 1) + (b.under + 1), some (n + (a.under + 1) + (b.under + 1))⟩, ?_, by simp [Form.under]; omega⟩
    have h1 := rows_length d a n (n + (a.under + 1) + (b.under + 1)) 1
    have h2 := rows_length d b (n + (a.under + 1)) (n + (a.under + 1) + (b.under + 1)) 2
    simp only [Form.rows, Form.under]
    rw [List.getElem?_append_right (by omega), List.getElem?_append_right (by omega)]
    have : a.under + 1 + (b.under + 1) - (a.rows d n (n + (a.under + 1) + (b.under + 1)) 1).length -
      (b.rows d (n + (a.under + 1)) (n + (a.under + 1) + (b.under + 1)) 2).length = 0 := by omega
    rw [this]; rfl

/-- The arrays of a form have numbers of its own rows. -/
theorem tables_range : ∀ (e : Form) (n i : Nat) (l : List Nat), (e.tables n).lookup i = some l → n ≤ i ∧ i ≤ n + e.under
  | .input _, _, _, _, h | .lit _ _, _, _, _, h => by simp [Form.tables] at h
  | .prim _ _ a b, n, i, l, h => by
    simp only [Form.tables, List.lookup_append, Option.or_eq_some_iff, Form.under] at h ⊢
    rcases h with h | ⟨-, h | ⟨-, h⟩⟩
    · have := tables_range a n i l h; omega
    · have := tables_range b _ i l h; omega
    · simp only [List.lookup_cons, List.lookup_nil] at h
      split at h
      · next he => simp only [beq_iff_eq] at he; omega
      · contradiction

/-- The arrays of the text give those of this form. -/
def Finds (t : CText) (e : Form) (n : Nat) : Prop := ∀ i l, (e.tables n).lookup i = some l → t.tables.lookup i = some l

theorem Finds.parts {t : CText} {s op a b n} (h : Finds t (.prim s op a b) n) :
    Finds t a n ∧ Finds t b (n + (a.under + 1)) ∧
    t.tables.lookup (n + (a.under + 1) + (b.under + 1)) = some [n + a.under, n + (a.under + 1) + b.under] := by
  have none_a : ∀ i, n + a.under < i → (a.tables n).lookup i = none := fun i hi => by
    cases h : (a.tables n).lookup i with
    | none => rfl
    | some l => have := tables_range a n i l h; omega
  have none_b : (b.tables (n + (a.under + 1))).lookup (n + (a.under + 1) + (b.under + 1)) = none := by
    cases h : (b.tables (n + (a.under + 1))).lookup (n + (a.under + 1) + (b.under + 1)) with
    | none => rfl
    | some l => have := tables_range b _ _ l h; omega
  refine ⟨fun i l hi => h i l ?_, fun i l hi => h i l ?_, h _ _ ?_⟩
  · simp [Form.tables, List.lookup_append, hi]
  · have := tables_range b _ i l hi
    simp [Form.tables, List.lookup_append, hi, none_a i (by omega)]
  · simp only [Form.tables, List.lookup_append, none_a _ (show n + a.under < n + (a.under + 1) + (b.under + 1) by omega), none_b]
    simp

/-! ## The calls of a form beside its evaluation -/

/-- The calls of a form, before whatever lines l, do what its evaluation does before whatever frames k: the value is in the
cell of the root, the other cells are as before; or both end; or a limit is met. -/
theorem code_beside (A : Assumed M) (T : M.Taken text o t) (P : Program) (d : String) (x : Value) :
    ∀ (e : Form) (n up pos : Nat) (l : List Stmt) (s : M.State) (k : List Frame), 1 ≤ n → e.Has o.pool →
    At t.rows (e.rows d n up pos) n → Finds t e n → (M.view s).Ready → (M.view s).cells 0 = some x →
    (∀ j, n ≤ j → (M.view s).cells j = none) →
    (∃ s' v b tr, M.rest text o (e.code n ++ l) s = M.rest text o l s' ∧
      M.view s' = { M.view s with cells := put (M.view s).cells (n + e.under) (some v), bal := b, trace := tr } ∧
      run P o.schedule ⟨.eval [x] (e.expr d o.pool), k, (M.view s).bal, (M.view s).trace⟩ = run P o.schedule ⟨.ret v, k, b, tr⟩) ∨
    (∃ s', M.rest text o (e.code n ++ l) s = M.rest text o (behind t.body) s' ∧ ((M.view s').limit = true ∨
      (M.view s').Stopped (run P o.schedule ⟨.eval [x] (e.expr d o.pool), k, (M.view s).bal, (M.view s).trace⟩)))
  | .input c, n, up, pos, l, s, k, hn, has, rows, tabs, ready, inp, free => by
    have row := rows 0 _ rfl
    have due : t.due o (M.view s).cells n = some ⟨⟨d, c⟩, localQuote, x, n⟩ := by
      simp only [Nat.add_zero] at row
      simp [CText.due, row, site_mk, inp]
    rcases step_beside A T (l := l) ready due (free n (Nat.le_refl n)) (P := P) (c := .eval [x] (Form.expr d o.pool (.input c))) (k := k)
      (c' := .ret x) (k' := k) rfl with ⟨s', b, tr, h1, h2, h3⟩ | h
    · exact .inl ⟨s', x, b, tr, h1, h2, h3⟩
    · exact .inr h
  | .lit c lab, n, up, pos, l, s, k, hn, has, rows, tabs, ready, inp, free => by
    obtain ⟨v, hv⟩ := has
    have row := rows 0 _ rfl
    have due : t.due o (M.view s).cells n = some ⟨⟨d, c⟩, literalQuote, v, n⟩ := by
      simp only [Nat.add_zero] at row
      simp [CText.due, row, site_mk, hv]
    rcases step_beside A T (l := l) ready due (free n (Nat.le_refl n)) (P := P) (c := .eval [x] (Form.expr d o.pool (.lit c lab))) (k := k)
      (c' := .ret v) (k' := k) (by simp [Form.expr, plan, hv]) with ⟨s', b, tr, h1, h2, h3⟩ | h
    · exact .inl ⟨s', v, b, tr, h1, h2, h3⟩
    · exact .inr h
  | .prim c op a b, n, up, pos, l, s, k, hn, has, rows, tabs, ready, inp, free => by
    -- the numbers: ra, rb the roots of the operands, i this row
    have la := rows_length d a n (n + (a.under + 1) + (b.under + 1)) 1
    have lb := rows_length d b (n + (a.under + 1)) (n + (a.under + 1) + (b.under + 1)) 2
    have rowsA := At.left rows
    have rowsB := At.left (At.right rows)
    have rowI := At.right (At.right rows) 0 _ rfl
    rw [la] at rowsB
    rw [la, lb] at rowI
    simp only [Nat.add_zero] at rowI
    obtain ⟨tabA, tabB, tabI⟩ := tabs.parts
    let ks (done : List Value) (todo : List Expr) : List Frame := .child [x] ⟨d, c⟩ (.prim op) done todo :: k
    -- into the left operand
    have go1 : run P o.schedule ⟨.eval [x] (Form.expr d o.pool (.prim c op a b)), k, (M.view s).bal, (M.view s).trace⟩ =
        run P o.schedule ⟨.eval [x] (a.expr d o.pool), ks [] [b.expr d o.pool], (M.view s).bal, (M.view s).trace⟩ :=
      (run_go rfl).trans (run_go rfl)
    simp only [Form.code, List.append_assoc]
    rcases code_beside A T P d x a n _ 1 _ s (ks [] [b.expr d o.pool]) hn has.1 rowsA tabA ready inp free with
      ⟨s1, va, b1, tr1, e1, v1, r1⟩ | ⟨s1, e1, h1⟩
    case inr => exact .inr ⟨s1, e1, by rwa [go1]⟩
    rw [e1]
    -- into the right operand
    have go2 : run P o.schedule ⟨.ret va, ks [] [b.expr d o.pool], b1, tr1⟩ =
        run P o.schedule ⟨.eval [x] (b.expr d o.pool), ks [va] [], b1, tr1⟩ := (run_go rfl).trans (run_go rfl)
    have ready1 : (M.view s1).Ready := by rw [v1]; exact ready
    have inp1 : (M.view s1).cells 0 = some x := by
      rw [v1]; simp only [put]; rw [ite_eq_right (by omega)]; exact inp
    have free1 : ∀ j, n + (a.under + 1) ≤ j → (M.view s1).cells j = none := fun j hj => by
      rw [v1]; simp only [put]; rw [ite_eq_right (by omega)]; exact free j (by omega)
    have bt1 : (M.view s1).bal = b1 ∧ (M.view s1).trace = tr1 := by rw [v1]; exact ⟨rfl, rfl⟩
    rcases code_beside A T P d x b (n + (a.under + 1)) _ 2 ([.orStop (.step (n + (a.under + 1) + (b.under + 1))),
        .orInvalid (.release (n + (a.under + 1) + b.under)), .orInvalid (.release (n + a.under))] ++ l) s1 (ks [va] []) (by omega) has.2
        rowsB tabB ready1 inp1 free1 with ⟨s2, vb, b2, tr2, e2, v2, r2⟩ | ⟨s2, e2, h2⟩
    case inr =>
      refine .inr ⟨s2, e2, ?_⟩
      rw [go1, r1, go2]; rw [bt1.1, bt1.2] at h2; exact h2
    rw [e2]
    rw [bt1.1, bt1.2] at r2
    -- the event itself
    have ready2 : (M.view s2).Ready := by rw [v2]; exact ready1
    have cellA : (M.view s2).cells (n + a.under) = some va := by
      rw [v2, v1]; simp only [put]; rw [ite_eq_right (by omega)]; simp
    have cellB : (M.view s2).cells (n + (a.under + 1) + b.under) = some vb := by
      rw [v2]; simp [put]
    have free2 : ∀ j, n + (a.under + 1) + (b.under + 1) ≤ j → (M.view s2).cells j = none := fun j hj => by
      rw [v2]; simp only [put]; rw [ite_eq_right (by omega)]; exact free1 j (by omega)
    have bt2 : (M.view s2).bal = b2 ∧ (M.view s2).trace = tr2 := by rw [v2]; exact ⟨rfl, rfl⟩
    have opA : t.operand (M.view s2).cells (n + a.under) = some va := by
      obtain ⟨r, hr, hd⟩ := root_row d a n (n + (a.under + 1) + (b.under + 1)) 1
      simp [CText.operand, rowsA _ _ hr, hd, cellA]
    have opB : t.operand (M.view s2).cells (n + (a.under + 1) + b.under) = some vb := by
      obtain ⟨r, hr, hd⟩ := root_row d b (n + (a.under + 1)) (n + (a.under + 1) + (b.under + 1)) 2
      simp [CText.operand, rowsB _ _ hr, hd, cellB]
    have due : t.due o (M.view s2).cells (n + (a.under + 1) + (b.under + 1)) =
        some ⟨⟨d, c⟩, { (primEvent op va vb).1 with operands := [va, vb] }, (primEvent op va vb).2, n + (a.under + 1) + (b.under + 1)⟩ := by
      cases op <;> simp [CText.due, rowI, site_mk, opOf, Op.prim, tabI, opA, opB]
    have go3 : run P o.schedule ⟨.ret vb, ks [va] [], b2, tr2⟩ =
        run P o.schedule ⟨.obtain [x] ⟨d, c⟩ (.prim op) [va, vb] [], k, b2, tr2⟩ := run_go rfl
    rcases step_beside A T (l := [.orInvalid (.release (n + (a.under + 1) + b.under)), .orInvalid (.release (n + a.under))] ++ l)
        ready2 due (free2 _ (Nat.le_refl _)) (P := P) (c := .obtain [x] ⟨d, c⟩ (.prim op) [va, vb] []) (k := k)
        (c' := .ret (primEvent op va vb).2) (k' := k) rfl with ⟨s3, b3, tr3, e3, v3, r3⟩ | ⟨s3, e3, h3⟩
    case inr =>
      refine .inr ⟨s3, e3, ?_⟩
      rw [bt2.1, bt2.2] at h3
      rw [go1, r1, go2, r2, go3]; exact h3
    simp only [List.cons_append, List.nil_append] at e3 ⊢
    rw [e3]
    rw [bt2.1, bt2.2] at r3
    -- the two cells are emptied
    have cellB3 : (M.view s3).cells (n + (a.under + 1) + b.under) = some vb := by
      rw [v3]; simp only [put]; rw [ite_eq_right (by omega)]; exact cellB
    have rel1 := A.r_release T _ s3 vb (by rw [v3]; exact ready2.2.2.1) cellB3
    rw [A.c_orInvalid T, ite_eq_left rel1.1]
    generalize (M.call text o (.release (n + (a.under + 1) + b.under)) s3).1 = s4 at rel1
    have cellA4 : (M.view s4).cells (n + a.under) = some va := by
      rw [rel1.2, v3]; simp only [put]; rw [ite_eq_right (by omega), ite_eq_right (by omega)]; exact cellA
    have rel2 := A.r_release T _ s4 va (by rw [rel1.2, v3]; exact ready2.2.2.1) cellA4
    rw [A.c_orInvalid T, ite_eq_left rel2.1]
    refine .inl ⟨_, (primEvent op va vb).2, b3, tr3, rfl, ?_, by rw [go1, r1, go2, r2, go3]; exact r3⟩
    rw [rel2.2, rel1.2, v3, v2, v1]
    simp only [Form.under, Memory.mk.injEq, and_true]
    funext j
    simp only [put]
    by_cases h1 : j = n + a.under
    · rw [ite_eq_left h1, ite_eq_right (by omega), h1]; exact (free _ (by omega)).symm
    · by_cases h2 : j = n + (a.under + 1) + b.under
      · rw [ite_eq_right h1, ite_eq_left h2, ite_eq_right (by omega), h2]; exact (free _ (by omega)).symm
      · by_cases h3 : j = n + (a.under + 1) + (b.under + 1)
        · rw [ite_eq_right h1, ite_eq_right h2, ite_eq_left h3, ite_eq_left (by omega)]
        · rw [ite_eq_right h1, ite_eq_right h2, ite_eq_right h3, ite_eq_right h2, ite_eq_right h1, ite_eq_right (by omega)]

/-! ## Behind the label -/

/-- If a limit was met, the rest of the function changes nothing about that, whichever way it goes. -/
theorem ending_limit (A : Assumed M) (T : M.Taken text o t) : ∀ (n : Nat) (s : M.State), (M.view s).limit = true →
    (M.view (M.rest text o (ending n) s).1).limit = true := by
  have sweep : ∀ (n : Nat) (s : M.State), (M.view s).limit = true →
      (M.view (M.rest text o (.sweep n :: [.abandon, .ifShort, .returnProject]) s).1).limit = true := by
    intro n
    induction n with
    | zero =>
      intro s h
      have ha := (A.r_limit T s h).2
      rw [A.c_sweep_end T, A.c_abandon T, A.c_ifShort T]
      split
      · exact (A.r_limit T _ ha).1 _
      · rw [A.c_returnProject T]; exact (A.r_limit T _ ha).1 _
    | succ n ih =>
      intro s h
      rw [A.c_sweep T]
      split
      · exact ih _ ((A.r_limit T s h).1 _)
      · exact (A.r_limit T s h).1 _
  intro n s h
  simp only [ending]
  rw [A.c_ifFault T]
  split
  · exact h
  · exact sweep n s h

/-- After a refused event the record is closed with this end, and the status is M1_DONE. -/
theorem ending_stopped (A : Assumed M) (T : M.Taken text o t) (n : Nat) (s : M.State) (e : Outcome) (h : (M.view s).Stopped e) :
    (M.view (M.rest text o (ending n) s).1).limit = true ∨
    ((M.rest text o (ending n) s).2 = .done ∧ (M.view (M.rest text o (ending n) s).1).record = some e ∧
      (M.view (M.rest text o (ending n) s).1).limit = false) := by
  have keep : ∀ s s' : M.State, (M.view s').said = (M.view s).said → (M.view s).Stopped e → (M.view s').Stopped e := by
    intro s s' h hs
    simp only [Memory.said, Prod.mk.injEq] at h
    obtain ⟨h1, h2, h3, h4, h5, h6, h7⟩ := h
    simp only [Memory.Stopped] at hs ⊢
    rw [h1, h2, h3, h4, h5, h6, h7]; exact hs
  have sweep : ∀ (n : Nat) (s : M.State), (M.view s).Stopped e →
      ∃ s', M.rest text o (.sweep n :: [.abandon, .ifShort, .returnProject]) s = M.rest text o [.returnProject] s' ∧ (M.view s').Stopped e := by
    intro n
    induction n with
    | zero =>
      intro s h
      have ha := keep _ _ (A.r_abandon T s) h
      exact ⟨_, by rw [A.c_sweep_end T, A.c_abandon T, A.c_ifShort T, ha.2.2.2.2.2.1]; rfl, ha⟩
    | succ n ih =>
      intro s h
      have hc := A.r_clean T n s h.2.2.2.2.1
      rw [A.c_sweep T, ite_eq_left hc.1]
      exact ih _ (keep _ _ hc.2 h)
  simp only [ending]
  rw [A.c_ifFault T, h.2.2.2.2.1]
  obtain ⟨s', hs, h'⟩ := sweep n s h
  simp only [Bool.false_eq_true, ite_false]
  rw [hs, A.c_returnProject T]
  rcases A.r_projectStop T s' e h' with hl | ⟨h1, h2, h3⟩
  · exact .inl hl
  · exact .inr ⟨by simp [h1], h2, h3⟩

/-! ## The theorem -/

theorem behind_tree (l1 l2 : List Stmt) (h : ∀ x ∈ l1, x ≠ .label) : behind (l1 ++ .label :: l2) = l2 := by
  induction l1 with
  | nil => rfl
  | cons x l ih =>
    have hx := h x (by simp)
    cases x <;> simp_all [behind]

theorem code_no_label : ∀ (e : Form) (n : Nat), ∀ x ∈ e.code n, x ≠ .label
  | .input _, _, x, h | .lit _ _, _, x, h => by simp [Form.code] at h; simp [h]
  | .prim _ _ a b, n, x, h => by
    simp only [Form.code, List.mem_append, List.mem_cons, List.not_mem_nil, or_false] at h
    rcases h with h | h | h | h | h
    · exact code_no_label a _ x h
    · exact code_no_label b _ x h
    all_goals simp [h]

/-- **A text that is accepted for a program writes the record of the program's run.** For every input, allowance and schedule:
if the image ends with exit 0, the record is that of the run, in full; and unless a limit of the computer is met, it does end so. -/
theorem text_right (M : Machine) (A : Assumed M) (text : String) (p : Source) (ok : accepts text p = true) (o : Offer)
    (has : p.body.Has o.pool) (taken : M.taken text o) :
    (M.exit text o = 0 → M.record text o = some (outcome (p.program o.pool) o.schedule o.input o.allowance)) ∧
    ((M.view (M.run text o).1).limit = false → M.exit text o = 0) := by
  obtain ⟨t, ht, tree, sound⟩ := accepts_iff ok
  have T : M.Taken text o t := ⟨ht, sound, taken⟩
  suffices key : (M.view (M.run text o).1).limit = true ∨ ((M.run text o).2 = .done ∧
      (M.view (M.run text o).1).record = some (outcome (p.program o.pool) o.schedule o.input o.allowance)) by
    rw [A.r_exit T]
    unfold Machine.record
    rcases key with h | ⟨h1, h2⟩
    · simp [h]
    · exact ⟨fun _ => h2, fun h => ⟨h1, h⟩⟩
  -- the parts of the tree
  let root := 1 + p.body.under
  let last : List Stmt := [.orStop (.move root), .orInvalid (.release 0), .projectOrStop, .orInvalid .releaseResult, .returnDone, .label] ++
    ending (root + 1)
  have hbody : t.body = .orStop (.step 0) :: (p.body.code 1 ++ last) := by rw [tree]; rfl
  have hbehind : behind t.body = ending (root + 1) := by
    have := behind_tree (.orStop (.step 0) :: (p.body.code 1 ++
      [.orStop (.move root), .orInvalid (.release 0), .projectOrStop, .orInvalid .releaseResult, .returnDone])) (ending (root + 1)) (by
        intro x hx
        simp only [List.mem_cons, List.mem_append, List.not_mem_nil, or_false] at hx
        rcases hx with h | h | h | h | h | h | h
        case inr.inl => exact code_no_label _ _ x h
        all_goals simp [h])
    rw [hbody]; simpa [last] using this
  have row0 : t.rows[0]? = some ⟨c!"entry", p.name.toList ++ '.' :: c!"entry", none, .entry, 0, 0, p.name.toList, 0, 0, 0, none⟩ := by
    rw [tree]; rfl
  have rows : At t.rows (p.body.rows p.name 1 0 0) 1 := by
    intro j r h
    rw [tree, Nat.add_comm]; exact h
  have tabs : Finds t p.body 1 := by intro i l h; rw [tree]; exact h
  -- what a stop leads to
  have stopped : ∀ s', ((M.view s').limit = true ∨ (M.view s').Stopped (outcome (p.program o.pool) o.schedule o.input o.allowance)) →
      M.run text o = M.rest text o (behind t.body) s' →
      (M.view (M.run text o).1).limit = true ∨ ((M.run text o).2 = .done ∧
        (M.view (M.run text o).1).record = some (outcome (p.program o.pool) o.schedule o.input o.allowance)) := by
    intro s' h e
    rw [e, hbehind]
    rcases h with h | h
    · exact .inl (ending_limit A T _ _ h)
    · rcases ending_stopped A T (root + 1) s' _ h with h | h
      · exact .inl h
      · exact .inr ⟨h.1, h.2.1⟩
  -- the entry
  have hb := A.r_begin T
  have run0 : M.run text o = M.rest text o (.orStop (.step 0) :: (p.body.code 1 ++ last)) (M.atRoot text o) := by rw [A.c_body T, hbody]
  have ready : (M.view (M.atRoot text o)).Ready := by rw [hb]; exact ⟨rfl, rfl, rfl, rfl, rfl⟩
  have due : t.due o (M.view (M.atRoot text o)).cells 0 = some ⟨⟨p.name, "entry"⟩, entryQuote, o.input, 0⟩ := by
    have : Row.site ⟨c!"entry", p.name.toList ++ '.' :: c!"entry", none, .entry, 0, 0, p.name.toList, 0, 0, 0, none⟩ = some ⟨p.name, "entry"⟩ :=
      site_mk p.name "entry" none .entry 0 0 0 0 0 none
    simp [CText.due, row0, this]
  have start_eq : outcome (p.program o.pool) o.schedule o.input o.allowance =
      run (p.program o.pool) o.schedule ⟨.enter o.input, [], (M.view (M.atRoot text o)).bal, (M.view (M.atRoot text o)).trace⟩ := by rw [hb]; rfl
  rcases step_beside A T (l := p.body.code 1 ++ last) ready due (by rw [hb]) (P := p.program o.pool) (c := .enter o.input) (k := [])
      (c' := .transfer 0 [o.input]) (k' := []) rfl with ⟨s1, b1, tr1, e1, v1, r1⟩ | ⟨s1, e1, h1⟩
  case inr => exact stopped s1 (by rw [start_eq]; exact h1) (run0.trans e1)
  -- the body
  have go : run (p.program o.pool) o.schedule ⟨.transfer 0 [o.input], [], b1, tr1⟩ =
      run (p.program o.pool) o.schedule ⟨.eval [o.input] (p.body.expr p.name o.pool), [], b1, tr1⟩ := run_go rfl
  have ready1 : (M.view s1).Ready := by rw [v1]; exact ready
  have bt1 : (M.view s1).bal = b1 ∧ (M.view s1).trace = tr1 := by rw [v1]; exact ⟨rfl, rfl⟩
  have cells1 : ∀ j, (M.view s1).cells j = if j = 0 then some o.input else none := by intro j; rw [v1, hb]; rfl
  rcases code_beside A T (p.program o.pool) p.name o.input p.body 1 0 0 last s1 [] (Nat.le_refl 1) has rows tabs ready1
      (by rw [cells1]; rfl) (by intro j hj; rw [cells1, ite_eq_right (by omega)]) with ⟨s2, v, b2, tr2, e2, v2, r2⟩ | ⟨s2, e2, h2⟩
  case inr => exact stopped s2 (by rw [start_eq, r1, go, ← bt1.1, ← bt1.2]; exact h2) (run0.trans (e1.trans e2))
  rw [bt1.1, bt1.2] at r2
  have final : outcome (p.program o.pool) o.schedule o.input o.allowance = ⟨.returned v, b2, tr2⟩ := by
    rw [start_eq, r1, go, r2]; exact run_stop rfl
  rw [run0, e1, e2, final]
  -- the value goes out
  have ready2 : (M.view s2).Ready := by rw [v2]; exact ready1
  have res2 : (M.view s2).result = none := by rw [v2, v1, hb]
  have mv := A.r_move T root s2 v ready2.2.2.1 (by rw [v2]; simp [put, root]) res2
  have step1 : M.rest text o last s2 = M.rest text o (last.drop 1) (M.call text o (.move root) s2).1 := by
    simp only [last, List.cons_append, List.drop_succ_cons, List.drop_zero]
    rw [A.c_orStop T, ite_eq_left mv.1]
  rw [step1]
  generalize (M.call text o (.move root) s2).1 = s3 at mv ⊢
  have rel := A.r_release T 0 s3 o.input (by rw [mv.2]; exact ready2.2.2.1) (by
    rw [mv.2, v2]; simp only [put]; rw [ite_eq_right (by omega), ite_eq_right (by omega), cells1]; rfl)
  simp only [last, List.cons_append, List.drop_succ_cons, List.drop_zero]
  rw [A.c_orInvalid T, ite_eq_left rel.1]
  generalize (M.call text o (.release 0) s3).1 = s4 at rel ⊢
  have ready4 : (M.view s4).Ready := by rw [rel.2, mv.2]; exact ready2
  have res4 : (M.view s4).result = some v := by rw [rel.2, mv.2]
  have bt4 : (M.view s4).bal = b2 ∧ (M.view s4).trace = tr2 := by rw [rel.2, mv.2, v2]; exact ⟨rfl, rfl⟩
  rw [A.c_projectOrStop T]
  rcases A.r_project T s4 v ready4 res4 with hl | ⟨h1, h2⟩
  · -- the last line isn't taken
    refine .inl ?_
    split
    · rw [A.c_orInvalid T]
      split
      · rw [A.c_return T]; exact (A.r_limit T _ hl).1 _
      · exact (A.r_limit T _ hl).1 _
    · split
      · rw [hbehind]; exact ending_limit A T _ _ hl
      · exact hl
  · rw [ite_eq_left h1]
    have out := A.r_releaseResult T (M.call text o .project s4).1 v (by rw [h2]; exact ready4.2.2.1) (by rw [h2]; exact res4)
    rw [A.c_orInvalid T, ite_eq_left out.1, A.c_return T]
    refine .inr ⟨rfl, ?_⟩
    rw [out.2, h2, bt4.1, bt4.2]

end LoomText
