import Shelf4.Colours.Price.CE
set_option linter.all false
set_option linter.deprecated false
namespace LoomE4.Allow639
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000
set_option linter.unusedSimpArgs false
def argsNil : Args:=⟨[],⟨0,0⟩,[]⟩
def argsCons (a:Out)(b:Args):Args:=⟨a.v::b.vs,a.p+b.p,a.asks++b.asks⟩
def emitOp (n:Nat)(s:Site)(op:Op)(a:Args):Option Out:=
 match op.event a.vs with
 | some (q,.ret v)=>some (emit a v q (bid n s op))
 | _=>none
mutual
def rawEval (n:Nat)(o:Oracle)(env:List Value):Expr→Option Out
 | .loc s i=>env[i]?.map (fun v=>fixed v localQuote unit)
 | .lit s v=>some (fixed v literalQuote unit)
 | .letIn s a b=>do
   let x←rawEval n o env a
   let y←rawEval n o (x.v::env) b
   pure (x.seq y)
 | .call s f es=>do
   let a←rawArgs n o env es
   let (v,p)←o f a.vs
   pure (callEmit a f v {callQuote with operands:=a.vs} unit p)
 | .prim s op l r=>do
   let x←rawEval n o env l
   let y←rawEval n o env r
   emitOp n s (.prim op) (argsCons x (argsCons y argsNil))
 | .len s t=>do
   let x←rawEval n o env t
   emitOp n s .len (argsCons x argsNil)
 | .get s t i=>do
   let x←rawEval n o env t
   let y←rawEval n o env i
   emitOp n s .get (argsCons x (argsCons y argsNil))
 | .caseOf s e c [(j,a)] (some b)=>do
   let x←rawEval n o env e
   match x.v with
   | .case c' t v=>
     if c'=c then
       if j=t then (rawEval n o (v::env) a).map x.seq
       else (rawEval n o env b).map x.seq
     else none
   | _=>none
 | _=>none
def rawArgs (n:Nat)(o:Oracle)(env:List Value):List Expr→Option Args
 | []=>some argsNil
 | e::es=>do
   let a←rawEval n o env e
   let b←rawArgs n o env es
   pure (argsCons a b)
