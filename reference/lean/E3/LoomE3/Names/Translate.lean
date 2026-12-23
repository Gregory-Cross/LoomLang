import LoomE3.Names.Old
/-
From the record under the rule for names to the record under the earlier rule.

The translation reads a record and the names of the document, nothing else. It goes through the events in
their order and keeps the table of the earlier rule and, for each value formed so far, its old name.
-/
namespace LoomE3.Names

structure Trans where
  table : Table
  /-- number of a formed value, and its old name -/
  map : List (Nat × Name)
  /-- the old events, the latest first -/
  events : List NEvent

/-- The old name for a new one. Names of the document stay. -/
def Trans.name (T : Trans) : Name → Name
  | .doc d => .doc d
  | .formed k => (T.map.lookup k).getD (.formed k)

/-- The translation of one more event. -/
def Trans.add (T : Trans) (x : NEvent) : Trans :=
  let ops := x.operands.map T.name
  match x.act with
  | .formed key a =>
    let r := oldRule.form T.table (key.rename T.name)
    let map := match a with
      | .formed k => (k, r.1) :: T.map
      | .doc _ => T.map
    ⟨r.2, map, ⟨x.base, ops, .formed (key.rename T.name) r.1⟩ :: T.events⟩
  | .chose a => ⟨T.table, T.map, ⟨x.base, ops, .chose (T.name a)⟩ :: T.events⟩
  | .entered => ⟨T.table, T.map, ⟨x.base, ops, .entered⟩ :: T.events⟩

/-- The translation of the committed events (the latest first, as a state keeps them). -/
def back (D : Catalogue) : List NEvent → Trans
  | [] => ⟨D.table, [], []⟩
  | x :: t => (back D t).add x

def NEnd.rename (f : Name → Name) : NEnd → NEnd
  | .returned v => .returned (v.rename f)
  | .failed g vs => .failed g (vs.map (NValue.rename f))
  | .cut r ops => .cut r (ops.map f)
  | .interrupted i o => .interrupted i o
  | .malformed => .malformed

/-- The translation of a whole record. -/
def translate (D : Catalogue) (r : Record) : Record :=
  ⟨r.result.rename (back D r.trace).name, r.bal, (back D r.trace).events⟩

/-! ## Renaming a state -/

def NControl.rename (f : Name → Name) : NControl → NControl
  | .enter v => .enter (v.rename f)
  | .eval env e => .eval (env.map (NValue.rename f)) e
  | .obtain env s op done todo => .obtain (env.map (NValue.rename f)) s op (done.map (NValue.rename f)) todo
  | .transfer g vs => .transfer g (vs.map (NValue.rename f))
  | .ret v => .ret (v.rename f)

def NFrame.rename (f : Name → Name) : NFrame → NFrame
  | .letBody env b => .letBody (env.map (NValue.rename f)) b
  | .child env s op done todo => .child (env.map (NValue.rename f)) s op (done.map (NValue.rename f)) todo
  | .arms env c as d => .arms (env.map (NValue.rename f)) c as d

def Act.rename (f : Name → Name) : Act → Act
  | .formed k a => .formed (k.rename f) (f a)
  | .chose a => .chose (f a)
  | .entered => .entered

def Effect.rename (f : Name → Name) : Effect → Effect
  | .go a c => .go (a.rename f) (c.rename f)
  | .form w => .form (w.rename f)

def NPlan.rename (f : Name → Name) : NPlan → NPlan
  | .move c k => .move (c.rename f) (k.map (NFrame.rename f))
  | .pay s q ops e k => .pay s q (ops.map f) (e.rename f) (k.map (NFrame.rename f))
  | .halt e => .halt (e.rename f)

section
variable {D : Catalogue} {f : Name → Name} (hf : ∀ d, f (.doc d) = .doc d)
include hf

