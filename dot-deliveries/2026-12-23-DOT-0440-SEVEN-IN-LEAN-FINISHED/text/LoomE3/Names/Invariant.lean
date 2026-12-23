import LoomE3.Names.Run
/-
Who holds a value in a state, and the one lemma behind everything that is kept from step to step: a
property of values that passes to parts, and that the values of the document have, holds for all that a
step leads to if it held for all that was held before.
-/
namespace LoomE3.Names

/-! ## The literals of a program -/

mutual
def lits : Expr → List Value
  | .loc _ _ => []
  | .lit _ v => [v]
  | .letIn _ a b => lits a ++ lits b
  | .call _ _ es => litsAll es
  | .tup _ es => litsAll es
  | .cas _ _ _ e => lits e
  | .caseOf _ e _ arms els => lits e ++ (litsArms arms ++ litsOpt els)
  | .prim _ _ l r => lits l ++ lits r
  | .len _ t => lits t
  | .get _ t i => lits t ++ lits i
def litsAll : List Expr → List Value
  | [] => []
  | e :: es => lits e ++ litsAll es
def litsArms : List (Nat × Expr) → List Value
  | [] => []
  | (_, e) :: es => lits e ++ litsArms es
def litsOpt : Option Expr → List Value
  | none => []
  | some e => lits e
end

def bodyLits : Body → List Value
  | .plain e => lits e
  | .ruled rs => rs.flatMap fun r => lits r.body

/-- Every literal that a program writes. -/
def programLits (P : Program) : List Value := P.defs.flatMap fun d => bodyLits d.body

theorem litsArms_find {j : Nat} {arms : List (Nat × Expr)} {e : Expr} (h : findArm j arms = some e) :
    ∀ v ∈ lits e, v ∈ litsArms arms := by
  induction arms with
  | nil => simp [findArm] at h
  | cons a rest ih =>
    obtain ⟨i, e'⟩ := a
    simp only [findArm] at h
    intro v hv
    split at h
    · cases h; simp [litsArms, hv]
    · simp [litsArms, ih h v hv]

/-! ## Holders

SOURCE docs/spec/evaluator/OWNERSHIP.md: "A value's *holder* is the activation that last received it."
Here a holder is a place of the state from which a value is reached: a binding, an obtained operand, an
argument on its way into a body, or the value handed on. -/

def NControl.holders : NControl → List NValue
  | .enter v => [v]
  | .eval env _ => env
  | .obtain env _ _ done _ => env ++ done
  | .transfer _ vs => vs
  | .ret v => [v]

def NFrame.holders : NFrame → List NValue
  | .letBody env _ => env
  | .child env _ _ done _ => env ++ done
  | .arms env _ _ _ => env

def NControl.lits : NControl → List Value
  | .eval _ e => Names.lits e
  | .obtain _ _ _ _ todo => litsAll todo
  | _ => []

def NFrame.lits : NFrame → List Value
  | .letBody _ b => Names.lits b
  | .child _ _ _ _ todo => litsAll todo
  | .arms _ _ as d => litsArms as ++ litsOpt d

def NEnd.holders : NEnd → List NValue
  | .returned v => [v]
  | .failed _ vs => vs
  | _ => []

/-- All values held in a state, the waiting frames included. -/
def NConfig.holders {S : Type} (c : NConfig S) : List NValue :=
  c.control.holders ++ c.stack.flatMap NFrame.holders

/-- A property of values that passes to parts and that the two constants of the document have. -/
structure Closed (D : Catalogue) (p : NValue → Prop) : Prop where
  tuple : ∀ {a vs}, p (.tuple a vs) → ∀ v ∈ vs, p v
  case : ∀ {a c j v}, p (.case a c j v) → p v
  empty : p (D.dress .empty)
  none : p (D.dress .none)

/-- Everything held has the property, and so has every literal that may still be read. -/
def NControl.OK (D : Catalogue) (p : NValue → Prop) (c : NControl) : Prop :=
  (∀ v ∈ c.holders, p v) ∧ ∀ v ∈ c.lits, p (D.dress v)

@[inherit_doc NControl.OK] def NFrame.OK (D : Catalogue) (p : NValue → Prop) (f : NFrame) : Prop :=
  (∀ v ∈ f.holders, p v) ∧ ∀ v ∈ f.lits, p (D.dress v)

def Effect.OK (D : Catalogue) (p : NValue → Prop) : Effect → Prop
  | .go _ c => c.OK D p
  | .form w => ∀ v ∈ w.children, p v

