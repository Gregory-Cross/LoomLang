import LoomE4.Rules
/-
What a definition returns, without prices: from any run back to the runs of its parts.

`P.value f vs` is what the call of definition f of P on the values vs returns, or `none` if it returns nothing.
Three theorems, for every program P:

* `value_plain`, `value_ruled`: `P.value` satisfies the equation that the body of the definition writes down. `ev` reads the body;
  `simp` turns the equation into an ordinary one between functions on numbers and values.
* `value_of_run`: if a run returned v, whatever its allowance and its schedule, then the entry's value on this input is v.
* `returns_of_value`: if the entry's value is v, then the program returns v at some price.

So a proof about answers can be done on `P.value` alone, and holds for all runs, right inputs or wrong ones. What is lost is the price
(it exists, but no formula comes out) and every run that doesn't return: refused, interrupted, or stopped at a call that no rule matches.
The equations alone don't fix `P.value` where a definition calls itself without end; a proof needs its own argument that the calls end.
-/
namespace LoomE4

/-! ## The value of an expression -/

mutual
/-- The value of e in env, if `call f vs` says what the call of f on vs returns. -/
def ev (call : Nat → List Value → Option Value) (env : List Value) : Expr → Option Value
  | .loc _ i => env[i]?
  | .lit _ v => some v
  | .letIn _ a b => (ev call env a).bind fun v => ev call (v :: env) b
  | .call _ f es => (evs call env es).bind (call f)
  | .tup _ es => (evs call env es).bind fun vs => some (.tuple vs)
  | .cas _ c j e => (ev call env e).bind fun v => some (.case c j v)
  | .prim _ op l r => (ev call env l).bind fun x => (ev call env r).bind fun y => some (primEvent op x y).2
  | .len _ t => (ev call env t).bind fun v => some (lengthEvent v).2
  | .get _ t i => (ev call env t).bind fun x => (ev call env i).bind fun y => some (getEvent x y).2
  | .caseOf _ e c arms els => (ev call env e).bind fun
    | .case c' j v => if c' = c then evArms call env v j (evElse call env els) arms else some .none
    | _ => some .none
/-- The values of several expressions, in order. -/
def evs (call : Nat → List Value → Option Value) (env : List Value) : List Expr → Option (List Value)
  | [] => some []
  | e :: es => (ev call env e).bind fun v => (evs call env es).bind fun vs => some (v :: vs)
/-- The branch with number j, its binder holding v, or `other`. -/
def evArms (call : Nat → List Value → Option Value) (env : List Value) (v : Value) (j : Nat) (other : Option Value) :
    List (Nat × Expr) → Option Value
  | [] => other
  | (i, e) :: rest => if i = j then ev call (v :: env) e else evArms call env v j other rest
/-- The else, if there is one. -/
def evElse (call : Nat → List Value → Option Value) (env : List Value) : Option Expr → Option Value
  | none => none
  | some e => ev call env e
end

/-! ## Derivations

`Gives P c v`: the control c comes to the value v. One constructor for each way in which `plan` goes on; allowance and price are
left out. -/

inductive Gives (P : Program) : Control → Value → Prop where
  | ret {v} : Gives P (.ret v) v
  | enter {x v} : Gives P (.transfer P.entry [x]) v → Gives P (.enter x) v
  | loc {env s i v} : env[i]? = some v → Gives P (.eval env (.loc s i)) v
  | lit {env s v} : Gives P (.eval env (.lit s v)) v
  | letIn {env s a b w v} : Gives P (.eval env a) w → Gives P (.eval (w :: env) b) v → Gives P (.eval env (.letIn s a b)) v
  | call {env s f es v} : Gives P (.obtain env s (.call f) [] es) v → Gives P (.eval env (.call s f es)) v
  | tup {env s es v} : Gives P (.obtain env s .tup [] es) v → Gives P (.eval env (.tup s es)) v
  | cas {env s c j e v} : Gives P (.obtain env s (.cas c j) [] [e]) v → Gives P (.eval env (.cas s c j e)) v
  | prim {env s op l r v} : Gives P (.obtain env s (.prim op) [] [l, r]) v → Gives P (.eval env (.prim s op l r)) v
  | len {env s t v} : Gives P (.obtain env s .len [] [t]) v → Gives P (.eval env (.len s t)) v
  | get {env s t i v} : Gives P (.obtain env s .get [] [t, i]) v → Gives P (.eval env (.get s t i)) v
  | caseOf {env s e c arms els w next v} : Gives P (.eval env e) w → analyse env c arms els w = some next → Gives P next v →
      Gives P (.eval env (.caseOf s e c arms els)) v
  | child {env s op done e es w v} : Gives P (.eval env e) w → Gives P (.obtain env s op (done ++ [w]) es) v →
      Gives P (.obtain env s op done (e :: es)) v
  | event {env s op done q c v} : op.event done = some (q, c) → Gives P c v → Gives P (.obtain env s op done []) v
  | plain {f vs d e v} : P.defs[f]? = some d → d.body = .plain e → Gives P (.eval vs e) v → Gives P (.transfer f vs) v
  | ruled {f vs d rs bs e v} : P.defs[f]? = some d → d.body = .ruled rs → firstMatch rs vs = some (bs, e) →
      Gives P (.eval bs e) v → Gives P (.transfer f vs) v