set_option linter.unusedSectionVars false in
mutual
theorem dress_rename : (v : Value) → (D.dress v).rename f = D.dress v
  | .nat _ => by simp [Catalogue.dress, NValue.rename, hf]
  | .tuple vs => by simp [Catalogue.dress, NValue.rename, hf, dressAll_rename vs]
  | .case _ _ v => by simp [Catalogue.dress, NValue.rename, hf, dress_rename v]
theorem dressAll_rename : (vs : List Value) → renameAll f (D.dressAll vs) = D.dressAll vs
  | [] => rfl
  | v :: vs => by simp [Catalogue.dressAll, renameAll, dress_rename v, dressAll_rename vs]
end

omit hf in
theorem fit_rename : (p : Pattern) → (v : NValue) → fit p (v.rename f) = (fit p v).map (List.map (NValue.rename f))
  | .var, v => by simp [fit]
  | .con0 c j, .nat _ _ => by simp [fit, NValue.rename]
  | .con0 c j, .tuple _ _ => by simp [fit, NValue.rename]
  | .con0 c j, .case _ c' j' (.nat _ _) => by simp [fit, NValue.rename]
  | .con0 c j, .case _ c' j' (.case _ _ _ _) => by simp [fit, NValue.rename]
  | .con0 c j, .case _ c' j' (.tuple _ []) => by
      simp only [fit, NValue.rename, renameAll]; split <;> rfl
  | .con0 c j, .case _ c' j' (.tuple _ (_ :: _)) => by simp [fit, NValue.rename, renameAll]
  | .con1 c j p, .nat _ _ => by simp [fit, NValue.rename]
  | .con1 c j p, .tuple _ _ => by simp [fit, NValue.rename]
  | .con1 c j p, .case _ c' j' v => by
      simp only [fit, NValue.rename]; split
      · exact fit_rename p v
      · rfl

omit hf in
theorem fitHead_rename (ps : List Pattern) (vs : List NValue) :
    nfitHead ps (vs.map (NValue.rename f)) = (nfitHead ps vs).map (List.map (NValue.rename f)) := by
  induction ps generalizing vs with
  | nil => cases vs <;> simp [nfitHead]
  | cons p ps ih =>
    cases vs with
    | nil => simp [nfitHead]
    | cons v vs =>
      simp only [nfitHead, List.map_cons, fit_rename, ih]
      cases fit p v <;> cases nfitHead ps vs <;> simp

omit hf in
theorem firstMatch_rename (rs : List LoomE3.Rule) (vs : List NValue) :
    nfirstMatch rs (vs.map (NValue.rename f)) =
      (nfirstMatch rs vs).map (fun r => (r.1.map (NValue.rename f), r.2)) := by
  induction rs with
  | nil => rfl
  | cons r rs ih =>
    simp only [nfirstMatch, fitHead_rename]
    cases nfitHead r.patterns vs <;> simp [ih]

omit hf in
theorem form_rename (w : Shape) : (Effect.form w).rename f = .form (w.rename f) := rfl

omit hf in
theorem choose_rename (v : NValue) : (Effect.choose v).rename f = .choose (v.rename f) := by
  simp [Effect.choose, Effect.rename, Act.rename, NControl.rename]

theorem primEffect_rename (op : PrimOp) (x y : NValue) :
    primEffect D op (x.rename f) (y.rename f) = (primEffect D op x y).rename f := by
  cases op <;> cases x <;> cases y <;>
    simp [primEffect, NValue.rename, choose_rename, dress_rename hf, form_rename, Shape.rename]

theorem lengthEffect_rename (t : NValue) : lengthEffect D (t.rename f) = (lengthEffect D t).rename f := by
  cases t <;> simp [lengthEffect, NValue.rename, choose_rename, dress_rename hf, form_rename, Shape.rename, renameAll_eq]

