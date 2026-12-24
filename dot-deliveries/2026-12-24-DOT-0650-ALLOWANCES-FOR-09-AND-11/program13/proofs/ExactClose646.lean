import Exact646
namespace LoomE3.Exact646
set_option maxRecDepth 20000
set_option linter.unusedVariables false
set_option linter.unusedSimpArgs false
set_option maxHeartbeats 12000000
def TariffOK (t:Tariff):Prop:=∀ s q,q.price=t s q
def OracleOK (P:Program)(o:Oracle):Prop:=∀ f vs v b,o f vs=some (v,b)→BCall P f vs v b
theorem exactOK : TariffOK exactTariff:=fun _ q=>leR _
mutual
theorem eval_checks (P:Program)(t:Tariff)(o:Oracle)(ht:TariffOK t)(ho:OracleOK P o)(env:List Value)(fuel:Nat)(e:Expr)(a:Out)
 (h:eval t o env fuel e=some a):Checks P a.asks:=by
 unfold TariffOK at ht
 cases fuel with
 | zero=>simp [eval] at h
 | succ fuel=>
  cases e with
  | loc s i=>
    cases he:env[i]? with
    | none=>simp [eval,he] at h
    | some v=>simp [eval,he] at h;subst a;simp [fixed,Ask.ok,ht] <;> apply ht
  | lit s v=>simp [eval] at h;subst a;simp [fixed,Ask.ok,ht] <;> apply ht
  | letIn s e f=>
    cases he:eval t o env fuel e with
    | none=>simp [eval,he] at h
    | some x=>
      cases hf:eval t o (x.v::env) fuel f with
      | none=>simp [eval,he,hf] at h
      | some y=>
        simp [eval,he,hf] at h;subst a
        exact checks_append.2 ⟨eval_checks P t o ht ho env fuel e x he,eval_checks P t o ht ho (x.v::env) fuel f y hf⟩
  | tup s es=>
    cases he:args t o env fuel es with
    | none=>simp [eval,he] at h
    | some x=>simp [eval,he] at h;subst a;simp [emit,Ask.ok,ht,args_checks P t o ht ho env fuel es x he] <;> apply ht
  | cas s c j e=>
    cases he:eval t o env fuel e with
    | none=>simp [eval,he] at h
    | some x=>simp [eval,he] at h;subst a;simp [emit,outArgs,Ask.ok,ht,eval_checks P t o ht ho env fuel e x he] <;> apply ht
  | prim s op l r=>
    cases hl:eval t o env fuel l with
    | none=>simp [eval,hl] at h
    | some x=>
      cases hr:eval t o env fuel r with
      | none=>simp [eval,hl,hr] at h
      | some y=>simp [eval,hl,hr] at h;subst a;simp [emit,cons,outArgs,Ask.ok,ht,eval_checks P t o ht ho env fuel l x hl,eval_checks P t o ht ho env fuel r y hr] <;> apply ht
  | len s e=>
    cases he:eval t o env fuel e with
    | none=>simp [eval,he] at h
    | some x=>simp [eval,he] at h;subst a;simp [emit,outArgs,Ask.ok,ht,eval_checks P t o ht ho env fuel e x he] <;> apply ht
  | get s e i=>
    cases he:eval t o env fuel e with
    | none=>simp [eval,he] at h
    | some x=>
      cases hi:eval t o env fuel i with
      | none=>simp [eval,he,hi] at h
      | some y=>simp [eval,he,hi] at h;subst a;simp [emit,cons,outArgs,Ask.ok,ht,eval_checks P t o ht ho env fuel e x he,eval_checks P t o ht ho env fuel i y hi] <;> apply ht
  | call s f es=>
    cases he:args t o env fuel es with
    | none=>simp [eval,he] at h
    | some x=>
      cases hoj:o f x.vs with
      | none=>simp [eval,he,hoj] at h
      | some vb=>
        rcases vb with ⟨v,b⟩
        simp [eval,he,hoj] at h;subst a
        simp [app,Ask.ok,ht,args_checks P t o ht ho env fuel es x he,ho f x.vs v b hoj] <;> apply ht
  | caseOf s e c as el=>
    cases he:eval t o env fuel e with
    | none=>simp [eval,he] at h
    | some x=>
      cases ha:analyse env c as el x.v with
      | none=>simp [eval,he,ha] at h
      | some ctrl=>
        cases ctrl with
        | eval en ee=>
          cases hj:eval t o en fuel ee with
          | none=>simp [eval,he,ha,hj] at h
          | some y=>
            simp [eval,he,ha,hj] at h;subst a
            exact checks_append.2 ⟨eval_checks P t o ht ho env fuel e x he,eval_checks P t o ht ho en fuel ee y hj⟩
        | ret v=>
          cases v with
          | nat n=>simp [eval,he,ha] at h
          | tuple vs=>simp [eval,he,ha] at h
          | case ch j w=>
            cases j with
            | succ n=>simp [eval,he,ha] at h
            | zero=>
              cases w with
              | nat n=>simp [eval,he,ha] at h
              | case c' k w=>simp [eval,he,ha] at h
              | tuple vs=>
                cases vs with
                | cons y ys=>simp [eval,he,ha] at h
                | nil=>
                  by_cases hc':ch=option
                  · subst ch
                    simp [eval,he,ha] at h;subst a
                    exact eval_checks P t o ht ho env fuel e x he
                  · simp [eval,he,ha,hc'] at h
        | _=>simp [eval,he,ha] at h
theorem args_checks (P:Program)(t:Tariff)(o:Oracle)(ht:TariffOK t)(ho:OracleOK P o)(env:List Value)(fuel:Nat)(es:List Expr)(a:Args)
 (h:args t o env fuel es=some a):Checks P a.asks:=by
 unfold TariffOK at ht
 cases fuel with
 | zero=>simp [args] at h
 | succ fuel=>
  cases es with
  | nil=>simp [args] at h;subst a;exact checks_nil P
  | cons e es=>
    cases he:eval t o env fuel e with
    | none=>simp [args,he] at h
    | some x=>
      cases hs:args t o env fuel es with
      | none=>simp [args,he,hs] at h
      | some y=>
        simp [args,he,hs] at h;subst a
        exact checks_append.2 ⟨eval_checks P t o ht ho env fuel e x he,args_checks P t o ht ho env fuel es y hs⟩
end

/-- Finite unfolding with a globally sound tariff; no assumed recursive results. -/
def close (P:Program)(t:Tariff)(syntaxFuel:Nat):Nat→Oracle
 | 0=>fun _ _=>none
 | k+1=>fun f vs=>do
    let d←P.defs[f]?
    let (env,e)←match d.body with
     | .plain e=>some (vs,e)
     | .ruled rs=>firstMatch rs vs
    let a←eval t (close P t syntaxFuel k) env syntaxFuel e
    pure (a.v,a.b)
theorem close_sound (P:Program)(t:Tariff)(ht:TariffOK t)(syntaxFuel k:Nat):OracleOK P (close P t syntaxFuel k):=by
 induction k with
 | zero=>intro f vs v b h;simp [close] at h
 | succ k ih=>
   intro f vs v b h
   cases hd:P.defs[f]? with
   | none=>simp [close,hd] at h
   | some d=>
     cases hb:d.body with
     | plain e=>
       cases he:eval t (close P t syntaxFuel k) vs syntaxFuel e with
       | none=>simp [close,hd,hb,he] at h
       | some a=>
         simp [close,hd,hb,he] at h;rcases h with ⟨rfl,rfl⟩
         exact ⟨d,e,vs,hd,Or.inl ⟨hb,rfl⟩,eval_sound P t _ vs syntaxFuel e a he (eval_checks P t _ ht ih vs syntaxFuel e a he)⟩
     | ruled rs=>
       cases hm:firstMatch rs vs with
       | none=>simp [close,hd,hb,hm] at h
       | some ee=>
         rcases ee with ⟨env,e⟩
         cases he:eval t (close P t syntaxFuel k) env syntaxFuel e with
         | none=>simp [close,hd,hb,hm,he] at h
         | some a=>
           simp [close,hd,hb,hm,he] at h;rcases h with ⟨rfl,rfl⟩
           exact ⟨d,e,env,hd,Or.inr ⟨rs,hb,hm⟩,eval_sound P t _ env syntaxFuel e a he (eval_checks P t _ ht ih env syntaxFuel e a he)⟩
theorem closed_entry_bound {P x d e t syntaxFuel k a}(ht:TariffOK t)(hd:P.defs[P.entry]?=some d)(hb:d.body=.plain e)
 (h:eval t (close P t syntaxFuel k) [x] syntaxFuel e=some a):
 ∃ p,Returns P x a.v p ∧ p=entryQuote.price+a.b:=
 entry_bound hd hb h (eval_checks P t _ ht (close_sound P t ht syntaxFuel k) [x] syntaxFuel e a h)
#print axioms closed_entry_bound
end LoomE3.Exact646
