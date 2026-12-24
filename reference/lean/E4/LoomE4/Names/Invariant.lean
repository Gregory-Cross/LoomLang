import Borrow
import LoomE4.Names.Run
borrow "E3/LoomE3/Names/Invariant.lean" until lits

/-- What an operation may take from the document although no literal says so: a division its standing zero. -/
def opLits : PrimOp → List Value
  | .divmod => [.nat 0]
  | _ => []

mutual
def lits : Expr → List Value
  | .loc _ _ => []
  | .lit _ v => [v]
  | .letIn _ a b => lits a ++ lits b
  | .call _ _ es => litsAll es
  | .tup _ es => litsAll es
  | .cas _ _ _ e => lits e
  | .caseOf _ e _ arms els => lits e ++ (litsArms arms ++ litsOpt els)
  | .prim _ op l r => opLits op ++ (lits l ++ lits r)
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

/-- Every literal that a program writes, and the standing zero if it divides. -/
def programLits (P : Program) : List Value := P.defs.flatMap fun d => bodyLits d.body

borrow "E3/LoomE3/Names/Invariant.lean" from litsArms_find until NControl.lits

/-- The same for a form whose children are being obtained. -/
def _root_.LoomE4.Op.lits : Op → List Value
  | .prim op => opLits op
  | _ => []

def NControl.lits : NControl → List Value
  | .eval _ e => Names.lits e
  | .obtain _ _ op _ todo => op.lits ++ litsAll todo
  | _ => []

def NFrame.lits : NFrame → List Value
  | .letBody _ b => Names.lits b
  | .child _ _ op _ todo => op.lits ++ litsAll todo
  | .arms _ _ as d => litsArms as ++ litsOpt d

borrow "E3/LoomE3/Names/Invariant.lean" from NEnd.holders until Effect.OK

def Effect.OK (D : Catalogue) (p : NValue → Prop) : Effect → Prop
  | .go _ c => c.OK D p
  | .form w => ∀ v ∈ w.children, p v
  | .divide _ _ => True

borrow "E3/LoomE3/Names/Invariant.lean" from NPlan.OK until effect_ok

theorem effect_ok (hp : Closed D p) {op : Op} {vs : List NValue} {e : Effect} (h : effect D op vs = some e)
    (hv : ∀ v ∈ vs, p v) (hz : ∀ v ∈ op.lits, p (D.dress v)) : e.OK D p := by
  unfold effect at h
  split at h <;> simp only [Option.some.injEq, reduceCtorEq] at h <;> subst h
  · exact ⟨hv, by simp [NControl.lits]⟩
  · exact hv
  · exact hv
  · unfold primEffect; split
    · simp [Effect.OK, Shape.children]
    · simp [Effect.OK, Shape.children]
    · simp [Effect.OK, Shape.children]
    · simp [Effect.OK, Shape.children]
    · simp [Effect.OK, Shape.children]
    · simp [Effect.OK, Shape.children]
    · simp [Effect.OK, Shape.children]
    · simp [Effect.OK, Shape.children]
    · split
      · intro v h
        simp only [Shape.children, List.mem_cons, List.not_mem_nil, or_false] at h
        rcases h with rfl | rfl
        · exact hz _ (List.mem_singleton.2 rfl)
        · exact hv _ (List.mem_cons_self ..)
      · trivial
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
    (h : event D op vs = some (q, e)) (hv : ∀ v ∈ vs, p v) (hz : ∀ v ∈ op.lits, p (D.dress v)) : e.OK D p := by
  unfold event at h
  split at h
  · rename_i he; simp only [Option.some.injEq, Prod.mk.injEq] at h; obtain ⟨_, rfl⟩ := h
    exact effect_ok hp he hv hz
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
    refine ⟨⟨fun v hv => hh v (.inl hv), fun v hv => hl v (.inr (.inl hv))⟩, fun f hf => ?_⟩
    rcases List.mem_cons.1 hf with rfl | hf
    · exact ⟨fun v hv => hh v (by simpa [NFrame.holders] using hv), fun v hv => hl v ((List.mem_append.1 hv).imp_right .inr)⟩
    · exact hk f hf
  case h_13 k env s op done =>
    split
    · rename_i q e he
      exact ⟨event_ok hp he (fun v hv => hh v (by simp [NControl.holders, hv]))
        fun v hv => hl v (by simp [NControl.lits, hv]), hk⟩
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
    exact hl v (by simpa [NControl.lits, lits, litsAll, Op.lits] using hv)

