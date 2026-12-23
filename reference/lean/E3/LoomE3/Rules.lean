import LoomE3.Refused
import LoomE3.Admission
/-
Rules by which one proves what a program computes and what it costs, one for each form.

`Computes P env e v p`: in the environment env the expression e returns v and costs exactly p. The
judgment speaks of runs, so each rule below is a theorem: its soundness is its proof. The schedule has
no interruption.
-/
namespace LoomE3

theorem Pair.add_assoc' (a b c : Pair) : a + b + c = a + (b + c) :=
  Pair.ext' (by simp only [add_W]; omega) (by simp only [add_C]; omega)
theorem Pair.add_comm' (a b : Pair) : a + b = b + a :=
  Pair.ext' (by simp only [add_W]; omega) (by simp only [add_C]; omega)
theorem Pair.split (b p q : Pair) : b + (p + q) = (b + q) + p := by
  rw [add_comm' p q, add_assoc']

/-- What a quote asks for, as a pair. -/
def Quote.price (q : Quote) : Pair := ⟨q.work, q.cons⟩

/-- With p in the balances beside any b, whatever waits and whatever happened before, e hands v on and
b is left. -/
def Computes (P : Program) (env : List Value) (e : Expr) (v : Value) (p : Pair) : Prop :=
  ∀ k b t, ∃ t', Reach P none ⟨.eval env e, k, b + p, t⟩ ⟨.ret v, k, b, t'⟩

/-- The same for the next children `es` of a form, obtained in order, whatever children follow. -/
def Obtains (P : Program) (env : List Value) (es : List Expr) (vs : List Value) (p : Pair) : Prop :=
  ∀ s op done rest k b t, ∃ t', Reach P none ⟨.obtain env s op done (es ++ rest), k, b + p, t⟩
    ⟨.obtain env s op (done ++ vs) rest, k, b, t'⟩

/-- In env the expression e ends the run by the unmatched call `f args` after paying exactly p. -/
def Fails (P : Program) (env : List Value) (e : Expr) (f : Nat) (args : List Value) (p : Pair) : Prop :=
  ∀ k b t, ∃ c t', Reach P none ⟨.eval env e, k, b + p, t⟩ c ∧
    step P none c = .stop ⟨.failed f args, b, t'⟩

/-! ## Two kinds of step -/

theorem reach_move {P : Program} {c c' : Control} {k k' b t d}
    (h : plan P c k = .move c' k') (hr : Reach P none ⟨c', k', b, t⟩ d) :
    Reach P none ⟨c, k, b, t⟩ d :=
  .step (by simp only [step, h]) hr

/-- An event with exactly its price beside b is paid, and b is left. -/
theorem reach_paid {P : Program} {c c' : Control} {s q k k' b t}
    (h : plan P c k = .pay s q c' k') :
    ∃ t', Reach P none ⟨c, k, b + q.price, t⟩ ⟨c', k', b, t'⟩ := by
  refine ⟨_, .step (c₁ := ⟨c', k', b, ⟨s, visitOf s t, q.row, q.work, q.cons⟩ :: t⟩) ?_ (.refl _)⟩
  simp only [step, h, pay, Schedule.hits, Bool.false_eq_true, ite_false, Pair.add_W, Pair.add_C,
    Quote.price]
  rw [ite_eq_right (by omega), ite_eq_right (by omega)]
  simp

theorem Computes.cast {P env e v p q} (h : Computes P env e v p) (hp : p = q) :
    Computes P env e v q := hp ▸ h

/-! ## The rules -/

/-- A local returns what its binder holds and costs its read. -/
theorem computes_loc {P env s i v} (h : env[i]? = some v) :
    Computes P env (.loc s i) v localQuote.price :=
  fun _ _ _ => reach_paid (s := s) (by simp only [plan, h])

/-- A literal returns itself and costs its read. -/
theorem computes_lit {P env s v} : Computes P env (.lit s v) v literalQuote.price :=
  fun _ _ _ => reach_paid rfl

/-- A let costs what its two parts cost. -/
theorem computes_let {P env s a b v w p q} (ha : Computes P env a v p)
    (hb : Computes P (v :: env) b w q) : Computes P env (.letIn s a b) w (p + q) := by
  intro k r t
  rw [Pair.split]
  obtain ⟨t₁, h₁⟩ := ha (.letBody env b :: k) (r + q) t
  obtain ⟨t₂, h₂⟩ := hb k r t₁
  exact ⟨t₂, reach_move rfl (h₁.trans (reach_move rfl h₂))⟩

