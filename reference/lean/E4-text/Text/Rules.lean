import Text.Beside
/-
A definition by rules: its rows and arrays, the search among the heads beside `LoomE4.firstMatch`, and the chain of the bodies.
-/
namespace LoomText4
open LoomE4

variable {M : Machine} {text : String} {o : Offer} {t : CText} {g : Fun} {S : Stack}

/-! ## Rule after rule -/

/-- The first row of the body of rule m, if that of the first one is n. -/
def ruleRow : List Ruling → (n m : Nat) → Nat
  | [], n, _ | _ :: _, n, 0 => n
  | r :: rs, n, m + 1 => ruleRow rs (n + r.body.size) m

theorem ruleEach_length {α} {g : Ruling → Nat → Nat → List α} (hg : ∀ r k n, (g r k n).length = r.body.size) : ∀ (rs : List Ruling) (k n : Nat),
    (ruleEach g rs k n).length = ruleSize rs
  | [], _, _ => rfl
  | r :: rs, k, n => by simp only [ruleEach, List.length_append, hg, ruleEach_length hg rs, ruleSize]

theorem ruleEach_stands {α} {g : Ruling → Nat → Nat → List α} (hg : ∀ r k n, (g r k n).length = r.body.size) {whole : List α} :
    ∀ {rs : List Ruling} {k n m : Nat} {r : Ruling}, Stands whole (ruleEach g rs k n) n → rs[m]? = some r →
    Stands whole (g r (k + m) (ruleRow rs n m)) (ruleRow rs n m) ∧ n ≤ ruleRow rs n m
  | [], _, _, _, _, _, h => by simp at h
  | x :: rs, k, n, 0, r, hs, h => by
    simp only [List.getElem?_cons_zero, Option.some.injEq] at h; subst h
    exact ⟨hs.left, Nat.le_refl _⟩
  | x :: rs, k, n, m + 1, r, hs, h => by
    simp only [List.getElem?_cons_succ] at h
    have := ruleEach_stands hg (Stands.right hs (hg ..)) h
    exact ⟨by rw [show k + (m + 1) = k + 1 + m by omega]; exact this.1, Nat.le_trans (Nat.le_add_right ..) this.2⟩

theorem ruleEach_mem {α} {g : Ruling → Nat → Nat → List α} : ∀ {rs : List Ruling} {k n m : Nat} {r : Ruling}, rs[m]? = some r →
    ∀ q ∈ g r (k + m) (ruleRow rs n m), q ∈ ruleEach g rs k n
  | [], _, _, _, _, h, _, _ => by simp at h
  | x :: rs, k, n, 0, r, h, q, hq => by
    simp only [List.getElem?_cons_zero, Option.some.injEq] at h; subst h
    exact List.mem_append_left _ hq
  | x :: rs, k, n, m + 1, r, h, q, hq => by
    simp only [List.getElem?_cons_succ] at h
    exact List.mem_append_right _ (ruleEach_mem h q (by rwa [show k + 1 + m = k + (m + 1) by omega]))

/-- And each of them comes from one rule. -/
theorem ruleEach_from {α} {g : Ruling → Nat → Nat → List α} {q : α} : ∀ {rs : List Ruling} {k n : Nat}, q ∈ ruleEach g rs k n →
    ∃ m r, rs[m]? = some r ∧ q ∈ g r (k + m) (ruleRow rs n m)
  | [], _, _, h => by simp [ruleEach] at h
  | x :: rs, k, n, h => by
    rcases List.mem_append.1 h with h | h
    · exact ⟨0, x, rfl, h⟩
    · obtain ⟨m, r, h1, h2⟩ := ruleEach_from h
      exact ⟨m + 1, r, h1, by rwa [show k + (m + 1) = k + 1 + m by omega]⟩

theorem ruleEach_within {α} {g : Ruling → Nat → Nat → List (Nat × α)} (hg : ∀ r k n, Within (g r k n) n r.body.size) :
    ∀ (rs : List Ruling) (k n : Nat), Within (ruleEach g rs k n) n (ruleSize rs)
  | [], _, _ => .nil _ _
  | r :: rs, k, n => (hg r k n).append (ruleEach_within hg rs (k + 1) (n + r.body.size))

theorem most_le {g : Ruling → Nat} : ∀ {rs : List Ruling} {r}, r ∈ rs → g r ≤ most g rs
  | x :: rs, r, h => by
    simp only [most]
    rcases List.mem_cons.1 h with rfl | h
    · omega
    · have := most_le (g := g) h; omega

/-! ## What the tree of a definition gives -/

theorem Doing.size_pos : ∀ D : Doing, 0 < D.size
  | .plain e => e.size_pos
  | .ruled _ => by simp [Doing.size]

