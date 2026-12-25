import Shelf4.Colours.Price.Price
set_option linter.all false
set_option linter.deprecated false
namespace LoomE4.Allow639
open ColourPrice631
set_option maxHeartbeats 40000000
set_option maxRecDepth 100000
set_option linter.unusedSimpArgs false
@[simp] theorem pair_zero_left (p:Pair):(⟨0,0⟩:Pair)+p=p:=by apply Pair.ext' <;> simp
@[simp] theorem pair_zero_right (p:Pair):p+(⟨0,0⟩:Pair)=p:=by apply Pair.ext' <;> simp
theorem pair_assoc (a b c:Pair):a+b+c=a+(b+c):=by apply Pair.ext' <;> simp [Nat.add_assoc]
def Bound (P:Program)(c:Control)(v:Value)(p:Pair):Prop:=∃ q,Priced P c v q ∧ q≤p
theorem ple_refl (p:Pair):p≤p:=⟨Nat.le_refl _,Nat.le_refl _⟩
theorem ple_add {a b c d:Pair}(h:a≤b)(j:c≤d):a+c≤b+d:=⟨Nat.add_le_add h.1 j.1,Nat.add_le_add h.2 j.2⟩
theorem ple_trans {a b c:Pair}(h:a≤b)(j:b≤c):a≤c:=⟨Nat.le_trans h.1 j.1,Nat.le_trans h.2 j.2⟩
theorem Bound.weaken {P c v p q}(h:Bound P c v p)(hp:p≤q):Bound P c v q:=by
 obtain ⟨b,hb,hle⟩:=h;exact ⟨b,hb,ple_trans hle hp⟩
inductive Ask where
 | charge (q:Quote)(b:Pair)
 | invoke (f:Nat)(vs:List Value)(v:Value)(p:Pair)
def Ask.ok (P:Program):Ask→Prop
 | .charge q b=>q.price≤b
 | .invoke f vs v p=>Bound P (.transfer f vs) v p
def Checks (P:Program)(xs:List Ask):Prop:=∀ a∈xs,a.ok P
theorem checks_append {P a b}:Checks P (a++b) ↔ Checks P a ∧ Checks P b := by simp [Checks]; grind
theorem checks_cons {P a as}:Checks P (a::as) ↔ a.ok P ∧ Checks P as := by simp [Checks] <;> grind
theorem checks_nil (P:Program):Checks P [] := by simp [Checks]
structure Out where
 v:Value
 p:Pair
 asks:List Ask
structure Args where
 vs:List Value
 p:Pair
 asks:List Ask
def Out.seq (a b:Out):Out:=⟨b.v,a.p+b.p,a.asks++b.asks⟩
def ArgSound (P:Program)(env:List Value)(es:List Expr)(a:Args):Prop:=
 ∀ s op done v q,Bound P (.obtain env s op (done++a.vs) []) v q →
 Bound P (.obtain env s op done es) v (a.p+q)
def EvalSound (P:Program)(env:List Value)(e:Expr)(a:Out):Prop:=
 Checks P a.asks→Bound P (.eval env e) a.v a.p
def ArgsSound (P:Program)(env:List Value)(es:List Expr)(a:Args):Prop:=
 Checks P a.asks→ArgSound P env es a
structure EvalRes (P:Program)(env:List Value)(e:Expr) where
 out:Out
 sound:EvalSound P env e out
structure ArgsRes (P:Program)(env:List Value)(es:List Expr) where
 out:Args
 sound:ArgsSound P env es out
abbrev Oracle:=Nat→List Value→Option (Value×Pair)
def bid (n:Nat)(s:Site)(op:Op):Pair:=
 nKTariffs n (match op with
 | .call _=>.unit
 | .get=>.get
 | .len=>.len
 | .prim .compare=>if s.definition="rows"∧s.occurrence="s15" then .rowCmp else .cmp
 | .prim .sub=>.sub
 | .prim .shr=>.shr
 | .prim .band=>.band
 | _=>.unit)
def fixed (v:Value)(q:Quote)(p:Pair):Out:=⟨v,p,[.charge q p]⟩
def emit (a:Args)(v:Value)(q:Quote)(p:Pair):Out:=⟨v,a.p+p,a.asks++[.charge q p]⟩
def callEmit (a:Args)(f:Nat)(v:Value)(q:Quote)(p b:Pair):Out:=
 ⟨v,a.p+(p+b),a.asks++[.charge q p,.invoke f a.vs v b]⟩
theorem retBound (P:Program)(v:Value):Bound P (.ret v) v ⟨0,0⟩:=⟨_,.ret,ple_refl _⟩
theorem eventBound {P env s op vs q c v b p}
 (hq:op.event vs=some (q,c))(hb:q.price≤b)(h:Bound P c v p):
 Bound P (.obtain env s op vs []) v (b+p) := by
 obtain ⟨z,hz,hle⟩:=h
 exact ⟨_,.event hq hz,ple_add hb hle⟩
