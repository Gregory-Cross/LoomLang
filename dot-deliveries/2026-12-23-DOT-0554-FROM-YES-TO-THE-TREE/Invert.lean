import LoomE3.Rules
namespace LoomE3
namespace Invert
/-- Finite successful value derivations for controls, with exact resolved
operand order and branch/definition selection; deliberately erase payment only. -/
inductive Val (P : Program) : Control → Value → Prop where
  | ret : Val P (.ret v) v
  | enter : Val P (.transfer P.entry [x]) v → Val P (.enter x) v
  | loc : env[i]? = some v → Val P (.eval env (.loc s i)) v
  | lit : Val P (.eval env (.lit s v)) v
  | letIn : Val P (.eval env a) w → Val P (.eval (w::env) b) v → Val P (.eval env (.letIn s a b)) v
  | call : Val P (.obtain env s (.call f) [] es) v → Val P (.eval env (.call s f es)) v
  | tup : Val P (.obtain env s .tup [] es) v → Val P (.eval env (.tup s es)) v
  | cas : Val P (.obtain env s (.cas c j) [] [e]) v → Val P (.eval env (.cas s c j e)) v
  | prim : Val P (.obtain env s (.prim op) [] [l,r]) v → Val P (.eval env (.prim s op l r)) v
  | len : Val P (.obtain env s .len [] [t]) v → Val P (.eval env (.len s t)) v
  | get : Val P (.obtain env s .get [] [t,i]) v → Val P (.eval env (.get s t i)) v
  | caseOf : Val P (.eval env e) w → analyse env c arms els w = some next → Val P next v →
      Val P (.eval env (.caseOf s e c arms els)) v
  | obtainCons : Val P (.eval env e) w → Val P (.obtain env s op (done++[w]) es) v →
      Val P (.obtain env s op done (e::es)) v
  | obtainNil : op.event done = some (q,c) → Val P c v → Val P (.obtain env s op done []) v
  | plain : P.defs[f]? = some d → d.body = .plain e → Val P (.eval args e) v → Val P (.transfer f args) v
  | ruled : P.defs[f]? = some d → d.body = .ruled rs → firstMatch rs args = some (bs,e) →
      Val P (.eval bs e) v → Val P (.transfer f args) v

def resume : Frame → Value → Option Control
  | .letBody env b, v => some (.eval (v::env) b)
  | .child env s op done es, v => some (.obtain env s op (done++[v]) es)
  | .arms env c arms els, v => analyse env c arms els v

def StackVal (P : Program) : List Frame → Value → Value → Prop
  | [], x, v => x=v
  | f::fs, x, v => ∃ c w, resume f x = some c ∧ Val P c w ∧ StackVal P fs w v

def Answer (P : Program) (c : Control) (k : List Frame) (v : Value) : Prop :=
  ∃ w, Val P c w ∧ StackVal P k w v

theorem moveBack {P : Program} {c k c' k' v}
    (h : plan P c k = .move c' k') (a : Answer P c' k' v) : Answer P c k v := by
  rcases a with ⟨w,hw,hs⟩
  cases c with
  | enter x => simp [plan] at h
  | eval env e =>
    cases e <;> simp only [plan] at h
    case loc s i => split at h <;> contradiction
    case lit => contradiction
    case letIn s x y =>
      cases h
      obtain ⟨b,z,hb,hz,hk⟩ := hs
      simp [resume] at hb
      subst b
      exact ⟨z,.letIn hw hz,hk⟩
    case call => cases h; exact ⟨w,.call hw,hs⟩
    case tup => cases h; exact ⟨w,.tup hw,hs⟩
    case cas => cases h; exact ⟨w,.cas hw,hs⟩
    case prim => cases h; exact ⟨w,.prim hw,hs⟩
    case len => cases h; exact ⟨w,.len hw,hs⟩
    case get => cases h; exact ⟨w,.get hw,hs⟩
    case caseOf s e c arms els =>
      cases h
      obtain ⟨b,z,hb,hz,hk⟩ := hs
      exact ⟨z,.caseOf hw hb hz,hk⟩
  | obtain env s op done todo =>
    cases todo with
    | nil => simp only [plan] at h; split at h <;> contradiction
    | cons e es =>
      simp only [plan] at h
      cases h
      obtain ⟨b,z,hb,hz,hk⟩ := hs
      simp [resume] at hb
      subst b
      exact ⟨z,.obtainCons hw hz,hk⟩
  | transfer f args =>
    simp only [plan] at h
    split at h
    · contradiction
    · rename_i d hd
      split at h
      · rename_i e he
        cases h
        exact ⟨w,.plain hd he hw,hs⟩
      · rename_i rs hr
        split at h
        · rename_i bs e hm
          cases h
          exact ⟨w,.ruled hd hr hm hw,hs⟩
        · contradiction
  | ret x =>
    cases k with
    | nil => contradiction
    | cons f fs =>
      cases f with
      | letBody env b =>
        simp only [plan] at h; cases h
        exact ⟨x,.ret,_,_,rfl,hw,hs⟩
      | child env s op done es =>
        simp only [plan] at h; cases h
        exact ⟨x,.ret,_,_,rfl,hw,hs⟩
      | arms env c arms els =>
        simp only [plan] at h
        split at h
        · rename_i b hb
          cases h
          exact ⟨x,.ret,_,_,hb,hw,hs⟩
        · contradiction

