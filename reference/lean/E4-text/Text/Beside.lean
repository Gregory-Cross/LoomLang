import Text.Tree
/-
The lines of a form beside its evaluation: they come to a value, to the next call, or to the end of the run.
-/
namespace LoomText4
open LoomE4

variable {M : Machine} {text : String} {o : Offer} {t : CText} {g : Fun} {S : Stack}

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

/-- What is paid is there, and is gone afterwards. -/
theorem pay_work {σ : Schedule} {s : Site} {q : Quote} {c : Control} {k : List Frame} {b : Pair} {tr : List Event} {x : Config}
    (h : pay σ s q c k b tr = .go x) : x.bal.W + q.work = b.W := by
  unfold pay at h
  by_cases h1 : σ.hits s (visitOf s tr) .beforeQuote = true
  · cases σ <;> simp [h1] at h
  by_cases h2 : b.W < q.work
  · simp [h1, h2] at h
  by_cases h3 : b.C < q.cons
  · simp [h1, h2, h3] at h
  by_cases h4 : σ.hits s (visitOf s tr) .hold = true
  · cases σ <;> simp [h1, h2, h3, h4] at h
  by_cases h5 : σ.hits s (visitOf s tr) .commit = true
  · cases σ <;> simp [h1, h2, h3, h4, h5] at h
  · simp [h1, h2, h3, h4, h5] at h
    subst h; simp only; omega

/-! ## The lines, one at a time

g is the function that runs, S are those that wait for it. -/

/-- The function has come to a stop: it goes on behind its label, after a limit or after the line that says this end. -/
def Halted (M : Machine) (text : String) (o : Offer) (t : CText) (g : Fun) (S : Stack) (r : Outcome) : Prop :=
  ∃ s, M.At text o t ((g, behind g.body) :: S) s ∧ ((M.view s).limit = true ∨ (M.view s).Stopped r)

theorem at_orStop {c l s} (h : M.At text o t ((g, .orStop c :: l) :: S) s) :
    if (M.call text o c s).2 then M.At text o t ((g, l) :: S) (M.call text o c s).1
    else M.At text o t ((g, behind g.body) :: S) (M.call text o c s).1 := by
  split <;> next hc => exact h.next (by simp [Machine.line, hc])

theorem at_orInvalid {c l s} (h : M.At text o t ((g, .orInvalid c :: l) :: S) s) (hc : (M.call text o c s).2 = true) :
    M.At text o t ((g, l) :: S) (M.call text o c s).1 := h.next (by simp [Machine.line, hc])

/-- The run is stopped, or it is one that the language doesn't have: no admitted start leads to it. -/
def Ended (M : Machine) (text : String) (o : Offer) (t : CText) (g : Fun) (S : Stack) (r : Outcome) : Prop :=
  Halted M text o t g S r ∨ r.result = .malformed

/-- One call of `a1_step` beside one paid step of the run: both go on, or both end in the same way, or a limit is met. -/
theorem step_beside (A : Assumed M) (T : M.Taken text o t) {i : Nat} {s : M.State} {d : Due} {l : List Stmt}
    (here : M.At text o t ((g, .orStop (.step i) :: l) :: S) s)
    (ready : (M.view s).Ready) (due : t.due o (M.view s).cells i = some d) (empty : (M.view s).cells d.dest = none)
    {P : Program} {c c' : Control} {k k' : List Frame} (hp : plan P c k = .pay d.site d.quote c' k') :
    (∃ s' b tr, M.At text o t ((g, l) :: S) s' ∧
      M.view s' = { M.view s with cells := put (M.view s).cells d.dest (some d.value), bal := b, trace := tr } ∧ b.W ≤ (M.view s).bal.W ∧
      run P o.schedule ⟨c, k, (M.view s).bal, (M.view s).trace⟩ = run P o.schedule ⟨c', k', b, tr⟩) ∨
    Halted M text o t g S (run P o.schedule ⟨c, k, (M.view s).bal, (M.view s).trace⟩) := by
  have hs : step P o.schedule ⟨c, k, (M.view s).bal, (M.view s).trace⟩ =
      pay o.schedule d.site d.quote c' k' (M.view s).bal (M.view s).trace := by simp [step, hp]
  have any := pay_any o.schedule d.site d.quote (.ret d.value) c' [] k' (M.view s).bal (M.view s).trace
  have on := at_orStop here
  rcases A.r_step T here d ready due empty with ⟨h, hl⟩ | h
  · exact .inr ⟨_, by simpa [h] using on, .inl hl⟩
  · split at h
    · next x hx =>
      rw [hx] at any
      exact .inl ⟨_, x.bal, x.trace, by simpa [h.1] using on, h.2, by have := pay_work hx; omega, run_go (hs.trans any)⟩
    · next e he =>
      rw [he] at any
      refine .inr ⟨_, by simpa [h.1] using on, .inr ?_⟩
      rw [run_stop (hs.trans any)]
      exact h.2

/-- The payment of a call beside that of the run: afterwards less work is left. -/
theorem call_beside (A : Assumed M) (T : M.Taken text o t) {i : Nat} {s : M.State} {l : List Stmt} {a : Call} (ha : a = .step i ∨ a = .tail i)
    (here : M.At text o t ((g, .orStop a :: l) :: S) s) (ready : (M.view s).Ready) {x : Site} {q : Quote} (fee : t.fee (M.view s).cells i = some (x, q))
    (one : q.work = 1) {P : Program} {c c' : Control} {k k' : List Frame} (hp : plan P c k = .pay x q c' k') :
    (∃ s' b tr, M.At text o t ((g, l) :: S) s' ∧ M.view s' = { M.view s with bal := b, trace := tr } ∧ b.W < (M.view s).bal.W ∧
      run P o.schedule ⟨c, k, (M.view s).bal, (M.view s).trace⟩ = run P o.schedule ⟨c', k', b, tr⟩) ∨
    Halted M text o t g S (run P o.schedule ⟨c, k, (M.view s).bal, (M.view s).trace⟩) := by
  have hs : step P o.schedule ⟨c, k, (M.view s).bal, (M.view s).trace⟩ = pay o.schedule x q c' k' (M.view s).bal (M.view s).trace := by
    simp [step, hp]
  have any := pay_any o.schedule x q (.ret .empty) c' [] k' (M.view s).bal (M.view s).trace
  have on := at_orStop here
  rcases A.r_call T ha here x q ready fee with ⟨h, hl⟩ | h
  · exact .inr ⟨_, by simpa [h] using on, .inl hl⟩
  · split at h
    · next y hy =>
      rw [hy] at any
      exact .inl ⟨_, y.bal, y.trace, by simpa [h.1] using on, h.2, by have := pay_work hy; omega, run_go (hs.trans any)⟩
    · next e he =>
      rw [he] at any
      refine .inr ⟨_, by simpa [h.1] using on, .inr ?_⟩
      rw [run_stop (hs.trans any)]
      exact h.2

/-- Full cells are emptied one after another. -/
theorem releases_beside (A : Assumed M) (T : M.Taken text o t) : ∀ (ds : List Nat) (l : List Stmt) (s : M.State), ds.Nodup →
    M.At text o t ((g, ds.map (fun i => .orInvalid (.release i)) ++ l) :: S) s → (M.view s).fault = false → (∀ j ∈ ds, ∃ v, (M.view s).cells j = some v) →
    ∃ s', M.At text o t ((g, l) :: S) s' ∧ M.view s' = { M.view s with cells := fun j => if j ∈ ds then none else (M.view s).cells j }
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

theorem site_row (d s : String) (l op up k a b e x y z u c) : (rowOf d s l op up k a b e x y z u c).site = some ⟨d, s⟩ := by
  simp [Row.site, rowOf]

/-- Each variable in scope has its value in its cell, below cell v. -/
def Holds (cells : Nat → Option Value) (sc : Scope) (env : List Value) (v : Nat) : Prop :=
  sc.length = env.length ∧ ∀ i c r : Nat, sc[i]? = some (c, r) → c < v ∧ cells c = env[i]?

/-- Nothing lies in the cells that a form will use: its variables' from v, and all from b on. -/
def Free (cells : Nat → Option Value) (v lets b : Nat) : Prop := ∀ j, (v ≤ j ∧ j < v + lets) ∨ b ≤ j → cells j = none

/-- What the lines of a form leave: a value in the cell j, the other cells as before, no more work than before; and the run has come to hand on this
value. -/
def Did (M : Machine) (text : String) (o : Offer) (t : CText) (P : Program) (g : Fun) (S : Stack) (l : List Stmt) (s : M.State) (j : Nat) (r : Outcome)
    (k : List Frame) : Prop :=
  ∃ s' v b tr, M.At text o t ((g, l) :: S) s' ∧ M.view s' = { M.view s with cells := put (M.view s).cells j (some v), bal := b, trace := tr } ∧
    b.W ≤ (M.view s).bal.W ∧ r = run P o.schedule ⟨.ret v, k, b, tr⟩

/-- Or they jump: the function is at its label `body:` again, the arguments ws of the next call lie in the parameters and nothing else in the frame, less
work is left; and the run has come to begin this call. -/
def Again (M : Machine) (text : String) (o : Offer) (t : CText) (P : Program) (g : Fun) (S : Stack) (y : Last) (s : M.State) (r : Outcome)
    (k : List Frame) : Prop :=
  ∃ s' ws b tr, M.At text o t ((g, bodyOf g.body) :: S) s' ∧ M.view s' = { M.view s with cells := fun j => ws[j]?, bal := b, trace := tr } ∧
    ws.length = y.arity ∧ b.W < (M.view s).bal.W ∧ r = run P o.schedule ⟨.transfer y.self ws, k, b, tr⟩

