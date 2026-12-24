import LoomE4.Run
namespace LoomE4.Choices640
set_option maxHeartbeats 30000000
set_option maxRecDepth 100000
set_option linter.unusedSimpArgs false
structure Rename where
 name : String → String
 inj : ∀ {x y}, name x = name y → x = y
 opt : name "option" = "option"
 ord : name "order" = "order"
 tru : name "truth" = "truth"

def choice (r:Rename)(c:Choice) : Choice := ⟨r.name c.name,c.count⟩
@[simp] theorem choice_eq (r:Rename)(c d:Choice) : choice r c = choice r d ↔ c=d := by
 cases c; cases d
 simp only [choice,Choice.mk.injEq]
 exact ⟨fun ⟨h,k⟩=>⟨r.inj h,k⟩,fun ⟨h,k⟩=>⟨congrArg r.name h,k⟩⟩
@[simp] theorem choice_option (r:Rename) : choice r option=option := by simp [choice,option,r.opt]
@[simp] theorem choice_order (r:Rename) : choice r order=order := by simp [choice,order,r.ord]
@[simp] theorem choice_truth (r:Rename) : choice r truth=truth := by simp [choice,truth,r.tru]

mutual
def val (r:Rename):Value→Value
 | .nat n=>.nat n
 | .tuple xs=>.tuple (vals r xs)
 | .case c j v=>.case (choice r c) j (val r v)
def vals (r:Rename):List Value→List Value
 | []=>[]
 | v::vs=>val r v::vals r vs
end
@[simp] theorem vals_map (r:Rename)(vs:List Value) : vals r vs=vs.map (val r) := by
 induction vs with
 | nil=>rfl
 | cons _ _ ih=>simp [vals,ih]
@[simp] theorem val_nat (r:Rename)(n:Nat) : val r (.nat n)=.nat n := rfl
@[simp] theorem val_tuple (r:Rename)(xs:List Value) : val r (.tuple xs)=.tuple (xs.map (val r)) := by simp [val]
@[simp] theorem val_case (r:Rename)(c:Choice)(j:Nat)(v:Value) : val r (.case c j v)=.case (choice r c) j (val r v) := rfl
@[simp] theorem val_none (r:Rename) : val r Value.none=Value.none := by simp [Value.none,Value.empty]
@[simp] theorem val_h (r:Rename)(v:Value) : (val r v).h=v.h := by cases v <;> simp [Value.h]
@[simp] theorem val_hs (r:Rename)(vs:List Value) : (vs.map (val r)).map Value.h=vs.map Value.h := by
 induction vs with
 | nil=>rfl
 | cons _ _ ih=>simp [ih]
@[simp] theorem val_order (r:Rename)(x y:Nat):val r (orderOf x y)=orderOf x y := by simp [orderOf,Value.empty]

mutual
def expr (r:Rename):Expr→Expr
 | .loc s i=>.loc s i
 | .lit s v=>.lit s (val r v)
 | .letIn s a b=>.letIn s (expr r a) (expr r b)
 | .call s f es=>.call s f (exprs r es)
 | .tup s es=>.tup s (exprs r es)
 | .cas s c j e=>.cas s (choice r c) j (expr r e)
 | .caseOf s e c as el=>.caseOf s (expr r e) (choice r c) (arms r as) (elseExpr r el)
 | .prim s op l h=>.prim s op (expr r l) (expr r h)
 | .len s e=>.len s (expr r e)
 | .get s t i=>.get s (expr r t) (expr r i)
def exprs (r:Rename):List Expr→List Expr
 | []=>[]
 | a::as=>expr r a::exprs r as
def arms (r:Rename):List (Nat×Expr)→List (Nat×Expr)
 | []=>[]
 | (j,e)::as=>(j,expr r e)::arms r as
def elseExpr (r:Rename):Option Expr→Option Expr
 | none=>none
 | some e=>some (expr r e)
end
def pattern (r:Rename):Pattern→Pattern
 | .var=>.var
 | .con0 c j=>.con0 (choice r c) j
 | .con1 c j p=>.con1 (choice r c) j (pattern r p)