def NPlan.OK (D : Catalogue) (p : NValue → Prop) : NPlan → Prop
  | .move c k => c.OK D p ∧ ∀ f ∈ k, f.OK D p
  | .pay _ _ _ e k => e.OK D p ∧ ∀ f ∈ k, f.OK D p
  | .halt e => ∀ v ∈ e.holders, p v

variable {D : Catalogue} {P : Program} {p : NValue → Prop}

theorem fit_ok (hp : Closed D p) : (q : Pattern) → (v : NValue) → (bs : List NValue) →
    fit q v = some bs → p v → ∀ b ∈ bs, p b
  | .var, v, bs, h, hv => by simp [fit] at h; subst h; simpa using hv
  | .con0 c j, v, bs, h, hv => by
      unfold fit at h; split at h <;> simp_all
  | .con1 c j q, .case a c' j' v, bs, h, hv => by
      simp only [fit] at h; split at h
      · exact fit_ok hp q v bs h (hp.case hv)
      · simp at h
  | .con1 c j q, .nat .., bs, h, hv => by simp [fit] at h
  | .con1 c j q, .tuple .., bs, h, hv => by simp [fit] at h

theorem fitHead_ok (hp : Closed D p) (ps : List Pattern) (vs bs : List NValue)
    (h : nfitHead ps vs = some bs) (hv : ∀ v ∈ vs, p v) : ∀ b ∈ bs, p b := by
  induction ps generalizing vs bs with
  | nil => cases vs <;> simp [nfitHead] at h; subst h; simp
  | cons q ps ih =>
    cases vs with
    | nil => simp [nfitHead] at h
    | cons v vs =>
      simp only [nfitHead] at h
      split at h
      · rename_i b1 b2 h1 h2
        simp only [Option.some.injEq] at h; subst h
        intro b hb
        rcases List.mem_append.1 hb with hb | hb
        · exact fit_ok hp q v b1 h1 (hv v (by simp)) b hb
        · exact ih vs b2 h2 (fun v hv' => hv v (by simp [hv'])) b hb
      · simp at h

theorem firstMatch_ok (hp : Closed D p) (rs : List LoomE3.Rule) (vs bs : List NValue) (e : Expr)
    (h : nfirstMatch rs vs = some (bs, e)) (hv : ∀ v ∈ vs, p v) :
    (∀ b ∈ bs, p b) ∧ ∃ r ∈ rs, r.body = e := by
  induction rs with
  | nil => simp [nfirstMatch] at h
  | cons r rs ih =>
    simp only [nfirstMatch] at h
    split at h
    · rename_i cs hc
      simp only [Option.some.injEq, Prod.mk.injEq] at h; obtain ⟨rfl, rfl⟩ := h
      exact ⟨fitHead_ok hp _ _ _ hc hv, r, by simp, rfl⟩
    · obtain ⟨h1, r', hr', he⟩ := ih h
      exact ⟨h1, r', by simp [hr'], he⟩

theorem choose_ok {v : NValue} (h : p v) : (Effect.choose v).OK D p := by
  simpa [Effect.choose, Effect.OK, NControl.OK, NControl.holders, NControl.lits] using h

theorem effect_ok (hp : Closed D p) {op : Op} {vs : List NValue} {e : Effect} (h : effect D op vs = some e)
    (hv : ∀ v ∈ vs, p v) : e.OK D p := by
  unfold effect at h
  split at h <;> simp only [Option.some.injEq, reduceCtorEq] at h <;> subst h
  · exact ⟨hv, by simp [NControl.lits]⟩
  · exact hv
  · exact hv
  · unfold primEffect; split
    · simp [Effect.OK, Shape.children]
    · simp [Effect.OK, Shape.children]
    · simpa [Effect.OK, Shape.children] using hp.empty
    · exact choose_ok hp.none
  · unfold lengthEffect; split
    · simp [Effect.OK, Shape.children]
    · exact choose_ok hp.none
  · unfold getEffect; split
    · split
      · rename_i hi
        exact choose_ok (hp.tuple (hv (.tuple _ _) (List.mem_cons_self ..)) _ (List.mem_of_getElem? hi))
      · exact choose_ok hp.none
    · exact choose_ok hp.none

theorem event_ok (hp : Closed D p) {op : Op} {vs : List NValue} {q : Quote} {e : Effect}
    (h : event D op vs = some (q, e)) (hv : ∀ v ∈ vs, p v) : e.OK D p := by
  unfold event at h
  split at h
  · rename_i he; simp only [Option.some.injEq, Prod.mk.injEq] at h; obtain ⟨_, rfl⟩ := h
    exact effect_ok hp he hv
  · simp at h