theorem Gives.unique {P c v w} (h : Gives P c v) (h' : Gives P c w) : v = w := by
  induction h generalizing w <;> cases h' <;> grind

/-! ### From a run to a derivation -/

/-- What the waiting frames make of the value x in the end. -/
def Through (P : Program) : List Frame → Value → Value → Prop
  | [], x, v => x = v
  | f :: k, x, v => ∃ c w, plan P (.ret x) [f] = .move c [] ∧ Gives P c w ∧ Through P k w v

def Answer (P : Program) (c : Control) (k : List Frame) (v : Value) : Prop := ∃ w, Gives P c w ∧ Through P k w v

theorem back_move {P c k c' k' v} (h : plan P c k = .move c' k') (a : Answer P c' k' v) : Answer P c k v := by
  obtain ⟨w, hw, hs⟩ := a
  cases c with
  | enter x => simp [plan] at h
  | eval env e =>
    cases e <;> simp only [plan] at h
    case loc => split at h <;> contradiction
    case lit => contradiction
    case letIn => cases h; obtain ⟨_, z, hb, hz, hk⟩ := hs; cases hb; exact ⟨z, .letIn hw hz, hk⟩
    case caseOf =>
      cases h; obtain ⟨_, z, hb, hz, hk⟩ := hs
      simp only [plan] at hb
      split at hb
      · rename_i ha; cases hb; exact ⟨z, .caseOf hw ha hz, hk⟩
      · contradiction
    all_goals cases h; exact ⟨w, by constructor; exact hw, hs⟩
  | obtain env s op done todo =>
    cases todo with
    | nil => simp only [plan] at h; split at h <;> contradiction
    | cons e es => cases h; obtain ⟨_, z, hb, hz, hk⟩ := hs; cases hb; exact ⟨z, .child hw hz, hk⟩
  | transfer f vs =>
    simp only [plan] at h
    repeat' split at h
    all_goals try contradiction
    · cases h; exact ⟨w, .plain (by assumption) (by assumption) hw, hs⟩
    · cases h; exact ⟨w, .ruled (by assumption) (by assumption) (by assumption) hw, hs⟩
  | ret x =>
    cases k with
    | nil => contradiction
    | cons f fs =>
      refine ⟨x, .ret, c', w, ?_, ?_, ?_⟩ <;> cases f <;> simp only [plan] at h ⊢ <;> try split at h
      all_goals first | contradiction | (cases h; first | rfl | assumption | simp_all)

theorem back_pay {P c k s q c' k' v} (h : plan P c k = .pay s q c' k') (a : Answer P c' k' v) : Answer P c k v := by
  obtain ⟨w, hw, hs⟩ := a
  cases c with
  | enter x => cases h; exact ⟨w, .enter hw, hs⟩
  | eval env e =>
    cases e <;> simp only [plan] at h
    case loc =>
      split at h
      · cases h; cases hw; exact ⟨_, .loc (by assumption), hs⟩
      · contradiction
    case lit => cases h; cases hw; exact ⟨_, .lit, hs⟩
    all_goals contradiction
  | obtain env s op done todo =>
    cases todo with
    | nil =>
      simp only [plan] at h
      split at h
      · cases h; exact ⟨w, .event (by assumption) hw, hs⟩
      · contradiction
    | cons => contradiction
  | transfer f vs => simp only [plan] at h; repeat' split at h
                     all_goals contradiction
  | ret x =>
    cases k with
    | nil => contradiction
    | cons f fs => cases f <;> simp only [plan] at h <;> first | contradiction | (split at h <;> contradiction)

theorem back_halt {P c k v} (h : plan P c k = .halt (.returned v)) : Answer P c k v := by
  unfold plan at h
  split at h
  all_goals repeat' split at h
  all_goals first | contradiction | (cases h; done) | (cases h; exact ⟨_, .ret, rfl⟩)

theorem back_reach {P σ c c' v} (h : Reach P σ c c') (a : Answer P c'.control c'.stack v) : Answer P c.control c.stack v := by
  induction h with
  | refl => exact a
  | step hs _ ih =>
    have a := ih a
    unfold step at hs
    split at hs
    · rename_i hp; cases hs; exact back_move hp a
    · rename_i hp; obtain ⟨_, _, rfl⟩ := pay_go hs; exact back_pay hp a
    · contradiction

theorem gives_of_run {P σ x k o v} (h : Runs P σ x k o) (hv : o.result = .returned v) : Gives P (.enter x) v := by
  obtain ⟨c, hr, hs⟩ := h
  have a : Answer P c.control c.stack v := by
    unfold step at hs
    split at hs
    · contradiction
    · unfold pay at hs; simp only at hs; repeat' split at hs
      all_goals cases hs <;> contradiction
    · rename_i hp; cases hs; exact back_halt (hv ▸ hp)
  obtain ⟨w, hw, rfl⟩ := back_reach hr a
  exact hw

/-! ### From a derivation to a run -/

theorem Gives.reach {P c v} (h : Gives P c v) : ∃ p : Pair, ∀ k b t, ∃ t', Reach P none ⟨c, k, b + p, t⟩ ⟨.ret v, k, b, t'⟩ := by
  have paid {c c' v s q} (hp : ∀ k, plan P c k = .pay s q c' k)
      (h : ∃ p : Pair, ∀ k b t, ∃ t', Reach P none ⟨c', k, b + p, t⟩ ⟨.ret v, k, b, t'⟩) :
      ∃ p : Pair, ∀ k b t, ∃ t', Reach P none ⟨c, k, b + p, t⟩ ⟨.ret v, k, b, t'⟩ := by
    obtain ⟨p, h⟩ := h
    refine ⟨q.price + p, fun k b t => ?_⟩
    obtain ⟨t₁, h₁⟩ := reach_paid (b := b + p) (t := t) (hp k)
    obtain ⟨t₂, h₂⟩ := h k b t₁
    exact ⟨t₂, by rw [Pair.split]; exact h₁.trans h₂⟩
  have moved {c c' v} (hp : ∀ k, plan P c k = .move c' k)
      (h : ∃ p : Pair, ∀ k b t, ∃ t', Reach P none ⟨c', k, b + p, t⟩ ⟨.ret v, k, b, t'⟩) :
      ∃ p : Pair, ∀ k b t, ∃ t', Reach P none ⟨c, k, b + p, t⟩ ⟨.ret v, k, b, t'⟩ := by
    obtain ⟨p, h⟩ := h
    exact ⟨p, fun k b t => (h k b t).imp fun _ h => reach_move (hp k) h⟩
  have two {c c₁ c₂ f w v} (hp : ∀ k, plan P c k = .move c₁ (f :: k)) (hf : ∀ k, plan P (.ret w) (f :: k) = .move c₂ k)
      (h₁ : ∃ p : Pair, ∀ k b t, ∃ t', Reach P none ⟨c₁, k, b + p, t⟩ ⟨.ret w, k, b, t'⟩)
      (h₂ : ∃ p : Pair, ∀ k b t, ∃ t', Reach P none ⟨c₂, k, b + p, t⟩ ⟨.ret v, k, b, t'⟩) :
      ∃ p : Pair, ∀ k b t, ∃ t', Reach P none ⟨c, k, b + p, t⟩ ⟨.ret v, k, b, t'⟩ := by
    obtain ⟨p, h₁⟩ := h₁
    obtain ⟨q, h₂⟩ := h₂
    refine ⟨p + q, fun k b t => ?_⟩
    obtain ⟨t₁, r₁⟩ := h₁ (f :: k) (b + q) t
    obtain ⟨t₂, r₂⟩ := h₂ k b t₁
    exact ⟨t₂, by rw [Pair.split]; exact reach_move (hp k) (r₁.trans (reach_move (hf k) r₂))⟩
  have here {v} : ∃ p : Pair, ∀ k b t, ∃ t', Reach P none ⟨.ret v, k, b + p, t⟩ ⟨.ret v, k, b, t'⟩ :=
    ⟨⟨0, 0⟩, fun _ _ t => ⟨t, .refl _⟩⟩
  induction h with
  | ret => exact here
  | enter _ ih => exact paid (fun _ => rfl) ih
  | loc h => exact paid (s := _) (q := localQuote) (fun _ => by simp only [plan, h]; rfl) here
  | lit => exact paid (fun _ => rfl) here
  | letIn _ _ ih₁ ih₂ => exact two (fun _ => rfl) (fun _ => rfl) ih₁ ih₂
  | caseOf _ ha _ ih₁ ih₂ => exact two (fun _ => rfl) (fun _ => by simp only [plan, ha]) ih₁ ih₂
  | child _ _ ih₁ ih₂ => exact two (fun _ => rfl) (fun _ => rfl) ih₁ ih₂
  | @event _ _ _ _ q _ _ h _ ih => exact paid (q := q) (fun _ => by simp only [plan, h]; rfl) ih
  | plain hd hb _ ih => exact moved (fun _ => by simp only [plan, hd, hb]) ih
  | ruled hd hb hm _ ih => exact moved (fun _ => by simp only [plan, hd, hb, hm]) ih
  | _ => exact moved (fun _ => rfl) (by assumption)

/-! ### Derivations and `ev` are the same -/

theorem gives_ret {P w v} : Gives P (.ret w) v ↔ w = v := ⟨fun h => by cases h; rfl, fun h => h ▸ .ret⟩

theorem gives_event {P env s op vs v} : Gives P (.obtain env s op vs []) v ↔ ∃ r, op.priced vs = some r ∧ Gives P r.2 v := by
  constructor
  · intro h
    cases h with
    | event h h' =>
      unfold Op.event at h
      cases hp : op.priced vs with
      | none => rw [hp] at h; cases h
      | some r => rw [hp] at h; cases h; exact ⟨r, rfl, h'⟩
  · rintro ⟨r, h, h'⟩
    exact .event (by unfold Op.event; rw [h]; rfl) h'

theorem gives_one {P env s op e v} : Gives P (.obtain env s op [] [e]) v ↔
    ∃ x, Gives P (.eval env e) x ∧ ∃ r, op.priced [x] = some r ∧ Gives P r.2 v :=
  ⟨fun h => by cases h with | child h h' => exact ⟨_, h, gives_event.1 h'⟩, fun ⟨_, h, h'⟩ => .child h (gives_event.2 h')⟩

theorem gives_two {P env s op e e' v} : Gives P (.obtain env s op [] [e, e']) v ↔
    ∃ x, Gives P (.eval env e) x ∧ ∃ y, Gives P (.eval env e') y ∧ ∃ r, op.priced [x, y] = some r ∧ Gives P r.2 v :=
  ⟨fun h => by cases h with | child h h' => cases h' with | child h' h'' => exact ⟨_, h, _, h', gives_event.1 h''⟩,
    fun ⟨_, h, _, h', h''⟩ => .child h (.child h' (gives_event.2 h''))⟩

/-- `call` says rightly what the calls of P return. -/
def Right (P : Program) (call : Nat → List Value → Option Value) : Prop :=
  ∀ f vs v, call f vs = some v ↔ Gives P (.transfer f vs) v

mutual
theorem ev_gives {P call} (hc : Right P call) (env : List Value) : (e : Expr) → (v : Value) → (ev call env e = some v ↔ Gives P (.eval env e) v)
  | .loc s i, v => by
    simp only [ev]; exact ⟨.loc, fun h => by cases h; assumption⟩
  | .lit s w, v => by
    simp only [ev, Option.some.injEq]; exact ⟨fun h => h ▸ .lit, fun h => by cases h; rfl⟩
  | .letIn s a b, v => by
    simp only [ev, Option.bind_eq_some_iff]
    exact ⟨fun ⟨w, h, h'⟩ => .letIn ((ev_gives hc env a w).1 h) ((ev_gives hc (w :: env) b v).1 h'),
      fun h => by cases h with | letIn h h' => exact ⟨_, (ev_gives hc env a _).2 h, (ev_gives hc _ b v).2 h'⟩⟩
  | .call s f es, v => by
    simp only [ev, Option.bind_eq_some_iff, hc _ _ _]
    refine .trans ?_ ⟨.call, fun h => by cases h; assumption⟩
    simp [evs_gives hc env es, Op.priced]
  | .tup s es, v => by
    simp only [ev, Option.bind_eq_some_iff]
    refine .trans ?_ ⟨.tup, fun h => by cases h; assumption⟩
    simp [evs_gives hc env es, Op.priced, gives_ret]
  | .cas s c j e, v => by
    simp only [ev, Option.bind_eq_some_iff]
    refine .trans ?_ ⟨.cas, fun h => by cases h; assumption⟩
    simp [gives_one, ← ev_gives hc env e, Op.priced, gives_ret]
  | .prim s op l r, v => by
    simp only [ev, Option.bind_eq_some_iff]
    refine .trans ?_ ⟨.prim, fun h => by cases h; assumption⟩
    simp [gives_two, ← ev_gives hc env l, ← ev_gives hc env r, Op.priced, gives_ret]
  | .len s t, v => by
    simp only [ev, Option.bind_eq_some_iff]
    refine .trans ?_ ⟨.len, fun h => by cases h; assumption⟩
    simp [gives_one, ← ev_gives hc env t, Op.priced, gives_ret]
  | .get s t i, v => by
    simp only [ev, Option.bind_eq_some_iff]
    refine .trans ?_ ⟨.get, fun h => by cases h; assumption⟩
    simp [gives_two, ← ev_gives hc env t, ← ev_gives hc env i, Op.priced, gives_ret]
  | .caseOf s e c arms els, v => by
    simp only [ev, Option.bind_eq_some_iff]
    have key : ∀ w, (match w with
        | .case c' j v => if c' = c then evArms call env v j (evElse call env els) arms else some .none
        | _ => some .none) = some v ↔ ∃ next, analyse env c arms els w = some next ∧ Gives P next v := by
      intro w
      cases w with
      | «case» c' j x =>
        simp only [analyse]
        split
        · rw [evArms_gives hc env x j _ arms v]
          cases hf : findArm j arms with
          | some b => simp
          | none =>
            cases els with
            | none => simp [evElse]
            | some e => simp [evElse, ev_gives hc env e v]
        · simp [gives_ret]
      | _ => simp [analyse, gives_ret]
    simp only [key]
    exact ⟨fun ⟨w, h, n, h₁, h₂⟩ => .caseOf ((ev_gives hc env e w).1 h) h₁ h₂,
      fun h => by cases h with | caseOf h h₁ h₂ => exact ⟨_, (ev_gives hc env e _).2 h, _, h₁, h₂⟩⟩