/-! ## Which names occur -/

borrow "E3/LoomE3/Names/Invariant.lean" from Among until plan_go

theorem effect_chose {D : Catalogue} {op : Op} {vs : List NValue} {a c}
    (h : effect D op vs = some (.go a c)) : a = .entered ∨ ∃ v, a = .chose v.name ∧ c = .ret v := by
  unfold effect at h
  split at h <;> simp only [Option.some.injEq, reduceCtorEq] at h
  · cases h; exact .inl rfl
  · unfold primEffect at h; split at h <;> (try split at h) <;> simp [Effect.choose] at h
    obtain ⟨rfl, rfl⟩ := h; exact .inr ⟨_, rfl, rfl⟩
  · unfold lengthEffect at h; split at h <;> simp [Effect.choose] at h
    obtain ⟨rfl, rfl⟩ := h; exact .inr ⟨_, rfl, rfl⟩
  · unfold getEffect at h; split at h
    · split at h <;> (simp [Effect.choose] at h; obtain ⟨rfl, rfl⟩ := h; exact .inr ⟨_, rfl, rfl⟩)
    · simp [Effect.choose] at h; obtain ⟨rfl, rfl⟩ := h; exact .inr ⟨_, rfl, rfl⟩

theorem plan_chose {D : Catalogue} {P : Program} {c k s q ops a c' k'}
    (h : nplan D P c k = .pay s q ops (.go a c') k') : a = .entered ∨ ∃ v, a = .chose v.name ∧ c' = .ret v := by
  unfold nplan at h
  split at h
  all_goals try (simp at h; done)
  · simp at h; exact .inl h.2.2.2.1.1.symm
  · split at h
    · simp [Effect.choose] at h; exact .inr ⟨_, h.2.2.2.1.1.symm, h.2.2.2.1.2.symm⟩
    · simp at h
  · simp [Effect.choose] at h; exact .inr ⟨_, h.2.2.2.1.1.symm, h.2.2.2.1.2.symm⟩
  · split at h
    · rename_i q' e he
      simp only [NPlan.pay.injEq] at h
      obtain ⟨_, _, _, rfl, _⟩ := h
      unfold event at he
      split at he
      · rename_i he'
        simp only [Option.some.injEq, Prod.mk.injEq] at he; obtain ⟨_, rfl⟩ := he
        exact effect_chose he'
      · simp at he
    · simp at h
  · split at h
    · simp at h
    · split at h
      · simp at h
      · split at h <;> simp at h
  · split at h <;> simp at h

/-- A paid effect that goes on without a formation forms nothing. -/
theorem plan_go {D : Catalogue} {P : Program} {c k s q ops a c' k'}
    (h : nplan D P c k = .pay s q ops (.go a c') k') : a.made = [] := by
  rcases plan_chose h with rfl | ⟨v, rfl, _⟩ <;> rfl

borrow "E3/LoomE3/Names/Invariant.lean" from below_mono until fresh_step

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
    | divide q r =>
      have mono : ∀ v, Among (Below c.names) v → Among (Below (c.names + 1 + 1 + 1)) v :=
        fun v hv a ha => below_mono (by omega) (hv a ha)
      refine ⟨⟨?_, by simp [Effect.commit, NControl.lits]⟩, fun f hf => (hok.2 f hf).mono mono⟩
      simp only [Effect.commit, newRule, NControl.holders, List.mem_singleton]
      rintro v rfl a ha k rfl
      simp only [NValue.names, namesAll, List.mem_cons, List.append_nil, List.cons_append, List.nil_append, List.not_mem_nil, or_false,
        Name.formed.injEq] at ha
      omega
  · cases h

borrow "E3/LoomE3/Names/Invariant.lean" from fresh_start
