import LoomE3.Rules
/-
From the text of a body to a bound for its price. `eval` reads a body with given values, a bound for each operation and, for each call, an answer and a bound
that are claimed; it gives the value, the sum, and the list of what is still to prove. `eval_sound`: if all of that is proved, the body returns this value and
costs at most the sum. Loops are not done by it: each needs its own induction.
-/
set_option linter.all false
namespace LoomE3.Bounds
set_option maxHeartbeats 12000000
set_option maxRecDepth 20000

def BExpr (P:Program) (env:List Value) (e:Expr) (v:Value) (b:Pair):Prop :=
  ∃ p, Computes P env e v p ∧ p≤b
def BArgs (P:Program) (env:List Value) (es:List Expr) (vs:List Value) (b:Pair):Prop :=
  ∃ p, Obtains P env es vs p ∧ p≤b
def BCall (P:Program) (f:Nat) (vs:List Value) (v:Value) (b:Pair):Prop :=
  ∃ d e env, P.defs[f]? = some d ∧
    ((d.body = .plain e ∧ env = vs) ∨ ∃ rs,d.body = .ruled rs ∧ firstMatch rs vs = some (env,e)) ∧
    BExpr P env e v b
theorem le0 (p:Pair):⟨0,0⟩≤p:=⟨Nat.zero_le _,Nat.zero_le _⟩
theorem leR (p:Pair):p≤p:=⟨Nat.le_refl _,Nat.le_refl _⟩
theorem leT {a b c:Pair}(h:a≤b)(j:b≤c):a≤c:=⟨Nat.le_trans h.1 j.1,Nat.le_trans h.2 j.2⟩
theorem leA {a b c d:Pair}(h:a≤b)(j:c≤d):a+c≤b+d:=⟨Nat.add_le_add h.1 j.1,Nat.add_le_add h.2 j.2⟩
@[simp] theorem zeroR (p:Pair):p+⟨0,0⟩=p:=by apply Pair.ext' <;> simp
theorem BExpr.weaken {P env e v b c}(h:BExpr P env e v b)(hc:b≤c):BExpr P env e v c:=by
 obtain ⟨p,hp,hb⟩:=h;exact ⟨p,hp,leT hb hc⟩
theorem BArgs.nil (P:Program)(env:List Value):BArgs P env [] [] ⟨0,0⟩:=⟨_,obtains_nil,leR _⟩
theorem BArgs.cons {P env e es v vs b c}(h:BExpr P env e v b)(j:BArgs P env es vs c):
 BArgs P env (e::es) (v::vs) (b+c):=by
 obtain ⟨p,hp,hb⟩:=h;obtain ⟨q,hq,hc⟩:=j
 exact ⟨_,obtains_cons hp hq,leA hb hc⟩
theorem BExpr.letIn {P env s a b v w p q}(h:BExpr P env a v p)(j:BExpr P (v::env) b w q):
 BExpr P env (.letIn s a b) w (p+q):=by
 obtain ⟨p',hp,hp'⟩:=h;obtain ⟨q',hq,hq'⟩:=j
 exact ⟨_,computes_let hp hq,leA hp' hq'⟩
theorem BExpr.caseOf {P env s e c arms els v env' e' w p q}(h:BExpr P env e v p)
 (ha:analyse env c arms els v=some (.eval env' e'))(j:BExpr P env' e' w q):
 BExpr P env (.caseOf s e c arms els) w (p+q):=by
 obtain ⟨p',hp,hp'⟩:=h;obtain ⟨q',hq,hq'⟩:=j
 exact ⟨_,computes_caseOf hp ha hq,leA hp' hq'⟩
theorem BExpr.outside {P env s e c arms els v p}(h:BExpr P env e v p)
 (ha:analyse env c arms els v=some (.ret .none)):BExpr P env (.caseOf s e c arms els) .none p :=by
 obtain ⟨q,hq,hp⟩:=h;exact ⟨q,computes_caseOf_outside hq ha,hp⟩