theorem getEffect_rename (t i : NValue) : getEffect D (t.rename f) (i.rename f) = (getEffect D t i).rename f := by
  cases t with
  | tuple a vs =>
    cases i with
    | nat b n =>
      simp only [getEffect, NValue.rename, renameAll_eq, List.getElem?_map]
      cases vs[n]? <;> simp [choose_rename, dress_rename hf]
    | _ => simp [getEffect, NValue.rename, choose_rename, dress_rename hf]
  | _ => simp [getEffect, NValue.rename, choose_rename, dress_rename hf]

theorem effect_rename (op : Op) (vs : List NValue) :
    effect D op (vs.map (NValue.rename f)) = (effect D op vs).map (Effect.rename f) := by
  cases op with
  | call g => simp [effect, Effect.rename, Act.rename, NControl.rename]
  | tup => simp [effect, form_rename, Shape.rename]
  | cas c j => rcases vs with _ | ⟨v, _ | ⟨w, vs⟩⟩ <;> simp [effect, form_rename, Shape.rename]
  | prim op =>
    rcases vs with _ | ⟨v, _ | ⟨w, _ | ⟨u, vs⟩⟩⟩ <;> simp [effect, primEffect_rename hf]
  | len => rcases vs with _ | ⟨v, _ | ⟨w, vs⟩⟩ <;> simp [effect, lengthEffect_rename hf]
  | get => rcases vs with _ | ⟨v, _ | ⟨w, _ | ⟨u, vs⟩⟩⟩ <;> simp [effect, getEffect_rename hf]

omit hf in
theorem map_erase_rename (vs : List NValue) : (vs.map (NValue.rename f)).map NValue.erase = vs.map NValue.erase := by
  simp [Function.comp_def]

theorem event_rename (op : Op) (vs : List NValue) :
    event D op (vs.map (NValue.rename f)) = (event D op vs).map (fun r => (r.1, r.2.rename f)) := by
  unfold event
  rw [map_erase_rename, effect_rename hf]
  cases op.event (vs.map NValue.erase) <;> cases effect D op vs <;> simp

theorem analyse_rename (env : List NValue) (c : Choice) (arms : List (Nat × Expr)) (els : Option Expr) (v : NValue) :
    nanalyse D (env.map (NValue.rename f)) c arms els (v.rename f) =
      (nanalyse D env c arms els v).map (NControl.rename f) := by
  cases v with
  | case a c' j v =>
    simp only [nanalyse, NValue.rename]
    split
    · cases findArm j arms <;> cases els <;> simp [NControl.rename]
    · simp [NControl.rename, dress_rename hf]
  | _ => simp [nanalyse, NValue.rename, NControl.rename, dress_rename hf]

/-- What comes next is the same under every renaming that keeps the names of the document: no rule of the
evaluator reads a name. -/
theorem plan_rename (P : Program) (c : NControl) (k : List NFrame) :
    nplan D P (c.rename f) (k.map (NFrame.rename f)) = (nplan D P c k).rename f := by
  cases c with
  | enter v => simp [nplan, NControl.rename, NPlan.rename, Effect.rename, Act.rename]
  | eval env e =>
    cases e with
    | loc s i =>
      simp only [nplan, NControl.rename, List.getElem?_map]
      cases env[i]? <;> simp [NPlan.rename, NEnd.rename, choose_rename]
    | lit s v => simp [nplan, NControl.rename, NPlan.rename, choose_rename, dress_rename hf]
    | _ => simp [nplan, NControl.rename, NPlan.rename, NFrame.rename]
  | obtain env s op done todo =>
    cases todo with
    | cons e es => simp [nplan, NControl.rename, NPlan.rename, NFrame.rename]
    | nil =>
      simp only [nplan, NControl.rename, event_rename hf]
      cases event D op done <;> simp [NPlan.rename, NEnd.rename, Function.comp_def]
  | transfer g vs =>
    simp only [nplan, NControl.rename]
    cases P.defs[g]? with
    | none => rfl
    | some d =>
      cases hd : d.body with
      | plain e => simp [hd, NPlan.rename, NControl.rename]
      | ruled rs =>
        simp only [hd, firstMatch_rename]
        cases nfirstMatch rs vs <;> simp [NPlan.rename, NEnd.rename, NControl.rename]
  | ret v =>
    cases k with
    | nil => simp [nplan, NControl.rename, NPlan.rename, NEnd.rename]
    | cons g k =>
      cases g with
      | arms env c as d =>
        simp only [nplan, NControl.rename, List.map_cons, NFrame.rename, analyse_rename hf]
        cases nanalyse D env c as d v <;> simp [NPlan.rename, NEnd.rename]
      | _ => simp [nplan, NControl.rename, NPlan.rename, NFrame.rename]