theorem Doing.rows_length (d ch fs a) : ∀ (D : Doing) n b w, (D.rows d ch fs a n b w).length = D.size
  | .plain e, _, _, _ => e.rows_length ..
  | .ruled rs, n, b, w => by
    simp only [Doing.rows, List.length_append, List.length_singleton, Doing.size]
    rw [ruleEach_length fun r k n => r.body.rows_length ..]

theorem Doing.tables_ok : ∀ (D : Doing) (n : Nat), Within (D.tables n) n D.size
  | .plain e, n => e.tables_ok n
  | .ruled rs, n => by
    simp only [Doing.tables, Doing.size]
    refine (ruleEach_within (fun r _ n => r.body.tables_ok n) rs 0 n).append ?_
    split
    · exact .nil _ 1
    · exact .one ⟨Nat.le_refl _, by omega⟩

theorem Doing.armsOf_ok (d a) : ∀ (D : Doing) (n : Nat), Within (D.armsOf d a n) n D.size
  | .plain e, n => e.armsOf_ok d n a
  | .ruled rs, n => (ruleEach_within (fun r _ n => r.body.armsOf_ok d n _) rs 0 n).more (Nat.le_refl _) (by simp only [Doing.size]; omega)

theorem Doing.headsOf_ok (d ch a) : ∀ (D : Doing) (n : Nat), Within (D.headsOf d ch a n) n D.size
  | .plain _, _ => .nil _ _
  | .ruled rs, n => .one ⟨by omega, by simp only [Doing.size]; omega⟩

theorem Doing.waits_fit (ch ar) {a : Nat} {last} : ∀ (D : Doing) (n : Nat), D.fits ch ar a = true → ∀ f ∈ D.waits last n, (ar[f.2]?).isSome = true
  | .plain e, n, h, f, hf => e.waits_fit ch ar n h f hf
  | .ruled rs, n, h, f, hf => by
    obtain ⟨m, r, h1, h2⟩ := ruleEach_from hf
    simp only [Doing.fits, Bool.and_eq_true, List.all_eq_true] at h
    exact r.body.waits_fit ch ar _ (h.2 r (List.mem_of_getElem? h1)).2 f h2

theorem ruleEach_same {α} {g g' : Ruling → Nat → Nat → List α} (h : ∀ r k n, g r k n = g' r k n) (rs : List Ruling) (k n : Nat) :
    ruleEach g rs k n = ruleEach g' rs k n := by rw [show g = g' from funext fun r => funext fun k => funext fun n => h r k n]

theorem Doing.waits_key (F : Nat) (a : Bool) : ∀ (D : Doing) (n : Nat), D.waits (some (F, a)) n = D.waits (some (F, true)) n
  | .plain e, n => e.waits_key F a n
  | .ruled rs, n => ruleEach_same (fun r _ n => r.body.waits_key F a n) rs 0 n

theorem Doing.waits_shift : ∀ (D : Doing) (last) (n m : Nat) (c), c ∈ D.waits last n → ∃ j, (j, c.2) ∈ D.waits last m
  | .plain e, last, n, m, c, h => e.waits_shift last n m c h
  | .ruled rs, last, n, m, c, h => by
    obtain ⟨i, r, h1, h2⟩ := ruleEach_from h
    obtain ⟨j, hj⟩ := r.body.waits_shift last _ (ruleRow rs m i) c h2
    exact ⟨j, ruleEach_mem h1 _ hj⟩

theorem Doing.given_root (F : Nat) : ∀ (D : Doing) (n : Nat), D.given (some (F, false)) n = []
  | .plain e, n => e.given_root F n
  | .ruled rs, n => by
    refine List.eq_nil_iff_forall_not_mem.2 fun q hq => ?_
    obtain ⟨m, r, -, h⟩ := ruleEach_from hq
    simp only [r.body.given_root F] at h
    exact List.not_mem_nil h

/-! ## The search -/

