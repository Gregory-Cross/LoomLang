import Shelf4.Content
import Shelf4.Meaning
import Shelf.Meaning
namespace OldBridge686
open BothEditions
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000
set_option linter.unusedSimpArgs false

def site (s:LoomE3.Site):LoomE4.Site:=⟨s.definition,s.occurrence⟩
def op : LoomE3.PrimOp→LoomE4.PrimOp
 | .add=>.add | .sub=>.sub | .compare=>.compare
mutual
def expr : LoomE3.Expr→LoomE4.Expr
 | .loc s i=>.loc (site s) i
 | .lit s v=>.lit (site s) (lift v)
 | .letIn s a b=>.letIn (site s) (expr a) (expr b)
 | .call s f es=>.call (site s) f (exprs es)
 | .tup s es=>.tup (site s) (exprs es)
 | .cas s c j e=>.cas (site s) (choice c) j (expr e)
 | .prim s o l r=>.prim (site s) (op o) (expr l) (expr r)
 | .len s t=>.len (site s) (expr t)
 | .get s t i=>.get (site s) (expr t) (expr i)
 | .caseOf s e c as els=>.caseOf (site s) (expr e) (choice c) (arms as) (otherwise els)
def exprs : List LoomE3.Expr→List LoomE4.Expr
 | []=>[]
 | e::es=>expr e::exprs es
def arms : List (Nat×LoomE3.Expr)→List (Nat×LoomE4.Expr)
 | []=>[]
 | (j,e)::as=>(j,expr e)::arms as
def otherwise : Option LoomE3.Expr→Option LoomE4.Expr
 | none=>none
 | some e=>some (expr e)
end

def pattern : LoomE3.Pattern→LoomE4.Pattern
 | .var=>.var
 | .con0 c j=>.con0 (choice c) j
 | .con1 c j p=>.con1 (choice c) j (pattern p)
def rule (r:LoomE3.Rule):LoomE4.Rule:=⟨r.patterns.map pattern,expr r.body⟩
def body : LoomE3.Body→LoomE4.Body
 | .plain e=>.plain (expr e)
 | .ruled rs=>.ruled (rs.map rule)
def defn (d:LoomE3.Def):LoomE4.Def:=⟨d.name,d.arity,body d.body⟩
def program (P:LoomE3.Program):LoomE4.Program:=⟨P.declared.map choice,P.defs.map defn,P.entry⟩
def operation : LoomE3.Op→LoomE4.Op
 | .call f=>.call f | .tup=>.tup | .cas c j=>.cas (choice c) j
 | .prim o=>.prim (op o) | .len=>.len | .get=>.get
def ctrl : LoomE3.Control→LoomE4.Control
 | .enter v=>.enter (lift v)
 | .eval env e=>.eval (env.map lift) (expr e)
 | .obtain env s o vs es=>.obtain (env.map lift) (site s) (operation o) (vs.map lift) (exprs es)
 | .transfer f vs=>.transfer f (vs.map lift)
 | .ret v=>.ret (lift v)
def Plain (P:LoomE3.Program):Prop:=∀ d∈P.defs, ∃ e,d.body=.plain e

theorem choice_inj {a b:LoomE3.Choice}:choice a=choice b↔a=b := by cases a;cases b;simp [choice]

theorem findArm_lift (j:Nat)(as:List (Nat×LoomE3.Expr)):
    LoomE4.findArm j (arms as)=(LoomE3.findArm j as).map expr := by
  induction as with
  | nil=>rfl
  | cons a as ih=>rcases a with ⟨k,e⟩;simp [arms,LoomE3.findArm,LoomE4.findArm,ih];split <;> rfl

theorem analyse_lift (env:List LoomE3.Value)(c:LoomE3.Choice)(as:List (Nat×LoomE3.Expr))
    (els:Option LoomE3.Expr)(v:LoomE3.Value):
    LoomE4.analyse (env.map lift) (choice c) (arms as) (otherwise els) (lift v) =
      (LoomE3.analyse env c as els v).map ctrl := by
  cases v with
  | nat n=>rfl
  | tuple vs=>rfl
  | case c' j payload=>
    simp only [lift,LoomE4.analyse,LoomE3.analyse,choice_inj]
    split
    · rw [findArm_lift]
      cases LoomE3.findArm j as <;> cases els <;> rfl
    · rfl

theorem prim_lift (o:LoomE3.PrimOp)(x y:LoomE3.Value):
    (LoomE4.primEvent (op o) (lift x) (lift y)).2 = lift (LoomE3.primEvent o x y).2 := by
  cases o <;> cases x <;> cases y <;> try rfl
  simp [op,LoomE4.primEvent,LoomE3.primEvent]
  split <;> try rfl

