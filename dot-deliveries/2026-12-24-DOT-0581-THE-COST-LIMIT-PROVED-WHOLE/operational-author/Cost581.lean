import Shelf4.Meaning
namespace LoomE4.Cost581
set_option maxRecDepth 30000
set_option maxHeartbeats 2000000
-- A finite costed derivation, for arbitrary program P. Not a new execution semantics.
mutual
inductive Big (P:Program) : List Value → Expr → Value → Pair → Prop
  | loc {env s i v} (h:env[i]?=some v) : Big P env (.loc s i) v localQuote.price
  | lit {env s v} : Big P env (.lit s v) v literalQuote.price
  | letIn {env s a b v w p q} :
      Big P env a v p → Big P (v::env) b w q → Big P env (.letIn s a b) w (p+q)
  | tup {env s es vs p} :
      BigList P env es vs p → Big P env (.tup s es) (.tuple vs) (p+(tupleQuote vs).price)
  | cas {env s c j e v p} :
      Big P env e v p → Big P env (.cas s c j e) (.case c j v) (p+(caseQuote v).price)
  | prim {env s op l r v w p q} :
      Big P env l v p → Big P env r w q →
      Big P env (.prim s op l r) (primEvent op v w).2 (p+q+(primEvent op v w).1.price)
  | len {env s e v p} :
      Big P env e v p → Big P env (.len s e) (lengthEvent v).2 (p+(lengthEvent v).1.price)
  | get {env s e i v w p q} :
      Big P env e v p → Big P env i w q →
      Big P env (.get s e i) (getEvent v w).2 (p+q+(getEvent v w).1.price)
  | caseOf {env s e c arms els v env' e' w p q} :
      Big P env e v p → analyse env c arms els v=some (.eval env' e') →
      Big P env' e' w q → Big P env (.caseOf s e c arms els) w (p+q)
  | outside {env s e c arms els v p} :
      Big P env e v p → analyse env c arms els v=some (.ret .none) →
      Big P env (.caseOf s e c arms els) .none p
  | call {env s f es vs d e w p q} :
      BigList P env es vs p → P.defs[f]?=some d → d.body=.plain e →
      Big P vs e w q → Big P env (.call s f es) w (p+callQuote.price+q)
  | ruled {env s f es vs d rs bs e w p q} :
      BigList P env es vs p → P.defs[f]?=some d → d.body=.ruled rs →
      firstMatch rs vs=some (bs,e) → Big P bs e w q →
      Big P env (.call s f es) w (p+callQuote.price+q)
inductive BigList (P:Program) : List Value → List Expr → List Value → Pair → Prop
  | nil {env} : BigList P env [] [] ⟨0,0⟩
  | cons {env e es v vs p q} :
      Big P env e v p → BigList P env es vs q → BigList P env (e::es) (v::vs) (p+q)
end
theorem Big.sound {P env e v p} (h:Big P env e v p) : Computes P env e v p := by
  induction h using Big.rec (motive_2:=fun env es vs p _ => Obtains P env es vs p) with
  | loc h => exact computes_loc h
  | lit => exact computes_lit
  | letIn _ _ h₁ h₂ => exact computes_let h₁ h₂
  | tup _ h₁ => exact computes_tup h₁
  | cas _ h₁ => exact computes_cas h₁
  | prim _ _ h₁ h₂ => exact computes_prim h₁ h₂
  | len _ h₁ => exact computes_len h₁
  | get _ _ h₁ h₂ => exact computes_get h₁ h₂
  | caseOf _ h _ h₁ h₂ => exact computes_caseOf h₁ h h₂
  | outside _ h h₁ => exact computes_caseOf_outside h₁ h
  | call _ hd hb _ h₁ h₂ => exact computes_call h₁ hd hb h₂
  | ruled _ hd hb hm _ h₁ h₂ => exact computes_call_ruled h₁ hd hb hm h₂
  | nil => exact obtains_nil
  | cons _ _ h₁ h₂ => exact obtains_cons h₁ h₂
theorem Big.cast {P env e v p q} (h:Big P env e v p) (he:p=q) : Big P env e v q := he ▸ h
theorem BigList.cast {P env es vs p q} (h:BigList P env es vs p) (he:p=q) : BigList P env es vs q := he ▸ h
theorem entry_price {P:Program} {x v:Value} {d:Def} {e:Expr} {p:Pair}
    (hd:P.defs[P.entry]?=some d) (hb:d.body=.plain e)
    (h:Big P [x] e v p) :
    Returns P x v (entryQuote.price+p) := program_returns_whole hd hb h.sound
-- Arbitrarily generous grant cannot cut a completed schedule-free derivation.
theorem covered_run {P:Program} {x v:Value} {p k:Pair}
    (h:Returns P x v p) (hk:p≤k) :
    ∃ o, Runs P none x k o ∧ (∀ o', Runs P none x k o'→o'=o) ∧
       o.result=.returned v ∧ total o.trace=p ∧ k=p+o.bal := by
  obtain ⟨o,ho,hu,hgood,_⟩:=h k
  exact ⟨o,ho,hu,hgood hk⟩
theorem entry_bound {P:Program} {x v:Value} {d:Def} {e:Expr} {p B k:Pair}
    (hd:P.defs[P.entry]?=some d) (hb:d.body=.plain e)
    (h:Big P [x] e v p) (hB:entryQuote.price+p≤B) (hk:B≤k) :
    ∃ o, Runs P none x k o ∧ (∀ o', Runs P none x k o'→o'=o) ∧
       o.result=.returned v ∧ total o.trace=entryQuote.price+p ∧ k=(entryQuote.price+p)+o.bal :=
  covered_run (entry_price hd hb h) (show entryQuote.price+p≤k from ⟨Nat.le_trans hB.1 hk.1,Nat.le_trans hB.2 hk.2⟩)
#print axioms Big.sound
#print axioms entry_price
#print axioms covered_run
#print axioms entry_bound
end LoomE4.Cost581