theorem payBack {P : Program} {c k s q c' k' v}
    (h : plan P c k = .pay s q c' k') (a : Answer P c' k' v) : Answer P c k v := by
  rcases a with ⟨w,hw,hs⟩
  cases c with
  | enter x => simp only [plan] at h; cases h; exact ⟨w,.enter hw,hs⟩
  | eval env e =>
    cases e <;> simp only [plan] at h
    case loc s i =>
      split at h
      · rename_i w0 hh
        cases h
        cases hw
        exact ⟨_,.loc hh,hs⟩
      · contradiction
    case lit => cases h; cases hw; exact ⟨_,.lit,hs⟩
    all_goals contradiction
  | obtain env s op done todo =>
    cases todo with
    | nil =>
      simp only [plan] at h
      split at h
      · rename_i q0 c0 hh
        cases h
        exact ⟨w,.obtainNil hh hw,hs⟩
      · contradiction
    | cons => contradiction
  | transfer f args =>
    simp only [plan] at h
    split at h
    · contradiction
    · split at h
      · contradiction
      · split at h <;> contradiction
  | ret x =>
    cases k with
    | nil => contradiction
    | cons f fs =>
      cases f <;> simp only [plan] at h
      all_goals try contradiction
      split at h <;> contradiction

theorem haltBack {P : Program} {c k v}
    (h : plan P c k = .halt (.returned v)) : Answer P c k v := by
  cases c with
  | enter => (first | contradiction | cases h)
  | eval env e =>
    cases e <;> simp only [plan] at h
    case loc => split at h <;> (first | contradiction | cases h)
    all_goals (first | contradiction | cases h)
  | obtain env s op done todo =>
    cases todo with
    | nil => simp only [plan] at h; split at h <;> (first | contradiction | cases h)
    | cons => (first | contradiction | cases h)
  | transfer f args =>
    simp only [plan] at h
    split at h
    · (first | contradiction | cases h)
    · split at h
      · (first | contradiction | cases h)
      · split at h <;> (first | contradiction | cases h)
  | ret x =>
    cases k with
    | nil => simp only [plan] at h; cases h; exact ⟨v,.ret,rfl⟩
    | cons f fs =>
      cases f <;> simp only [plan] at h
      all_goals try (first | contradiction | cases h)
      split at h <;> (first | contradiction | cases h)

theorem stepBack {P : Program} {σ : Schedule} {c c' : Config} {v : Value}
    (h : step P σ c = .go c') (a : Answer P c'.control c'.stack v) :
    Answer P c.control c.stack v := by
  unfold step at h
  split at h
  · rename_i hp
    cases h
    exact moveBack hp a
  · rename_i s q cf k hp
    obtain ⟨_,_,rfl⟩ := pay_go h
    exact payBack hp a
  · contradiction

theorem reachBack {P : Program} {σ : Schedule} {c c' : Config} {v : Value}
    (h : Reach P σ c c') (a : Answer P c'.control c'.stack v) :
    Answer P c.control c.stack v := by
  induction h with
  | refl => exact a
  | step hs _ ih => exact stepBack hs (ih a)

theorem stopReturned {P : Program} {σ : Schedule} {c : Config} {o : Outcome} {v : Value}
    (h : step P σ c = .stop o) (hv : o.result=.returned v) :
    Answer P c.control c.stack v := by
  unfold step at h
  split at h
  · contradiction
  · rename_i s q cf k hp
    unfold pay at h
    simp only at h
    repeat' split at h
    all_goals cases h <;> contradiction
  · rename_i e hp
    cases h
    exact haltBack (hv ▸ hp)

theorem runsVal {P : Program} {σ : Schedule} {x : Value} {grant : Pair} {o : Outcome} {v : Value}
    (h : Runs P σ x grant o) (hv : o.result=.returned v) : Val P (.enter x) v := by
  obtain ⟨c,hr,hs⟩ := h
  obtain ⟨w,hw,hv⟩ := reachBack hr (stopReturned hs hv)
  change w=v at hv
  exact hv ▸ hw

theorem valUnique {P : Program} {c : Control} {v w : Value} (a : Val P c v) (b : Val P c w) : v=w := by
  induction a generalizing w <;> cases b <;> grind

theorem computesVal {P : Program} {env : List Value} {e : Expr} {v : Value} {cost : Pair}
    (h : Computes P env e v cost) : Val P (.eval env e) v := by
  obtain ⟨t,hr⟩ := h [] ⟨0,0⟩ []
  have a : Answer P (.ret v) [] v := ⟨v,.ret,rfl⟩
  obtain ⟨w,hw,hv⟩ := reachBack hr a
  change w=v at hv
  exact hv ▸ hw

theorem computesInversion {P : Program} {env : List Value} {e : Expr} {v w : Value} {cost : Pair}
    (ha : Val P (.eval env e) v) (hc : Computes P env e w cost) : v=w :=
  valUnique ha (computesVal hc)

#print axioms valUnique
#print axioms computesInversion
#print axioms runsVal
end Invert
end LoomE3
