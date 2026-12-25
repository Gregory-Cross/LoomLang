import LoomE4.Rules
namespace LoomE4.ExactBody687
open Classical
noncomputable section
abbrev Oracle:=Nat→List Value→Option (Value×Pair)
def Call (P:Program)(f:Nat)(vs:List Value)(v:Value)(q:Pair):Prop:=
 (∃ d e, P.defs[f]?=some d ∧ d.body=.plain e ∧ Computes P vs e v q) ∨
 (∃ d rs bs e, P.defs[f]?=some d ∧ d.body=.ruled rs ∧ firstMatch rs vs=some (bs,e) ∧ Computes P bs e v q)
def OracleOK (P:Program)(o:Oracle):Prop:=∀ f vs v q,o f vs=some (v,q)→Call P f vs v q
mutual
def eval (o:Oracle)(env:List Value):Nat→Expr→Option (Value×Pair)
 | 0,_=>none
 | k+1,.loc _ i => (env[i]?).map fun v=>(v,localQuote.price)
 | k+1,.lit _ v => some (v,literalQuote.price)
 | k+1,.letIn _ a b => do
   let (v,p)←eval o env k a
   let (w,q)←eval o (v::env) k b
   pure (w,p+q)
 | k+1,.prim _ op a b=>do
   let (v,p)←eval o env k a
   let (w,q)←eval o env k b
   let (r,u):=primEvent op v w
   pure (u,p+q+r.price)
 | k+1,.get _ a b=>do
   let (v,p)←eval o env k a
   let (w,q)←eval o env k b
   let (r,u):=getEvent v w
   pure (u,p+q+r.price)
 | k+1,.len _ a=>do
   let (v,p)←eval o env k a
   let (r,u):=lengthEvent v
   pure (u,p+r.price)
 | k+1,.cas _ c j a=>do
   let (v,p)←eval o env k a
   pure (.case c j v,p+(caseQuote v).price)
 | k+1,.tup _ es=>do
   let (vs,p)←args o env k es
   pure (.tuple vs,p+(tupleQuote vs).price)
 | k+1,.call _ f es=>do
   let (vs,p)←args o env k es
   let (v,q)←o f vs
   pure (v,p+callQuote.price+q)
 | k+1,.caseOf _ a c arms els=>do
   let (v,p)←eval o env k a
   match ← analyse env c arms els v with
   | .ret w=>pure (w,p)
   | .eval env' b=>do let (w,q)←eval o env' k b;pure (w,p+q)
   | _=>none
def args (o:Oracle)(env:List Value):Nat→List Expr→Option (List Value×Pair)
 | 0,_=>none
 | _+1,[]=>some ([],⟨0,0⟩)
 | k+1,e::es=>do
   let (v,p)←eval o env k e
   let (vs,q)←args o env k es
   pure (v::vs,p+q)
end

private theorem ret_none {env c arms els x y}(hh:analyse env c arms els x=some (.ret y)):y=Value.none:=by
 cases x with
 | nat a=>simpa [analyse] using hh.symm
 | tuple vs=>simpa [analyse] using hh.symm
 | case c' j v=>
   by_cases h:c'=c
   · simp [analyse,h] at hh
     split at hh <;> simp at hh
   · simpa [analyse,h] using hh.symm