/-- Or they hand a call over: the function is about to return, its frame is empty, the row of the call is noted and the arguments ws lie in the driver's
`pass`, less work is left; and the run has come to begin this call. -/
def Over (M : Machine) (text : String) (o : Offer) (t : CText) (P : Program) (ar : List Nat) (g : Fun) (S : Stack) (s : M.State) (r : Outcome)
    (k : List Frame) (given : List (Nat × Nat)) : Prop :=
  ∃ s' l' i F ws b tr, M.At text o t ((g, .returnTrue :: l') :: S) s' ∧ M.view s' = { M.view s with cells := fun _ => none, next := i, bal := b, trace := tr } ∧
    (∀ j v, ws[j]? = some v → M.pass s' j = some v) ∧ i ≠ 0 ∧ (i, F) ∈ given ∧ (t.fn F).isSome = true ∧ ar[F]? = some ws.length ∧ b.W < (M.view s).bal.W ∧
    r = run P o.schedule ⟨.transfer F ws, k, b, tr⟩

/-- The two ways on that aren't a value. -/
def Next (M : Machine) (text : String) (o : Offer) (t : CText) (P : Program) (ar : List Nat) (g : Fun) (S : Stack) (y : Last) (s : M.State) (r : Outcome)
    (k : List Frame) (jumps : Bool) (given : List (Nat × Nat)) : Prop :=
  (jumps = true ∧ Again M text o t P g S y s r k) ∨ Over M text o t P ar g S s r k given

/-- They are the same seen from an earlier state of the same frame. -/
theorem Next.from {P ar} {y y' : Last} {s s0 : M.State} {r k jumps jumps' given given'} {C : Nat → Option Value} {b : Pair} {tr : List Event}
    (h : Next M text o t P ar g S y s r k jumps given) (hs : M.view s = { M.view s0 with cells := C, bal := b, trace := tr }) (hb : b.W ≤ (M.view s0).bal.W)
    (hself : y.self = y'.self) (har : y.arity = y'.arity) (hj : jumps = true → jumps' = true) (hg : ∀ q ∈ given, q ∈ given') :
    Next M text o t P ar g S y' s0 r k jumps' given' := by
  have bt : (M.view s).bal = b := by rw [hs]
  rcases h with ⟨h, s', ws, b', tr', h1, h2, h3, h4, h5⟩ | ⟨s', l', i, F, ws, b', tr', h1, h2, h3, h4, h5, h6, h7, h8, h9⟩
  · exact .inl ⟨hj h, s', ws, b', tr', h1, by rw [h2, hs], by rw [h3, har], by rw [bt] at h4; omega, by rw [h5, hself]⟩
  · exact .inr ⟨s', l', i, F, ws, b', tr', h1, by rw [h2, hs], h3, h4, hg _ h5, h6, h7, by rw [bt] at h8; omega, h9⟩

/-- The ways in which a form can be done: with a value, or, if it is in last place, with the next call, by a jump or handed over. -/
def Went (M : Machine) (text : String) (o : Offer) (t : CText) (P : Program) (ar : List Nat) (g : Fun) (S : Stack) (l : List Stmt) (s : M.State) (j : Nat)
    (r : Outcome) (k : List Frame) (z : Option Last) (gives jumps : Bool) (given : List (Nat × Nat)) : Prop :=
  (gives = true ∧ Did M text o t P g S l s j r k) ∨ ∃ y, z = some y ∧ Next M text o t P ar g S y s r k jumps given

theorem Went.value {P ar l s j r k a b c} (h : Went M text o t P ar g S l s j r k none a b c) : Did M text o t P g S l s j r k := by
  rcases h with h | ⟨_, h, _⟩
  · exact h.2
  · cases h

/-- The call of row i of definition F through this driver, or through none: the way is there, for it and for whatever F hands over. -/
def Goes (t : CText) (given : List (List (Nat × Nat))) (via : Option Nat) (i F : Nat) : Prop :=
  (t.fn F).isSome = true ∧ t.goes via i F = some F ∧ (via = none → given.getD F [] = [])

/-- What is known of the frame where a form stands in last place: full are just the parameters and the variables that `held` lists. -/
structure Stays (ar : List Nat) (y : Last) (cells : Nat → Option Value) (v : Nat) : Prop where
  arity : ar[y.self]? = some y.arity
  only : ∀ j x, cells j = some x → j < y.arity ∨ j ∈ y.held
  nodup : y.held.Nodup
  held : ∀ j ∈ y.held, y.arity ≤ j ∧ j < v ∧ ∃ x, cells j = some x
  params : ∀ j, j < y.arity → ∃ x, cells j = some x
  low : y.arity ≤ v

theorem Stays.more {ar y cells v v'} (h : Stays ar y cells v) (hv : v ≤ v') : Stays ar y cells v' :=
  ⟨h.arity, h.only, h.nodup, fun j hj => by have := h.held j hj; exact ⟨this.1, by omega, this.2.2⟩, h.params, by have := h.low; omega⟩

theorem Stays.holding {ar y cells v} (h : Stays ar y cells v) (x : Value) (hx : cells v = none) : Stays ar (y.holding v) (put cells v (some x)) (v + 1) where
  arity := h.arity
  only j z hz := by
    simp only [put] at hz
    by_cases hj : j = v
    · exact .inr (by simp [Last.holding, hj])
    · rw [ite_eq_right hj] at hz
      rcases h.only j z hz with h | h
      · exact .inl h
      · exact .inr (by simp [Last.holding, h])
  nodup := List.nodup_cons.2 ⟨fun hv => by have := h.held v hv; omega, h.nodup⟩
  held j hj := by
    simp only [Last.holding, List.mem_cons] at hj
    simp only [Last.holding, put]
    rcases hj with rfl | hj
    · exact ⟨h.low, by omega, x, by simp⟩
    · have := h.held j hj
      exact ⟨this.1, by omega, by rw [ite_eq_right (by omega)]; exact this.2.2⟩
  params j hj := by
    have := h.low
    simp only [Last.holding] at hj
    simp only [put]; rw [ite_eq_right (by omega)]; exact h.params j hj
  low := by have := h.low; simp only [Last.holding]; omega

/-- What the induction gives for a call that waits, if less than W work is left when it begins: a value lies in the cell of the call, the arguments'
cells are empty, all else is as before; and the run has come to hand on this value. Or the run ends. -/
def Calls (M : Machine) (text : String) (o : Offer) (t : CText) (P : Program) (ar : List Nat) (gs : List (List (Nat × Nat))) (W : Nat) : Prop :=
  ∀ (g : Fun) (S : Stack) (F i : Nat) (cs : List Nat) (sp : Bool) (via : Option Nat) (l : List Stmt) (s : M.State) (k : List Frame) (vs : List Value) (r : Row),
    M.At text o t ((g, .call F i cs sp via :: l) :: S) s → (M.view s).Ready → Goes t gs via i F → ar[F]? = some vs.length →
    (∀ j, handed (M.view s).cells cs j = vs[j]?) → t.rows[i]? = some r → (M.view s).cells r.dest = none → (M.view s).bal.W < W →
    (∃ s' v b tr, M.At text o t ((g, l) :: S) s' ∧
      M.view s' = { M.view s with cells := put (without (M.view s).cells cs) r.dest (some v), bal := b, trace := tr } ∧ b.W ≤ (M.view s).bal.W ∧
      run P o.schedule ⟨.transfer F vs, k, (M.view s).bal, (M.view s).trace⟩ = run P o.schedule ⟨.ret v, k, b, tr⟩) ∨
    Ended M text o t g S (run P o.schedule ⟨.transfer F vs, k, (M.view s).bal, (M.view s).trace⟩)

theorem values_same {t : CText} {c c' : Nat → Option Value} : ∀ {l : List Nat} {vs}, t.values c l = some vs →
    (∀ a ∈ l, t.operand c' a = t.operand c a) → t.values c' l = some vs
  | [], _, h, _ => h
  | a :: l, vs, h, hs => by
    simp only [CText.values] at h ⊢
    rw [hs a (by simp)]
    split at h
    · next v ws h1 h2 => rw [h1, values_same h2 fun x hx => hs x (by simp [hx])]; exact h
    · contradiction

/-! ## Past the paths of a choice -/

/-- A list that begins with a path of a choice, seen with the value b: its block, or what comes later. -/
def into (b : Nat) : List Stmt → List Stmt
  | .path k :: l => if k = b then l else later (some b) 0 l
  | l => l

/-- The first line isn't `if(b==0) {`, which stands only behind a `select`. -/
def Shut : List Stmt → Prop
  | .path k :: _ => k ≠ 0
  | _ => True

theorem branch_shut {b : Nat} : ∀ {l : List Stmt}, Shut l → branch b l = l
  | [], _ => rfl
  | .path 0 :: _, h => absurd rfl h
  | .path (_ + 1) :: _, _ => rfl
  | .orStop _ :: _, _ | .orInvalid _ :: _, _ | .projectOrStop :: _, _ | .returnDone :: _, _ | .label :: _, _ | .ifFault :: _, _
  | .sweep _ :: _, _ | .abandon :: _, _ | .ifShort :: _, _ | .returnProject :: _, _ | .select _ :: _, _ | .join :: _, _
  | .matching _ :: _, _ | .call .. :: _, _ | .close :: _, _ | .body :: _, _ | .goBody :: _, _ | .returnTrue :: _, _ | .returnFalse :: _, _ => rfl

theorem shut_if {l : List Stmt} (h : Shut l) (a : Bool) (c : Call) : Shut ((if a = true then [.orInvalid c] else []) ++ l) := by
  cases a
  · exact h
  · trivial

theorem later_emptied (q D l) (ds : List Nat) : later q D (ds.map (fun c => .orInvalid (.release c)) ++ l) = later q D l := by
  induction ds with
  | nil => rfl
  | cons d ds ih => simpa [later] using ih

theorem later_releases (q D l) (ds : List Nat) : later q D (releases ds ++ l) = later q D l := later_emptied _ _ _ _

theorem later_opened (q D l i) (o : LoomE4.Op) : later q D (opened o i ++ l) = later q D l := by cases o <;> simp [opened, later]

theorem later_finished (q D l sp z i) (o : LoomE4.Op) (ds : List Nat) : later q D (finished sp z o i ds ++ l) = later q D l := by
  unfold finished
  split
  · split
    · simp only [List.cons_append, List.append_assoc, later, later_emptied, List.nil_append]
    · split
      · simp only [List.cons_append, List.append_assoc, later, later_emptied, List.nil_append]
      · simp [later]
  · simp [later]
  · simp only [List.cons_append, later, later_releases]

theorem later_if (q D l c) (a : Bool) : later q D ((if a = true then [.orInvalid c] else []) ++ l) = later q D l := by cases a <;> simp [later]

mutual
/-- The lines of a form open no more blocks than they close. -/
theorem Form.later_code (sp) : ∀ (e : Form) (z : Option Last) (n v b w : Nat) (q : Option Nat) (D : Nat) (l : List Stmt),
    later q D (e.code sp z n v b w ++ l) = later q D l
  | .loc _ _, _, _, _, _, _, _, _, _ | .lit _ _, _, _, _, _, _, _, _, _ => by simp [Form.code, later]
  | .letIn _ a e, z, n, v, b, w, q, D, l => by
    simp only [Form.code, List.append_assoc, List.cons_append, a.later_code, later, e.later_code, later_if]
  | .op _ _ es, z, n, v, b, w, q, D, l => by simp only [Form.code, List.append_assoc, later_opened, es.later_code, later_finished]
  | .caseOf _ e _ ps, z, n, v, b, w, q, D, l => by
    have := ps.later_code sp z (n + e.size) (v + e.lets) b w 0 q D l
    simp only [ite_true] at this
    simp [Form.code, later, e.later_code, this]
theorem Forms.later_code (sp) : ∀ (es : Forms) (n v b : Nat) (q : Option Nat) (D : Nat) (l : List Stmt),
    later q D (es.code sp n v b ++ l) = later q D l
  | .nil, _, _, _, _, _, _ => rfl
  | .cons e es, n, v, b, q, D, l => by simp [Forms.code, e.later_code, es.later_code]
/-- Neither do those of a whole choice. The paths behind the first close the one that is open. -/
theorem Paths.later_code (sp) : ∀ (ps : Paths) (z : Option Last) (n v b w k : Nat) (q : Option Nat) (D : Nat) (l : List Stmt),
    later q (if k = 0 then D else D + 1) (ps.code sp z n v b w k ++ l) = later q D l
  | .nil, _, _, _, _, _, k, q, D, l => by by_cases h : k = 0 <;> simp [Paths.code, later, h]
  | .els e, z, n, v, b, w, k, q, D, l => by by_cases h : k = 0 <;> simp [Paths.code, later, h, e.later_code]
  | .arm _ e ps, z, n, v, b, w, k, q, D, l => by
    have := ps.later_code sp z (n + e.size) v b w (k + 1) q D l
    simp only [Nat.add_eq_zero_iff, Nat.one_ne_zero, and_false, ite_false] at this
    by_cases h : k = 0
    · subst h; simpa only [Paths.code, List.append_assoc, List.cons_append, later, ite_true, e.later_code, later_if] using this
    · simp only [Paths.code, List.append_assoc, List.cons_append, later, h, ite_false, e.later_code, later_if, this]
      simp
end

/-- From inside a choice, with a value that none of the paths to come has: behind the choice. -/
theorem Paths.later_past (sp) : ∀ (ps : Paths) (z : Option Last) (n v b w k : Nat) (q : Option Nat) (l : List Stmt), (∀ m, q = some m → k + ps.count ≤ m) →
    k ≠ 0 → later q 0 (ps.code sp z n v b w k ++ l) = l
  | .nil, _, _, _, _, _, k, q, l, _, h => by simp [Paths.code, later, h]
  | .els e, z, n, v, b, w, k, q, l, hq, h => by
    have : q ≠ some k := fun e => by have := hq k e; simp only [Paths.count] at this; omega
    simp [Paths.code, later, h, this, e.later_code]
  | .arm _ e ps, z, n, v, b, w, k, q, l, hq, h => by
    have : q ≠ some k := fun e => by have := hq k e; simp only [Paths.count] at this; omega
    have ih := ps.later_past sp z (n + e.size) v b w (k + 1) q l (fun m hm => by have := hq m hm; simp only [Paths.count] at this; omega) (by omega)
    simp only [Paths.code, List.append_assoc, List.cons_append, later, h, ite_false, this, and_false, e.later_code, later_if, ih]

theorem Paths.into_later {ps : Paths} (h : ps.count ≠ 0) (sp z) (n v b w k m : Nat) (l : List Stmt) (hk : k ≠ 0) :
    later (some m) 0 (ps.code sp z n v b w k ++ l) = into m (ps.code sp z n v b w k ++ l) := by
  cases ps with
  | nil => simp [Paths.count] at h
  | els e => simp only [Paths.code, List.cons_append, later, into, hk, ite_false, true_and, Option.some.injEq, eq_comm (a := m)]
  | arm j e ps => simp only [Paths.code, List.cons_append, later, into, hk, ite_false, true_and, Option.some.injEq, eq_comm (a := m)]

theorem Paths.into_branch {ps : Paths} (h : ps.count ≠ 0) (sp z) (n v b w m : Nat) (l : List Stmt) :
    branch m (ps.code sp z n v b w 0 ++ l) = into m (ps.code sp z n v b w 0 ++ l) := by
  cases ps with
  | nil => simp [Paths.count] at h
  | els e => simp only [Paths.code, List.cons_append, branch, into, eq_comm (a := m)]
  | arm j e ps => simp only [Paths.code, List.cons_append, branch, into, eq_comm (a := m)]

/-- With the number behind the last path C goes on behind the whole choice. -/
theorem Paths.branch_past (sp) (ps : Paths) (z : Option Last) (n v b w : Nat) (l : List Stmt) (hl : Shut l) : branch ps.count (ps.code sp z n v b w 0 ++ l) = l := by
  cases ps with
  | nil => simpa [Paths.code] using branch_shut hl
  | els e => simp [Paths.code, Paths.count, branch, e.later_code, later]
  | arm j e ps =>
    have := ps.later_past sp z (n + e.size) v b w 1 (some (ps.count + 1)) l (fun m hm => by cases hm; omega) (by omega)
    simp only [Paths.code, Paths.count, List.append_assoc, List.cons_append, branch, Nat.add_eq_zero_iff, Nat.one_ne_zero, and_false, ite_false,
      e.later_code, later_if, Nat.zero_add, this]

/-- At the end of a path the run goes on behind the choice. -/
theorem Paths.leave (ps : Paths) {sp z} {n v b w k : Nat} {l : List Stmt} {s : M.State} (hk : k ≠ 0)
    (h : M.At text o t ((g, ps.code sp z n v b w k ++ l) :: S) s) : M.At text o t ((g, l) :: S) s := by
  have past := ps.later_past sp z n v b w k none l (by simp) hk
  cases ps with
  | nil => simp only [Paths.code, hk, ite_false] at h; exact h.next rfl
  | els e =>
    refine h.next ?_
    simp only [Paths.code, List.cons_append, later, hk, ite_false, reduceCtorEq, and_false] at past
    simp only [Paths.code, List.cons_append, Machine.line, hk, ite_false, past]
  | arm j e ps =>
    refine h.next ?_
    simp only [Paths.code, List.cons_append, later, hk, ite_false, reduceCtorEq, and_false] at past
    simp only [Paths.code, List.cons_append, Machine.line, hk, ite_false, past]

mutual
theorem Form.shut (sp) : ∀ (e : Form) (z : Option Last) (n v b w : Nat) (l : List Stmt), Shut (e.code sp z n v b w ++ l)
  | .loc _ _, _, _, _, _, _, _ | .lit _ _, _, _, _, _, _, _ | .caseOf _ _ _ _, _, _, _, _, _, _ => by simp [Form.code, Shut]
  | .letIn _ a e, z, n, v, b, w, l => by simp only [Form.code, List.append_assoc]; exact a.shut ..
  | .op _ o es, z, n, v, b, w, l => by
    simp only [Form.code, List.append_assoc]
    have h : Shut (finished sp z o (n + es.size) (es.dests b) ++ l) := by
      unfold finished
      split
      · split
        · trivial
        · split <;> trivial
      all_goals trivial
    cases o with
    | call g => trivial
    | _ => exact es.shut _ _ _ _ _ h
theorem Forms.shut (sp) : ∀ (es : Forms) (n v b : Nat) (l : List Stmt), Shut l → Shut (es.code sp n v b ++ l)
  | .nil, _, _, _, _, h => h
  | .cons e es, n, v, b, l, _ => by simp only [Forms.code, List.append_assoc]; exact e.shut ..
end

theorem Paths.shut (sp) (ps : Paths) (z : Option Last) (n v b w : Nat) {k : Nat} (l : List Stmt) (hk : k ≠ 0) : Shut (ps.code sp z n v b w k ++ l) := by
  cases ps with
  | nil => simp only [Paths.code, hk, ite_false]; trivial
  | els e => exact hk
  | arm j e ps => exact hk

/-- An operation that is no call: its event, then the operands' cells are emptied. -/
theorem finished_plain {f : LoomE4.Op} (hc : ∀ g, f ≠ .call g) (sp z i l) : finished sp z f i l = .orStop (.step i) :: releases l := by
  cases f <;> first | rfl | exact absurd rfl (hc _)
theorem jumping_plain {f : LoomE4.Op} (hc : ∀ g, f ≠ .call g) (z) : jumping z f = false := by
  cases f <;> first | rfl | exact absurd rfl (hc _)
theorem handing_plain {f : LoomE4.Op} (hc : ∀ g, f ≠ .call g) (z) : handing z f = false := by
  cases f <;> first | rfl | exact absurd rfl (hc _)
/-- One that waits. -/
theorem finished_wait {z : Option Last} {f : Nat} (h : jumping (z.map Last.key) (.call f) = false) (h' : handing (z.map Last.key) (.call f) = false) (sp i l) :
    finished sp z (.call f) i l = [.orStop (.step i), .call f i l sp.spare (sp.via i f)] := by
  cases z with
  | none => rfl
  | some y =>
    simp only [Option.map_some, jumping, Last.key, Option.some.injEq, decide_eq_false_iff_not] at h
    simp only [Option.map_some, handing, Last.key, Bool.and_eq_false_iff, decide_eq_false_iff_not, ne_eq, Option.some.injEq, h, not_false_eq_true, not_true_eq_false, false_or, Bool.not_eq_true] at h'
    simp [finished, h, h']

/-! ## The calls of a form beside its evaluation -/

/-- What an operation that waits needs at its beginning: a call opens its set of arguments. -/
theorem opened_beside (A : Assumed M) (T : M.Taken text o t) (f : LoomE4.Op) {i : Nat} {l : List Stmt} {s : M.State} (ready : (M.view s).Ready)
    (here : M.At text o t ((g, opened f i ++ l) :: S) s) : (∃ s', M.At text o t ((g, l) :: S) s' ∧ M.view s' = M.view s) ∨ ∀ r, Halted M text o t g S r := by
  cases f with
  | call f =>
    have on := at_orStop here
    rcases A.r_open T here ready with ⟨h, hl⟩ | h
    · exact .inr fun r => ⟨_, by simpa [h] using on, .inl hl⟩
    · rw [ite_eq_left h.1] at on
      exact .inl ⟨_, on, h.2⟩
  | _ => exact .inl ⟨s, here, rfl⟩

/-- A call that waits: its payment, and then what the induction gives. -/
theorem wait_beside (A : Assumed M) (T : M.Taken text o t) {P : Program} {ar : List Nat} {gs : List (List (Nat × Nat))} {W : Nat} (ih : Calls M text o t P ar gs W) {f i : Nat}
    {cs : List Nat} {sp : Bool} {via : Option Nat} {l : List Stmt} {s : M.State} {k : List Frame} {vs : List Value} {r : Row} {x : Site} {env : List Value}
    (here : M.At text o t ((g, .orStop (.step i) :: .call f i cs sp via :: l) :: S) s) (ready : (M.view s).Ready) (hf : Goes t gs via i f)
    (har : ar[f]? = some vs.length) (hand : ∀ j, handed (M.view s).cells cs j = vs[j]?) (row : t.rows[i]? = some r) (empty : (M.view s).cells r.dest = none)
    (fee : t.fee (M.view s).cells i = some (x, { callQuote with operands := vs })) (hW : (M.view s).bal.W ≤ W) :
    (∃ s' v b tr, M.At text o t ((g, l) :: S) s' ∧
      M.view s' = { M.view s with cells := put (without (M.view s).cells cs) r.dest (some v), bal := b, trace := tr } ∧ b.W ≤ (M.view s).bal.W ∧
      run P o.schedule ⟨.obtain env x (.call f) vs [], k, (M.view s).bal, (M.view s).trace⟩ = run P o.schedule ⟨.ret v, k, b, tr⟩) ∨
    Ended M text o t g S (run P o.schedule ⟨.obtain env x (.call f) vs [], k, (M.view s).bal, (M.view s).trace⟩) := by
  rcases call_beside A T (.inl rfl) here ready fee rfl (P := P) (c := .obtain env x (.call f) vs []) (k := k) (c' := .transfer f vs) (k' := k) rfl with
    ⟨s1, b1, tr1, h1, v1, w1, r1⟩ | h
  case inr => exact .inr (.inl h)
  have b1e : (M.view s1).bal = b1 ∧ (M.view s1).trace = tr1 := by rw [v1]; exact ⟨rfl, rfl⟩
  have c1 : (M.view s1).cells = (M.view s).cells := by rw [v1]
  rw [r1, ← b1e.1, ← b1e.2]
  rcases ih g S f i cs sp via l s1 k vs r h1 (by rw [v1]; exact ready) hf har (by rw [c1]; exact hand) row (by rw [c1]; exact empty) (by rw [b1e.1]; omega) with
    ⟨s2, v, b2, tr2, h2, v2, w2, r2⟩ | h
  · exact .inl ⟨s2, v, b2, tr2, h2, by rw [v2, v1], by rw [b1e.1] at w2; omega, r2⟩
  · exact .inr h

/-- A call in last place, of whatever definition F: its payment, then all but the arguments is emptied. -/
theorem last_beside (A : Assumed M) (T : M.Taken text o t) {P : Program} {ar : List Nat} {y : Last} {i v : Nat} {cs : List Nat} {l : List Stmt}
    {s0 s : M.State} {k : List Frame} {vs : List Value} {x : Site} {env : List Value} {tr0 : List Event} {b0 : Pair} {F : Nat}
    (here : M.At text o t ((g, .orStop (.tail i) :: ((y.held ++ (List.range y.arity).reverse).map (fun c => .orInvalid (.release c)) ++ l)) :: S) s)
    (ready : (M.view s).Ready) (stay : Stays ar y (M.view s0).cells v) (nodup : cs.Nodup) (hcs : ∀ c ∈ cs, v ≤ c)
    (hv : M.view s = { M.view s0 with cells := fill (M.view s0).cells cs vs, bal := b0, trace := tr0 })
    (len : vs.length = cs.length)
    (fee : t.fee (M.view s).cells i = some (x, { callQuote with operands := vs })) (hb : b0.W ≤ (M.view s0).bal.W) :
    (∃ s2 C b1 tr1, M.At text o t ((g, l) :: S) s2 ∧ M.view s2 = { M.view s0 with cells := C, bal := b1, trace := tr1 } ∧ (M.view s2).Ready ∧
      (∀ j, C j = if j ∈ cs then fill (M.view s0).cells cs vs j else none) ∧ (∀ j, handed C cs j = vs[j]?) ∧ b1.W < (M.view s0).bal.W ∧
      run P o.schedule ⟨.obtain env x (.call F) vs [], k, b0, tr0⟩ = run P o.schedule ⟨.transfer F vs, k, b1, tr1⟩) ∨
    Halted M text o t g S (run P o.schedule ⟨.obtain env x (.call F) vs [], k, b0, tr0⟩) := by
  have bt : (M.view s).bal = b0 ∧ (M.view s).trace = tr0 := by rw [hv]; exact ⟨rfl, rfl⟩
  have cells : (M.view s).cells = fill (M.view s0).cells cs vs := by rw [hv]
  rcases call_beside A T (.inr rfl) here ready fee rfl (P := P) (c := .obtain env x (.call F) vs []) (k := k) (c' := .transfer F vs) (k' := k) rfl with
    ⟨s1, b1, tr1, h1, v1, w1, r1⟩ | h
  case inr => rw [bt.1, bt.2] at h; exact .inr h
  rw [bt.1] at w1
  rw [bt.1, bt.2] at r1
  have low := stay.low
  have ready1 : (M.view s1).Ready := by rw [v1]; exact ready
  have c1 : (M.view s1).cells = fill (M.view s0).cells cs vs := by rw [v1]; exact cells
  have old : ∀ j, j < v → (M.view s1).cells j = (M.view s0).cells j := fun j hj => by
    rw [c1, fill_other (fun h => by have := hcs _ h; omega)]
  obtain ⟨s2, h2, v2⟩ := releases_beside A T _ _ s1 (List.nodup_append.2 ⟨stay.nodup, (List.reverse_perm _).nodup_iff.2 List.nodup_range, by
      intro a ha b hb e
      have := stay.held a ha; simp only [List.mem_reverse, List.mem_range] at hb; omega⟩) h1 ready1.1.2.2.1 (by
    intro j hj
    simp only [List.mem_append, List.mem_reverse, List.mem_range] at hj
    rcases hj with hj | hj
    · have := stay.held j hj; rw [old j this.2.1]; exact this.2.2
    · rw [old j (by omega)]; exact stay.params j hj)
  have ready2 : (M.view s2).Ready := by rw [v2]; exact ready1
  have c2 : ∀ j, (M.view s2).cells j = if j ∈ cs then fill (M.view s0).cells cs vs j else none := by
    intro j
    rw [v2]; simp only [c1, List.mem_append, List.mem_reverse, List.mem_range]
    by_cases hc : j ∈ cs
    · have := hcs j hc
      rw [ite_eq_left hc, ite_eq_right]
      rintro (h | h)
      · have := stay.held j h; omega
      · omega
    · rw [ite_eq_right hc, fill_other hc]
      split
      · rfl
      · next h =>
        cases hx : (M.view s0).cells j with
        | none => rfl
        | some x => exact absurd (stay.only j x hx).symm h
  have hand : ∀ j, handed (M.view s2).cells cs j = vs[j]? := by
    intro j
    rw [← handed_fill nodup len (c := (M.view s0).cells) j]
    unfold handed
    cases hj : cs[j]? with
    | none => rfl
    | some c => simp only [Option.bind_some]; rw [c2, ite_eq_left (List.mem_of_getElem? hj)]
  exact .inl ⟨s2, (M.view s2).cells, b1, tr1, h2, by rw [v2, v1, hv], ready2, c2, hand, by omega, r1⟩

/-- A call in last place of its own definition: the arguments go into the parameters. -/
theorem jump_beside (A : Assumed M) (T : M.Taken text o t) {P : Program} {ar : List Nat} {y : Last} {i v : Nat} {cs : List Nat} {l : List Stmt}
    {s0 s : M.State} {k : List Frame} {vs : List Value} {x : Site} {env : List Value} {tr0 : List Event} {b0 : Pair}
    (here : M.At text o t ((g, .orStop (.tail i) ::
      ((y.held ++ (List.range y.arity).reverse).map (fun c => .orInvalid (.release c)) ++ (.orStop (.jump i) :: .goBody :: l))) :: S) s)
    (ready : (M.view s).Ready) (stay : Stays ar y (M.view s0).cells v) (nodup : cs.Nodup) (hcs : ∀ c ∈ cs, v ≤ c)
    (hv : M.view s = { M.view s0 with cells := fill (M.view s0).cells cs vs, bal := b0, trace := tr0 })
    (len : vs.length = cs.length) (alen : vs.length = y.arity) (args : t.arguments i = some cs)
    (fee : t.fee (M.view s).cells i = some (x, { callQuote with operands := vs })) (hb : b0.W ≤ (M.view s0).bal.W) :
    Again M text o t P g S y s0 (run P o.schedule ⟨.obtain env x (.call y.self) vs [], k, b0, tr0⟩) k ∨
    Halted M text o t g S (run P o.schedule ⟨.obtain env x (.call y.self) vs [], k, b0, tr0⟩) := by
  rcases last_beside A T (F := y.self) (k := k) (P := P) (env := env) here ready stay nodup hcs hv len fee hb with ⟨s2, C, b1, tr1, h2, v2, ready2, c2, hand, w1, r1⟩ | h
  case inr => exact .inr h
  have low := stay.low
  have e2 : (M.view s2).cells = C := by rw [v2]
  have jump := A.r_jump T h2 cs ready2 args (fun c hc => ⟨by have := hcs c hc; omega, by
      rw [e2, c2, ite_eq_left hc]; exact fill_full nodup len hc⟩) (fun j hj => by
      rw [e2, c2, ite_eq_right (fun h => by have := hcs j h; omega)])
  have on := at_orStop h2
  rcases jump with ⟨h, hl⟩ | jump
  · exact .inr ⟨_, by simpa [h] using on, .inl hl⟩
  rw [ite_eq_left jump.1] at on
  refine .inl ⟨_, vs, b1, tr1, on.next rfl, ?_, alen, w1, r1⟩
  rw [jump.2, v2]
  simp only [Memory.mk.injEq, and_true]
  funext j
  by_cases hj : j < cs.length
  · rw [ite_eq_left hj]; exact hand j
  · rw [ite_eq_right hj, List.getElem?_eq_none (by omega)]
    simp only [without]
    by_cases hc : j ∈ cs
    · rw [ite_eq_left hc]
    · rw [ite_eq_right hc, c2 j, ite_eq_right hc]

/-- A call in last place of another definition: the arguments go to the driver, and the function is about to return. -/
theorem hand_beside (A : Assumed M) (T : M.Taken text o t) {P : Program} {ar : List Nat} {y : Last} {i v : Nat} {cs : List Nat} {l : List Stmt}
    {s0 s : M.State} {k : List Frame} {vs : List Value} {x : Site} {env : List Value} {tr0 : List Event} {b0 : Pair} {F : Nat} {given : List (Nat × Nat)}
    (here : M.At text o t ((g, .orStop (.tail i) ::
      ((y.held ++ (List.range y.arity).reverse).map (fun c => .orInvalid (.release c)) ++ (.orStop (.hand i) :: .returnTrue :: l))) :: S) s)
    (ready : (M.view s).Ready) (stay : Stays ar y (M.view s0).cells v) (nodup : cs.Nodup) (hcs : ∀ c ∈ cs, v ≤ c)
    (hv : M.view s = { M.view s0 with cells := fill (M.view s0).cells cs vs, bal := b0, trace := tr0 })
    (len : vs.length = cs.length) (args : t.arguments i = some cs)
    (fee : t.fee (M.view s).cells i = some (x, { callQuote with operands := vs })) (hb : b0.W ≤ (M.view s0).bal.W)
    (pos : i ≠ 0) (mem : (i, F) ∈ given) (hf : (t.fn F).isSome = true) (har : ar[F]? = some vs.length) :
    Over M text o t P ar g S s0 (run P o.schedule ⟨.obtain env x (.call F) vs [], k, b0, tr0⟩) k given ∨
    Halted M text o t g S (run P o.schedule ⟨.obtain env x (.call F) vs [], k, b0, tr0⟩) := by
  rcases last_beside A T (F := F) (k := k) (P := P) (env := env) here ready stay nodup hcs hv len fee hb with ⟨s2, C, b1, tr1, h2, v2, ready2, c2, hand, w1, r1⟩ | h
  case inr => exact .inr h
  have e2 : (M.view s2).cells = C := by rw [v2]
  have on := at_orStop h2
  rcases A.r_hand T h2 cs ready2 args (fun c hc => by rw [e2, c2, ite_eq_left hc]; exact fill_full nodup len hc)
      (fun j hj => by rw [e2, c2, ite_eq_right hj]) with ⟨h, hl⟩ | ⟨h, hp, hv2⟩
  · exact .inr ⟨_, by simpa [h] using on, .inl hl⟩
  rw [ite_eq_left h] at on
  exact .inl ⟨_, l, i, F, vs, b1, tr1, on, by rw [hv2, v2], fun j v hj => hp j v (by rw [e2, hand j]; exact hj), pos, mem, hf, har, w1, r1⟩

mutual
/-- The lines of a form, before whatever lines l, do what its evaluation does before whatever frames k: they come to a value or to the next call; or both
end; or a limit is met. -/
theorem Form.beside (A : Assumed M) (T : M.Taken text o t) (P : Program) (d : String) (fs : List Chars) (ar : List Nat) (gs : List (List (Nat × Nat))) (sp : Style) (W : Nat)
    (ih : Calls M text o t P ar gs W) :
    ∀ (e : Form) (z : Option Last) (sc : Scope) (env : List Value) (n v b w up pos : Nat) (l : List Stmt) (s : M.State) (k : List Frame), 0 < n → Shut l →
    e.Has o.pool → e.fits t.choices ar sc.length = true → (∀ q ∈ e.waits (z.map Last.key) n, Goes t gs (sp.via q.1 q.2) q.1 q.2) →
    Stands t.rows (e.rows d t.choices fs sc n v b w up pos) n →
    (∀ p ∈ e.tables n, t.tables.lookup p.1 = some p.2) → (∀ p ∈ e.armsOf d n v, t.arms.lookup p.1 = some p.2) →
    (M.view s).Ready → Holds (M.view s).cells sc env v → v + e.lets ≤ b → b + e.temps ≤ w →
    Free (M.view s).cells v e.lets b → (M.view s).bal.W ≤ W → (∀ y, z = some y → Stays ar y (M.view s).cells v) →
    M.At text o t ((g, e.code sp z n v b w ++ l) :: S) s →
    Went M text o t P ar g S l s w (run P o.schedule ⟨.eval env (e.expr d o.pool), k, (M.view s).bal, (M.view s).trace⟩) k z
      (e.gives (z.map Last.key)) (e.jumps (z.map Last.key)) (e.given (z.map Last.key) n) ∨
    Ended M text o t g S (run P o.schedule ⟨.eval env (e.expr d o.pool), k, (M.view s).bal, (M.view s).trace⟩)
  | .loc c i, z, sc, env, n, v, b, w, up, pos, l, s, k, hn, hl, has, fits, wt, rows, tabs, arms, ready, holds, hvb, hbw, free, hW, stay, here => by
    have row := Stands.one rows
    simp only [Form.fits, decide_eq_true_eq] at fits
    obtain ⟨⟨c', r'⟩, hsc⟩ : ∃ x : Nat × Nat, sc[i]? = some x := ⟨_, List.getElem?_eq_getElem fits⟩
    have hget : sc.getD i (0, 0) = (c', r') := by simp [List.getD, hsc]
    have hcell := (holds.2 i c' r' hsc).2
    obtain ⟨x, hx⟩ : ∃ x : Value, env[i]? = some x := ⟨_, List.getElem?_eq_getElem (holds.1 ▸ fits)⟩
    have due : t.due o (M.view s).cells n = some ⟨⟨d, c⟩, localQuote, x, w⟩ := by
      rw [hget] at row
      simp only [CText.due, row, site_row, Option.bind_eq_bind, Option.bind_some]
      simp [rowOf, hcell, hx]
    rcases step_beside A T (l := l) here ready due (free w (.inr (by omega))) (P := P) (c := .eval env (.loc ⟨d, c⟩ i)) (k := k)
      (c' := .ret x) (k' := k) (by simp [plan, hx]) with ⟨s', b', tr, h1, h2, h3, h4⟩ | h
    · exact .inl (.inl ⟨rfl, s', x, b', tr, h1, h2, h3, h4⟩)
    · exact .inr (.inl h)
  | .lit c lab, z, sc, env, n, v, b, w, up, pos, l, s, k, hn, hl, has, fits, wt, rows, tabs, arms, ready, holds, hvb, hbw, free, hW, stay, here => by
    have row := Stands.one rows
    obtain ⟨x, hx⟩ := has
    have due : t.due o (M.view s).cells n = some ⟨⟨d, c⟩, literalQuote, x, w⟩ := by
      simp only [CText.due, row, site_row, Option.bind_eq_bind, Option.bind_some]
      simp [rowOf, hx]
    rcases step_beside A T (l := l) here ready due (free w (.inr (by omega))) (P := P) (c := .eval env (Form.expr d o.pool (.lit c lab))) (k := k)
      (c' := .ret x) (k' := k) (by simp [Form.expr, plan, hx]) with ⟨s', b', tr, h1, h2, h3, h4⟩ | h
    · exact .inl (.inl ⟨rfl, s', x, b', tr, h1, h2, h3, h4⟩)
    · exact .inr (.inl h)
  | .letIn c a e, z, sc, env, n, v, b, w, up, pos, l, s, k, hn, hl, has, fits, wt, rows, tabs, arms, ready, holds, hvb, hbw, free, hW, stay, here => by
    have sa := a.size_pos
    simp only [Form.temps] at hbw
    simp only [Form.fits, Bool.and_eq_true] at fits
    simp only [Form.waits, List.mem_append] at wt
    simp only [Form.lets] at hvb free
    simp only [Form.rows] at rows
    have rowsA := rows.left
    have rowsE := (rows.right (a.rows_length ..)).left
    have rowI := Stands.one ((rows.right (a.rows_length ..)).right (e.rows_length ..))
    simp only [Form.tables, List.mem_append, List.mem_singleton] at tabs
    simp only [Form.armsOf, List.mem_append] at arms
    simp only [Form.code, List.append_assoc, List.cons_append] at here
    have go1 : run P o.schedule ⟨.eval env (Form.expr d o.pool (.letIn c a e)), k, (M.view s).bal, (M.view s).trace⟩ =
        run P o.schedule ⟨.eval env (a.expr d o.pool), .letBody env (e.expr d o.pool) :: k, (M.view s).bal, (M.view s).trace⟩ := run_go rfl
    rw [go1]
    -- the first part
    rcases Form.beside A T P d fs ar gs sp W ih a none sc env n v b _ _ 1 _ s (.letBody env (e.expr d o.pool) :: k) hn (by exact trivial) has.1 fits.1
      (fun f hf => wt f (.inl hf)) rowsA (fun p hp => tabs p (.inl hp)) (fun p hp => arms p (.inl hp)) ready holds (by omega) (Nat.le_refl _)
      (fun j hj => free j (by omega)) hW (fun _ h => nomatch h) here with h | h
    case inr => exact .inr h
    obtain ⟨s1, x, b1, tr1, h1, v1, w1, r1⟩ := h.value
    rw [r1]
    have ready1 : (M.view s1).Ready := by rw [v1]; exact ready
    -- the move into the variable
    have moves : t.moves (n + a.size + e.size) = some (b + a.temps, v + a.lets) := by
      obtain ⟨r, hr, hd⟩ := root_row a rowsA
      have ht := tabs _ (.inr (.inr rfl))
      simp only [CText.moves, rowI, Option.bind_eq_bind, Option.bind_some]
      simp [rowOf, CText.children, ht, hr, hd]
    have on := at_orStop h1
    rcases A.r_bind T h1 _ _ x ready1 moves (by rw [v1]; simp [put]) (by
        rw [v1]; simp only [put]; rw [ite_eq_right (by omega)]; exact free _ (by omega)) with ⟨h, hl⟩ | ⟨hyes, v2⟩
    · exact .inr (.inl ⟨_, by simpa [h] using on, .inl hl⟩)
    rw [ite_eq_left hyes] at on
    generalize (M.call text o (.bind (n + a.size + e.size)) s1).1 = s2 at on v2
    have ready2 : (M.view s2).Ready := by rw [v2]; exact ready1
    have cells2 : (M.view s2).cells = put (M.view s).cells (v + a.lets) (some x) := by
      rw [v2, v1]; funext j
      simp only [put]
      by_cases h1 : j = v + a.lets
      · simp [h1]
      · by_cases h2 : j = b + a.temps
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
    rcases Form.beside A T P d fs ar gs sp W ih e (z.map (·.holding (v + a.lets))) _ (x :: env) (n + a.size) (v + a.lets + 1) (b + a.temps + 1) w _ 2 _ s2 k
      (by omega) (shut_if hl _ _) has.2 (by simpa using fits.2) (fun f hf => wt f (.inr (by rwa [holding_self] at hf))) rowsE
      (fun p hp => tabs p (.inr (.inl hp))) (fun p hp => arms p (.inr hp)) ready2 holds2 (by omega) (by omega) (fun j hj => by
        rw [cells2]; simp only [put]; rw [ite_eq_right (by omega)]; exact free j (by omega)) (by rw [bt2.1]; omega) (fun y hy => by
        cases z with
        | none => cases hy
        | some y' =>
          simp only [Option.map_some, Option.some.injEq] at hy
          subst hy
          rw [cells2]
          exact ((stay y' rfl).more (Nat.le_add_right v a.lets)).holding x (free _ (by omega))) on with h | h
    rotate_left
    · exact .inr h
    rcases h with ⟨gives, s3, y, b3, tr3, h3, v3, w3, r3⟩ | ⟨y, hy, h⟩
    rotate_left
    · -- the body has jumped, or handed a call over
      rw [holding_self] at h
      cases z with
      | none => cases hy
      | some y' =>
        simp only [Option.map_some, Option.some.injEq] at hy
        subst hy
        exact .inl (.inr ⟨y', rfl, h.from (y' := y') (by rw [v2, v1]) (by omega) rfl rfl id (fun _ h => h)⟩)
    rw [holding_self] at gives
    rw [r3]
    -- the variable is emptied
    rw [ite_eq_left gives] at h3
    have rel := A.r_release T h3 x (by rw [v3]; exact ready2.1.2.2.1) (by
      rw [v3]; simp only [put]; rw [ite_eq_right (by omega), cells2]; simp [put])
    refine .inl (.inl ⟨gives, _, y, b3, tr3, at_orInvalid h3 rel.1, ?_, by rw [bt2.1] at w3; omega, rfl⟩)
    rw [rel.2, v3]; simp only [cells2]; rw [v2, v1]
    simp only [Memory.mk.injEq, and_true]
    funext j
    simp only [put]
    by_cases h1 : j = v + a.lets
    · rw [ite_eq_left h1, ite_eq_right (by omega), h1]; exact (free _ (by omega)).symm
    · by_cases h2 : j = w
      · rw [ite_eq_right h1, ite_eq_left h2, ite_eq_left h2]
      · rw [ite_eq_right h1, ite_eq_right h2, ite_eq_right h1, ite_eq_right h2]
  | .op c f es, z, sc, env, n, v, b, w, up, pos, l, s, k, hn, hl, has, fits, wt, rows, tabs, arms, ready, holds, hvb, hbw, free, hW, stay, here => by
    simp only [Form.fits, Bool.and_eq_true] at fits
    simp only [Form.waits, List.mem_append] at wt
    simp only [Form.lets] at hvb free
    simp only [Form.temps] at hbw
    simp only [Form.armsOf] at arms
    simp only [Form.rows] at rows
    have rowsE := rows.left
    have rowI := Stands.one (rows.right (es.rows_length ..))
    simp only [Form.code, List.append_assoc] at here
    have go1 : run P o.schedule ⟨.eval env (Form.expr d o.pool (.op c f es)), k, (M.view s).bal, (M.view s).trace⟩ =
        run P o.schedule ⟨.obtain env ⟨d, c⟩ f [] (es.exprs d o.pool), k, (M.view s).bal, (M.view s).trace⟩ := by
      refine run_go ?_
      simp only [step, Form.expr]
      rw [plan_op P ⟨d, c⟩ f _ env k (by rw [es.exprs_length]; exact fits.1.1)]
    rw [go1]
    -- a call opens its arguments
    rcases opened_beside A T f ready here with ⟨s0, on, v0⟩ | h
    case inr => exact .inr (.inl (h _))
    unfold Went Did Next Again Over
    rw [← v0] at ready holds free hW stay ⊢
    have shut : Shut (finished sp z f (n + es.size) (es.dests b) ++ l) := by
      unfold finished
      split
      · split
        · trivial
        · split <;> trivial
      all_goals trivial
    -- the operands
    rcases Forms.beside A T P d fs ar gs sp W ih ⟨d, c⟩ f es sc env [] n v b _ 1 _ s0 k hn shut has fits.1.2 (fun f hf => wt f (.inr hf)) rowsE
      (fun p hp => tabs p (by simp only [Form.tables, List.mem_append]; exact .inl hp)) arms ready holds hvb free hW on with
      ⟨s1, vs, b1, tr1, h1, v1, w1, hlen, hvals, r1⟩ | h
    case inr => exact .inr h
    rw [r1, List.nil_append]
    have ready1 : (M.view s1).Ready := by rw [v1]; exact ready
    have bt1 : (M.view s1).bal = b1 ∧ (M.view s1).trace = tr1 := by rw [v1]; exact ⟨rfl, rfl⟩
    have dlen := es.dests_length b
    have range := es.dests_range b
    have empty : (M.view s1).cells w = none := by
      rw [v1]; simp only
      rw [fill_other (fun h => by have := range _ h; omega)]; exact free _ (by omega)
    have children : t.children (rowOf d c none (opOf f) up pos es.count 0 w (if es.count = 0 then none else some (n + es.size)) 0 (tagOf t.choices f) none
        (calleeOf fs f)) = some (es.roots n) := by
      by_cases h0 : es.count = 0
      · cases es with
        | nil => simp [CText.children, rowOf, h0, Forms.roots]
        | cons => simp [Forms.count] at h0
      · have := tabs (n + es.size, es.roots n) (by simp [Form.tables, h0])
        simpa [CText.children, rowOf, h0] using this
    by_cases hcall : ∃ f', f = .call f'
    · -- a call
      obtain ⟨f', rfl⟩ := hcall
      have har : ar[f']? = some es.count := by simpa using fits.2
      have fee : t.fee (M.view s1).cells (n + es.size) = some (⟨d, c⟩, { callQuote with operands := vs }) := by
        simp only [CText.fee, rowI, site_row, Option.bind_eq_bind, Option.bind_some, children, hvals]
        simp [rowOf, opOf]
      by_cases hj : jumping (z.map Last.key) (.call f') = true
      · -- in last place of its own definition
        cases z with
        | none => simp [jumping] at hj
        | some y =>
          simp only [Option.map_some, jumping, Last.key, Option.some.injEq, decide_eq_true_eq] at hj
          subst hj
          have st := stay y rfl
          simp only [finished, ite_true, List.cons_append, List.append_assoc, List.nil_append] at h1
          have args : t.arguments (n + es.size) = some (es.dests b) := by
            simp only [CText.arguments, rowI, Option.bind_eq_bind, Option.bind_some, children, es.cells_of rowsE]
          have alen : es.count = y.arity := by have := st.arity; rw [har] at this; simpa using this
          rcases jump_beside A T (P := P) (k := k) (env := env) h1 ready1 st (es.dests_nodup b) (fun c hc => by have := range c hc; omega) v1
            (by omega) (by omega) args fee w1 with h | h
          · exact .inl (.inr ⟨y, rfl, .inl ⟨by simp [Form.jumps, jumping, Last.key], h⟩⟩)
          · exact .inr (.inl h)
      have hj : jumping (z.map Last.key) (.call f') = false := by simpa using hj
      have goes : Goes t gs (sp.via (n + es.size) f') (n + es.size) f' := wt (n + es.size, f') (.inl (by simp [hj]))
      by_cases hh : handing (z.map Last.key) (.call f') = true
      · -- in last place of another one: it is handed over
        cases z with
        | none => simp [handing] at hh
        | some y =>
          have hand := hh
          simp only [Option.map_some, handing, Last.key, Option.some.injEq, Bool.and_eq_true, decide_eq_true_eq, ne_eq] at hh
          have st := stay y rfl
          simp only [finished, hh.1, hh.2, ite_true, ite_false, List.cons_append, List.append_assoc, List.nil_append] at h1
          have args : t.arguments (n + es.size) = some (es.dests b) := by
            simp only [CText.arguments, rowI, Option.bind_eq_bind, Option.bind_some, children, es.cells_of rowsE]
          rcases hand_beside A T (P := P) (k := k) (env := env) h1 ready1 st (es.dests_nodup b) (fun c hc => by have := range c hc; omega) v1
            (by omega) args fee w1 (F := f') (given := [(n + es.size, f')]) (by omega) (by simp) goes.1 (by rw [hlen]; exact har) with h | h
          · exact .inl (.inr ⟨y, rfl, .inr (by simp only [Form.given, hand, ite_true]; exact h)⟩)
          · exact .inr (.inl h)
      · -- it waits
        have hh : handing (z.map Last.key) (.call f') = false := by simpa using hh
        rw [finished_wait hj hh] at h1
        rcases wait_beside A T ih (k := k) (env := env) h1 ready1 goes (by rw [hlen]; exact har) (fun j => by
            rw [v1]; exact handed_fill (es.dests_nodup b) (by omega) j) rowI empty fee (by rw [bt1.1]; omega) with ⟨s2, x, b2, tr2, h2, v2, w2, r2⟩ | h
        case inr => rw [bt1.1, bt1.2] at h; exact .inr h
        rw [bt1.1, bt1.2] at r2
        rw [bt1.1] at w2
        refine .inl (.inl ⟨by simp [Form.gives, hj, hh], s2, x, b2, tr2, h2, ?_, by omega, r2⟩)
        rw [v2, v1]
        simp only [Memory.mk.injEq, and_true]
        funext j
        show put _ w _ j = put _ w _ j
        simp only [put, without]
        by_cases h1 : j = w
        · rw [ite_eq_left h1, ite_eq_left h1]
        · rw [ite_eq_right h1, ite_eq_right h1]
          by_cases h2 : j ∈ es.dests b
          · have := range _ h2
            rw [ite_eq_left h2]; exact (free _ (by omega)).symm
          · rw [ite_eq_right h2, fill_other h2]
    · -- no call: the event
      have hc : ∀ f', f ≠ .call f' := fun f' h => hcall ⟨f', h⟩
      rw [finished_plain hc, List.cons_append] at h1
      obtain ⟨q, y, hev⟩ := event_of f vs (by rw [hlen]; exact fits.1.1) hc
      have what : t.what (rowOf d c none (opOf f) up pos es.count 0 w (if es.count = 0 then none else some (n + es.size)) 0 (tagOf t.choices f) none
          (calleeOf fs f)) = some f := by
        cases f with
        | prim o => cases o <;> rfl
        | cas ch j =>
          have hf := fits.2
          simp only [Bool.and_eq_true] at hf
          simp only [CText.what, rowOf, opOf, tagOf, numberOf, find_choice hf.1, Option.map_some, String.ofList_toList]
        | call g => exact absurd rfl (hc g)
        | _ => rfl
      have due : t.due o (M.view s1).cells (n + es.size) = some ⟨⟨d, c⟩, q, y, w⟩ := by
        have hop : ∀ x, (rowOf d c none (opOf f) up pos es.count 0 w x 0 (tagOf t.choices f) none (calleeOf fs f)).op = opOf f := fun _ => rfl
        simp only [CText.due, rowI, site_row, Option.bind_eq_bind, Option.bind_some, what, children, hvals, hev, hop]
        cases f with
        | prim o => cases o <;> rfl
        | call g => exact absurd rfl (hc g)
        | _ => rfl
      rcases step_beside A T h1 ready1 due empty (P := P) (c := .obtain env ⟨d, c⟩ f vs []) (k := k) (c' := .ret y) (k' := k) (by simp [plan, hev]) with
        ⟨s2, b2, tr2, h2, v2, w2, r2⟩ | h
      case inr => rw [bt1.1, bt1.2] at h; exact .inr (.inl h)
      rw [bt1.1, bt1.2] at r2
      rw [bt1.1] at w2
      rw [r2]
      -- the operands' cells are emptied
      have cells2 : (M.view s2).cells = put (fill (M.view s0).cells (es.dests b) vs) w (some y) := by rw [v2, v1]
      rw [releases] at h2
      obtain ⟨s3, h3, v3⟩ := releases_beside A T (es.dests b).reverse l s2 ((List.reverse_perm _).nodup_iff.2 (es.dests_nodup b)) h2
        (by rw [v2]; exact ready1.1.2.2.1) (fun j hj => by
          have hj := List.mem_reverse.1 hj
          rw [cells2]; simp only [put]; rw [ite_eq_right (by have := range _ hj; omega)]
          exact fill_full (es.dests_nodup b) (by omega) hj)
      refine .inl (.inl ⟨by simp [Form.gives, jumping_plain hc, handing_plain hc], s3, y, b2, tr2, h3, ?_, by omega, rfl⟩)
      rw [v3]; simp only [cells2]; rw [v2, v1]
      simp only [Memory.mk.injEq, and_true, List.mem_reverse]
      funext j
      simp only [put]
      by_cases h1 : j ∈ es.dests b
      · have := range _ h1
        rw [ite_eq_left h1, ite_eq_right (by omega)]; exact (free _ (by omega)).symm
      · rw [ite_eq_right h1, fill_other h1]
  | .caseOf c e ch ps, z, sc, env, n, v, b, w, up, pos, l, s, k, hn, hl, has, fits, wt, rows, tabs, arms, ready, holds, hvb, hbw, free, hW, stay, here => by
    have se := e.size_pos
    simp only [Form.fits, Bool.and_eq_true] at fits
    simp only [Form.waits, List.mem_append] at wt
    simp only [Form.lets] at hvb free
    simp only [Form.temps] at hbw
    simp only [Form.rows] at rows
    simp only [Form.tables, List.mem_append, List.mem_singleton] at tabs
    simp only [Form.armsOf, List.mem_append] at arms
    simp only [Form.code, List.append_assoc, List.cons_append] at here
    have rowsE := rows.left
    have rowsP := (rows.right (e.rows_length ..)).left
    have rowI := Stands.one ((rows.right (e.rows_length ..)).right (ps.rows_length ..))
    have go1 : run P o.schedule ⟨.eval env (Form.expr d o.pool (.caseOf c e ch ps)), k, (M.view s).bal, (M.view s).trace⟩ =
        run P o.schedule ⟨.eval env (e.expr d o.pool), .arms env ch (ps.arms d o.pool) (ps.other d o.pool) :: k, (M.view s).bal, (M.view s).trace⟩ :=
      run_go rfl
    rw [go1]
    -- the subject is announced
    have on := at_orStop here
    rcases A.r_enter T here ready (by rw [rowI]; rfl) with ⟨h, hl⟩ | ⟨hyes, v0⟩
    · exact .inr (.inl ⟨_, by simpa [h] using on, .inl hl⟩)
    rw [ite_eq_left hyes] at on
    generalize (M.call text o (.enter (n + e.size + ps.size)) s).1 = s0 at on v0
    unfold Went Did Next Again Over
    rw [← v0] at ready holds free hW stay ⊢
    -- its value
    rcases Form.beside A T P d fs ar gs sp W ih e none sc env n v b _ _ 1 _ s0 (.arms env ch (ps.arms d o.pool) (ps.other d o.pool) :: k) hn (by exact trivial)
      has.1 fits.1.2 (fun f hf => wt f (.inl hf)) rowsE
      (fun p hp => tabs p (.inl hp)) (fun p hp => arms p (.inl hp)) ready holds (by omega) (Nat.le_refl _) (fun j hj => free j (by omega)) hW
      (fun _ h => nomatch h) on with h | h
    case inr => exact .inr h
    obtain ⟨s1, x, b1, tr1, h1, v1, w1, r1⟩ := h.value
    rw [r1]
    have ready1 : (M.view s1).Ready := by rw [v1]; exact ready
    have cells1 : (M.view s1).cells = put (M.view s0).cells (b + e.temps) (some x) := by rw [v1]
    have bt1 : (M.view s1).bal = b1 ∧ (M.view s1).trace = tr1 := by rw [v1]; exact ⟨rfl, rfl⟩
    have back : put (M.view s1).cells (b + e.temps) none = (M.view s0).cells := by
      rw [cells1]; funext j; simp only [put]
      by_cases h : j = b + e.temps
      · rw [ite_eq_left h, h]; exact (free _ (by omega)).symm
      · rw [ite_eq_right h, ite_eq_right h]
    -- the way, read off the arrays
    have way : t.way (M.view s1).cells (n + e.size + ps.size) =
        wayOf (b + e.temps) w (ps.count + 1) ch (ps.table (d.toList ++ '.' :: c.toList) (v + e.lets) 0) x := by
      obtain ⟨r, hr, hd⟩ := root_row e rowsE
      have ht := tabs _ (.inr (.inr rfl))
      have hc : t.choices[numberOf t.choices ch]? = some (ch.name.toList, ch.count) := find_choice fits.1.1
      have ha : (match (if ps.armed = 0 then none else some (n + e.size + ps.size)) with
          | none => some []
          | some k => t.arms.lookup k) = some (ps.table (d.toList ++ '.' :: c.toList) (v + e.lets) 0) := by
        by_cases h0 : ps.armed = 0
        · have := ps.table_length (d.toList ++ '.' :: c.toList) (v + e.lets) 0
          simp only [h0, ite_true]
          rw [h0] at this; rw [List.length_eq_zero_iff.1 this]
        · simp only [h0, ite_false]
          exact arms (n + e.size + ps.size, ps.table (d.toList ++ '.' :: c.toList) (v + e.lets) 0) (.inr (.inr (by simp [h0])))
      have hx : (M.view s1).cells (b + e.temps) = some x := by rw [cells1]; simp [put]
      exact way_of (r := rowOf d c none .analysis up pos (ps.count + 1) 0 w (some (n + e.size + ps.size)) 0 (numberOf t.choices ch, ps.armed)
        (if ps.armed = 0 then none else some (n + e.size + ps.size))) rowI rfl (by simpa [CText.children, rowOf] using ht) hr hd hc ha hx
    have step := A.r_select T h1
    -- what the evaluation does with the value
    by_cases hc : ∃ j p, x = .case ch j p
    · obtain ⟨j, p, rfl⟩ := hc
      cases hp : ps.place j with
      | none =>
        -- no path has this number: no admitted start leads here
        refine .inr (.inr ?_)
        have : analyse env ch (ps.arms d o.pool) (ps.other d o.pool) (.case ch j p) = none := by
          have := ps.place_none d o.pool hp
          simp only [analyse, ite_true, this.1, this.2]
        rw [run_stop (o := ⟨.malformed, b1, tr1⟩) (by simp [LoomE4.step, plan, this])]
      | some m =>
        obtain ⟨ctl, hctl⟩ := ps.place_some d o.pool env ch p hp
        have hcount := ps.place_count hp
        have hne : ps.count ≠ 0 := by omega
        have hway := wayOf_case (b + e.temps) w ch (d.toList ++ '.' :: c.toList) (v + e.lets) p hp
        rw [← way] at hway
        rcases step _ ready1 hway (fun j' v' h => by
          split at h
          · simp only [Option.some.injEq, Prod.mk.injEq] at h
            rename_i ha
            have := ps.armed_lets (by simp only [Paths.isArm, decide_eq_true_eq] at ha; omega)
            rw [← h.1, cells1]; simp only [put]; rw [ite_eq_right (by omega)]; exact free _ (by omega)
          · simp at h) with ⟨h, hl'⟩ | ⟨h, v2⟩
        · exact .inr (.inl ⟨_, h1.next (by simp only [Machine.line, h]), .inl hl'⟩)
        have h2 : M.At text o t ((g, branch m (ps.code sp z (n + e.size) (v + e.lets) b w 0 ++ l)) :: S) (M.select text o (n + e.size + ps.size) s1).1 :=
          h1.next (by simp only [Machine.line, h])
        generalize (M.select text o (n + e.size + ps.size) s1).1 = s2 at h2 v2
        rw [Paths.into_branch hne] at h2
        have cells2 : (M.view s2).cells = if ps.isArm m then put (M.view s0).cells (v + e.lets) (some p) else (M.view s0).cells := by
          rw [v2]; simp only [Way.move]
          by_cases ha : ps.isArm m = true <;> simp only [ha, ite_true, ite_false, Bool.false_eq_true] <;> rw [back]
        have bt2 : (M.view s2).bal = b1 ∧ (M.view s2).trace = tr1 := by rw [v2]; exact bt1
        have go2 : run P o.schedule ⟨.ret (.case ch j p), .arms env ch (ps.arms d o.pool) (ps.other d o.pool) :: k, b1, tr1⟩ =
            run P o.schedule ⟨ctl, k, (M.view s2).bal, (M.view s2).trace⟩ := by
          rw [bt2.1, bt2.2]; exact run_go (by simp [LoomE4.step, plan, hctl])
        rw [go2]
        rcases Paths.beside A T P d fs ar gs sp W ih (n + e.size + ps.size) ch j p ps z sc env (n + e.size) (v + e.lets) b w 0 m l s2 k ctl (M.view s0).cells
          (by omega) hl has.2 fits.2 (fun f hf => wt f (.inr hf)) rowsP (fun q hq => tabs q (.inr (.inl hq))) (fun q hq => arms q (.inr (.inl hq)))
          (by rw [v2]; exact ready1)
          ⟨holds.1, fun i c' r' hi => by have := holds.2 i c' r' hi; exact ⟨by omega, this.2⟩⟩ (by omega) (by omega)
          (fun j' hj => free j' (by omega)) (by rw [bt2.1]; omega) (fun y hy => (stay y hy).more (Nat.le_add_right v e.lets)) cells2 hp hctl
          (by simpa using h2) with ⟨s3, y, b3, tr3, h3, v3, w3, r3⟩ | ⟨y, hy, h⟩ | h
        rotate_left
        · have h := h.from (y' := y) (s0 := s0) (jumps' := ps.jumps (z.map Last.key)) (given' := ps.given (z.map Last.key) (n + e.size)) (by rw [v2, v1]) (by omega) rfl rfl id (fun _ h => h)
          exact .inl (.inr ⟨y, hy, by simpa only [Next, Again, Over, Form.jumps, Form.given] using h⟩)
        · exact .inr h
        refine .inl (.inl ⟨rfl, s3, y, b3, tr3, h3, ?_, by rw [bt2.1] at w3; omega, r3⟩)
        rw [v3, v2, v1]
    · -- the subject isn't of this choice: the bare none, and no path
      have hway := wayOf_outside (b + e.temps) w (ps.count + 1) ch (ps.table (d.toList ++ '.' :: c.toList) (v + e.lets) 0) hc
      rw [← way] at hway
      rcases step _ ready1 hway (fun j' v' h => by
        simp only [Option.some.injEq, Prod.mk.injEq] at h
        rw [← h.1, cells1]; simp only [put]; rw [ite_eq_right (by omega)]; exact free _ (by omega)) with ⟨h, hl'⟩ | ⟨h, v2⟩
      · exact .inr (.inl ⟨_, h1.next (by simp only [Machine.line, h]), .inl hl'⟩)
      have h2 := h1.next (l' := branch ps.count (ps.code sp z (n + e.size) (v + e.lets) b w 0 ++ l)) (s' := (M.select text o (n + e.size + ps.size) s1).1)
        (by simp only [Machine.line, h]; rfl)
      rw [ps.branch_past _ _ _ _ _ _ _ hl] at h2
      refine .inl (.inl ⟨rfl, _, .none, b1, tr1, h2, ?_, w1, ?_⟩)
      · rw [v2]; simp only [Way.move, back]; rw [v1]
      · refine run_go ?_
        have : analyse env ch (ps.arms d o.pool) (ps.other d o.pool) x = some (.ret .none) := by
          cases x with
          | case ch' j p =>
            have : ch' ≠ ch := fun h => hc ⟨j, p, by rw [h]⟩
            simp only [analyse, this, ite_false]
          | _ => rfl
        simp [LoomE4.step, plan, this]
/-- The same for the operands of a form, one after another: their values lie in their cells. -/
theorem Forms.beside (A : Assumed M) (T : M.Taken text o t) (P : Program) (d : String) (fs : List Chars) (ar : List Nat) (gs : List (List (Nat × Nat))) (sp : Style) (W : Nat)
    (ih : Calls M text o t P ar gs W) (st : Site) (f : LoomE4.Op) :
    ∀ (es : Forms) (sc : Scope) (env done : List Value) (n v b up pos : Nat) (l : List Stmt) (s : M.State) (k : List Frame), 0 < n → Shut l → es.Has o.pool →
    es.fits t.choices ar sc.length = true → (∀ q ∈ es.waits n, Goes t gs (sp.via q.1 q.2) q.1 q.2) → Stands t.rows (es.rows d t.choices fs sc n v b up pos) n →
    (∀ p ∈ es.tables n, t.tables.lookup p.1 = some p.2) → (∀ p ∈ es.armsOf d n v, t.arms.lookup p.1 = some p.2) → (M.view s).Ready → Holds (M.view s).cells sc env v → v + es.lets ≤ b →
    Free (M.view s).cells v es.lets b → (M.view s).bal.W ≤ W → M.At text o t ((g, es.code sp n v b ++ l) :: S) s →
    (∃ s' vs b' tr, M.At text o t ((g, l) :: S) s' ∧ M.view s' = { M.view s with cells := fill (M.view s).cells (es.dests b) vs, bal := b', trace := tr } ∧
      b'.W ≤ (M.view s).bal.W ∧ vs.length = es.count ∧ t.values (M.view s').cells (es.roots n) = some vs ∧
      run P o.schedule ⟨.obtain env st f done (es.exprs d o.pool), k, (M.view s).bal, (M.view s).trace⟩ =
        run P o.schedule ⟨.obtain env st f (done ++ vs) [], k, b', tr⟩) ∨
    Ended M text o t g S (run P o.schedule ⟨.obtain env st f done (es.exprs d o.pool), k, (M.view s).bal, (M.view s).trace⟩)
  | .nil, sc, env, done, n, v, b, up, pos, l, s, k, hn, hl, has, fits, wt, rows, tabs, arms, ready, holds, hvb, free, hW, here =>
    .inl ⟨s, [], _, _, here, rfl, Nat.le_refl _, rfl, rfl, by simp [Forms.exprs]⟩
  | .cons e es, sc, env, done, n, v, b, up, pos, l, s, k, hn, hl, has, fits, wt, rows, tabs, arms, ready, holds, hvb, free, hW, here => by
    have se := e.size_pos
    simp only [Forms.fits, Bool.and_eq_true] at fits
    simp only [Forms.waits, List.mem_append] at wt
    simp only [Forms.lets] at hvb free
    simp only [Forms.rows] at rows
    simp only [Forms.tables, List.mem_append] at tabs
    simp only [Forms.armsOf, List.mem_append] at arms
    simp only [Forms.code, List.append_assoc] at here
    have rowsE := rows.left
    have rowsF := rows.right (e.rows_length ..)
    have go1 : run P o.schedule ⟨.obtain env st f done ((Forms.cons e es).exprs d o.pool), k, (M.view s).bal, (M.view s).trace⟩ =
        run P o.schedule ⟨.eval env (e.expr d o.pool), .child env st f done (es.exprs d o.pool) :: k, (M.view s).bal, (M.view s).trace⟩ := run_go rfl
    rw [go1]
    rcases Form.beside A T P d fs ar gs sp W ih e none sc env n v b _ _ _ _ s (.child env st f done (es.exprs d o.pool) :: k) hn (es.shut _ _ _ _ _ hl) has.1 fits.1
      (fun f hf => wt f (.inl hf)) rowsE
      (fun p hp => tabs p (.inl hp)) (fun p hp => arms p (.inl hp)) ready holds (by omega) (Nat.le_refl _) (fun j hj => free j (by omega)) hW
      (fun _ h => nomatch h) here with h | h
    case inr => exact .inr h
    obtain ⟨s1, x, b1, tr1, h1, v1, w1, r1⟩ := h.value
    have ready1 : (M.view s1).Ready := by rw [v1]; exact ready
    have cells1 : (M.view s1).cells = put (M.view s).cells (b + e.temps) (some x) := by rw [v1]
    have bt1 : (M.view s1).bal = b1 ∧ (M.view s1).trace = tr1 := by rw [v1]; exact ⟨rfl, rfl⟩
    have go2 : run P o.schedule ⟨.ret x, .child env st f done (es.exprs d o.pool) :: k, b1, tr1⟩ =
        run P o.schedule ⟨.obtain env st f (done ++ [x]) (es.exprs d o.pool), k, (M.view s1).bal, (M.view s1).trace⟩ := by
      rw [bt1.1, bt1.2]; exact run_go rfl
    rw [r1, go2]
    have holds1 : Holds (M.view s1).cells sc env (v + e.lets) := ⟨holds.1, fun i c r hi => by
      have := holds.2 i c r hi
      exact ⟨by omega, by rw [cells1]; simp only [put]; rw [ite_eq_right (by omega)]; exact this.2⟩⟩
    rcases Forms.beside A T P d fs ar gs sp W ih st f es sc env (done ++ [x]) (n + e.size) (v + e.lets) (b + e.temps + 1) _ _ _ s1 k (by omega) hl has.2 fits.2
      (fun f hf => wt f (.inr hf)) rowsF
      (fun p hp => tabs p (.inr hp)) (fun p hp => arms p (.inr hp)) ready1 holds1 (by omega) (fun j hj => by
        rw [cells1]; simp only [put]; rw [ite_eq_right (by omega)]; exact free j (by omega)) (by rw [bt1.1]; omega) h1 with
      ⟨s2, vs, b2, tr2, h2, v2, w2, hlen, hvals, r2⟩ | h
    case inr => exact .inr h
    refine .inl ⟨s2, x :: vs, b2, tr2, h2, by rw [v2, v1]; rfl, by rw [bt1.1] at w2; omega, by simp [Forms.count, hlen], ?_, by rw [r2]; simp⟩
    obtain ⟨r, hr, hd⟩ := root_row e rowsE
    have : t.operand (M.view s2).cells (n + e.size - 1) = some x := by
      simp only [CText.operand, hr, Option.bind_some, hd]
      rw [v2]; simp only
      rw [fill_other (fun h => by have := es.dests_range _ _ h; omega), cells1]; simp [put]
    simp only [Forms.roots, CText.values, this, hvals]
/-- The lines from the head of path q on, with the value q + m of the variable `b`, where m is the place of the case's number j among the paths to
come: they do what the evaluation of the path that `analyse` chooses does. C are the cells before the payload p went into the variable. -/
theorem Paths.beside (A : Assumed M) (T : M.Taken text o t) (P : Program) (d : String) (fs : List Chars) (ar : List Nat) (gs : List (List (Nat × Nat))) (sp : Style) (W : Nat)
    (ih : Calls M text o t P ar gs W) (i : Nat) (ch : Choice) (j : Nat) (p : Value) :
    ∀ (ps : Paths) (z : Option Last) (sc : Scope) (env : List Value) (n v b w q m : Nat) (l : List Stmt) (s : M.State) (k : List Frame) (ctl : Control)
    (C : Nat → Option Value), 0 < n → Shut l → ps.Has o.pool → ps.fits t.choices ar sc.length = true →
    (∀ q ∈ ps.waits (z.map Last.key) n, Goes t gs (sp.via q.1 q.2) q.1 q.2) →
    Stands t.rows (ps.rows d t.choices fs i sc n v b w (q + 2)) n →
    (∀ x ∈ ps.tables n, t.tables.lookup x.1 = some x.2) → (∀ x ∈ ps.armsOf d n v, t.arms.lookup x.1 = some x.2) →
    (M.view s).Ready → Holds C sc env v → v + ps.lets ≤ b → b + ps.temps ≤ w → Free C v ps.lets b →
    (M.view s).bal.W ≤ W → (∀ y, z = some y → Stays ar y C v) →
    (M.view s).cells = (if ps.isArm m then put C v (some p) else C) → ps.place j = some m →
    analyse env ch (ps.arms d o.pool) (ps.other d o.pool) (.case ch j p) = some ctl →
    M.At text o t ((g, into (q + m) (ps.code sp z n v b w q ++ l)) :: S) s →
    (∃ s' x b' tr, M.At text o t ((g, l) :: S) s' ∧ M.view s' = { M.view s with cells := put C w (some x), bal := b', trace := tr } ∧
      b'.W ≤ (M.view s).bal.W ∧
      run P o.schedule ⟨ctl, k, (M.view s).bal, (M.view s).trace⟩ = run P o.schedule ⟨.ret x, k, b', tr⟩) ∨
    (∃ y, z = some y ∧ Next M text o t P ar g S y s (run P o.schedule ⟨ctl, k, (M.view s).bal, (M.view s).trace⟩) k (ps.jumps (z.map Last.key))
      (ps.given (z.map Last.key) n)) ∨
    Ended M text o t g S (run P o.schedule ⟨ctl, k, (M.view s).bal, (M.view s).trace⟩)
  | .nil, z, sc, env, n, v, b, w, q, m, l, s, k, ctl, C, hn, hl, has, fits, wt, rows, tabs, arms, ready, holds, hvb, hbw, free, hW, stay, cells, hp, hctl, here => by
    simp [Paths.place] at hp
  | .els e, z, sc, env, n, v, b, w, q, m, l, s, k, ctl, C, hn, hl, has, fits, wt, rows, tabs, arms, ready, holds, hvb, hbw, free, hW, stay, cells, hp, hctl, here => by
    simp only [Paths.place, Option.some.injEq] at hp
    subst hp
    simp only [Paths.arms, Paths.other, analyse, ite_true, findArm, Option.some.injEq] at hctl
    subst hctl
    simp only [Paths.isArm, Paths.armed, Nat.lt_irrefl, decide_false, Bool.false_eq_true, ite_false] at cells
    simp only [Paths.code, List.cons_append, List.append_assoc, into, Nat.add_zero, ite_true, List.nil_append] at here
    subst cells
    rcases Form.beside A T P d fs ar gs sp W ih e z sc env n v b w i _ _ s k hn (by exact trivial) has fits wt rows tabs arms ready holds hvb hbw free hW stay here with
      (⟨_, s1, x, b1, tr1, h1, v1, w1, r1⟩ | h) | h
    · exact .inl ⟨s1, x, b1, tr1, h1.next rfl, v1, w1, r1⟩
    · exact .inr (.inl h)
    · exact .inr (.inr h)
  | .arm j' e ps, z, sc, env, n, v, b, w, q, m, l, s, k, ctl, C, hn, hl, has, fits, wt, rows, tabs, arms, ready, holds, hvb, hbw, free, hW, stay, cells, hp, hctl, here => by
    have se := e.size_pos
    simp only [Paths.fits, Bool.and_eq_true] at fits
    simp only [Paths.waits, List.mem_append] at wt
    simp only [Paths.lets] at hvb free
    simp only [Paths.temps] at hbw
    simp only [Paths.rows] at rows
    simp only [Paths.tables, List.mem_append] at tabs
    simp only [Paths.armsOf, List.mem_append] at arms
    simp only [Paths.code, List.cons_append, List.append_assoc, into] at here
    simp only [Paths.place] at hp
    by_cases hj : j' = j
    · -- this arm
      simp only [hj, ite_true, Option.some.injEq] at hp
      subst hp
      simp only [Paths.arms, analyse, ite_true, findArm, hj, Option.some.injEq] at hctl
      subst hctl
      simp only [Paths.isArm, Paths.armed, Nat.zero_lt_succ, decide_true, ite_true] at cells
      simp only [Nat.add_zero, ite_true] at here
      have holds1 : Holds (M.view s).cells ((v, i) :: sc) (p :: env) (v + 1) := by
        refine ⟨by simp [holds.1], fun a c r hi => ?_⟩
        rw [cells]
        cases a with
        | zero =>
          simp only [List.getElem?_cons_zero, Option.some.injEq, Prod.mk.injEq] at hi
          exact ⟨by omega, by simp [put, hi.1]⟩
        | succ a =>
          simp only [List.getElem?_cons_succ] at hi ⊢
          have := holds.2 a c r hi
          exact ⟨by omega, by simp only [put]; rw [ite_eq_right (by omega)]; exact this.2⟩
      rcases Form.beside A T P d fs ar gs sp W ih e (z.map (·.holding v)) _ (p :: env) n (v + 1) b w i _ _ s k hn
        (shut_if (ps.shut _ _ _ _ _ _ _ (by omega)) _ _) has.1 (by simpa using fits.1) (fun f hf => wt f (.inl (by rwa [holding_self] at hf))) rows.left
        (fun x hx => tabs x (.inl hx)) (fun x hx => arms x (.inl hx)) ready holds1 (by omega) (by omega) (fun a ha => by
          rw [cells]; simp only [put]; rw [ite_eq_right (by omega)]; exact free a (by omega)) hW (fun y hy => by
          cases z with
          | none => cases hy
          | some y' =>
            simp only [Option.map_some, Option.some.injEq] at hy
            subst hy
            rw [cells]
            exact (stay y' rfl).holding p (free _ (by omega))) here with h | h
      rotate_left
      · exact .inr (.inr h)
      rcases h with ⟨gives, s1, x, b1, tr1, h1, v1, w1, r1⟩ | ⟨y, hy, h⟩
      rotate_left
      · rw [holding_self] at h
        cases z with
        | none => cases hy
        | some y' =>
          simp only [Option.map_some, Option.some.injEq] at hy
          subst hy
          exact .inr (.inl ⟨y', rfl, h.from (y' := y') rfl (Nat.le_refl _) rfl rfl (fun h => by simp only [Paths.jumps, Bool.or_eq_true]; exact .inl h)
            (fun q hq => by simp only [Paths.given, List.mem_append]; exact .inl hq)⟩)
      rw [holding_self] at gives
      rw [ite_eq_left gives] at h1
      have rel := A.r_release T h1 p (by rw [v1]; exact ready.1.2.2.1) (by
        rw [v1]; simp only [put]; rw [ite_eq_right (by omega), cells]; simp [put])
      refine .inl ⟨_, x, b1, tr1, ps.leave (by omega) (at_orInvalid h1 rel.1), ?_, w1, r1⟩
      rw [rel.2, v1]
      simp only [cells, Memory.mk.injEq, and_true]
      funext a
      simp only [put]
      by_cases h1 : a = v
      · rw [ite_eq_left h1, ite_eq_right (by omega), h1]; exact (free _ (by omega)).symm
      · rw [ite_eq_right h1, ite_eq_right h1]
    · -- a later one
      simp only [hj, ite_false] at hp
      cases hp' : ps.place j with
      | none => rw [hp'] at hp; simp at hp
      | some m' =>
        simp only [hp', Option.map_some, Option.some.injEq] at hp
        subst hp
        have hne : ps.count ≠ 0 := by have := ps.place_count hp'; omega
        rw [ite_eq_right (by omega), e.later_code, later_if] at here
        rw [Paths.into_later hne _ _ _ _ _ _ _ _ _ (by omega)] at here
        rw [show q + (m' + 1) = q + 1 + m' by omega] at here
        rcases Paths.beside A T P d fs ar gs sp W ih i ch j p ps z sc env (n + e.size) v b w (q + 1) m' l s k ctl C (by omega) hl has.2 fits.2
          (fun f hf => wt f (.inr hf))
          (by have := rows.right (e.rows_length ..); rwa [show q + 2 + 1 = q + 1 + 2 by omega] at this)
          (fun x hx => tabs x (.inr hx)) (fun x hx => arms x (.inr hx)) ready holds (by omega) (by omega) (fun a ha => free a (by omega)) hW stay
          (by simpa [Paths.isArm, Paths.armed] using cells) hp'
          (by simpa [Paths.arms, Paths.other, analyse, findArm, hj] using hctl) here with h | ⟨y, hy, h⟩ | h
        · exact .inl h
        · exact .inr (.inl ⟨y, hy, h.from (y' := y) rfl (Nat.le_refl _) rfl rfl (fun h => by simp only [Paths.jumps, Bool.or_eq_true]; exact .inr h)
            (fun q hq => by simp only [Paths.given, List.mem_append]; exact .inr hq)⟩)
        · exact .inr (.inr h)
end

end LoomText4