end
def argsRead (P:Program)(n:Nat)(o:Oracle)(env:List Value)(es:List Expr):Option Args:=(evalArgs P n o env es).map ArgsRes.out
mutual
theorem raw_eq (P:Program)(n:Nat)(o:Oracle)(env:List Value)(e:Expr):
 rawEval n o env e=readEval P n o env e := by
 cases e with
 | loc s i=>simp only [rawEval,readEval,eval]; split <;> rename_i h <;> simp [h,locRes]
 | lit s v=>rfl
 | letIn s a b=>
   simp only [rawEval,readEval,eval,raw_eq P n o env a]
   cases ha:eval P n o env a with
   | none=>rfl
   | some x=>
     simp only [Option.map_some,Option.bind_some,Bind.bind,Pure.pure,Option.bind]
     rw [raw_eq P n o (x.out.v::env) b]
     unfold readEval
     cases eval P n o (x.out.v::env) b <;> rfl
 | call s f es=>
   simp only [rawEval,readEval,eval,rawArgs_eq P n o env es,argsRead]
   cases ha:evalArgs P n o env es with
   | none=>rfl
   | some x=>
     simp only [Option.map_some,Option.bind_some,Bind.bind,Pure.pure,Option.bind]
     cases o f x.out.vs <;> rfl
 | prim s op l r=>
   simp only [rawEval,readEval,eval,raw_eq P n o env l]
   cases ha:eval P n o env l with
   | none=>rfl
   | some x=>
     simp only [Option.map_some,Option.bind_some,Bind.bind,Pure.pure,Option.bind]
     rw [raw_eq P n o env r]
     unfold readEval
     cases hb:eval P n o env r with
     | none=>rfl
     | some y=>
       simp only [Option.map_some,Option.bind_some,Bind.bind,Pure.pure,Option.bind]
       unfold emitOp
       have hh:(argsCons x.out (argsCons y.out argsNil))=(consArgs x (consArgs y (nilArgs P env))).out:=rfl
       rw [hh]
       split <;> try split <;> simp_all [Bind.bind,Pure.pure,Option.bind,Option.map,locRes,primRes,lenRes,getRes]
 | len s t=>
   simp only [rawEval,readEval,eval,raw_eq P n o env t]
   cases ha:eval P n o env t with
   | none=>rfl
   | some x=>
     simp only [Option.map_some,Option.bind_some,Bind.bind,Pure.pure,Option.bind]
     unfold emitOp
     have hh:argsCons x.out argsNil=(consArgs x (nilArgs P env)).out:=rfl
     rw [hh];split <;> try split <;> simp_all [Bind.bind,Pure.pure,Option.bind,Option.map,locRes,primRes,lenRes,getRes]
 | get s t i=>
   simp only [rawEval,readEval,eval,raw_eq P n o env t]
   cases ha:eval P n o env t with
   | none=>rfl
   | some x=>
     simp only [Option.map_some,Option.bind_some,Bind.bind,Pure.pure,Option.bind]
     rw [raw_eq P n o env i]
     unfold readEval
     cases hb:eval P n o env i with
     | none=>rfl
     | some y=>
       simp only [Option.map_some,Option.bind_some,Bind.bind,Pure.pure,Option.bind]
       unfold emitOp
       have hh:argsCons x.out (argsCons y.out argsNil)=(consArgs x (consArgs y (nilArgs P env))).out:=rfl
       rw [hh];split <;> try split <;> simp_all [Bind.bind,Pure.pure,Option.bind,Option.map,locRes,primRes,lenRes,getRes]
 | caseOf s e c as el=>
   rcases as with _|⟨a,_|⟨b,bs⟩⟩ <;> cases el <;> try rfl
   rcases a with ⟨j,a⟩
   rename_i b
   simp only [rawEval,readEval,eval,raw_eq P n o env e]
   cases ha:eval P n o env e with
   | none=>rfl
   | some x=>
     simp only [Option.map_some,Option.bind_some,Bind.bind,Pure.pure,Option.bind]
     rcases x with ⟨⟨val,p,asks⟩,sound⟩
     cases val with
     | nat a=>rfl
     | tuple vs=>rfl
     | case c' t v=>
       by_cases hc:c'=c
       · subst c'
         simp only [EvalRes.out,Out.v,ite_true,dif_pos rfl]
         by_cases hj:j=t
         · subst t
           simp only [ite_true,dif_pos rfl]
           rw [raw_eq P n o (v::env) a]
           unfold readEval
           cases eval P n o (v::env) a <;> rfl
         · simp only [hj,ite_false,dif_neg hj]
           rw [raw_eq P n o env b]
           unfold readEval
           cases eval P n o env b <;> rfl
       · simp [hc]

 | tup s es=>rfl
 | cas s ch j e=>rfl
theorem rawArgs_eq (P:Program)(n:Nat)(o:Oracle)(env:List Value)(es:List Expr):
 rawArgs n o env es=argsRead P n o env es := by
 cases es with
 | nil=>rfl
 | cons e es=>
   simp only [rawArgs,argsRead,evalArgs,raw_eq P n o env e,readEval]
   cases ha:eval P n o env e with
   | none=>rfl
   | some a=>
     simp only [Option.map_some,Option.bind_some,Bind.bind,Pure.pure,Option.bind]
     rw [rawArgs_eq P n o env es]
     unfold argsRead
     cases evalArgs P n o env es <;> rfl
end
theorem raw_sound {P n o env e a}(h:rawEval n o env e=some a)(hc:Checks P a.asks):Bound P (.eval env e) a.v a.p :=
 readSound ((raw_eq P n o env e).symm.trans h) hc
end LoomE4.Allow639