set_option maxHeartbeats 20000000
set_option maxRecDepth 30000
mutual
theorem eval_sound {P:Program}{o:Oracle}(ho:OracleOK P o)(env:List Value)(fuel:Nat)(e:Expr)(v:Value)(p:Pair)
 (h:eval o env fuel e=some (v,p)):Computes P env e v p := by
 cases fuel with
 | zero => simp [eval] at h
 | succ k =>
   cases e with
   | loc s i =>
      cases hh:env[i]? with
      | none=>simp [eval,hh] at h
      | some w=>simp [eval,hh] at h;rcases h with ⟨rfl,rfl⟩;exact computes_loc hh
   | lit s w=>simp [eval] at h;rcases h with ⟨rfl,rfl⟩;exact computes_lit
   | letIn s a b =>
      cases ha:eval o env k a with
      | none=>simp [eval,ha] at h
      | some z =>
        rcases z with ⟨x,q⟩
        cases hb:eval o (x::env) k b with
        | none=>simp [eval,ha,hb] at h
        | some z =>
          rcases z with ⟨y,r⟩
          simp [eval,ha,hb] at h;rcases h with ⟨rfl,rfl⟩
          exact computes_let (eval_sound ho env k a x q ha) (eval_sound ho (x::env) k b y r hb)
   | prim s op a b =>
      cases ha:eval o env k a with
      | none=>simp [eval,ha] at h
      | some z =>
        rcases z with ⟨x,q⟩
        cases hb:eval o env k b with
        | none=>simp [eval,ha,hb] at h
        | some z =>
          rcases z with ⟨y,r⟩
          simp [eval,ha,hb] at h;rcases h with ⟨rfl,rfl⟩
          exact computes_prim (eval_sound ho env k a x q ha) (eval_sound ho env k b y r hb)
   | get s a b =>
      cases ha:eval o env k a with
      | none=>simp [eval,ha] at h
      | some z =>
        rcases z with ⟨x,q⟩
        cases hb:eval o env k b with
        | none=>simp [eval,ha,hb] at h
        | some z =>
          rcases z with ⟨y,r⟩
          simp [eval,ha,hb] at h;rcases h with ⟨rfl,rfl⟩
          exact computes_get (eval_sound ho env k a x q ha) (eval_sound ho env k b y r hb)
   | len s a =>
      cases ha:eval o env k a with
      | none=>simp [eval,ha] at h
      | some z =>
        rcases z with ⟨x,q⟩
        simp [eval,ha] at h;rcases h with ⟨rfl,rfl⟩
        exact computes_len (eval_sound ho env k a x q ha)
   | cas s c j a =>
      cases ha:eval o env k a with
      | none=>simp [eval,ha] at h
      | some z =>
        rcases z with ⟨x,q⟩
        simp [eval,ha] at h;rcases h with ⟨rfl,rfl⟩
        exact computes_cas (eval_sound ho env k a x q ha)
   | tup s es =>
      cases ha:args o env k es with
      | none=>simp [eval,ha] at h
      | some z =>
        rcases z with ⟨xs,q⟩
        simp [eval,ha] at h;rcases h with ⟨rfl,rfl⟩
        exact computes_tup (args_sound ho env k es xs q ha)
   | call s f es =>
      cases ha:args o env k es with
      | none=>simp [eval,ha] at h
      | some z =>
        rcases z with ⟨xs,q⟩
        cases hc:o f xs with
        | none=>simp [eval,ha,hc] at h
        | some z =>
          rcases z with ⟨w,r⟩
          simp [eval,ha,hc] at h;rcases h with ⟨rfl,rfl⟩
          rcases ho f xs w r hc with ⟨d,b,hd,he,hb⟩ | ⟨d,rs,bs,b,hd,he,hm,hb⟩
          · exact computes_call (args_sound ho env k es xs q ha) hd he hb
          · exact computes_call_ruled (args_sound ho env k es xs q ha) hd he hm hb
   | caseOf s a c arms els =>
      cases ha:eval o env k a with
      | none=>simp [eval,ha] at h
      | some z =>
        rcases z with ⟨x,q⟩
        have hc:=eval_sound ho env k a x q ha
        cases hb:analyse env c arms els x with
        | none=>simp [eval,ha,hb] at h
        | some ctrl =>
          cases ctrl with
          | ret y =>
            simp [eval,ha,hb] at h;rcases h with ⟨rfl,rfl⟩
            have hn:=ret_none hb
            subst y
            exact computes_caseOf_outside hc hb
          | eval env' b =>
            cases ht:eval o env' k b with
            | none=>simp [eval,ha,hb,ht] at h
            | some z =>
              rcases z with ⟨y,r⟩
              simp [eval,ha,hb,ht] at h;rcases h with ⟨rfl,rfl⟩
              exact computes_caseOf hc hb (eval_sound ho env' k b y r ht)
          | enter _=>simp [eval,ha,hb] at h
          | obtain _ _ _ _ _=>simp [eval,ha,hb] at h
          | transfer _ _=>simp [eval,ha,hb] at h
termination_by fuel
theorem args_sound {P:Program}{o:Oracle}(ho:OracleOK P o)(env:List Value)(fuel:Nat)(es:List Expr)(vs:List Value)(p:Pair)
 (h:args o env fuel es=some (vs,p)):Obtains P env es vs p:=by
 cases fuel with
 | zero=>simp [args] at h
 | succ k =>
   cases es with
   | nil=>simp [args] at h;rcases h with ⟨rfl,rfl⟩;exact obtains_nil
   | cons a as =>
      cases ha:eval o env k a with
      | none=>simp [args,ha] at h
      | some z =>
        rcases z with ⟨x,q⟩
        cases hb:args o env k as with
        | none=>simp [args,ha,hb] at h
        | some z =>
          rcases z with ⟨xs,r⟩
          simp [args,ha,hb] at h;rcases h with ⟨rfl,rfl⟩
          exact obtains_cons (eval_sound ho env k a x q ha) (args_sound ho env k as xs r hb)
termination_by fuel
end

def NoCalls : Oracle := fun _ _=>none
theorem noCalls_ok {P:Program}:OracleOK P NoCalls:=by intro f vs v q h;simp [NoCalls] at h

def extendO (o:Oracle)(f:Nat)(vs:List Value)(v:Value)(p:Pair):Oracle:=
 fun g ws=>if g=f ∧ ws=vs then some (v,p) else o g ws
theorem extendO_hit (o:Oracle)(f:Nat)(vs:List Value)(v:Value)(p:Pair):
 extendO o f vs v p f vs=some (v,p):=by simp [extendO]
theorem extendO_miss (o:Oracle)(f g:Nat)(vs ws:List Value)(v:Value)(p:Pair)(h:g≠f):
 extendO o f vs v p g ws=o g ws:=by simp [extendO,h]
theorem extendO_ok {P:Program}{o:Oracle}{f:Nat}{vs:List Value}{v:Value}{p:Pair}
 (ho:OracleOK P o)(hc:Call P f vs v p):OracleOK P (extendO o f vs v p):=by
 intro g ws w q h
 unfold extendO at h
 split at h
 · rename_i he
   obtain ⟨rfl,rfl⟩:=he
   simp at h
   obtain ⟨rfl,rfl⟩:=h
   exact hc
 · exact ho g ws w q h
#print axioms eval_sound
#print axioms extendO_ok
end
end LoomE4.ExactBody687