/-- The lemma of this file. -/
theorem plan_ok (hp : Closed D p) (hP : ∀ v ∈ programLits P, p (D.dress v)) {c : NControl} {k : List NFrame}
    (hc : c.OK D p) (hk : ∀ f ∈ k, f.OK D p) : (nplan D P c k).OK D p := by
  obtain ⟨hh, hl⟩ := hc
  unfold nplan
  split
  case h_1 v k => exact ⟨⟨by simpa [NControl.holders] using hh, by simp [NControl.lits]⟩, hk⟩
  case h_2 k env s i =>
    split
    · rename_i v hv; exact ⟨choose_ok (hh v (List.mem_of_getElem? hv)), hk⟩
    · simp [NPlan.OK, NEnd.holders]
  case h_3 k env s v => exact ⟨choose_ok (hl v (by simp [NControl.lits, lits])), hk⟩
  case h_4 =>
    simp only [NControl.lits, lits, List.mem_append] at hl
    refine ⟨⟨hh, fun v hv => hl v (.inl hv)⟩, fun f hf => ?_⟩
    rcases List.mem_cons.1 hf with rfl | hf
    · exact ⟨hh, fun v hv => hl v (.inr hv)⟩
    · exact hk f hf
  case h_8 =>
    simp only [NControl.lits, lits, List.mem_append] at hl
    refine ⟨⟨hh, fun v hv => hl v (.inl hv)⟩, fun f hf => ?_⟩
    rcases List.mem_cons.1 hf with rfl | hf
    · exact ⟨hh, fun v hv => hl v (.inr (by simpa [NFrame.lits] using hv))⟩
    · exact hk f hf
  case h_12 =>
    simp only [NControl.lits, litsAll, List.mem_append] at hl
    simp only [NControl.holders, List.mem_append] at hh
    refine ⟨⟨fun v hv => hh v (.inl hv), fun v hv => hl v (.inl hv)⟩, fun f hf => ?_⟩
    rcases List.mem_cons.1 hf with rfl | hf
    · exact ⟨fun v hv => hh v (by simpa [NFrame.holders] using hv), fun v hv => hl v (.inr hv)⟩
    · exact hk f hf
  case h_13 k env s op done =>
    split
    · rename_i q e he
      exact ⟨event_ok hp he fun v hv => hh v (by simp [NControl.holders, hv]), hk⟩
    · simp [NPlan.OK, NEnd.holders]
  case h_14 k f vs =>
    split
    · simp [NPlan.OK, NEnd.holders]
    · rename_i d hd
      have hd := List.mem_of_getElem? hd
      split
      · rename_i e he
        refine ⟨⟨hh, fun v hv => hP v ?_⟩, hk⟩
        exact List.mem_flatMap.2 ⟨d, hd, by simpa [bodyLits, he, NControl.lits] using hv⟩
      · rename_i rs hr
        split
        · rename_i bs e hm
          obtain ⟨h1, r, hr', rfl⟩ := firstMatch_ok hp _ _ _ _ hm hh
          refine ⟨⟨h1, fun v hv => hP v ?_⟩, hk⟩
          exact List.mem_flatMap.2 ⟨d, hd, by simp only [bodyLits, hr]; exact List.mem_flatMap.2 ⟨r, hr', hv⟩⟩
        · exact hh
  case h_15 => exact hh
  case h_16 v env b k =>
    have hf := hk _ (List.mem_cons_self ..)
    refine ⟨⟨fun w hw => ?_, hf.2⟩, fun f h => hk f (List.mem_cons_of_mem _ h)⟩
    rcases List.mem_cons.1 hw with rfl | hw
    · exact hh _ (by simp [NControl.holders])
    · exact hf.1 w hw
  case h_17 v env s op done es k =>
    have hf := hk _ (List.mem_cons_self ..)
    refine ⟨⟨fun w hw => ?_, hf.2⟩, fun f h => hk f (List.mem_cons_of_mem _ h)⟩
    simp only [NControl.holders, List.mem_append, List.mem_singleton] at hw
    rcases hw with hw | hw | rfl
    · exact hf.1 w (by simp [NFrame.holders, hw])
    · exact hf.1 w (by simp [NFrame.holders, hw])
    · exact hh _ (by simp [NControl.holders])
  case h_18 v env c arms els k =>
    have hf := hk _ (List.mem_cons_self ..)
    have hk' : ∀ f ∈ k, f.OK D p := fun f h => hk f (List.mem_cons_of_mem _ h)
    have hv : p v := hh _ (by simp [NControl.holders])
    have hnone : (NControl.ret (D.dress .none)).OK D p := by
      simpa [NControl.OK, NControl.holders, NControl.lits] using hp.none
    split
    · rename_i c' ha
      refine ⟨?_, hk'⟩
      unfold nanalyse at ha
      split at ha
      · split at ha
        · split at ha
          · rename_i e _ he
            simp only [Option.some.injEq] at ha; subst ha
            refine ⟨fun w hw => ?_, fun w hw => hf.2 w ?_⟩
            · rcases List.mem_cons.1 hw with rfl | hw
              · exact hp.case hv
              · exact hf.1 w hw
            · simp [NFrame.lits, litsArms_find he w hw]
          · rename_i e he
            simp only [Option.some.injEq] at ha; subst ha
            exact ⟨hf.1, fun w hw => hf.2 w (by
              simp only [NControl.lits] at hw; simp [NFrame.lits, litsOpt, hw])⟩
          · simp at ha
        · simp only [Option.some.injEq] at ha; subst ha; exact hnone
      · simp only [Option.some.injEq] at ha; subst ha; exact hnone
    · simp [NPlan.OK, NEnd.holders]
  all_goals
    refine ⟨⟨by simpa [NControl.holders] using hh, ?_⟩, hk⟩
    intro v hv
    exact hl v (by simpa [NControl.lits, lits, litsAll] using hv)

