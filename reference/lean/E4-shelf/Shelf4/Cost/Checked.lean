import Shelf4.Cost.Bound

set_option linter.unusedSimpArgs false
namespace LoomE4.Cost
set_option maxRecDepth 30000
set_option maxHeartbeats 6000000
structure Limits where
  quote : Site→Pair
  call : Nat→Pair
  mask : Site→Nat→Bool
def Orac := Nat→List Value→Option Value

/- Local static bound. Reads use actual constant quote; only a reached
    permitted case continuation contributes, upper-bounded by max. -/
mutual
def static (L:Limits) : Expr→Pair
  | .loc .. =>localQuote.price
  | .lit .. =>literalQuote.price
  | .letIn _ a b => static L a+static L b
  | .call _ f es => staticList L es+callQuote.price+L.call f
  | .tup s es =>staticList L es+L.quote s
  | .cas s _ _ e =>static L e+L.quote s
  | .prim s _ l r =>static L l+static L r+L.quote s
  | .len s e =>static L e+L.quote s
  | .get s e i =>static L e+static L i+L.quote s
  | .caseOf s e _ arms els =>static L e+(staticArms L s arms).sup (staticElse L els)
def staticList (L:Limits) : List Expr→Pair
  | []=>⟨0,0⟩
  | e::es=>static L e+staticList L es
def staticArms (L:Limits) (s:Site) : List (Nat×Expr)→Pair
  | []=>⟨0,0⟩
  | (j,e)::as=>if L.mask s j then (static L e).sup (staticArms L s as) else staticArms L s as
def staticElse (L:Limits) : Option Expr→Pair
  | none=>⟨0,0⟩
  | some e=>static L e
end

def checkedQuote (L:Limits) (s:Site) (q:Quote) (v:Value) : Option Value :=
  if q.price.W≤(L.quote s).W ∧ q.price.C≤(L.quote s).C then some v else none

/- This is a checking device, not a replacement evaluator. An accepted
    output proves exact evaluation with bounded real price under sound calls. -/
mutual
def ce (L:Limits) (O:Orac) (env:List Value) : Expr→Option Value
  | .loc _ i=>env[i]?
  | .lit _ v=>some v
  | .letIn _ a b=>(ce L O env a).bind fun v=>ce L O (v::env) b
  | .call _ f es=>(ceList L O env es).bind (O f)
  | .tup s es=>(ceList L O env es).bind fun vs=>checkedQuote L s (tupleQuote vs) (.tuple vs)
  | .cas s c j e=>(ce L O env e).bind fun v=>checkedQuote L s (caseQuote v) (.case c j v)
  | .prim s op l r=>(ce L O env l).bind fun v=>(ce L O env r).bind fun w=>checkedQuote L s (primEvent op v w).1 (primEvent op v w).2
  | .len s e=>(ce L O env e).bind fun v=>checkedQuote L s (lengthEvent v).1 (lengthEvent v).2
  | .get s e i=>(ce L O env e).bind fun v=>(ce L O env i).bind fun w=>checkedQuote L s (getEvent v w).1 (getEvent v w).2
  | .caseOf s e c arms els=>(ce L O env e).bind fun v=>
      match v with
      | .case c' j payload=>if c'=c then ceArms L O env s payload j (ceElse L O env els) arms else some .none
      | _=>some .none
def ceList (L:Limits) (O:Orac) (env:List Value) : List Expr→Option (List Value)
  | []=>some []
  | e::es=>(ce L O env e).bind fun v=>(ceList L O env es).bind fun vs=>some (v::vs)
def ceArms (L:Limits) (O:Orac) (env:List Value) (s:Site) (payload:Value) (j:Nat) (other:Option Value) : List (Nat×Expr)→Option Value
  | []=>other
  | (i,e)::as=>if i=j then (if L.mask s i then ce L O (payload::env) e else none) else ceArms L O env s payload j other as
def ceElse (L:Limits) (O:Orac) (env:List Value) : Option Expr→Option Value
  | none=>none
  | some e=>ce L O env e
end