end

/-! ## The two runs, step for step -/

/-- The state of the run of the earlier rule that belongs to a state of the run of the edition. -/
def NConfig.toOld (D : Catalogue) (c : NConfig Nat) : NConfig Table :=
  let T := back D c.trace
  ⟨c.control.rename T.name, c.stack.map (NFrame.rename T.name), c.bal, T.events, T.table⟩

@[inherit_doc NConfig.toOld] def NOutcome.toOld (D : Catalogue) (o : NOutcome Nat) : NOutcome Table :=
  let T := back D o.trace
  ⟨o.result.rename T.name, o.bal, T.events, T.table⟩

def NNext.toOld (D : Catalogue) : NNext Nat → NNext Table
  | .go c => .go (c.toOld D)
  | .stop o => .stop (o.toOld D)

theorem back_name_doc (D : Catalogue) (t : List NEvent) (d : DocName) : (back D t).name (.doc d) = .doc d := rfl

theorem add_base (T : Trans) (x : NEvent) : (T.add x).events.map NEvent.base = x.base :: T.events.map NEvent.base := by
  unfold Trans.add; split <;> simp

/-- The translated events have the same sites, visits, rows and prices. -/
theorem back_base (D : Catalogue) (t : List NEvent) : (back D t).events.map NEvent.base = t.map NEvent.base := by
  induction t with
  | nil => rfl
  | cons x t ih => simp [back, add_base, ih]

theorem map_rename_congr {f g : Name → Name} {vs : List NValue} (h : ∀ v ∈ vs, ∀ a ∈ v.names, f a = g a) :
    vs.map (NValue.rename f) = vs.map (NValue.rename g) :=
  List.map_congr_left fun v hv => NValue.rename_congr v (h v hv)

theorem NControl.rename_congr {f g : Name → Name} {c : NControl} (h : ∀ v ∈ c.holders, ∀ a ∈ v.names, f a = g a) :
    c.rename f = c.rename g := by
  cases c with
  | enter v => simp [NControl.rename, NValue.rename_congr v (h v (by simp [NControl.holders]))]
  | eval env e => simp only [NControl.rename]; rw [map_rename_congr (vs := env) h]
  | obtain env s op done todo =>
    simp only [NControl.rename]
    rw [map_rename_congr fun v hv => h v (by simp [NControl.holders, hv]),
      map_rename_congr (vs := done) fun v hv => h v (by simp [NControl.holders, hv])]
  | transfer g vs => simp only [NControl.rename]; rw [map_rename_congr (vs := vs) h]
  | ret v => simp [NControl.rename, NValue.rename_congr v (h v (by simp [NControl.holders]))]

theorem NFrame.rename_congr {f g : Name → Name} {c : NFrame} (h : ∀ v ∈ c.holders, ∀ a ∈ v.names, f a = g a) :
    c.rename f = c.rename g := by
  cases c with
  | letBody env b => simp only [NFrame.rename]; rw [map_rename_congr (vs := env) h]
  | child env s op done todo =>
    simp only [NFrame.rename]
    rw [map_rename_congr fun v hv => h v (by simp [NFrame.holders, hv]),
      map_rename_congr (vs := done) fun v hv => h v (by simp [NFrame.holders, hv])]
  | arms env c as d => simp only [NFrame.rename]; rw [map_rename_congr (vs := env) h]