/-! ## Which names occur -/

/-- `Among q v`: every name in v has the property q. -/
def Among (q : Name → Prop) (v : NValue) : Prop := ∀ a ∈ v.names, q a

theorem among_dress {q : Name → Prop} (h : ∀ d, q (.doc d)) (v : Value) : Among q (D.dress v) := by
  intro a ha; obtain ⟨d, rfl⟩ := D.names_dress v a ha; exact h d

theorem among_closed {q : Name → Prop} (h : ∀ d, q (.doc d)) : Closed D (Among q) where
  tuple := fun hv v hm a ha => hv a (by simp only [NValue.names, List.mem_cons]; exact .inr (mem_namesAll.2 ⟨v, hm, ha⟩))
  case := fun hv a ha => hv a (by simp [NValue.names, ha])
  empty := among_dress h _
  none := among_dress h _

theorem among_named {q : Name → Prop} {a : Name} {w : Shape} (ha : q a) (hw : ∀ v ∈ w.children, Among q v) :
    Among q (w.named a) := by
  intro b hb
  cases w with
  | nat n => simp [Shape.named, NValue.names] at hb; subst hb; exact ha
  | tuple vs =>
    simp only [Shape.named, NValue.names, List.mem_cons] at hb
    rcases hb with rfl | hb
    · exact ha
    · obtain ⟨v, hv, hb⟩ := mem_namesAll.1 hb; exact hw v hv b hb
  | case c j v =>
    simp only [Shape.named, NValue.names, List.mem_cons] at hb
    rcases hb with rfl | hb
    · exact ha
    · exact hw v (by simp [Shape.children]) b hb

/-! ## States after a number of steps -/

/-- The state after n steps, or nothing if the run ended before. -/
def after {S : Type} (R : Rule S) (D : Catalogue) (P : Program) (σ : Schedule) : Nat → NConfig S → Option (NConfig S)
  | 0, c => some c
  | n + 1, c =>
    match nstep R D P σ c with
    | .go c' => after R D P σ n c'
    | .stop _ => none

/-- Every value of the state has the property, and every literal still to be read. -/
def NConfig.OK {S : Type} (D : Catalogue) (p : NValue → Prop) (c : NConfig S) : Prop :=
  c.control.OK D p ∧ ∀ f ∈ c.stack, f.OK D p

theorem NConfig.OK.held {S : Type} {c : NConfig S} (h : c.OK D p) : ∀ v ∈ c.holders, p v := by
  intro v hv
  rcases List.mem_append.1 hv with hv | hv
  · exact h.1.1 v hv
  · obtain ⟨f, hf, hv⟩ := List.mem_flatMap.1 hv; exact (h.2 f hf).1 v hv

/-! ## Names that are given already -/

/-- `Below n a`: if a is the name of a formed value, its number is less than n. -/
def Below (n : Nat) (a : Name) : Prop := ∀ k, a = .formed k → k < n

theorem below_doc (n : Nat) (d : DocName) : Below n (.doc d) := fun _ h => by cases h