theorem obtains_nil {P env} : Obtains P env [] [] ⟨0, 0⟩ :=
  fun _ _ _ _ _ _ t => ⟨t, by rw [List.append_nil]; exact .refl _⟩

theorem obtains_cons {P env e es v vs p q} (h : Computes P env e v p) (hs : Obtains P env es vs q) :
    Obtains P env (e :: es) (v :: vs) (p + q) := by
  intro s op done rest k r t
  rw [Pair.split]
  obtain ⟨t₁, h₁⟩ := h (.child env s op done (es ++ rest) :: k) (r + q) t
  obtain ⟨t₂, h₂⟩ := hs s op (done ++ [v]) rest k r t₁
  rw [List.append_assoc] at h₂
  exact ⟨t₂, reach_move rfl (h₁.trans (reach_move rfl h₂))⟩

/-- Children first, then one event. All rules for forms with children come from this one. -/
theorem obtains_event {P env es vs p s op q c} (hs : Obtains P env es vs p)
    (he : op.event vs = some (q, c)) (k : List Frame) (r : Pair) (t : List Event) :
    ∃ t', Reach P none ⟨.obtain env s op [] es, k, r + (p + q.price), t⟩ ⟨c, k, r, t'⟩ := by
  rw [Pair.split]
  obtain ⟨t₁, h₁⟩ := hs s op [] [] k (r + q.price) t
  rw [List.append_nil] at h₁
  obtain ⟨t₂, h₂⟩ := reach_paid (P := P) (c := .obtain env s op ([] ++ vs) []) (c' := c) (s := s)
    (q := q) (k := k) (k' := k) (b := r) (t := t₁) (by simp only [plan, List.nil_append, he])
  exact ⟨t₂, h₁.trans h₂⟩

/-- Tuple formation. -/
theorem computes_tup {P env s es vs p} (hs : Obtains P env es vs p) :
    Computes P env (.tup s es) (.tuple vs) (p + (tupleQuote vs).price) := by
  intro k r t
  obtain ⟨t', h⟩ := obtains_event (s := s) (op := .tup) hs rfl k r t
  exact ⟨t', reach_move rfl h⟩

theorem obtains_one {P env e v p} (h : Computes P env e v p) : Obtains P env [e] [v] p := by
  have := obtains_cons h obtains_nil
  rwa [show p + ⟨0, 0⟩ = p from rfl] at this

theorem obtains_two {P env e e' v v' p p'} (h : Computes P env e v p) (h' : Computes P env e' v' p') :
    Obtains P env [e, e'] [v, v'] (p + p') := obtains_cons h (obtains_one h')

/-- Case formation. -/
theorem computes_cas {P env s c j e v p} (h : Computes P env e v p) :
    Computes P env (.cas s c j e) (.case c j v) (p + (caseQuote v).price) := by
  intro k r t
  obtain ⟨t', h'⟩ := obtains_event (s := s) (op := .cas c j) (obtains_one h) rfl k r t
  exact ⟨t', reach_move rfl h'⟩

/-- Addition, subtraction and comparison, on operands of any kind. -/
theorem computes_prim {P env s op l r v w p q} (hl : Computes P env l v p) (hr : Computes P env r w q) :
    Computes P env (.prim s op l r) (primEvent op v w).2 (p + q + (primEvent op v w).1.price) := by
  intro k b t
  obtain ⟨t', h'⟩ := obtains_event (s := s) (op := .prim op) (obtains_two hl hr) rfl k b t
  exact ⟨t', reach_move rfl h'⟩

/-- Addition of two naturals. -/
theorem computes_add {P env s l r x y p q} (hl : Computes P env l (.nat x) p)
    (hr : Computes P env r (.nat y) q) :
    Computes P env (.prim s .add l r) (.nat (x + y)) (p + q + (addQuote x y).price) :=
  computes_prim hl hr

/-- Truncated subtraction of two naturals. -/
theorem computes_sub {P env s l r x y p q} (hl : Computes P env l (.nat x) p)
    (hr : Computes P env r (.nat y) q) :
    Computes P env (.prim s .sub l r) (.nat (x - y)) (p + q + (subQuote x y).price) :=
  computes_prim hl hr

/-- Comparison of two naturals. -/
theorem computes_compare {P env s l r x y p q} (hl : Computes P env l (.nat x) p)
    (hr : Computes P env r (.nat y) q) :
    Computes P env (.prim s .compare l r) (orderOf x y) (p + q + (compareQuote x y).price) :=
  computes_prim hl hr

/-- `length`, on an operand of any kind. -/
theorem computes_len {P env s e v p} (h : Computes P env e v p) :
    Computes P env (.len s e) (lengthEvent v).2 (p + (lengthEvent v).1.price) := by
  intro k b t
  obtain ⟨t', h'⟩ := obtains_event (s := s) (op := .len) (obtains_one h) rfl k b t
  exact ⟨t', reach_move rfl h'⟩

/-- `get`, on operands of any kind. -/
theorem computes_get {P env s e i v w p q} (h : Computes P env e v p) (hi : Computes P env i w q) :
    Computes P env (.get s e i) (getEvent v w).2 (p + q + (getEvent v w).1.price) := by
  intro k b t
  obtain ⟨t', h'⟩ := obtains_event (s := s) (op := .get) (obtains_two h hi) rfl k b t
  exact ⟨t', reach_move rfl h'⟩

/-- `get` inside a tuple gives the field. -/
theorem computes_get_inside {P env s e i vs n v p q} (h : Computes P env e (.tuple vs) p)
    (hi : Computes P env i (.nat n) q) (hv : vs[n]? = some v) :
    Computes P env (.get s e i) v (p + q + Quote.price (.known .getInside (2 + bits n) 0)) := by
  have := computes_get (s := s) h hi
  simpa only [getEvent, hv] using this

/-- `get` beyond the last field gives none. -/
theorem computes_get_outside {P env s e i vs n p q} (h : Computes P env e (.tuple vs) p)
    (hi : Computes P env i (.nat n) q) (hv : vs.length ≤ n) :
    Computes P env (.get s e i) .none
      (p + q + Quote.price (.known .getOutside ((Value.tuple vs).h + (Value.nat n).h + 1) 0)) := by
  have := computes_get (s := s) h hi
  simpa only [getEvent, List.getElem?_eq_none hv] using this

/-- Case analysis: the subject, then what `analyse` selects: a branch or the else. -/
theorem computes_caseOf {P env s e c arms els v env' e' w p q} (h : Computes P env e v p)
    (ha : analyse env c arms els v = some (.eval env' e')) (hb : Computes P env' e' w q) :
    Computes P env (.caseOf s e c arms els) w (p + q) := by
  intro k r t
  rw [Pair.split]
  obtain ⟨t₁, h₁⟩ := h (.arms env c arms els :: k) (r + q) t
  obtain ⟨t₂, h₂⟩ := hb k r t₁
  exact ⟨t₂, reach_move rfl (h₁.trans (reach_move (by simp only [plan, ha]) h₂))⟩

/-- Case analysis of a subject outside the choice gives none, at the price of the subject. -/
theorem computes_caseOf_outside {P env s e c arms els v p} (h : Computes P env e v p)
    (ha : analyse env c arms els v = some (.ret .none)) :
    Computes P env (.caseOf s e c arms els) .none p := by
  intro k r t
  obtain ⟨t₁, h₁⟩ := h (.arms env c arms els :: k) r t
  exact ⟨t₁, reach_move rfl (h₁.trans (reach_move (by simp only [plan, ha]) (.refl _)))⟩

/-- Call of a definition with a root: the arguments, one unit of work, the body. -/
theorem computes_call {P env s f es vs d e w p q} (hs : Obtains P env es vs p)
    (hd : P.defs[f]? = some d) (hb : d.body = .plain e) (h : Computes P vs e w q) :
    Computes P env (.call s f es) w (p + callQuote.price + q) := by
  intro k r t
  rw [Pair.split]
  obtain ⟨t₁, h₁⟩ := obtains_event (s := s) (op := .call f) hs rfl k (r + q) t
  obtain ⟨t₂, h₂⟩ := h k r t₁
  exact ⟨t₂, reach_move rfl (h₁.trans (reach_move (by simp only [plan, hd, hb]) h₂))⟩

/-- Call of a definition by rules: the first rule whose head matches gives the body. -/
theorem computes_call_ruled {P env s f es vs d rs bs e w p q} (hs : Obtains P env es vs p)
    (hd : P.defs[f]? = some d) (hb : d.body = .ruled rs) (hm : firstMatch rs vs = some (bs, e))
    (h : Computes P bs e w q) :
    Computes P env (.call s f es) w (p + callQuote.price + q) := by
  intro k r t
  rw [Pair.split]
  obtain ⟨t₁, h₁⟩ := obtains_event (s := s) (op := .call f) hs rfl k (r + q) t
  obtain ⟨t₂, h₂⟩ := h k r t₁
  exact ⟨t₂, reach_move rfl (h₁.trans (reach_move (by simp only [plan, hd, hb, hm]) h₂))⟩

/-! ## Failure -/

/-- A call that no rule matches fails after it is paid. -/
theorem fails_call {P env s f es vs d rs p} (hs : Obtains P env es vs p)
    (hd : P.defs[f]? = some d) (hb : d.body = .ruled rs) (hm : firstMatch rs vs = none) :
    Fails P env (.call s f es) f vs (p + callQuote.price) := by
  intro k r t
  obtain ⟨t₁, h₁⟩ := obtains_event (s := s) (op := .call f) hs rfl k r t
  exact ⟨_, t₁, reach_move rfl h₁, by simp only [step, plan, hd, hb, hm]⟩

theorem fails_let_left {P env s a b f vs p} (h : Fails P env a f vs p) :
    Fails P env (.letIn s a b) f vs p := by
  intro k r t
  obtain ⟨c, t', h₁, h₂⟩ := h (.letBody env b :: k) r t
  exact ⟨c, t', reach_move rfl h₁, h₂⟩

theorem fails_let_right {P env s a b v f vs p q} (ha : Computes P env a v p)
    (hb : Fails P (v :: env) b f vs q) : Fails P env (.letIn s a b) f vs (p + q) := by
  intro k r t
  rw [Pair.split]
  obtain ⟨t₁, h₁⟩ := ha (.letBody env b :: k) (r + q) t
  obtain ⟨c, t₂, h₂, h₃⟩ := hb k r t₁
  exact ⟨c, t₂, reach_move rfl (h₁.trans (reach_move rfl h₂)), h₃⟩

theorem fails_subject {P env s e c arms els f vs p} (h : Fails P env e f vs p) :
    Fails P env (.caseOf s e c arms els) f vs p := by
  intro k r t
  obtain ⟨c, t', h₁, h₂⟩ := h (.arms env c arms els :: k) r t
  exact ⟨c, t', reach_move rfl h₁, h₂⟩

theorem fails_branch {P env s e c arms els v env' e' f vs p q} (h : Computes P env e v p)
    (ha : analyse env c arms els v = some (.eval env' e')) (hb : Fails P env' e' f vs q) :
    Fails P env (.caseOf s e c arms els) f vs (p + q) := by
  intro k r t
  rw [Pair.split]
  obtain ⟨t₁, h₁⟩ := h (.arms env c arms els :: k) (r + q) t
  obtain ⟨c', t₂, h₂, h₃⟩ := hb k r t₁
  exact ⟨c', t₂, reach_move rfl (h₁.trans (reach_move (by simp only [plan, ha]) h₂)), h₃⟩

/-- The forms with children, as the event they lead to. -/
def Expr.children : Expr → Option (Site × Op × List Expr)
  | .call s f es => some (s, .call f, es)
  | .tup s es => some (s, .tup, es)
  | .cas s c j e => some (s, .cas c j, [e])
  | .prim s op l r => some (s, .prim op, [l, r])
  | .len s t => some (s, .len, [t])
  | .get s t i => some (s, .get, [t, i])
  | _ => none

/-- A failing child ends every form with children: the earlier children are paid, the later ones and
the event of the form are not reached. -/
theorem fails_child {P env e₀ s op es e rest us f vs p q} (hc : e₀.children = some (s, op, es ++ e :: rest))
    (hs : Obtains P env es us p) (h : Fails P env e f vs q) : Fails P env e₀ f vs (p + q) := by
  intro k r t
  have hm : plan P (.eval env e₀) k = .move (.obtain env s op [] (es ++ e :: rest)) k := by
    cases e₀ <;> simp only [Expr.children, Option.some.injEq, Prod.mk.injEq, reduceCtorEq] at hc
    all_goals
      obtain ⟨rfl, rfl, he⟩ := hc
      simp only [plan]
      rw [he]
  rw [Pair.split]
  obtain ⟨t₁, h₁⟩ := hs s op [] (e :: rest) k (r + q) t
  obtain ⟨c, t₂, h₂, h₃⟩ := h (.child env s op ([] ++ us) rest :: k) r t₁
  exact ⟨c, t₂, reach_move hm (h₁.trans (reach_move rfl h₂)), h₃⟩

/-- A failing body fails the call. -/
theorem fails_body {P env s f es vs d e g ws p q} (hs : Obtains P env es vs p)
    (hd : P.defs[f]? = some d) (hb : d.body = .plain e) (h : Fails P vs e g ws q) :
    Fails P env (.call s f es) g ws (p + callQuote.price + q) := by
  intro k r t
  rw [Pair.split]
  obtain ⟨t₁, h₁⟩ := obtains_event (s := s) (op := .call f) hs rfl k (r + q) t
  obtain ⟨c, t₂, h₂, h₃⟩ := h k r t₁
  exact ⟨c, t₂, reach_move rfl (h₁.trans (reach_move (by simp only [plan, hd, hb]) h₂)), h₃⟩

theorem fails_body_ruled {P env s f es vs d rs bs e g ws p q} (hs : Obtains P env es vs p)
    (hd : P.defs[f]? = some d) (hb : d.body = .ruled rs) (hm : firstMatch rs vs = some (bs, e))
    (h : Fails P bs e g ws q) : Fails P env (.call s f es) g ws (p + callQuote.price + q) := by
  intro k r t
  rw [Pair.split]
  obtain ⟨t₁, h₁⟩ := obtains_event (s := s) (op := .call f) hs rfl k (r + q) t
  obtain ⟨c, t₂, h₂, h₃⟩ := h k r t₁
  exact ⟨c, t₂, reach_move rfl (h₁.trans (reach_move (by simp only [plan, hd, hb, hm]) h₂)), h₃⟩

/-! ## From the rules to runs -/

/-- If the body of the entry computes v at price p, then the program returns v on this input, its
price is p and one unit of work for the entry, and by theorem 4 every allowance that covers this price
is enough and no other is. -/
theorem program_returns {P : Program} {x v : Value} {d : Def} {e : Expr} {p : Pair}
    (hd : P.defs[P.entry]? = some d) (hb : d.body = .plain e) (h : Computes P [x] e v p) :
    Price P none x (entryQuote.price + p) ∧
    ∀ k o, Runs P none x k o → entryQuote.price + p ≤ k →
      o.result = .returned v ∧ total o.trace = entryQuote.price + p := by
  have key : ∃ o, Runs P none x (⟨0, 0⟩ + (entryQuote.price + p)) o ∧ o.result = .returned v ∧
      total o.trace = entryQuote.price + p := by
    rw [Pair.split]
    obtain ⟨t₁, h₁⟩ := reach_paid (P := P) (c := .enter x) (k := []) (b := ⟨0, 0⟩ + p) (t := [])
      (s := P.entrySite) (q := entryQuote) (c' := .transfer P.entry [x]) (k' := []) rfl
    obtain ⟨t₂, h₂⟩ := h [] ⟨0, 0⟩ t₁
    have hr : Runs P none x (⟨0, 0⟩ + p + entryQuote.price) ⟨.returned v, ⟨0, 0⟩, t₂⟩ :=
      ⟨_, h₁.trans (reach_move (by simp only [plan, hd, hb]) h₂), rfl⟩
    refine ⟨_, hr, rfl, ?_⟩
    have := account hr
    exact Pair.ext' (by simp only [Pair.add_W] at *; omega) (by simp only [Pair.add_C] at *; omega)
  obtain ⟨o₀, h₀, hr₀, ht₀⟩ := key
  refine ⟨⟨_, o₀, h₀, by rw [hr₀]; rfl, ht₀⟩, ?_⟩
  intro k o ho hk
  obtain ⟨o', h', hr', ht'⟩ := larger_allowance h₀ (by rw [hr₀]; rfl) (k' := k)
    ⟨by have := hk.1; simp only [Pair.add_W] at *; omega,
     by have := hk.2; simp only [Pair.add_C] at *; omega⟩
  obtain rfl := runs_unique ho h'
  exact ⟨by rw [hr', hr₀], by rw [ht', ht₀]⟩

/-- The same for failure: with every allowance that covers the price the run ends in this failure. -/
theorem program_fails {P : Program} {x : Value} {d : Def} {e : Expr} {f : Nat} {args : List Value}
    {p : Pair} (hd : P.defs[P.entry]? = some d) (hb : d.body = .plain e)
    (h : Fails P [x] e f args p) :
    Price P none x (entryQuote.price + p) ∧
    ∀ k o, Runs P none x k o → entryQuote.price + p ≤ k →
      o.result = .failed f args ∧ total o.trace = entryQuote.price + p := by
  have key : ∃ o, Runs P none x (⟨0, 0⟩ + (entryQuote.price + p)) o ∧ o.result = .failed f args ∧
      total o.trace = entryQuote.price + p := by
    rw [Pair.split]
    obtain ⟨t₁, h₁⟩ := reach_paid (P := P) (c := .enter x) (k := []) (b := ⟨0, 0⟩ + p) (t := [])
      (s := P.entrySite) (q := entryQuote) (c' := .transfer P.entry [x]) (k' := []) rfl
    obtain ⟨c, t₂, h₂, h₃⟩ := h [] ⟨0, 0⟩ t₁
    have hr : Runs P none x (⟨0, 0⟩ + p + entryQuote.price) ⟨.failed f args, ⟨0, 0⟩, t₂⟩ :=
      ⟨_, h₁.trans (reach_move (by simp only [plan, hd, hb]) h₂), h₃⟩
    refine ⟨_, hr, rfl, ?_⟩
    have := account hr
    exact Pair.ext' (by simp only [Pair.add_W] at *; omega) (by simp only [Pair.add_C] at *; omega)
  obtain ⟨o₀, h₀, hr₀, ht₀⟩ := key
  refine ⟨⟨_, o₀, h₀, by rw [hr₀]; rfl, ht₀⟩, ?_⟩
  intro k o ho hk
  obtain ⟨o', h', hr', ht'⟩ := larger_allowance h₀ (by rw [hr₀]; rfl) (k' := k)
    ⟨by have := hk.1; simp only [Pair.add_W] at *; omega,
     by have := hk.2; simp only [Pair.add_C] at *; omega⟩
  obtain rfl := runs_unique ho h'
  exact ⟨by rw [hr', hr₀], by rw [ht', ht₀]⟩

/-! ## From the run back to the entry's body -/

/-- The state in which the body of the entry begins: the input alone is bound, nothing waits, one unit of work is paid and the
event of the entry is the only one. -/
def bodyStart (P : Program) (x : Value) (e : Expr) (k : Pair) : Config :=
  ⟨.eval [x] e, [], ⟨k.W - 1, k.C⟩, [⟨P.entrySite, 1, .topEntry, 1, 0⟩]⟩

/-- With a unit of work and no scheduled interruption the run of a program is the run of its entry's body from `bodyStart`,
whatever its end is. -/
theorem runs_iff_body {P : Program} {x : Value} {d : Def} {e : Expr} {k : Pair} {o : Outcome}
    (hd : P.defs[P.entry]? = some d) (hb : d.body = .plain e) (hk : 1 ≤ k.W) :
    Runs P none x k o ↔ Ends P none (bodyStart P x e k) o := by
  have h₁ : step P none (start x k) = .go ⟨.transfer P.entry [x], [], ⟨k.W - 1, k.C⟩, [⟨P.entrySite, 1, .topEntry, 1, 0⟩]⟩ := by
    simp [step, start, plan, pay, visitOf, Schedule.hits, entryQuote, Quote.known, Nat.not_lt.2 hk]
  have h₂ : step P none ⟨.transfer P.entry [x], [], ⟨k.W - 1, k.C⟩, [⟨P.entrySite, 1, .topEntry, 1, 0⟩]⟩ =
      .go (bodyStart P x e k) := by simp [bodyStart, step, plan, hd, hb]
  rw [Runs, ends_iff, ends_iff, run_go h₁, run_go h₂]

/-- A run without a scheduled interruption that finished has paid the entry and gone into its body. So what a program returns, or how it fails, is decided there.
This is only the first step back from a run to the rules above; that they suffice for every finished run isn't proved. -/
theorem finished_enters_body {P : Program} {x : Value} {d : Def} {e : Expr} {k : Pair} {o : Outcome}
    (hd : P.defs[P.entry]? = some d) (hb : d.body = .plain e) (h : Runs P none x k o) (hf : o.result.finished = true) :
    1 ≤ k.W ∧ Ends P none (bodyStart P x e k) o := by
  have hk := Nat.le_trans (price_work_pos ⟨k, o, h, hf, rfl⟩) ((finishes_iff_covers ⟨k, o, h, hf, rfl⟩ k).1 ⟨o, h, hf⟩).1
  exact ⟨hk, (runs_iff_body hd hb hk).1 h⟩

/-! ## The whole behaviour of a program that returns -/

/-- On the input x the program returns v at the price p; `Behaves` says what that means for every allowance. No
interruption is scheduled. -/
abbrev Returns (P : Program) (x v : Value) (p : Pair) : Prop := Behaves P none x (.returned v) p

theorem returns_of_price {P : Program} {x v : Value} {p : Pair} (h : Price P none x p ∧
    ∀ k o, Runs P none x k o → p ≤ k → o.result = .returned v ∧ total o.trace = p) : Returns P x v p :=
  behaves_of_price h

/-- From what the body of the entry computes to the whole behaviour. -/
theorem program_returns_whole {P : Program} {x v : Value} {d : Def} {e : Expr} {p : Pair}
    (hd : P.defs[P.entry]? = some d) (hb : d.body = .plain e) (h : Computes P [x] e v p) :
    Returns P x v (entryQuote.price + p) := behaves_of_price (program_returns hd hb h)

/-- The same for failure. -/
theorem program_fails_whole {P : Program} {x : Value} {d : Def} {e : Expr} {f : Nat} {args : List Value} {p : Pair}
    (hd : P.defs[P.entry]? = some d) (hb : d.body = .plain e) (h : Fails P [x] e f args p) :
    Behaves P none x (.failed f args) (entryQuote.price + p) := behaves_of_price (program_fails hd hb h)

theorem Returns.unique {P x v v' p p'} (h : Returns P x v p) (h' : Returns P x v' p') : v = v' ∧ p = p' := by
  obtain ⟨he, hp⟩ := Behaves.unique h h'
  exact ⟨by injection he, hp⟩

/-- One computed run that returned shows the value and the price; `rfl` proves the hypothesis if n steps are enough. -/
theorem returns_of_computed {P : Program} {x v : Value} {n : Nat} {k p : Pair}
    (h : (runFor P none n (start x k)).map (fun o => (o.result, total o.trace)) = some (.returned v, p)) :
    Returns P x v p := by
  cases hr : runFor P none n (start x k) with
  | none => rw [hr] at h; cases h
  | some o =>
    rw [hr] at h
    obtain ⟨e, b, t⟩ := o
    simp only [Option.map_some, Option.some.injEq, Prod.mk.injEq] at h
    obtain ⟨rfl, rfl⟩ := h
    exact behaves_of_finished (runFor_ends hr) rfl

/-- One computed run that was refused with an allowance of p or more shows that p is not the price, whatever the value.
For a program that no allowance lets finish, this refutes any price. -/
theorem not_returns_of_cut {P : Program} {x v : Value} {n : Nat} {k p : Pair} (hk : p ≤ k)
    (h : (runFor P none n (start x k)).map (fun o => o.result.isCut) = some true) : ¬ Returns P x v p := by
  intro hr
  cases ho : runFor P none n (start x k) with
  | none => rw [ho] at h; cases h
  | some o =>
    rw [ho] at h
    simp only [Option.map_some, Option.some.injEq] at h
    exact (cut_iff_short hr.price (runFor_ends ho)).1 h hk

/-- The claim about every input at once. The inputs are the values `enc a`, for the members a of A, and there is one.
The edition lets P in with each of them (`Program.enters`: the checks of the program, of the input and of the operands),
no interruption is scheduled, and with every allowance P does what `Returns` says, with the value `f a` and the price
`p a`. Nothing is said about other inputs. What `enc`, `f` and `p` are, a reader has to look up in each use: a coding that
puts the answer beside the input leaves nothing to compute. The price adds no demand of its own (`exists_solves_iff`), so a wasteful
program solves the task too. `enters` is asked without a schedule and for the ordinary observer (linked-exact refuses more, by the
place it is told to sample), and it doesn't see two sites with one name (see `Program.admitted`). -/
def Solves {A : Type} (P : Program) (enc f : A → Value) (p : A → Pair) : Prop :=
  Nonempty A ∧ ∀ a, P.enters none (enc a) = true ∧ Returns P (enc a) (f a) (p a)

/-! ### The same claim seen from the runs -/

/-- A run under a schedule is interrupted, or it is the run without one. -/
theorem runs_without_schedule {P : Program} {σ : Schedule} {x : Value} {k : Pair} {o : Outcome} (h : Runs P σ x k o) :
    (∃ i out, o.result = .interrupted i out) ∨ Runs P none x k o := by
  cases σ with
  | none => exact .inr h
  | some i =>
    obtain ⟨c, hr, hs⟩ := h
    have hr' : Reach P none (start x k) c := by
      clear hs
      generalize start x k = c₀ at hr ⊢
      induction hr with
      | refl => exact .refl _
      | step hg _ ih =>
        refine .step ?_ ih
        unfold step at hg ⊢
        split at hg
        · exact hg
        · obtain ⟨hw, hc, rfl⟩ := pay_go hg
          simp only [pay, Schedule.hits, Bool.false_eq_true, ite_false]
          rw [ite_eq_right (by omega), ite_eq_right (by omega)]
        · cases hg
    unfold step at hs
    split at hs
    · cases hs
    · rename_i hp
      unfold pay at hs
      simp only at hs
      repeat' split at hs
      all_goals cases hs
      · exact .inl ⟨_, _, rfl⟩
      · rename_i h₁
        exact .inr ⟨c, hr', by unfold step; rw [hp]; simp only [pay, Schedule.hits, Bool.false_eq_true, ite_false, h₁, ite_true]⟩
      · rename_i h₁ h₂
        exact .inr ⟨c, hr', by unfold step; rw [hp]; simp only [pay, Schedule.hits, Bool.false_eq_true, ite_false, h₁, h₂, ite_true]⟩
      · exact .inl ⟨_, _, rfl⟩
      · exact .inl ⟨_, _, rfl⟩
    · rename_i hp
      cases hs
      exact .inr ⟨c, hr', by unfold step; rw [hp]⟩

/-- What a user meets: any allowance, any schedule. The run returns `f a` at the price `p a`, or the allowance doesn't cover that
price and the run is refused, or the host interrupted it. So it never returns another value, never fails at a call and
never gets stuck. -/
theorem Solves.any_run {A : Type} {P : Program} {enc f : A → Value} {p : A → Pair} (h : Solves P enc f p) (a : A)
    {σ : Schedule} {k : Pair} {o : Outcome} (ho : Runs P σ (enc a) k o) :
    (p a ≤ k ∧ o.result = .returned (f a) ∧ total o.trace = p a) ∨ (¬ p a ≤ k ∧ ∃ r, o.result = .cut r) ∨
      ∃ i out, o.result = .interrupted i out := by
  rcases runs_without_schedule ho with hi | ho
  · exact .inr (.inr hi)
  · obtain ⟨o', _, hu, h₁, h₂⟩ := (h.2 a).2 k
    obtain rfl := hu o ho
    by_cases hk : p a ≤ k
    · exact .inl ⟨hk, (h₁ hk).1, (h₁ hk).2.1⟩
    · obtain ⟨r, hr, _⟩ := h₂ hk
      exact .inr (.inl ⟨hk, r, hr⟩)

/-- No right program is left out, and the price adds no demand: for some p the claim holds if and only if there is an
input, every input is let in, and on each some allowance makes the program return the value. -/
theorem exists_solves_iff {A : Type} {P : Program} {enc f : A → Value} : (∃ p, Solves P enc f p) ↔
    Nonempty A ∧ ∀ a, P.enters none (enc a) = true ∧ ∃ k o, Runs P none (enc a) k o ∧ o.result = .returned (f a) := by
  constructor
  · rintro ⟨p, hA, h⟩
    refine ⟨hA, fun a => ⟨(h a).1, p a, ?_⟩⟩
    obtain ⟨o, ho, _, h₁, _⟩ := (h a).2 (p a)
    exact ⟨o, ho, (h₁ ⟨Nat.le_refl _, Nat.le_refl _⟩).1⟩
  · rintro ⟨hA, h⟩
    have h' : ∀ a, ∃ q, Returns P (enc a) (f a) q := fun a => by
      obtain ⟨_, k, o, ho, hr⟩ := h a
      have hb := behaves_of_finished ho (by rw [hr]; rfl)
      rw [hr] at hb
      exact ⟨_, hb⟩
    exact ⟨fun a => Classical.choose (h' a), hA, fun a => ⟨(h a).1, Classical.choose_spec (h' a)⟩⟩

end LoomE3