theorem add_plain {T : Trans} {x : NEvent} (h : ∀ k a, x.act ≠ .formed k a) : (T.add x).name = T.name := by
  unfold Trans.add; split
  · rename_i k a hx; exact absurd hx (h k a)
  · rfl
  · rfl

/-- After a formation the name of every value that was there is translated as before. -/
theorem add_formed_below {T : Trans} {b : Event} {ops : List Name} {key : Key} {n : Nat}
    {a : Name} (h : Below n a) : (T.add ⟨b, ops, .formed key (.formed n)⟩).name a = T.name a := by
  cases a with
  | doc d => rfl
  | formed k =>
    have : k ≠ n := by have := h k rfl; omega
    simp [Trans.add, Trans.name, List.lookup_cons, beq_eq_false_iff_ne.2 this]

theorem stack_rename_congr {f g : Name → Name} {q : Name → Prop} {k : List NFrame} (hk : ∀ f ∈ k, f.OK D (Among q))
    (h : ∀ a, q a → f a = g a) : k.map (NFrame.rename f) = k.map (NFrame.rename g) :=
  List.map_congr_left fun fr hfr => NFrame.rename_congr fun v hv a ha => h a ((hk fr hfr).1 v hv a ha)

/-- Committing under the earlier rule what the translation gives is the translation of the commit. -/
theorem commit_toOld {T : Trans} {n : Nat} {e : Effect} (b : Event) (ops : List Name)
    (hg : ∀ a c, e = .go a c → ∀ k x, a ≠ .formed k x)
    (he : e.OK D (Among (Below n))) {k : List NFrame} (hk : ∀ f ∈ k, f.OK D (Among (Below n))) :
    let r := e.commit newRule n
    let T' := T.add ⟨b, ops, r.1⟩
    let r' := (e.rename T.name).commit oldRule T.table
    r'.2.1 = r.2.1.rename T'.name ∧ r'.2.2 = T'.table ∧
      T'.events = ⟨b, ops.map T.name, r'.1⟩ :: T.events ∧
      k.map (NFrame.rename T.name) = k.map (NFrame.rename T'.name) := by
  cases e with
  | go a c =>
    have hn : ∀ i, (T.add ⟨b, ops, a⟩).name i = T.name i := fun i => by rw [add_plain (hg a c rfl)]
    have hn' : (T.add ⟨b, ops, a⟩).name = T.name := funext hn
    refine ⟨?_, ?_, ?_, ?_⟩
    · simp [Effect.commit, Effect.rename, hn']
    · cases a with
      | formed k x => exact absurd rfl (hg _ c rfl k x)
      | _ => simp [Effect.commit, Effect.rename, Trans.add]
    · cases a with
      | formed k x => exact absurd rfl (hg _ c rfl k x)
      | _ => simp [Effect.commit, Effect.rename, Trans.add, Act.rename]
    · simp [Effect.commit, hn']
  | form w =>
    have hb : ∀ a, Below n a → (T.add ⟨b, ops, .formed w.key (.formed n)⟩).name a = T.name a :=
      fun a h => add_formed_below h
    refine ⟨?_, ?_, ?_, ?_⟩
    · have hw : w.rename (T.add ⟨b, ops, .formed w.key (.formed n)⟩).name = w.rename T.name := by
        cases w with
        | nat m => rfl
        | tuple vs =>
          simp only [Shape.rename]
          rw [map_rename_congr (vs := vs) fun v hv a ha => hb a (he v hv a ha)]
        | case c j v =>
          simp only [Shape.rename]
          rw [NValue.rename_congr v fun a ha => hb a (he v (by simp [Shape.children]) a ha)]
      simp only [Effect.commit, Effect.rename, newRule, NControl.rename, Shape.named_rename, hw]
      simp [Trans.add, Trans.name, Shape.key_rename]
    · simp [Effect.commit, Effect.rename, newRule, Trans.add, Shape.key_rename]
    · simp [Effect.commit, Effect.rename, newRule, Trans.add, Shape.key_rename]
    · exact stack_rename_congr hk fun a ha => (hb a ha).symm

theorem pay_toOld {σ : Schedule} {s : Site} {q : Quote} {ops : List Name} {e : Effect} {k : List NFrame}
    {b : Pair} {t : List NEvent} {n : Nat} (hg : ∀ a c, e = .go a c → ∀ k x, a ≠ .formed k x)
    (he : e.OK D (Among (Below n))) (hk : ∀ f ∈ k, f.OK D (Among (Below n))) :
    npay oldRule σ s q (ops.map (back D t).name) (e.rename (back D t).name)
      (k.map (NFrame.rename (back D t).name)) b (back D t).events (back D t).table =
    (npay newRule σ s q ops e k b t n).toOld D := by
  unfold npay
  simp only [back_base]
  obtain ⟨h1, h2, h3, h4⟩ := commit_toOld (T := back D t)
    ⟨s, visitOf s (t.map NEvent.base), q.row, q.work, q.cons⟩ ops hg he hk
  cases σ <;> (repeat' split) <;>
    simp_all [NNext.toOld, NOutcome.toOld, NConfig.toOld, NEnd.rename, back]

/-- One step of the run of the earlier rule from the translated state is the translation of the new step. -/
theorem step_toOld {D : Catalogue} {P : Program} {σ : Schedule} {c : NConfig Nat} (hc : Fresh D c) :
    nstep oldRule D P σ (c.toOld D) = (nstep newRule D P σ c).toOld D := by
  have hok := plan_ok (P := P) (among_closed (below_doc c.names)) (fun v _ => among_dress (below_doc c.names) v) hc.1 hc.2
  unfold nstep
  simp only [NConfig.toOld]
  rw [plan_rename (back_name_doc D c.trace)]
  cases hp : nplan D P c.control c.stack with
  | move c' k => simp [NPlan.rename, NNext.toOld, NConfig.toOld]
  | pay s q ops e k =>
    rw [hp] at hok
    simp only [NPlan.rename]
    exact pay_toOld (fun a c' ha => plan_go (ha ▸ hp)) hok.1 hok.2
  | halt e => simp [NPlan.rename, NNext.toOld, NOutcome.toOld]

theorem start_toOld (D : Catalogue) (x : Value) (k : Pair) (n : Nat) :
    (nstart D n x k).toOld D = nstart D D.table x k := by
  simp only [nstart, NConfig.toOld, back, NControl.rename, List.map_nil]
  rw [dress_rename fun _ => rfl]

theorem run_toOld {D : Catalogue} {P : Program} {σ : Schedule} {c : NConfig Nat} (hc : Fresh D c) :
    nrun oldRule D P σ (c.toOld D) = (nrun newRule D P σ c).toOld D := by
  match h : nstep newRule D P σ c with
  | .stop o => rw [nrun_stop h, nrun_stop]; rw [step_toOld hc, h]; rfl
  | .go c' =>
    have h' : nstep oldRule D P σ (c.toOld D) = .go (c'.toOld D) := by rw [step_toOld hc, h]; rfl
    rw [nrun_go h, nrun_go h']; exact run_toOld (fresh_step hc h)
termination_by (c.erase.bal.W, measureOf P c.erase.control c.erase.stack)
decreasing_by exact step_down (nstep_go (by assumption))

theorem after_toOld {D : Catalogue} {P : Program} {σ : Schedule} (n : Nat) {c : NConfig Nat} (hc : Fresh D c) :
    after oldRule D P σ n (c.toOld D) = (after newRule D P σ n c).map (NConfig.toOld D) := by
  induction n generalizing c with
  | zero => rfl
  | succ n ih =>
    simp only [after, step_toOld hc]
    cases h : nstep newRule D P σ c with
    | go c' => simp only [NNext.toOld]; exact ih (fresh_step hc h)
    | stop o => simp [NNext.toOld]

end LoomE3.Names