def rule (r:Rename)(a:Rule):Rule:=⟨a.patterns.map (pattern r),expr r a.body⟩
def body (r:Rename):Body→Body
 | .plain e=>.plain (expr r e)
 | .ruled rs=>.ruled (rs.map (rule r))
def defn (r:Rename)(d:Def):Def:=⟨d.name,d.arity,body r d.body⟩
def program (r:Rename)(P:Program):Program:={P with declared:=P.declared.map (choice r),defs:=P.defs.map (defn r)}
@[simp] theorem program_entry (r:Rename)(P:Program):(program r P).entry=P.entry := rfl
def quote (r:Rename)(q:Quote):Quote:={q with operands:=q.operands.map (val r)}
def refusal (r:Rename)(f:Refusal):Refusal:={f with operands:=f.operands.map (val r)}
def ending (r:Rename):End→End
 | .returned v=>.returned (val r v)
 | .failed f vs=>.failed f (vs.map (val r))
 | .cut f=>.cut (refusal r f)
 | .interrupted i b=>.interrupted i b
 | .malformed=>.malformed
def outcome (r:Rename)(o:Outcome):Outcome:=⟨ending r o.result,o.bal,o.trace⟩
def op (r:Rename):Op→Op
 | .cas c j=>.cas (choice r c) j
 | x=>x
def control (r:Rename):Control→Control
 | .enter v=>.enter (val r v)
 | .eval env e=>.eval (env.map (val r)) (expr r e)
 | .obtain env s o done todo=>.obtain (env.map (val r)) s (op r o) (done.map (val r)) (exprs r todo)
 | .transfer f vs=>.transfer f (vs.map (val r))
 | .ret v=>.ret (val r v)
def frame (r:Rename):Frame→Frame
 | .letBody env e=>.letBody (env.map (val r)) (expr r e)
 | .child env s o done todo=>.child (env.map (val r)) s (op r o) (done.map (val r)) (exprs r todo)
 | .arms env c as el=>.arms (env.map (val r)) (choice r c) (arms r as) (elseExpr r el)
def config (r:Rename)(c:Config):Config:=⟨control r c.control,c.stack.map (frame r),c.bal,c.trace⟩
def next (r:Rename):Next→Next
 | .go c=>.go (config r c)
 | .stop o=>.stop (outcome r o)
def planning (r:Rename):Plan→Plan
 | .move c k=>.move (control r c) (k.map (frame r))
 | .pay s q c k=>.pay s (quote r q) (control r c) (k.map (frame r))
 | .halt e=>.halt (ending r e)

theorem entry_site (r:Rename)(P:Program):(program r P).entrySite=P.entrySite := by
 unfold Program.entrySite program
 simp only [List.getElem?_map]
 cases P.defs[P.entry]? <;> rfl
theorem pat_fit (r:Rename)(p:Pattern)(v:Value):
 (pattern r p).fit (val r v)=(p.fit v).map (List.map (val r)) := by
 induction p generalizing v with
 | var=>rfl
 | con0 c j=>
   cases v <;> try rfl
   rename_i c' j' payload
   cases payload <;> try rfl
   rename_i xs
   cases xs <;> simp [Pattern.fit,pattern,val,vals,choice_eq]
 | con1 c j p ih=>
   cases v <;> try rfl
   simp [Pattern.fit,pattern,ih]
   split <;> simp
theorem head_fit (r:Rename)(ps:List Pattern)(vs:List Value):
 fitHead (ps.map (pattern r)) (vs.map (val r))=(fitHead ps vs).map (List.map (val r)) := by
 induction ps generalizing vs with
 | nil=>cases vs <;> rfl
 | cons p ps ih=>
   cases vs with
   | nil=>rfl
   | cons v vs=>
     simp only [List.map_cons,fitHead,pat_fit,ih]
     cases p.fit v <;> cases fitHead ps vs <;> simp
theorem first_match (r:Rename)(rs:List Rule)(vs:List Value):
 firstMatch (rs.map (rule r)) (vs.map (val r))=(firstMatch rs vs).map (fun (bs,e)=>(bs.map (val r),expr r e)) := by
 induction rs with
 | nil=>rfl
 | cons a as ih=>
   simp only [List.map_cons,firstMatch,rule,head_fit]
   cases fitHead a.patterns vs <;> simp [ih]