theorem evs_gives {P call} (hc : Right P call) (env : List Value) : (es : List Expr) → {s : Site} → {op : Op} → {done : List Value} → {v : Value} →
    (Gives P (.obtain env s op done es) v ↔
      ∃ vs, evs call env es = some vs ∧ ∃ r, op.priced (done ++ vs) = some r ∧ Gives P r.2 v)
  | [], s, op, done, v => by
    simp only [evs, Option.some.injEq, exists_eq_left', List.append_nil]
    exact gives_event
  | e :: es, s, op, done, v => by
    simp only [evs, Option.bind_eq_some_iff]
    constructor
    · intro h
      cases h with
      | child h h' =>
        obtain ⟨vs, hv, r⟩ := (evs_gives hc env es).1 h'
        exact ⟨_, ⟨_, (ev_gives hc env e _).2 h, vs, hv, rfl⟩, by simpa using r⟩
    · rintro ⟨_, ⟨w, h, vs, hv, ⟨⟩⟩, r⟩
      exact .child ((ev_gives hc env e w).1 h) ((evs_gives hc env es).2 ⟨vs, hv, by simpa using r⟩)
theorem evArms_gives {P call} (hc : Right P call) (env : List Value) (x : Value) (j : Nat) (other : Option Value) : (arms : List (Nat × Expr)) → (v : Value) →
    (evArms call env x j other arms = some v ↔ match findArm j arms with
      | some b => Gives P (.eval (x :: env) b) v
      | none => other = some v)
  | [], v => by simp [evArms, findArm]
  | (i, b) :: rest, v => by
    simp only [evArms, findArm]
    split
    · exact ev_gives hc (x :: env) b v
    · exact evArms_gives hc env x j other rest v
end

/-! ## The value of a call, and the equations it satisfies -/

open Classical in
/-- What the call of definition f of P on the values vs returns. -/
noncomputable def Program.value (P : Program) (f : Nat) (vs : List Value) : Option Value :=
  if h : ∃ v, Gives P (.transfer f vs) v then some h.choose else none

theorem value_iff {P : Program} {f vs v} : P.value f vs = some v ↔ Gives P (.transfer f vs) v := by
  unfold Program.value
  split
  · rename_i h; rw [Option.some.injEq]; exact ⟨fun e => e ▸ h.choose_spec, fun h' => h.choose_spec.unique h'⟩
  · rename_i h; exact ⟨nofun, fun h' => absurd ⟨v, h'⟩ h⟩

/-- The equation of a definition with a root. -/
theorem value_plain {P : Program} {f vs d e} (hd : P.defs[f]? = some d) (hb : d.body = .plain e) :
    P.value f vs = ev P.value vs e := by
  ext v
  rw [value_iff, ev_gives (fun _ _ _ => value_iff) vs e v]
  refine ⟨fun h => ?_, .plain hd hb⟩
  cases h with
  | plain hd' hb' h => rw [hd] at hd'; cases hd'; rw [hb] at hb'; cases hb'; exact h
  | ruled hd' hb' => rw [hd] at hd'; cases hd'; rw [hb] at hb'; cases hb'

/-- The equation of a definition by rules. -/
theorem value_ruled {P : Program} {f vs d rs} (hd : P.defs[f]? = some d) (hb : d.body = .ruled rs) :
    P.value f vs = (firstMatch rs vs).bind fun r => ev P.value r.1 r.2 := by
  ext v
  simp only [value_iff, Option.bind_eq_some_iff, ev_gives (fun _ _ _ => value_iff)]
  constructor
  · intro h
    cases h with
    | plain hd' hb' => rw [hd] at hd'; cases hd'; rw [hb] at hb'; cases hb'
    | ruled hd' hb' hm h => rw [hd] at hd'; cases hd'; rw [hb] at hb'; cases hb'; exact ⟨_, hm, h⟩
  · rintro ⟨⟨bs, e⟩, hm, h⟩; exact .ruled hd hb hm h

/-! ## Runs and values -/

/-- Any run that returned, whatever the input, the allowance and the schedule: the value is that of the entry. -/
theorem value_of_run {P σ x k o v} (h : Runs P σ x k o) (hv : o.result = .returned v) : P.value P.entry [x] = some v :=
  value_iff.2 (by cases gives_of_run h hv; assumption)

/-- If the entry has a value, then the program returns it, at some price, whenever the allowance covers that price. -/
theorem returns_of_value {P x v} (h : P.value P.entry [x] = some v) : ∃ p, Returns P x v p := by
  obtain ⟨p, h⟩ := (Gives.enter (value_iff.1 h)).reach
  obtain ⟨t, h⟩ := h [] ⟨0, 0⟩ []
  have h : Runs P none x (⟨0, 0⟩ + p) ⟨.returned v, ⟨0, 0⟩, t⟩ := ⟨_, h, rfl⟩
  exact ⟨_, behaves_of_finished h rfl⟩

/-- Both together. -/
theorem value_iff_run {P : Program} {x v} : P.value P.entry [x] = some v ↔ ∃ σ k o, Runs P σ x k o ∧ o.result = .returned v := by
  constructor
  · intro h
    obtain ⟨p, h⟩ := returns_of_value h
    obtain ⟨o, ho, _, h, _⟩ := h p
    exact ⟨none, p, o, ho, (h ⟨Nat.le_refl _, Nat.le_refl _⟩).1⟩
  · rintro ⟨σ, k, o, h, hv⟩; exact value_of_run h hv

end LoomE4
