import Invert
namespace LoomE3.Invert
abbrev Eval (P : Program) (env : List Value) (e : Expr) (v : Value) := Val P (.eval env e) v
inductive Args (P : Program) (env : List Value) : List Expr → List Value → Prop where
  | nil : Args P env [] []
  | cons : Eval P env e w → Args P env es ws → Args P env (e::es) (w::ws)

theorem obtainInv {P : Program} {env : List Value} {s : Site} {op : Op} {done : List Value}
    {es : List Expr} {v : Value} (h : Val P (.obtain env s op done es) v) :
    ∃ ws q c, Args P env es ws ∧ op.event (done++ws)=some (q,c) ∧ Val P c v := by
  induction es generalizing done with
  | nil =>
    cases h with
    | obtainNil he hv => exact ⟨[],_,_,.nil,by simpa using he,hv⟩
  | cons e es ih =>
    cases h with
    | obtainCons he hr =>
      obtain ⟨ws,q,c,ha,hop,hv⟩ := ih hr
      exact ⟨_::ws,q,c,.cons he ha,by simpa [List.append_assoc] using hop,hv⟩

theorem primInv {P : Program} {env : List Value} {s : Site} {op : PrimOp} {l r : Expr} {v : Value}
    (h : Eval P env (.prim s op l r) v) :
    ∃ a b, Eval P env l a ∧ Eval P env r b ∧ v=(primEvent op a b).2 := by
  cases h with
  | prim he =>
    obtain ⟨ws,q,c,ha,hop,hv⟩ := obtainInv he
    cases ha with
    | cons hl ht =>
      cases ht with
      | cons hr hn =>
        cases hn
        simp [Op.event,Op.priced] at hop
        obtain ⟨_,rfl⟩ := hop
        cases hv
        exact ⟨_,_,hl,hr,rfl⟩

theorem getInv {P : Program} {env : List Value} {s : Site} {t i : Expr} {v : Value}
    (h : Eval P env (.get s t i) v) :
    ∃ a b, Eval P env t a ∧ Eval P env i b ∧ v=(getEvent a b).2 := by
  cases h with
  | get he =>
    obtain ⟨ws,q,c,ha,hop,hv⟩ := obtainInv he
    cases ha with
    | cons hl ht =>
      cases ht with
      | cons hr hn =>
        cases hn
        simp [Op.event,Op.priced] at hop
        obtain ⟨_,rfl⟩ := hop
        cases hv
        exact ⟨_,_,hl,hr,rfl⟩

theorem lengthInv {P : Program} {env : List Value} {s : Site} {t : Expr} {v : Value}
    (h : Eval P env (.len s t) v) :
    ∃ a, Eval P env t a ∧ v=(lengthEvent a).2 := by
  cases h with
  | len he =>
    obtain ⟨ws,q,c,ha,hop,hv⟩ := obtainInv he
    cases ha with
    | cons hl ht =>
      cases ht
      simp [Op.event,Op.priced] at hop
      obtain ⟨_,rfl⟩ := hop
      cases hv
      exact ⟨_,hl,rfl⟩

theorem callInv {P : Program} {env : List Value} {s : Site} {f : Nat} {es : List Expr} {v : Value}
    (h : Eval P env (.call s f es) v) :
    ∃ ws, Args P env es ws ∧ Val P (.transfer f ws) v := by
  cases h with
  | call he =>
    obtain ⟨ws,q,c,ha,hop,hv⟩ := obtainInv he
    simp [Op.event,Op.priced] at hop
    obtain ⟨_,rfl⟩ := hop
    exact ⟨ws,ha,hv⟩

theorem branchInv {P : Program} {env : List Value} {s : Site} {e : Expr} {c : Choice}
    {arms : List (Nat × Expr)} {els : Option Expr} {v : Value}
    (h : Eval P env (.caseOf s e c arms els) v) :
    ∃ w next, Eval P env e w ∧ analyse env c arms els w=some next ∧ Val P next v := by
  cases h with
  | caseOf hs ha hb => exact ⟨_,_,hs,ha,hb⟩

theorem letInv {P : Program} {env : List Value} {s : Site} {a b : Expr} {v : Value}
    (h : Eval P env (.letIn s a b) v) : ∃ w, Eval P env a w ∧ Eval P (w::env) b v := by
  cases h with
  | letIn ha hb => exact ⟨_,ha,hb⟩

theorem plainInv {P : Program} {f : Nat} {ws : List Value} {d : Def} {e : Expr} {v : Value}
    (hd : P.defs[f]?=some d) (hb : d.body=.plain e) (h : Val P (.transfer f ws) v) :
    Eval P ws e v := by
  cases h with
  | plain hd' hb' he =>
      rw [hd] at hd'
      cases hd'
      rw [hb] at hb'
      cases hb'
      exact he
  | ruled hd' hb' hm he =>
      rw [hd] at hd'
      cases hd'
      rw [hb] at hb'
      contradiction

theorem locInv {P : Program} {env : List Value} {s : Site} {i : Nat} {v : Value}
    (h : Eval P env (.loc s i) v) : env[i]?=some v := by cases h; assumption

theorem litInv {P : Program} {env : List Value} {s : Site} {w v : Value}
    (h : Eval P env (.lit s w) v) : v=w := by cases h; rfl

#print axioms obtainInv
#print axioms primInv
#print axioms getInv
#print axioms lengthInv
#print axioms callInv
#print axioms branchInv
#print axioms letInv
#print axioms plainInv
end LoomE3.Invert