theorem emitBound {P env es a s op v q p}
 (hs:ArgsSound P env es a)(hq:op.event a.vs=some (q,.ret v))(h:Checks P (emit a v q p).asks):
 Bound P (.obtain env s op [] es) v (emit a v q p).p := by
 have ha:Checks P a.asks ∧ Checks P [.charge q p]:=(checks_append).1 h
 have hb:q.price≤p:= (checks_cons.1 ha.2).1
 have h':Bound P (.obtain env s op a.vs []) v (p+⟨0,0⟩):=eventBound hq hb (retBound P v)
 have h'':Bound P (.obtain env s op ([]++a.vs) []) v p:=by simpa using h'
 exact hs ha.1 s op [] v p h''
theorem callBound {P env es a s f v q p b}
 (hs:ArgsSound P env es a)(hq:(Op.call f).event a.vs=some (q,.transfer f a.vs))
 (h:Checks P (callEmit a f v q p b).asks):
 Bound P (.obtain env s (.call f) [] es) v (callEmit a f v q p b).p := by
 have ha:Checks P a.asks ∧ Checks P [.charge q p,.invoke f a.vs v b]:=(checks_append).1 h
 have hq':q.price≤p:=(checks_cons.1 ha.2).1
 have hb:Bound P (.transfer f a.vs) v b:=(checks_cons.1 (checks_cons.1 ha.2).2).1
 exact hs ha.1 s (.call f) [] v (p+b) (eventBound hq hq' hb)
theorem letBound {P env s a b w v p q}
 (h:Bound P (.eval env a) w p)(j:Bound P (.eval (w::env) b) v q):
 Bound P (.eval env (.letIn s a b)) v (p+q) := by
 obtain ⟨p',hp',hle⟩:=h;obtain ⟨q',hq',hle'⟩:=j
 exact ⟨_,.letIn hp' hq',ple_add hle hle'⟩
theorem caseBound {P env s e c arms els w v p q nc}
 (h:Bound P (.eval env e) w p)(ha:analyse env c arms els w=some nc)(j:Bound P nc v q):
 Bound P (.eval env (.caseOf s e c arms els)) v (p+q) := by
 obtain ⟨p',hp',hle⟩:=h;obtain ⟨q',hq',hle'⟩:=j
 exact ⟨_,.caseOf hp' ha hq',ple_add hle hle'⟩
theorem childBound {P env s op done e es w v p q}
 (h:Bound P (.eval env e) w p)(j:Bound P (.obtain env s op (done++[w]) es) v q):
 Bound P (.obtain env s op done (e::es)) v (p+q) := by
 obtain ⟨p',hp',hle⟩:=h;obtain ⟨q',hq',hle'⟩:=j
 exact ⟨_,.child hp' hq',ple_add hle hle'⟩
def unit : Pair:=⟨1,0⟩
def nilArgs (P:Program)(env:List Value):ArgsRes P env [] :=
 ⟨⟨[],⟨0,0⟩,[]⟩,by intro _ s op done v p h;simpa using h⟩
def consArgs {P env e es}(a:EvalRes P env e)(b:ArgsRes P env es):ArgsRes P env (e::es) :=
 ⟨⟨a.out.v::b.out.vs,a.out.p+b.out.p,a.out.asks++b.out.asks⟩,by
  intro h s op done v p hb
  have hh:=checks_append.1 h
  have h1:=a.sound hh.1
  have h2:=b.sound hh.2 s op (done++[a.out.v]) v p (by simpa using hb)
  have hc:=childBound h1 h2
  simpa [pair_assoc] using hc⟩
def litRes (P:Program)(env:List Value)(s:Site)(v:Value):EvalRes P env (.lit s v) :=
 ⟨fixed v literalQuote unit,by intro h;exact ⟨_,.lit,(checks_cons.1 h).1⟩⟩
def locRes (P:Program)(env:List Value)(s:Site)(i:Nat)(v:Value)(hv:env[i]?=some v):EvalRes P env (.loc s i) :=
 ⟨fixed v localQuote unit,by intro h;exact ⟨_,.loc hv,(checks_cons.1 h).1⟩⟩
def letRes {P env s e f}(a:EvalRes P env e)(b:EvalRes P (a.out.v::env) f):EvalRes P env (.letIn s e f) :=
 ⟨a.out.seq b.out,by intro h;have hc:=checks_append.1 h;exact letBound (a.sound hc.1) (b.sound hc.2)⟩
def caseYes {P env s e c j a b c' t w}(x:EvalRes P env e)(y:EvalRes P (w::env) a)
 (hx:x.out.v=.case c' t w)(hc:c'=c)(hj:j=t):EvalRes P env (.caseOf s e c [(j,a)] (some b)) :=
 ⟨x.out.seq y.out,by
  intro h;have hh:=checks_append.1 h
  exact caseBound (x.sound hh.1) (by simp [hx,analyse,hc,findArm,hj]) (y.sound hh.2)⟩
def caseNo {P env s e c j a b c' t w}(x:EvalRes P env e)(y:EvalRes P env b)
 (hx:x.out.v=.case c' t w)(hc:c'=c)(hj:j≠t):EvalRes P env (.caseOf s e c [(j,a)] (some b)) :=
 ⟨x.out.seq y.out,by
  intro h;have hh:=checks_append.1 h
  exact caseBound (x.sound hh.1) (by simp [hx,analyse,hc,findArm,hj]) (y.sound hh.2)⟩
def primRes {P env s op l r}(a:ArgsRes P env [l,r])(v:Value)(q:Quote)(b:Pair)
 (he:(Op.prim op).event a.out.vs=some (q,.ret v)):EvalRes P env (.prim s op l r) :=
 ⟨emit a.out v q b,by intro h;obtain ⟨p,hp,hp'⟩:=emitBound a.sound he h;exact ⟨p,.prim hp,hp'⟩⟩
def lenRes {P env s t}(a:ArgsRes P env [t])(v:Value)(q:Quote)(b:Pair)
 (he:Op.len.event a.out.vs=some (q,.ret v)):EvalRes P env (.len s t) :=
 ⟨emit a.out v q b,by intro h;obtain ⟨p,hp,hp'⟩:=emitBound a.sound he h;exact ⟨p,.len hp,hp'⟩⟩
def getRes {P env s t i}(a:ArgsRes P env [t,i])(v:Value)(q:Quote)(b:Pair)
 (he:Op.get.event a.out.vs=some (q,.ret v)):EvalRes P env (.get s t i) :=
 ⟨emit a.out v q b,by intro h;obtain ⟨p,hp,hp'⟩:=emitBound a.sound he h;exact ⟨p,.get hp,hp'⟩⟩
def callRes {P env s es f}(a:ArgsRes P env es)(v:Value)(b:Pair):EvalRes P env (.call s f es):=
 ⟨callEmit a.out f v {callQuote with operands:=a.out.vs} unit b,by
  intro h
  obtain ⟨p,hp,hp'⟩:=callBound a.sound rfl h
  exact ⟨p,.call hp,hp'⟩⟩

mutual
def eval (P:Program)(n:Nat)(o:Oracle)(env:List Value):(e:Expr)→Option (EvalRes P env e)
 | .loc s i=>match h:env[i]? with | some v=>some (locRes P env s i v h) | none=>none
 | .lit s v=>some (litRes P env s v)
 | .letIn s a b=>do
   let x←eval P n o env a
   let y←eval P n o (x.out.v::env) b
   pure (letRes x y)
 | .call s f es=>do
   let a←evalArgs P n o env es
   let (v,p)←o f a.out.vs
   pure (callRes a v p)
 | .prim s op l r=>do
   let x←eval P n o env l
   let y←eval P n o env r
   let a:=consArgs x (consArgs y (nilArgs P env))
   match h:(Op.prim op).event a.out.vs with
   | some (q,.ret v)=>some (primRes a v q (bid n s (.prim op)) h)
   | _=>none
 | .len s t=>do
   let x←eval P n o env t
   let a:=consArgs x (nilArgs P env)
   match h:Op.len.event a.out.vs with
   | some (q,.ret v)=>some (lenRes a v q (bid n s .len) h)
   | _=>none
 | .get s t i=>do
   let x←eval P n o env t
   let y←eval P n o env i
   let a:=consArgs x (consArgs y (nilArgs P env))
   match h:Op.get.event a.out.vs with
   | some (q,.ret v)=>some (getRes a v q (bid n s .get) h)
   | _=>none
 | .caseOf s e c [(j,a)] (some b)=>do
   let x←eval P n o env e
   match hx:x.out.v with
   | .case c' t v=>
      if hc:c'=c then
        if hj:j=t then
          let y←eval P n o (v::env) a
          pure (caseYes x y hx hc hj)
        else
          let y←eval P n o env b
          pure (caseNo x y hx hc hj)
      else none
   | _=>none
 | _=>none
def evalArgs (P:Program)(n:Nat)(o:Oracle)(env:List Value):(es:List Expr)→Option (ArgsRes P env es)
 | []=>some (nilArgs P env)
 | e::es=>do
   let a←eval P n o env e
   let b←evalArgs P n o env es
   pure (consArgs a b)
end
def readEval (P:Program)(n:Nat)(o:Oracle)(env:List Value)(e:Expr):Option Out:=(eval P n o env e).map EvalRes.out
theorem readSound {P n o env e a}(h:readEval P n o env e=some a)(ha:Checks P a.asks):Bound P (.eval env e) a.v a.p := by
 unfold readEval at h
 cases he:eval P n o env e with
 | none=>rw [he] at h;contradiction
 | some r=>rw [he] at h;simp at h;subst a;exact r.sound ha
end LoomE4.Allow639