theorem find_arm (r:Rename)(j:Nat)(as:List (Nat×Expr)):
 findArm j (arms r as)=(findArm j as).map (expr r) := by
 induction as with
 | nil=>rfl
 | cons a as ih=>rcases a with ⟨i,e⟩;simp [arms,findArm];split <;> simp [ih]
theorem analyse_eq (r:Rename)(env:List Value)(c:Choice)(as:List (Nat×Expr))(el:Option Expr)(v:Value):
 analyse (env.map (val r)) (choice r c) (arms r as) (elseExpr r el) (val r v)=(analyse env c as el v).map (control r) := by
 cases v <;> try simp [analyse,control]
 rename_i c' j v
 by_cases h:c'=c
 · subst c';simp [find_arm,analyse]
   cases findArm j as <;> cases el <;> simp [elseExpr,control]
 · simp [analyse,h,control]

theorem prim_eq (r:Rename)(p:PrimOp)(x y:Value):
 primEvent p (val r x) (val r y)=((primEvent p x y).1,val r (primEvent p x y).2) := by
 cases p <;> cases x <;> cases y <;> simp [primEvent,wrongQuote,Value.h,divmodOf]
theorem len_eq (r:Rename)(v:Value):
 lengthEvent (val r v)=((lengthEvent v).1,val r (lengthEvent v).2) := by
 cases v <;> simp [lengthEvent,Value.h]
theorem get_eq (r:Rename)(t i:Value):
 getEvent (val r t) (val r i)=((getEvent t i).1,val r (getEvent t i).2) := by
 cases t <;> cases i <;> simp [getEvent,Value.h,List.getElem?_map]
 rename_i xs n
 cases xs[n]? <;> simp
@[simp] theorem tuple_quote (r:Rename)(vs:List Value):tupleQuote (vs.map (val r))=tupleQuote vs := by
 simp only [tupleQuote,List.length_map,val_hs]
@[simp] theorem case_quote (r:Rename)(v:Value):caseQuote (val r v)=caseQuote v := by simp [caseQuote]
theorem priced_eq (r:Rename)(o:Op)(vs:List Value):
 Op.priced (op r o) (vs.map (val r))=(Op.priced o vs).map (fun p=>(p.1,control r p.2)) := by
 cases o
 all_goals try simp [op,Op.priced,control]
 all_goals cases vs with
 | nil=>rfl
 | cons v tail=>
   cases tail with
   | nil=>try simp [op,Op.priced,control,len_eq];try rfl
   | cons u tail=>cases tail <;> simp [op,Op.priced,control,prim_eq,len_eq,get_eq]
theorem event_eq (r:Rename)(o:Op)(vs:List Value):
 Op.event (op r o) (vs.map (val r))=(Op.event o vs).map (fun p=>(quote r p.1,control r p.2)) := by
 simp only [Op.event,priced_eq]
 cases Op.priced o vs <;> rfl

theorem plan_eq (r:Rename)(P:Program)(c:Control)(k:List Frame):
 plan (program r P) (control r c) (k.map (frame r))=planning r (plan P c k) := by
 cases c with
 | enter v=>simp [plan,control,planning,entry_site,quote,entryQuote,Quote.known]
 | eval env e=>
   cases e <;> simp [plan,control,expr,planning,frame,exprs,op,quote,localQuote,literalQuote,Quote.known,List.getElem?_map]
   rename_i s i
   cases env[i]? <;> rfl
 | obtain env s o done todo=>
   cases todo with
   | cons e es=>simp [plan,control,exprs,planning,frame]
   | nil=>
     simp only [control,exprs,plan,event_eq]
     cases he:Op.event o done with
     | none=>rfl
     | some p=>rcases p with ⟨q,c⟩;rfl
 | transfer f vs=>
   simp only [control,plan,program,List.getElem?_map]
   cases he:P.defs[f]? with
   | none=>rfl
   | some d=>
     simp only [Option.map_some,defn]
     cases hd:d.body with
     | plain e=>simp [body,planning,control]
     | ruled rs=>
       simp only [body,first_match]
       cases hf:firstMatch rs vs with
       | none=>rfl
       | some v=>rcases v with ⟨bs,e⟩;rfl
 | ret v=>
   cases k with
   | nil=>rfl
   | cons x xs=>
     cases x with
     | letBody env e=>rfl
     | child env s o done todo=>simp [control,frame,plan,planning]
     | arms env c as el=>
       simp only [control,List.map_cons,frame,plan,analyse_eq]
       cases ha:analyse env c as el v <;> rfl