/-- All names in a state of the run of the edition have been given already. -/
def Fresh (D : Catalogue) (c : NConfig Nat) : Prop := c.OK D (Among (Below c.names))

/-- A paid effect that goes on without a formation says so. -/
theorem plan_go {D : Catalogue} {P : Program} {c k s q ops a c' k'}
    (h : nplan D P c k = .pay s q ops (.go a c') k') : ∀ key x, a ≠ .formed key x := by
  intro key x hx; subst hx
  unfold nplan at h
  split at h
  all_goals try (simp [Effect.choose] at h; done)
  · split at h <;> simp [Effect.choose] at h
  · split at h
    · rename_i q' e he
      simp only [NPlan.pay.injEq] at h
      obtain ⟨_, _, _, rfl, _⟩ := h
      unfold event at he
      split at he
      · rename_i he'
        simp only [Option.some.injEq, Prod.mk.injEq] at he; obtain ⟨_, rfl⟩ := he
        unfold effect at he'
        split at he' <;> simp only [Option.some.injEq, reduceCtorEq] at he'
        · simp at he'
        · unfold primEffect at he'; split at he' <;> simp [Effect.choose] at he'
        · unfold lengthEffect at he'; split at he' <;> simp [Effect.choose] at he'
        · unfold getEffect at he'; split at he'
          · split at he' <;> simp [Effect.choose] at he'
          · simp [Effect.choose] at he'
      · simp at he
    · simp at h
  · split at h
    · simp at h
    · split at h
      · simp at h
      · split at h <;> simp at h
  · split at h <;> simp at h

theorem below_mono {n m : Nat} (h : n ≤ m) {a : Name} (ha : Below n a) : Below m a :=
  fun k hk => Nat.lt_of_lt_of_le (ha k hk) h

theorem NControl.OK.mono {p q : NValue → Prop} (h : ∀ v, p v → q v) {c : NControl} (hc : c.OK D p) : c.OK D q :=
  ⟨fun v hv => h v (hc.1 v hv), fun v hv => h _ (hc.2 v hv)⟩

theorem NFrame.OK.mono {p q : NValue → Prop} (h : ∀ v, p v → q v) {c : NFrame} (hc : c.OK D p) : c.OK D q :=
  ⟨fun v hv => h v (hc.1 v hv), fun v hv => h _ (hc.2 v hv)⟩

theorem npay_go {S : Type} {R : Rule S} {σ s q ops e k b t} {m : S} {c' : NConfig S}
    (h : npay R σ s q ops e k b t m = .go c') :
    c' = ⟨(e.commit R m).2.1, k, ⟨b.W - q.work, b.C - q.cons⟩,
      ⟨⟨s, visitOf s (t.map NEvent.base), q.row, q.work, q.cons⟩, ops, (e.commit R m).1⟩ :: t, (e.commit R m).2.2⟩ := by
  unfold npay at h
  simp only at h
  cases σ <;> (repeat' split at h) <;> simp at h <;> exact h.symm

theorem fresh_step {D : Catalogue} {P : Program} {σ : Schedule} {c c' : NConfig Nat} (hc : Fresh D c)
    (h : nstep newRule D P σ c = .go c') : Fresh D c' := by
  have hok := plan_ok (P := P) (among_closed (below_doc c.names)) (fun v _ => among_dress (below_doc c.names) v) hc.1 hc.2
  unfold nstep at h
  split at h
  · rename_i hp; rw [hp] at hok; cases h; exact hok
  · rename_i s q ops e k hp
    rw [hp] at hok
    have := npay_go h; subst this
    cases e with
    | go a c => exact hok
    | form w =>
      have mono : ∀ v, Among (Below c.names) v → Among (Below (c.names + 1)) v :=
        fun v hv a ha => below_mono (Nat.le_succ _) (hv a ha)
      refine ⟨⟨?_, by simp [Effect.commit, NControl.lits]⟩, fun f hf => (hok.2 f hf).mono mono⟩
      simp only [Effect.commit, newRule, NControl.holders, List.mem_singleton]
      rintro v rfl
      exact among_named (fun k hk => by cases hk; exact Nat.lt_succ_self _) fun v hv => mono v (hok.1 v hv)
  · cases h

theorem fresh_start (D : Catalogue) (x : Value) (k : Pair) (n : Nat) : Fresh D (nstart D n x k) := by
  refine ⟨⟨?_, by simp [nstart, NControl.lits]⟩, by simp [nstart]⟩
  simp only [nstart, NControl.holders, List.mem_singleton]
  rintro v rfl; exact among_dress (below_doc _) x

end LoomE3.Names