theorem BExpr.call {P env s f es vs v p q b}(h:BArgs P env es vs p)(hq:callQuote.price≤q)(j:BCall P f vs v b):
 BExpr P env (.call s f es) v (p+q+b):=by
 obtain ⟨p',hp,hp'⟩:=h;obtain ⟨d,e,env',hd,hb,u,hu,hb'⟩:=j
 rcases hb with ⟨hb,rfl⟩|⟨rs,hb,hm⟩
 · exact ⟨_,computes_call hp hd hb hu,leA (leA hp' hq) hb'⟩
 · exact ⟨_,computes_call_ruled hp hd hb hm hu,leA (leA hp' hq) hb'⟩

inductive Ask where
 | charge (q:Quote)(b:Pair)
 | invoke (f:Nat)(vs:List Value)(v:Value)(b:Pair)
def Ask.ok (P:Program):Ask→Prop
 | .charge q b=>q.price≤b
 | .invoke f vs v b=>BCall P f vs v b
def Checks (P:Program)(xs:List Ask):Prop:=∀ x∈xs,x.ok P
@[simp] theorem checks_nil (P:Program):Checks P []:=by simp [Checks]
@[simp] theorem checks_cons {P a bs}:Checks P (a::bs) ↔ a.ok P ∧ Checks P bs:=by simp [Checks]
@[simp] theorem checks_append {P a b}:Checks P (a++b) ↔ Checks P a ∧ Checks P b:=by simp [Checks];grind
structure Out where
 v:Value
 b:Pair
 asks:List Ask
structure Args where
 vs:List Value
 b:Pair
 asks:List Ask
abbrev Tariff:=Site→Quote→Pair
abbrev Oracle:=Nat→List Value→Option (Value×Pair)
def fixed (v:Value)(q:Quote)(b:Pair):Out:=⟨v,b,[.charge q b]⟩
def seq (a b:Out):Out:=⟨b.v,a.b+b.b,a.asks++b.asks⟩
def outArgs (a:Out):Args:=⟨[a.v],a.b,a.asks⟩
def cons (a:Out)(b:Args):Args:=⟨a.v::b.vs,a.b+b.b,a.asks++b.asks⟩
def nil : Args:=⟨[],⟨0,0⟩,[]⟩
def emit (a:Args)(v:Value)(q:Quote)(p:Pair):Out:=⟨v,a.b+p,a.asks++[.charge q p]⟩
def app (a:Args)(f:Nat)(v:Value)(q b:Pair):Out:=⟨v,a.b+q+b,a.asks++[.charge callQuote q,.invoke f a.vs v b]⟩
def exactTariff : Tariff:=fun _ q=>q.price
mutual
def eval (t:Tariff)(o:Oracle)(env:List Value):Nat→Expr→Option Out
 | 0,_=>none
 | fuel+1,.loc s i=>env[i]?.map fun v=>fixed v localQuote (t s localQuote)
 | fuel+1,.lit s v=>some (fixed v literalQuote (t s literalQuote))
 | fuel+1,.letIn s e f=>do
    let a←eval t o env fuel e
    let b←eval t o (a.v::env) fuel f
    pure (seq a b)
 | fuel+1,.tup s es=>do
    let a←args t o env fuel es
    pure (emit a (.tuple a.vs) (tupleQuote a.vs) (t s (tupleQuote a.vs)))
 | fuel+1,.cas s c j e=>do
    let a←eval t o env fuel e
    pure (emit (outArgs a) (.case c j a.v) (caseQuote a.v) (t s (caseQuote a.v)))
 | fuel+1,.prim s op l r=>do
    let a←eval t o env fuel l
    let b←eval t o env fuel r
    let (q,v):=primEvent op a.v b.v
    pure (emit (cons a (outArgs b)) v q (t s q))
 | fuel+1,.len s e=>do
    let a←eval t o env fuel e
    let (q,v):=lengthEvent a.v
    pure (emit (outArgs a) v q (t s q))
 | fuel+1,.get s e i=>do
    let a←eval t o env fuel e
    let b←eval t o env fuel i
    let (q,v):=getEvent a.v b.v
    pure (emit (cons a (outArgs b)) v q (t s q))
 | fuel+1,.call s f es=>do
    let a←args t o env fuel es
    let (v,b)←o f a.vs
    pure (app a f v (t s callQuote) b)
 | fuel+1,.caseOf s e c as el=>do
    let a←eval t o env fuel e
    match analyse env c as el a.v with
    | some (.eval env' e')=>(eval t o env' fuel e').map (seq a)
    | some (.ret (.case c 0 (.tuple [])))=> if c=option then some ⟨Value.none,a.b,a.asks⟩ else none
    | _=>none
def args (t:Tariff)(o:Oracle)(env:List Value):Nat→List Expr→Option Args
 | 0,_=>none
 | fuel+1,[]=>some nil
 | fuel+1,e::es=>do
    let a←eval t o env fuel e
    let b←args t o env fuel es
    pure (cons a b)
end
theorem outArgs_sound {P env e} {a:Out}(h:BExpr P env e a.v a.b):BArgs P env [e] [a.v] a.b:=by
 obtain ⟨p,hp,hb⟩:=h;exact ⟨p,obtains_one hp,hb⟩
theorem BExpr.prim {P env s op l r v w p q b}(hl:BExpr P env l v p)(hr:BExpr P env r w q)(hb:(primEvent op v w).1.price≤b):
 BExpr P env (.prim s op l r) (primEvent op v w).2 (p+q+b):=by
 obtain ⟨a,ha,hle⟩:=hl;obtain ⟨c,hc,hle'⟩:=hr
 exact ⟨_,computes_prim ha hc,leA (leA hle hle') hb⟩
theorem BExpr.get {P env s e i v w p q b}(hl:BExpr P env e v p)(hr:BExpr P env i w q)(hb:(getEvent v w).1.price≤b):
 BExpr P env (.get s e i) (getEvent v w).2 (p+q+b):=by
 obtain ⟨a,ha,hle⟩:=hl;obtain ⟨c,hc,hle'⟩:=hr
 exact ⟨_,computes_get ha hc,leA (leA hle hle') hb⟩
theorem BExpr.len {P env s e v p b}(h:BExpr P env e v p)(hb:(lengthEvent v).1.price≤b):
 BExpr P env (.len s e) (lengthEvent v).2 (p+b):=by
 obtain ⟨a,ha,hle⟩:=h;exact ⟨_,computes_len ha,leA hle hb⟩
theorem BExpr.tup {P env s es vs p b}(h:BArgs P env es vs p)(hb:(tupleQuote vs).price≤b):
 BExpr P env (.tup s es) (.tuple vs) (p+b):=by
 obtain ⟨a,ha,hle⟩:=h;exact ⟨_,computes_tup ha,leA hle hb⟩
theorem BExpr.cas {P env s c j e v p b}(h:BExpr P env e v p)(hb:(caseQuote v).price≤b):
 BExpr P env (.cas s c j e) (.case c j v) (p+b):=by
 obtain ⟨a,ha,hle⟩:=h;exact ⟨_,computes_cas ha,leA hle hb⟩

mutual
theorem eval_sound (P:Program)(t:Tariff)(o:Oracle)(env:List Value)(fuel:Nat)(e:Expr)(a:Out)
 (h:eval t o env fuel e=some a)(hc:Checks P a.asks):BExpr P env e a.v a.b:=by
 cases fuel with
 | zero=>simp [eval] at h
 | succ fuel=>
  cases e with
  | loc s i=>
    cases he:env[i]? with
    | none=>simp [eval,he] at h
    | some v=>
      simp [eval,he] at h;subst a
      exact ⟨_,computes_loc he,(checks_cons.1 hc).1⟩
  | lit s v=>
    simp [eval] at h;subst a
    exact ⟨_,computes_lit,(checks_cons.1 hc).1⟩
  | letIn s e f=>
    cases he:eval t o env fuel e with
    | none=>simp [eval,he] at h
    | some x=>
      cases hf:eval t o (x.v::env) fuel f with
      | none=>simp [eval,he,hf] at h
      | some y=>
        simp [eval,he,hf] at h;subst a
        have hh:Checks P x.asks ∧ Checks P y.asks:=checks_append.1 hc
        exact BExpr.letIn (eval_sound P t o env fuel e x he hh.1)
          (eval_sound P t o (x.v::env) fuel f y hf hh.2)
  | tup s es=>
    cases he:args t o env fuel es with
    | none=>simp [eval,he] at h
    | some x=>
      simp [eval,he] at h;subst a
      have hh:Checks P x.asks ∧ Checks P [.charge (tupleQuote x.vs) (t s (tupleQuote x.vs))]:=checks_append.1 hc
      exact BExpr.tup (args_sound P t o env fuel es x he hh.1) (checks_cons.1 hh.2).1
  | cas s c j e=>
    cases he:eval t o env fuel e with
    | none=>simp [eval,he] at h
    | some x=>
      simp [eval,he] at h;subst a
      have hh:Checks P x.asks ∧ Checks P [.charge (caseQuote x.v) (t s (caseQuote x.v))]:=checks_append.1 hc
      exact BExpr.cas (eval_sound P t o env fuel e x he hh.1) (checks_cons.1 hh.2).1
  | prim s op l r=>
    cases hl:eval t o env fuel l with
    | none=>simp [eval,hl] at h
    | some x=>
      cases hr:eval t o env fuel r with
      | none=>simp [eval,hl,hr] at h
      | some y=>
        simp [eval,hl,hr] at h;subst a
        have hh:Checks P (x.asks++y.asks) ∧ Checks P [.charge (primEvent op x.v y.v).1 (t s (primEvent op x.v y.v).1)]:=checks_append.1 hc
        have hh2:=checks_append.1 hh.1
        exact BExpr.prim (eval_sound P t o env fuel l x hl hh2.1) (eval_sound P t o env fuel r y hr hh2.2) (checks_cons.1 hh.2).1
  | len s e=>
    cases he:eval t o env fuel e with
    | none=>simp [eval,he] at h
    | some x=>
      simp [eval,he] at h;subst a
      have hh:Checks P x.asks ∧ Checks P [.charge (lengthEvent x.v).1 (t s (lengthEvent x.v).1)]:=checks_append.1 hc
      exact BExpr.len (eval_sound P t o env fuel e x he hh.1) (checks_cons.1 hh.2).1
  | get s e i=>
    cases he:eval t o env fuel e with
    | none=>simp [eval,he] at h
    | some x=>
      cases hi:eval t o env fuel i with
      | none=>simp [eval,he,hi] at h
      | some y=>
        simp [eval,he,hi] at h;subst a
        have hh:Checks P (x.asks++y.asks) ∧ Checks P [.charge (getEvent x.v y.v).1 (t s (getEvent x.v y.v).1)]:=checks_append.1 hc
        have hh2:=checks_append.1 hh.1
        exact BExpr.get (eval_sound P t o env fuel e x he hh2.1) (eval_sound P t o env fuel i y hi hh2.2) (checks_cons.1 hh.2).1
  | call s f es=>
    cases he:args t o env fuel es with
    | none=>simp [eval,he] at h
    | some x=>
      cases ho:o f x.vs with
      | none=>simp [eval,he,ho] at h
      | some vb=>
        rcases vb with ⟨v,b⟩
        simp [eval,he,ho] at h;subst a
        have hh:Checks P x.asks ∧ Checks P [.charge callQuote (t s callQuote),.invoke f x.vs v b]:=checks_append.1 hc
        exact BExpr.call (args_sound P t o env fuel es x he hh.1) (checks_cons.1 hh.2).1 (checks_cons.1 (checks_cons.1 hh.2).2).1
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
            have hh:Checks P x.asks ∧ Checks P y.asks:=checks_append.1 hc
            exact BExpr.caseOf (eval_sound P t o env fuel e x he hh.1) ha (eval_sound P t o en fuel ee y hj hh.2)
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
                    exact BExpr.outside (eval_sound P t o env fuel e x he hc) ha
                  · simp [eval,he,ha,hc'] at h
        | _=>simp [eval,he,ha] at h
theorem args_sound (P:Program)(t:Tariff)(o:Oracle)(env:List Value)(fuel:Nat)(es:List Expr)(a:Args)
 (h:args t o env fuel es=some a)(hc:Checks P a.asks):BArgs P env es a.vs a.b:=by
 cases fuel with
 | zero=>simp [args] at h
 | succ fuel=>
  cases es with
  | nil=>simp [args] at h;subst a;exact BArgs.nil P env
  | cons e es=>
    cases he:eval t o env fuel e with
    | none=>simp [args,he] at h
    | some x=>
      cases hs:args t o env fuel es with
      | none=>simp [args,he,hs] at h
      | some y=>
        simp [args,he,hs] at h;subst a
        have hh:Checks P x.asks ∧ Checks P y.asks:=checks_append.1 hc
        exact BArgs.cons (eval_sound P t o env fuel e x he hh.1) (args_sound P t o env fuel es y hs hh.2)
end
theorem entry_bound {P x d e t o fuel a}(hd:P.defs[P.entry]?=some d)(hb:d.body=.plain e)
 (h:eval t o [x] fuel e=some a)(hc:Checks P a.asks):
 ∃ p,Returns P x a.v p ∧ p≤entryQuote.price+a.b:=by
 obtain ⟨p,hp,hp'⟩:=eval_sound P t o [x] fuel e a h hc
 exact ⟨_,program_returns_whole hd hb hp,leA (leR _) hp'⟩
end LoomE3.Bounds