theorem pay_eq (r:Rename)(σ:Schedule)(s:Site)(q:Quote)(c:Control)(k:List Frame)(b:Pair)(t:List Event):
 pay σ s (quote r q) (control r c) (k.map (frame r)) b t = next r (pay σ s q c k b t) := by
 unfold pay
 simp only [quote]
 by_cases h0:σ.hits s (visitOf s t) .beforeQuote=true <;>
 by_cases hw:b.W<q.work <;>
 by_cases hc:b.C<q.cons <;>
 by_cases hh:σ.hits s (visitOf s t) .hold=true <;>
 by_cases hm:σ.hits s (visitOf s t) .commit=true <;>
 simp only [h0,hw,hc,hh,hm,ite_true,ite_false]
 all_goals try rfl
 all_goals cases σ <;> rfl

theorem step_eq (r:Rename)(P:Program)(σ:Schedule)(c:Config):
 step (program r P) σ (config r c)=next r (step P σ c) := by
 unfold step
 change (match plan (program r P) (control r c.control) (c.stack.map (frame r)) with
 | .move c' k=>Next.go ⟨c',k,c.bal,c.trace⟩
 | .pay s q c' k=>pay σ s q c' k c.bal c.trace
 | .halt e=>Next.stop ⟨e,c.bal,c.trace⟩)=_
 rw [plan_eq]
 cases he:plan P c.control c.stack <;> simp [planning,next,config,outcome,pay_eq]
theorem reach_rename (r:Rename){P σ c d}(h:Reach P σ c d):
 Reach (program r P) σ (config r c) (config r d) := by
 induction h with
 | refl=>exact .refl _
 | step h1 h2 ih=>apply Reach.step _ ih;rw [step_eq,h1];rfl
theorem runs_rename (r:Rename){P σ x k o}(h:Runs P σ x k o):
 Runs (program r P) σ (val r x) k (outcome r o) := by
 obtain ⟨c,h1,h2⟩:=h
 refine ⟨config r c,reach_rename r h1,?_⟩
 rw [step_eq,h2];rfl
theorem reach_back (r:Rename){P σ a d}
 (h:Reach (program r P) σ a d):
 ∀ c,a=config r c→∃ e,Reach P σ c e ∧ d=config r e := by
 induction h with
 | refl a=>intro c he;exact ⟨c,.refl _,he⟩
 | @step a a' d hs hr ih=>
   intro c hc;subst a
   rw [step_eq] at hs
   cases he:step P σ c with
   | stop o=>rw [he] at hs;cases hs
   | go a=>
     rw [he] at hs
     have ha:config r a=a':=by simpa [next] using hs
     obtain ⟨e,he',hf⟩:=ih a ha.symm
     exact ⟨e,.step he he',hf⟩
theorem runs_back (r:Rename){P σ x k o}
 (h:Runs (program r P) σ (val r x) k o):
 ∃ p,Runs P σ x k p ∧ o=outcome r p := by
 obtain ⟨d,hr,hs⟩:=h
 obtain ⟨c,hc,hd⟩:=reach_back r hr (start x k) rfl
 rw [hd,step_eq] at hs
 cases he:step P σ c with
 | go a=>rw [he] at hs;cases hs
 | stop p=>
   rw [he] at hs
   exact ⟨p,⟨c,hc,he⟩,by simpa [next] using (Next.stop.inj hs).symm⟩
theorem price_rename (r:Rename)(o:Outcome):total (outcome r o).trace=total o.trace := rfl
#print axioms plan_eq
#print axioms step_eq
#print axioms runs_rename
#print axioms runs_back
#print axioms price_rename
end LoomE4.Choices640