theorem len_lift (v:LoomE3.Value):
    (LoomE4.lengthEvent (lift v)).2=lift (LoomE3.lengthEvent v).2 := by
  cases v <;> simp [lift_tuple,lift,LoomE4.lengthEvent,LoomE3.lengthEvent]

theorem get_lift (x y:LoomE3.Value):
    (LoomE4.getEvent (lift x) (lift y)).2=lift (LoomE3.getEvent x y).2 := by
  cases x <;> cases y <;> try rfl
  rename_i vs i
  simp only [lift_tuple,lift,LoomE4.getEvent,LoomE3.getEvent,List.getElem?_map]
  cases vs[i]? <;> rfl

theorem event_lift {o:LoomE3.Op}{vs:List LoomE3.Value}{q:LoomE3.Quote}{c:LoomE3.Control}
    (h:LoomE3.Op.event o vs=some (q,c)):
    ∃ q4,LoomE4.Op.event (operation o) (vs.map lift)=some (q4,ctrl c) := by
  cases o with
  | call f=>simp [LoomE3.Op.event,LoomE3.Op.priced] at h;obtain ⟨rfl,rfl⟩:=h;exact ⟨_,rfl⟩
  | tup=>simp [LoomE3.Op.event,LoomE3.Op.priced] at h;obtain ⟨rfl,rfl⟩:=h;simp [operation,LoomE4.Op.event,LoomE4.Op.priced,ctrl,lift_tuple]
  | cas ch j=>
    rcases vs with _|⟨v,_|⟨w,vs⟩⟩ <;> simp [LoomE3.Op.event,LoomE3.Op.priced] at h
    obtain ⟨rfl,rfl⟩:=h;exact ⟨_,rfl⟩
  | prim o=>
    rcases vs with _|⟨x,_|⟨y,_|⟨z,vs⟩⟩⟩ <;> simp [LoomE3.Op.event,LoomE3.Op.priced] at h
    obtain ⟨rfl,rfl⟩:=h
    simp [operation,LoomE4.Op.event,LoomE4.Op.priced,ctrl,prim_lift]
  | len=>
    rcases vs with _|⟨v,_|⟨w,vs⟩⟩ <;> simp [LoomE3.Op.event,LoomE3.Op.priced] at h
    obtain ⟨rfl,rfl⟩:=h
    simp [operation,LoomE4.Op.event,LoomE4.Op.priced,ctrl,len_lift]
  | get=>
    rcases vs with _|⟨x,_|⟨y,_|⟨z,vs⟩⟩⟩ <;> simp [LoomE3.Op.event,LoomE3.Op.priced] at h
    obtain ⟨rfl,rfl⟩:=h
    simp [operation,LoomE4.Op.event,LoomE4.Op.priced,ctrl,get_lift]

theorem gives_lift {P:LoomE3.Program}{c:LoomE3.Control}{v:LoomE3.Value}
    (hp:Plain P)(h:LoomE3.Gives P c v) : LoomE4.Gives (program P) (ctrl c) (lift v) := by
  induction h with
  | ret=>exact .ret
  | enter _ ih=>exact .enter ih
  | loc he=>exact .loc (by simp [List.getElem?_map,he])
  | lit=>exact .lit
  | letIn _ _ ih1 ih2=>exact .letIn ih1 ih2
  | call _ ih=>exact .call ih
  | tup _ ih=>exact .tup ih
  | cas _ ih=>exact .cas ih
  | prim _ ih=>exact .prim ih
  | len _ ih=>exact .len ih
  | get _ ih=>exact .get ih
  | caseOf _ ha _ ih1 ih2=>exact .caseOf ih1 (by rw [analyse_lift,ha];rfl) ih2
  | child _ _ ih1 ih2=>
    apply LoomE4.Gives.child ih1
    simpa [ctrl,List.map_append] using ih2
  | event he _ ih=>
    obtain ⟨q4,hq4⟩:=event_lift he
    exact .event hq4 ih
  | plain he hb _ ih=>exact .plain (by simp [program,List.getElem?_map,he]) (by simp [defn,hb,body]) ih
  | ruled he hb _ _ _=>
    obtain ⟨e,he'⟩:=hp _ (List.mem_of_getElem? he)
    rw [he'] at hb
    contradiction

theorem old_value_lift {P:LoomE3.Program}{f:Nat}{vs:List LoomE3.Value}{v:LoomE3.Value}
    (hp:Plain P)(h:P.value f vs=some v):
    (program P).value f (vs.map lift)=some (lift v) :=
  LoomE4.value_iff.mpr (gives_lift hp (LoomE3.value_iff.mp h))

#print axioms old_value_lift
end OldBridge686