/-- One place of a head beside one pattern: what a variable gets is what the pattern binds. -/
theorem Shape.takes_fit {ch : List (Chars × Nat)} (hch : t.choices = ch) (c : Nat) (x : Option Chars) : ∀ (p : Shape) (v : Value), p.fits ch = true →
    x.isSome = p.variable.isSome →
    t.takes ⟨p.tags ch, c, x⟩ v = (p.pattern.fit v).map (·.map (c, ·)) ∧ ∀ bs, p.pattern.fit v = some bs → bs.length = if p.variable.isSome then 1 else 0
  | .var y, v, _, hx => by
    obtain ⟨x, rfl⟩ := Option.isSome_iff_exists.1 (hx.trans rfl)
    refine ⟨by simp [CText.takes, Shape.tags, CText.under, Shape.pattern, Pattern.fit], fun bs h => ?_⟩
    simp only [Shape.pattern, Pattern.fit, Option.some.injEq] at h; subst h; rfl
  | .con0 k j, v, hf, hx => by
    have hx : x = none := by simpa [Shape.variable] using hx
    subst hx
    simp only [Shape.fits, Bool.and_eq_true] at hf
    have hc : t.choices[numberOf ch k]? = some (k.name.toList, k.count) := by rw [hch]; exact find_choice hf.1
    constructor
    · cases v with
      | case k' j' y =>
        simp only [CText.takes, Shape.tags, CText.under, hc, Shape.pattern, String.ofList_toList]
        by_cases h : k' = k ∧ j' = j
        · obtain ⟨rfl, rfl⟩ := h
          cases y with
          | tuple l => cases l <;> simp [Pattern.fit]
          | _ => simp [Pattern.fit]
        · have h' : ¬(k = k' ∧ j = j') := fun e => h ⟨e.1.symm, e.2.symm⟩
          rw [ite_eq_right h]
          cases y with
          | tuple l => cases l <;> simp [Pattern.fit, h']
          | _ => simp [Pattern.fit]
      | _ => simp [CText.takes, Shape.tags, CText.under, Shape.pattern, Pattern.fit]
    · intro bs h
      cases v with
      | case k' j' y =>
        cases y with
        | tuple l =>
          cases l with
          | nil =>
            simp only [Shape.pattern, Pattern.fit] at h
            split at h <;> cases h; rfl
          | cons => simp [Shape.pattern, Pattern.fit] at h
        | _ => simp [Shape.pattern, Pattern.fit] at h
      | _ => simp [Shape.pattern, Pattern.fit] at h
  | .con1 k j p, v, hf, hx => by
    simp only [Shape.fits, Bool.and_eq_true] at hf
    have hc : t.choices[numberOf ch k]? = some (k.name.toList, k.count) := by rw [hch]; exact find_choice hf.1.1
    cases v with
    | case k' j' y =>
      have ih := Shape.takes_fit hch c x p y hf.2 hx
      by_cases h : k' = k ∧ j' = j
      · obtain ⟨rfl, rfl⟩ := h
        have e1 : t.takes ⟨(Shape.con1 k' j' p).tags ch, c, x⟩ (.case k' j' y) = t.takes ⟨p.tags ch, c, x⟩ y := by
          simp [CText.takes, Shape.tags, CText.under, hc, String.ofList_toList]
        have e2 : (Shape.con1 k' j' p).pattern.fit (.case k' j' y) = p.pattern.fit y := by simp [Shape.pattern, Pattern.fit]
        rw [e1, e2]; exact ih
      · have h' : ¬(k = k' ∧ j = j') := fun e => h ⟨e.1.symm, e.2.symm⟩
        have e1 : t.takes ⟨(Shape.con1 k j p).tags ch, c, x⟩ (.case k' j' y) = none := by
          simp only [CText.takes, Shape.tags, CText.under, hc, String.ofList_toList]; rw [ite_eq_right h]
        have e2 : (Shape.con1 k j p).pattern.fit (.case k' j' y) = none := by simp only [Shape.pattern, Pattern.fit]; rw [ite_eq_right h']
        rw [e1, e2]; exact ⟨rfl, fun _ h => by cases h⟩
    | _ => exact ⟨by simp [CText.takes, Shape.tags, CText.under, Shape.pattern, Pattern.fit], fun _ h => by simp [Shape.pattern, Pattern.fit] at h⟩

/-- A whole head beside `fitHead`: its variables get their values one after another, from the cell v on. -/
theorem placesOf_fit {ch : List (Chars × Nat)} (hch : t.choices = ch) (cells : Nat → Option Value) (d : String) (k : Nat) :
    ∀ (ps : List Shape) (ws : List Value) (v j : Nat), (∀ i, i < ws.length → cells (j + i) = ws[i]?) → ws.length = ps.length → (∀ p ∈ ps, p.fits ch = true) →
    t.headed cells (placesOf ch d k v ps) j = (fitHead (ps.map Shape.pattern) ws).map (fun bs => (List.range' v bs.length).zip bs) ∧
      ∀ bs, fitHead (ps.map Shape.pattern) ws = some bs → bs.length = (ps.filterMap Shape.variable).length
  | [], [], v, j, _, _, _ => ⟨rfl, fun bs h => by simp only [List.map_nil, fitHead, Option.some.injEq] at h; subst h; rfl⟩
  | [], _ :: _, _, _, _, h, _ | _ :: _, [], _, _, _, h, _ => by simp at h
  | p :: ps, w :: ws, v, j, hc, hl, hf => by
    have h0 : cells j = some w := by have := hc 0 (by simp); simpa using this
    have hp := hf p (by simp)
    have ih := fun v => placesOf_fit hch cells d k ps ws v (j + 1) (fun i hi => by
      have := hc (i + 1) (by simp; omega)
      rw [show j + 1 + i = j + (i + 1) by omega, this]; rfl) (by simpa using hl) (fun q hq => hf q (by simp [hq]))
    cases hx : p.variable with
    | none =>
      have one := p.takes_fit hch 0 none w hp (by simp [hx])
      have ih := ih v
      simp only [placesOf, hx, CText.headed, h0, Option.bind_some, one.1, ih.1, List.map_cons, fitHead, List.filterMap_cons]
      have o2 := one.2; have i2 := ih.2
      rw [hx] at o2
      cases h1 : p.pattern.fit w with
      | none => exact ⟨rfl, fun _ h => by cases h⟩
      | some bs =>
        have := o2 bs h1
        simp only [Option.isSome_none, Bool.false_eq_true, ite_false, List.length_eq_zero_iff] at this
        subst this
        cases h2 : fitHead (ps.map Shape.pattern) ws with
        | none => exact ⟨rfl, fun _ h => by cases h⟩
        | some cs => exact ⟨by simp, fun bs h => by simp only [List.nil_append, Option.some.injEq] at h; subst h; exact i2 _ h2⟩
    | some x =>
      have one := p.takes_fit hch v (some (ruleName d k x)) w hp (by rw [hx]; rfl)
      have ih := ih (v + 1)
      simp only [placesOf, hx, CText.headed, h0, Option.bind_some, one.1, ih.1, List.map_cons, fitHead, List.filterMap_cons]
      have o2 := one.2; have i2 := ih.2
      rw [hx] at o2
      cases h1 : p.pattern.fit w with
      | none => exact ⟨rfl, fun _ h => by cases h⟩
      | some bs =>
        have := o2 bs h1
        simp only [Option.isSome_some, ite_true] at this
        obtain ⟨b, rfl⟩ := List.length_eq_one_iff.1 this
        cases h2 : fitHead (ps.map Shape.pattern) ws with
        | none => exact ⟨rfl, fun _ h => by cases h⟩
        | some cs =>
          exact ⟨by simp [List.range'_succ], fun bs h => by
            simp only [List.cons_append, List.nil_append, Option.some.injEq] at h; subst h; simp [i2 _ h2]⟩

theorem free_fits : ∀ {ps : List Shape} {ws : List Value}, (ps.all fun | .var _ => true | _ => false) = true → ws.length = ps.length →
    (fitHead (ps.map Shape.pattern) ws).isSome = true
  | [], [], _, _ => rfl
  | [], _ :: _, _, h | _ :: _, [], _, h => by simp at h
  | p :: ps, w :: ws, h, hl => by
    simp only [List.all_cons, Bool.and_eq_true] at h
    cases p with
    | var x =>
      obtain ⟨bs, hb⟩ := Option.isSome_iff_exists.1 (free_fits (ws := ws) h.2 (by simpa using hl))
      simp [Shape.pattern, fitHead, Pattern.fit, hb]
    | _ => simp at h

/-- The first head that fits is that of the first rule that matches. -/
theorem found_first {ch : List (Chars × Nat)} (hch : t.choices = ch) (cells : Nat → Option Value) (d : String) (pool : String → Option Value) (a : Nat) (ws : List Value)
    (hc : ∀ i, i < ws.length → cells i = ws[i]?) : ∀ (rs : List Ruling) (k : Nat), (∀ r ∈ rs, ws.length = r.head.length ∧ ∀ p ∈ r.head, p.fits ch = true) →
    rs.any Ruling.free = true →
    ∃ m r bs, rs[m]? = some r ∧ firstMatch (rs.map (·.rule d pool)) ws = some (bs, r.body.expr d pool) ∧ bs.length = r.vars ∧
      t.firstHead cells ((rs.zipIdx k).map fun (r, k) => placesOf ch d k a r.head) k = some (k + m, (List.range' a bs.length).zip bs)
  | [], _, _, h => by simp at h
  | r :: rs, k, hr, hany => by
    have hr0 := hr r (by simp)
    have fit := placesOf_fit hch cells d k r.head ws a 0 (fun i hi => by rw [Nat.zero_add]; exact hc i hi) hr0.1 hr0.2
    simp only [List.map_cons, firstMatch, List.zipIdx_cons, CText.firstHead, Ruling.rule, fit.1]
    cases h : fitHead (r.head.map Shape.pattern) ws with
    | some bs => exact ⟨0, r, bs, rfl, rfl, fit.2 bs h, rfl⟩
    | none =>
      have hany : rs.any Ruling.free = true := by
        simp only [List.any_cons, Bool.or_eq_true] at hany
        rcases hany with hf | hf
        · have := free_fits (ws := ws) hf hr0.1
          rw [h] at this; cases this
        · exact hf
      obtain ⟨m, r', bs, h1, h2, h3, h4⟩ := found_first hch cells d pool a ws hc rs (k + 1) (fun r hr' => hr r (by simp [hr'])) hany
      exact ⟨m + 1, r', bs, h1, h2, h3, by simpa [show k + (m + 1) = k + 1 + m by omega] using h4⟩

/-! ## The chain of the bodies -/

/-- The lines of a rule open no more blocks than they close. -/
theorem Ruling.later_code (r : Ruling) (sp z b w n) (q : Option Nat) (D : Nat) (l : List Stmt) : later q D (r.code sp z b w n ++ l) = later q D l := by
  simp only [Ruling.code, List.append_assoc, Form.later_code]
  split
  · exact later_emptied _ _ _ _
  · rfl

theorem ruleBlocks_length (sp z b w) : ∀ (rs : List Ruling) (n : Nat), (ruleBlocks sp z b w rs n).length = rs.length
  | [], _ => rfl
  | r :: rs, n => by simp [ruleBlocks, ruleBlocks_length sp z b w rs]

/-- From inside a chain, with no value that a later block has: behind it. -/
theorem chain_past (sp z b w) : ∀ (rs : List Ruling) (n k : Nat) (l : List Stmt), k ≠ 0 → later none 0 (chain (ruleBlocks sp z b w rs n) k ++ l) = l
  | [], _, k, l, hk => by simp [ruleBlocks, chain, hk, later]
  | r :: rs, n, k, l, hk => by
    simp only [ruleBlocks, chain, List.cons_append, List.append_assoc, later, hk, ite_false, reduceCtorEq, and_false, r.later_code]
    exact chain_past sp z b w rs _ (k + 1) l (by omega)

/-- At the end of a block the run goes on behind the chain. -/
theorem chain_leave (sp z b w) (rs : List Ruling) {n k : Nat} {l : List Stmt} {s : M.State} (hk : k ≠ 0)
    (h : M.At text o t ((g, chain (ruleBlocks sp z b w rs n) k ++ l) :: S) s) : M.At text o t ((g, l) :: S) s := by
  have past := chain_past sp z b w rs n k l hk
  cases rs with
  | nil => simp only [ruleBlocks, chain, hk, ite_false] at h; exact h.next rfl
  | cons r rs =>
    refine h.next ?_
    simp only [ruleBlocks, chain, List.cons_append, later, hk, ite_false, reduceCtorEq, and_false] at past
    simp only [ruleBlocks, chain, List.cons_append, Machine.line, hk, ite_false, past]

/-- With the number of a rule C comes to its block, and behind that stands the rest of the chain. -/
theorem chain_into (sp z b w) : ∀ (rs : List Ruling) (n q m : Nat) (r : Ruling) (l : List Stmt), rs[m]? = some r →
    ∃ rs' n', into (q + m) (chain (ruleBlocks sp z b w rs n) q ++ l) =
      r.code sp z b w (ruleRow rs n m) ++ (chain (ruleBlocks sp z b w rs' n') (q + m + 1) ++ l)
  | [], _, _, _, _, _, h => by simp at h
  | x :: rs, n, q, 0, r, l, h => by
    simp only [List.getElem?_cons_zero, Option.some.injEq] at h; subst h
    exact ⟨rs, n + x.body.size, by simp [ruleBlocks, chain, into, ruleRow]⟩
  | x :: rs, n, q, m + 1, r, l, h => by
    simp only [List.getElem?_cons_succ] at h
    obtain ⟨rs', n', ih⟩ := chain_into sp z b w rs (n + x.body.size) (q + 1) m r l h
    refine ⟨rs', n', ?_⟩
    simp only [ruleBlocks, chain, List.cons_append, List.append_assoc, into, ruleRow]
    rw [ite_eq_right (by omega), x.later_code, show q + (m + 1) = q + 1 + m by omega, ← ih]
    cases rs with
    | nil => simp at h
    | cons y rs => simp only [ruleBlocks, chain, List.cons_append, later, into, Nat.add_eq_zero_iff, Nat.one_ne_zero, and_false, ite_false, true_and,
        Option.some.injEq, eq_comm (a := q + 1 + m)]

theorem chain_branch (sp z b w) {rs : List Ruling} (h : rs ≠ []) (n m : Nat) (l : List Stmt) :
    branch m (chain (ruleBlocks sp z b w rs n) 0 ++ l) = into m (chain (ruleBlocks sp z b w rs n) 0 ++ l) := by
  cases rs with
  | nil => exact absurd rfl h
  | cons r rs => simp only [ruleBlocks, chain, List.cons_append, branch, into, eq_comm (a := m)]

/-! ## A definition begins -/

theorem range_cells (a n : Nat) : List.range' a n = (List.range n).map (a + ·) := by
  rw [List.range'_eq_map_range]

theorem Ruling.mem_cells {r : Ruling} {a j : Nat} : j ∈ r.cells a ↔ a ≤ j ∧ j < a + r.vars := by
  simp only [Ruling.cells, List.mem_reverse, ← range_cells, List.mem_range'_1]
theorem Ruling.cells_nodup (r : Ruling) (a : Nat) : (r.cells a).Nodup := by
  rw [Ruling.cells, ← range_cells]; exact (List.reverse_perm _).nodup_iff.2 (List.nodup_range' ..)

/-- Cells that were filled one after another. -/
theorem fill_range {c : Nat → Option Value} {a : Nat} {bs : List Value} {i : Nat} (h : i < bs.length) : fill c (List.range' a bs.length) bs (a + i) = bs[i]? := by
  have := handed_fill (c := c) (List.nodup_range' (s := a) (n := bs.length)) (by simp) (vs := bs) i
  rw [← this]; unfold handed
  rw [List.getElem?_range' h]; simp

/-- The lines of a definition, before whatever lines l, do what a call of it does before whatever frames k: from the parameters alone, full with the
arguments ws, they come to a value or to the next call; or both end; or a limit is met. -/
theorem Doing.beside (A : Assumed M) (T : M.Taken text o t) (P : Program) (d : String) (fs : List Chars) (ar : List Nat) (gs : List (List (Nat × Nat))) (sp : Style) (W : Nat)
    (ih : Calls M text o t P ar gs W) (D : Doing) (z : Last) (hP : P.defs[z.self]? = some ⟨d, z.arity, D.body d o.pool⟩) (ws : List Value) (n b w : Nat)
    (l : List Stmt) (s : M.State) (k : List Frame) (hn : 0 < n) (hl : Shut l) (has : D.Has o.pool) (fits : D.fits t.choices ar z.arity = true)
    (wt : ∀ q ∈ D.waits (some z.key) n, Goes t gs (sp.via q.1 q.2) q.1 q.2) (rows : Stands t.rows (D.rows d t.choices fs z.arity n b w) n)
    (tabs : ∀ p ∈ D.tables n, t.tables.lookup p.1 = some p.2) (arms : ∀ p ∈ D.armsOf d z.arity n, t.arms.lookup p.1 = some p.2)
    (heads : ∀ p ∈ D.headsOf d t.choices z.arity n, t.heads.lookup p.1 = some p.2) (ready : (M.view s).Ready)
    (cells : (M.view s).cells = fun j => ws[j]?) (len : ws.length = z.arity) (held : z.held = []) (har : ar[z.self]? = some z.arity)
    (hvb : z.arity + D.lets ≤ b) (hbw : b + D.temps ≤ w) (hW : (M.view s).bal.W ≤ W) (here : M.At text o t ((g, D.code sp z n b w ++ l) :: S) s) :
    Went M text o t P ar g S l s w (run P o.schedule ⟨.transfer z.self ws, k, (M.view s).bal, (M.view s).trace⟩) k (some z)
      (D.gives (some z.key)) (D.jumps (some z.key)) (D.given (some z.key) n) ∨
    Ended M text o t g S (run P o.schedule ⟨.transfer z.self ws, k, (M.view s).bal, (M.view s).trace⟩) := by
  have params : ∀ j, j < z.arity → ∃ v, (M.view s).cells j = some v := fun j hj => ⟨_, by rw [cells]; exact List.getElem?_eq_getElem (by omega)⟩
  have beyond : ∀ j, z.arity ≤ j → (M.view s).cells j = none := fun j hj => by rw [cells]; exact List.getElem?_eq_none (by omega)
  cases D with
  | plain e =>
    have go : run P o.schedule ⟨.transfer z.self ws, k, (M.view s).bal, (M.view s).trace⟩ =
        run P o.schedule ⟨.eval ws (e.expr d o.pool), k, (M.view s).bal, (M.view s).trace⟩ :=
      run_go (by simp [LoomE4.step, plan, hP, Doing.body])
    rw [go]
    have scope : (scopeOf z.arity).length = z.arity := by simp [scopeOf]
    have holds : Holds (M.view s).cells (scopeOf z.arity) ws z.arity := by
      refine ⟨by rw [scope, len], fun i c r hi => ?_⟩
      simp only [scopeOf, List.getElem?_map, Option.map_eq_some_iff, Prod.mk.injEq] at hi
      obtain ⟨a, ha, rfl, -⟩ := hi
      obtain ⟨hl, ha⟩ := List.getElem?_eq_some_iff.1 ha
      simp only [List.length_range] at hl
      simp only [List.getElem_range] at ha
      subst ha
      exact ⟨hl, by rw [cells]⟩
    exact Form.beside A T P d fs ar gs sp W ih e (some z) _ ws n _ b w 0 0 l s k hn hl has (by rw [scope]; exact fits) wt rows tabs arms ready holds hvb hbw
      (fun j hj => beyond j (by omega)) hW (fun y hy => by
        cases hy
        exact ⟨har, fun j x hx => .inl (Nat.lt_of_not_le fun h => by rw [beyond j h] at hx; cases hx), by rw [held]; exact List.nodup_nil,
          by simp [held], params, Nat.le_refl _⟩) here
  | ruled rs =>
    simp only [Doing.fits, Bool.and_eq_true, List.all_eq_true, decide_eq_true_eq] at fits
    simp only [Doing.rows] at rows
    simp only [Doing.lets] at hvb
    simp only [Doing.temps] at hbw
    have rowI := Stands.one (rows.right (ruleEach_length (fun r k n => r.body.rows_length ..) rs 0 n))
    -- the search
    obtain ⟨m, r, bs, hr, hmatch, hlen, hfound⟩ := found_first rfl (M.view s).cells d o.pool z.arity ws (fun i _ => by rw [cells]) rs 0
      (fun r hr => ⟨by rw [len, (fits.2 r hr).1.1], (fits.2 r hr).1.2⟩) fits.1
    rw [Nat.zero_add] at hfound
    have hmem := List.mem_of_getElem? hr
    have fit := (fits.2 r hmem).2
    have hlets := most_le (g := fun r => r.vars + r.body.lets) hmem
    have htemps := most_le (g := fun r => r.body.temps) hmem
    have go : run P o.schedule ⟨.transfer z.self ws, k, (M.view s).bal, (M.view s).trace⟩ =
        run P o.schedule ⟨.eval bs (r.body.expr d o.pool), k, (M.view s).bal, (M.view s).trace⟩ :=
      run_go (by simp [LoomE4.step, plan, hP, Doing.body, hmatch])
    rw [go]
    have found : t.found (M.view s).cells (n + ruleSize rs) = some (m, (List.range' z.arity bs.length).zip bs) := by
      have hh := heads (n + ruleSize rs, rs.zipIdx.map fun (r, k) => placesOf t.choices d k z.arity r.head) (by simp [Doing.headsOf])
      simp only at hh
      simp only [CText.found, rowI, Option.bind_eq_bind, Option.bind_some]
      simp only [rulesRow, rowOf, ne_eq, not_true_eq_false, ite_false, Option.bind_some, hh, hfound]
    simp only [Doing.code, List.cons_append] at here
    have fsts : ((List.range' z.arity bs.length).zip bs).map (·.1) = List.range' z.arity bs.length := List.map_fst_zip (by simp)
    have snds : ((List.range' z.arity bs.length).zip bs).map (·.2) = bs := List.map_snd_zip (by simp)
    rcases A.r_match T here _ m _ ready rowI (fun j hj => params j (by simpa [rulesRow, rowOf] using hj)) found (fun x hx => by
        have := (List.of_mem_zip hx).1
        simp only [List.mem_range'_1] at this
        exact beyond _ this.1) with ⟨h, hl'⟩ | ⟨h, v2⟩
    · exact .inr (.inl ⟨_, here.next (by simp only [Machine.line, h]), .inl hl'⟩)
    have h2 := here.next (l' := branch m (chain (ruleBlocks sp z b w rs n) 0 ++ l)) (s' := (M.matching text o (n + ruleSize rs) s).1) (by simp only [Machine.line, h])
    generalize (M.matching text o (n + ruleSize rs) s).1 = s2 at h2 v2
    rw [fsts, snds] at v2
    rw [chain_branch sp z b w (by rintro rfl; simp at hr)] at h2
    obtain ⟨rs', n', eq⟩ := chain_into sp z b w rs n 0 m r l hr
    rw [Nat.zero_add] at eq
    rw [eq] at h2
    -- the body
    have ready2 : (M.view s2).Ready := by rw [v2]; exact ready
    have bt2 : (M.view s2).bal = (M.view s).bal ∧ (M.view s2).trace = (M.view s).trace := by rw [v2]; exact ⟨rfl, rfl⟩
    have in2 : ∀ i, i < r.vars → (M.view s2).cells (z.arity + i) = bs[i]? := fun i hi => by rw [v2]; exact fill_range (by omega)
    have out2 : ∀ j, ¬(z.arity ≤ j ∧ j < z.arity + r.vars) → (M.view s2).cells j = (M.view s).cells j := fun j hj => by
      rw [v2]; exact fill_other (by rw [List.mem_range'_1, hlen]; exact hj)
    have holds : Holds (M.view s2).cells (r.scope z.arity (n + ruleSize rs)) bs (z.arity + r.vars) := by
      refine ⟨by simp [Ruling.scope, hlen], fun i c q hi => ?_⟩
      simp only [Ruling.scope, List.getElem?_map, Option.map_eq_some_iff, Prod.mk.injEq] at hi
      obtain ⟨a, ha, rfl, -⟩ := hi
      obtain ⟨hl, ha⟩ := List.getElem?_eq_some_iff.1 ha
      simp only [List.length_range] at hl
      simp only [List.getElem_range] at ha
      subst ha
      exact ⟨by omega, in2 i hl⟩
    have st := ruleEach_stands (fun r k n => r.body.rows_length ..) rows.left hr
    simp only [Ruling.code, List.append_assoc] at h2
    have shut : Shut ((if r.body.gives (some z.key) then (r.cells z.arity).map (fun c => Stmt.orInvalid (.release c)) else []) ++
        (chain (ruleBlocks sp z b w rs' n') (m + 1) ++ l)) := by
      have : Shut (chain (ruleBlocks sp z b w rs' n') (m + 1) ++ l) := by
        cases rs' with
        | nil => simp only [ruleBlocks, chain, Nat.add_eq_zero_iff, Nat.one_ne_zero, and_false, ite_false]; trivial
        | cons => exact Nat.succ_ne_zero m
      split
      · cases r.cells z.arity with
        | nil => exact this
        | cons => trivial
      · exact this
    rw [← bt2.1, ← bt2.2]
    rcases Form.beside A T P d fs ar gs sp W ih r.body (some (z.under r)) _ bs _ _ b w _ _ _ s2 k (by omega) shut (has r hmem) (by simpa [Ruling.scope] using fit)
      (fun q hq => wt q (ruleEach_mem hr q hq)) st.1 (fun p hp => tabs p (by simp only [Doing.tables, List.mem_append]; exact .inl (ruleEach_mem hr p hp)))
      (fun p hp => arms p (ruleEach_mem hr p hp)) ready2 holds (by omega) (by omega)
      (fun j hj => by rw [out2 j (by omega)]; exact beyond j (by omega)) (by rw [bt2.1]; exact hW) (fun y hy => by
        cases hy
        refine ⟨har, fun j x hx => ?_, r.cells_nodup _, fun j hj => ?_, fun j hj => ?_, Nat.le_add_right _ _⟩
        · by_cases hj : z.arity ≤ j ∧ j < z.arity + r.vars
          · exact .inr (Ruling.mem_cells.2 hj)
          · rw [out2 j hj] at hx
            exact .inl (Nat.lt_of_not_le fun h => by rw [beyond j h] at hx; cases hx)
        · have hj := Ruling.mem_cells.1 hj
          refine ⟨hj.1, hj.2, ?_⟩
          have := in2 (j - z.arity) (by omega)
          rw [show z.arity + (j - z.arity) = j by omega] at this
          exact ⟨_, by rw [this]; exact List.getElem?_eq_getElem (by omega)⟩
        · replace hj : j < z.arity := hj
          rw [out2 j (by omega)]; exact params j hj) h2 with h | h
    case inr => exact .inr h
    refine .inl ?_
    rcases h with ⟨gives, s3, v, b3, tr3, h3, v3, w3, r3⟩ | ⟨y, hy, h⟩
    · -- a value: the variables of the head are emptied
      replace gives : r.body.gives (some z.key) = true := gives
      rw [ite_eq_left gives] at h3
      obtain ⟨s4, h4, v4⟩ := releases_beside A T (r.cells z.arity) _ s3 (r.cells_nodup _) h3 (by rw [v3]; exact ready2.1.2.2.1) (fun j hj => by
        have hj := Ruling.mem_cells.1 hj
        have := in2 (j - z.arity) (by omega)
        rw [show z.arity + (j - z.arity) = j by omega] at this
        exact ⟨_, by rw [v3]; simp only [put]; rw [ite_eq_right (by omega), this]; exact List.getElem?_eq_getElem (by omega)⟩)
      refine .inl ⟨by simp only [Doing.gives, List.any_eq_true]; exact ⟨r, hmem, gives⟩, s4, v, b3, tr3, chain_leave sp z b w rs' (by omega) h4, ?_,
        by rw [bt2.1] at w3; exact w3, r3⟩
      rw [v4, v3, v2]
      simp only [Memory.mk.injEq, and_true]
      funext j
      simp only [put, Ruling.mem_cells]
      by_cases h1 : z.arity ≤ j ∧ j < z.arity + r.vars
      · rw [ite_eq_left h1, ite_eq_right (by omega)]; exact (beyond j h1.1).symm
      · rw [ite_eq_right h1]
        split
        · rfl
        · have := out2 j h1; rw [v2] at this; exact this
    · cases hy
      exact .inr ⟨z, rfl, h.from (y' := z) v2 (Nat.le_refl _) rfl rfl
        (fun h => by simp only [Doing.jumps, List.any_eq_true]; exact ⟨r, hmem, h⟩) (fun q hq => ruleEach_mem hr q hq)⟩

end LoomText4