def CallsSound (P:Program) (L:Limits) (O:Orac) : Prop :=
  ∀ f vs v, O f vs=some v→ ∃ d e,P.defs[f]?=some d ∧ d.body=.plain e ∧ Bounded P vs e v (L.call f)

theorem quote_checked {L s q v w} (h:checkedQuote L s q v=some w) : q.price≤L.quote s ∧ v=w := by
  unfold checkedQuote at h
  split at h
  · rename_i hq
    exact ⟨hq,Option.some.inj h⟩
  · cases h

theorem pair_sup_left (a b:Pair) : a≤a.sup b := ⟨Nat.le_max_left ..,Nat.le_max_left ..⟩
theorem pair_sup_right (a b:Pair) : b≤a.sup b := ⟨Nat.le_max_right ..,Nat.le_max_right ..⟩

end LoomE4.Cost
namespace LoomE4.Cost
mutual
theorem ce_sound (P:Program) (L:Limits) (O:Orac) (ok:CallsSound P L O) (env:List Value) (e:Expr) (v:Value)
    (h:ce L O env e=some v) : Bounded P env e v (static L e) := by
  cases he:e <;> rw [he] at h <;> simp only [ce,static] at h ⊢
  case loc s i => exact Bounded.loc h
  case lit s w =>
    cases h
    exact Bounded.lit
  case letIn s a b =>
    obtain ⟨w,ha,hb⟩:=Option.bind_eq_some_iff.mp h
    exact Bounded.letIn (ce_sound P L O ok env a w ha) (ce_sound P L O ok (w::env) b v hb)
  case call s f es =>
    obtain ⟨vs,ha,hb⟩:=Option.bind_eq_some_iff.mp h
    obtain ⟨d,e,hd,he,hc⟩:=ok f vs v hb
    exact Bounded.call (ceList_sound P L O ok env es vs ha) hd he hc
  case tup s es =>
    obtain ⟨vs,ha,hb⟩:=Option.bind_eq_some_iff.mp h
    obtain ⟨hq,rfl⟩:=quote_checked hb
    exact (Bounded.tup (ceList_sound P L O ok env es vs ha)).weaken
      (pair_add_le (pair_refl _) hq)
  case cas s c j e =>
    obtain ⟨w,ha,hb⟩:=Option.bind_eq_some_iff.mp h
    obtain ⟨hq,rfl⟩:=quote_checked hb
    exact (Bounded.cas (ce_sound P L O ok env e w ha)).weaken
      (pair_add_le (pair_refl _) hq)
  case prim s op l r =>
    obtain ⟨w,ha,hb⟩:=Option.bind_eq_some_iff.mp h
    obtain ⟨u,hc,hd⟩:=Option.bind_eq_some_iff.mp hb
    obtain ⟨hq,rfl⟩:=quote_checked hd
    exact (Bounded.prim (ce_sound P L O ok env l w ha) (ce_sound P L O ok env r u hc)).weaken
      (pair_add_le (pair_refl _) hq)
  case len s e =>
    obtain ⟨w,ha,hb⟩:=Option.bind_eq_some_iff.mp h
    obtain ⟨hq,rfl⟩:=quote_checked hb
    exact (Bounded.len (ce_sound P L O ok env e w ha)).weaken
      (pair_add_le (pair_refl _) hq)
  case get s e i =>
    obtain ⟨w,ha,hb⟩:=Option.bind_eq_some_iff.mp h
    obtain ⟨u,hc,hd⟩:=Option.bind_eq_some_iff.mp hb
    obtain ⟨hq,rfl⟩:=quote_checked hd
    exact (Bounded.get (ce_sound P L O ok env e w ha) (ce_sound P L O ok env i u hc)).weaken
      (pair_add_le (pair_refl _) hq)
  case caseOf s e c arms els =>
    obtain ⟨w,hw,hh⟩:=Option.bind_eq_some_iff.mp h
    have hsubject:=ce_sound P L O ok env e w hw
    cases w with
    | nat n =>
      cases hh
      exact (Bounded.outside hsubject rfl).weaken ⟨by simp [static],by simp [static]⟩
    | tuple ts =>
      cases hh
      exact (Bounded.outside hsubject rfl).weaken ⟨by simp [static],by simp [static]⟩
    | case c' j payload =>
      by_cases hc:c'=c
      · subst c'
        simp only [ite_true] at hh
        obtain hArm|hElse:=ceArms_sound P L O ok env s payload j (ceElse L O env els) arms v hh
        · obtain ⟨b,hb,hbnd⟩:=hArm
          have han : analyse env c arms els (.case c j payload)=some (.eval (payload::env) b) := by
            simp [analyse,hb]
          exact (Bounded.caseOf hsubject han hbnd).weaken (pair_add_le (pair_refl _) (pair_sup_left _ _))
        · obtain ⟨hf,hv⟩:=hElse
          cases els with
          | none => cases hv
          | some b =>
            have hb := ce_sound P L O ok env b v hv
            have han : analyse env c arms (some b) (.case c j payload)=some (.eval env b) := by
              simp [analyse,hf]
            exact (Bounded.caseOf hsubject han hb).weaken (pair_add_le (pair_refl _) (pair_sup_right _ _))
      · simp only [hc,ite_false] at hh
        cases hh
        have han : analyse env c arms els (.case c' j payload)=some (.ret .none) := by simp [analyse,hc]
        exact (Bounded.outside hsubject han).weaken ⟨by simp [static],by simp [static]⟩
termination_by sizeOf e
decreasing_by all_goals simp_wf; subst_vars; simp_wf; omega

theorem ceList_sound (P:Program) (L:Limits) (O:Orac) (ok:CallsSound P L O) (env:List Value) (es:List Expr) (vs:List Value)
    (h:ceList L O env es=some vs) : BoundedList P env es vs (staticList L es) := by
  cases hes:es <;> rw [hes] at h <;> simp only [ceList,staticList] at h ⊢
  case nil => cases h; exact BoundedList.nil
  case cons e es =>
    obtain ⟨x,ha,hb⟩:=Option.bind_eq_some_iff.mp h
    obtain ⟨xs,hc,hd⟩:=Option.bind_eq_some_iff.mp hb
    cases hd
    exact BoundedList.cons (ce_sound P L O ok env e x ha) (ceList_sound P L O ok env es xs hc)
termination_by sizeOf es
decreasing_by all_goals simp_wf; subst_vars; simp_wf;omega

theorem ceArms_sound (P:Program) (L:Limits) (O:Orac) (ok:CallsSound P L O)
    (env:List Value) (s:Site) (payload:Value) (j:Nat) (other:Option Value) (arms:List (Nat×Expr)) (v:Value)
    (h:ceArms L O env s payload j other arms=some v) :
    (∃ e,findArm j arms=some e ∧ Bounded P (payload::env) e v (staticArms L s arms)) ∨
    (findArm j arms=none ∧ other=some v) := by
  cases harms:arms <;> rw [harms] at h
  case nil => exact .inr ⟨rfl,h⟩
  case cons a as =>
    cases ha:a
    rename_i i e
    rw [ha] at h
    by_cases hj:i=j
    · subst i
      simp only [ceArms,ite_true] at h
      by_cases hm:L.mask s j=true
      · rw [ite_eq_left hm] at h
        refine .inl ⟨e,by simp [findArm],?_⟩
        have hh:=ce_sound P L O ok (payload::env) e v h
        rw [staticArms,ite_eq_left hm]
        exact hh.weaken (pair_sup_left _ _)
      · rw [ite_eq_right hm] at h
        cases h
    · simp only [ceArms,hj,ite_false] at h
      obtain h1|h2:=ceArms_sound P L O ok env s payload j other as v h
      · obtain ⟨e,he,hb⟩:=h1
        refine .inl ⟨e,by simp [findArm,hj,he],?_⟩
        rw [staticArms]
        split
        · exact hb.weaken (pair_sup_right _ _)
        · exact hb
      · exact .inr ⟨by simp [findArm,hj,h2.1],h2.2⟩
termination_by sizeOf arms
decreasing_by all_goals simp_wf; subst_vars; simp_wf;omega
end
end LoomE4.Cost
