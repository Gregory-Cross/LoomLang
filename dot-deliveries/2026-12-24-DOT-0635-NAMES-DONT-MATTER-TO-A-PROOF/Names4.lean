import LoomE4.Run
namespace LoomE4.Names635
set_option maxHeartbeats 30000000
set_option maxRecDepth 100000
structure Rename where
 defn : String→String
 occ : String→String
 idef : ∀{x y},defn x=defn y→x=y
 iocc : ∀{x y},occ x=occ y→x=y
 empty : defn ""=""
 entry : occ "entry"="entry"
def site (r:Rename)(s:Site):Site:=⟨r.defn s.definition,r.occ s.occurrence⟩
theorem site_inj (r:Rename)(x y:Site):site r x=site r y ↔ x=y := by
 constructor
 · intro h;cases x;cases y;simp [site] at h
   obtain ⟨h1,h2⟩:=h
   simp [r.idef h1,r.iocc h2]
 · rintro rfl;rfl
mutual
def expr (r:Rename):Expr→Expr
 | .loc s i=>.loc (site r s) i
 | .lit s v=>.lit (site r s) v
 | .letIn s a b=>.letIn (site r s) (expr r a) (expr r b)
 | .call s f es=>.call (site r s) f (exprs r es)
 | .tup s es=>.tup (site r s) (exprs r es)
 | .cas s c j e=>.cas (site r s) c j (expr r e)
 | .caseOf s e c as el=>.caseOf (site r s) (expr r e) c (arms r as) (elseExpr r el)
 | .prim s op l h=>.prim (site r s) op (expr r l) (expr r h)
 | .len s e=>.len (site r s) (expr r e)
 | .get s t i=>.get (site r s) (expr r t) (expr r i)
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
def rule (r:Rename)(a:Rule):Rule:={a with body:=expr r a.body}
def body (r:Rename):Body→Body
 | .plain e=>.plain (expr r e)
 | .ruled rs=>.ruled (rs.map (rule r))
def defn (r:Rename)(d:Def):Def:=⟨r.defn d.name,d.arity,body r d.body⟩
def program (r:Rename)(P:Program):Program:={P with defs:=P.defs.map (defn r)}
def event (r:Rename)(e:Event):Event:={e with site:=site r e.site}
def interrupt (r:Rename)(i:Interrupt):Interrupt:={i with site:=site r i.site}
def schedule (r:Rename)(σ:Schedule):Schedule:=σ.map (interrupt r)
def refusal (r:Rename)(f:Refusal):Refusal:={f with site:=site r f.site}
def ending (r:Rename):End→End
 | .cut f=>.cut (refusal r f)
 | .interrupted i b=>.interrupted (interrupt r i) b
 | x=>x
def outcome (r:Rename)(o:Outcome):Outcome:=⟨ending r o.result,o.bal,o.trace.map (event r)⟩
def control (r:Rename):Control→Control
 | .eval env e=>.eval env (expr r e)
 | .obtain env s op done todo=>.obtain env (site r s) op done (exprs r todo)
 | x=>x
def frame (r:Rename):Frame→Frame
 | .letBody env e=>.letBody env (expr r e)
 | .child env s op done todo=>.child env (site r s) op done (exprs r todo)
 | .arms env c as el=>.arms env c (arms r as) (elseExpr r el)
def config (r:Rename)(c:Config):Config:=⟨control r c.control,c.stack.map (frame r),c.bal,c.trace.map (event r)⟩
def next (r:Rename):Next→Next
 | .go c=>.go (config r c)
 | .stop o=>.stop (outcome r o)
def planning (r:Rename):Plan→Plan
 | .move c k=>.move (control r c) (k.map (frame r))
 | .pay s q c k=>.pay (site r s) q (control r c) (k.map (frame r))
 | .halt e=>.halt (ending r e)
theorem entry_site (r:Rename)(P:Program):(program r P).entrySite=site r P.entrySite := by
 unfold Program.entrySite program site defn
 simp only [List.getElem?_map]
 cases P.defs[P.entry]? <;> simp [r.empty,r.entry]
theorem first_match (r:Rename)(rs:List Rule)(vs:List Value):
 firstMatch (rs.map (rule r)) vs=(firstMatch rs vs).map (fun (bs,e)=>(bs,expr r e)) := by
 induction rs with
 | nil=>rfl
 | cons a as ih=>simp [firstMatch,rule];split <;> simp [ih]
theorem find_arm (r:Rename)(j:Nat)(as:List (Nat×Expr)):
 findArm j (arms r as)=(findArm j as).map (expr r) := by
 induction as with
 | nil=>rfl
 | cons a as ih=>rcases a with ⟨i,e⟩;simp [arms,findArm];split <;> simp [ih]
theorem analyse_eq (r:Rename)(env:List Value)(c:Choice)(as:List (Nat×Expr))(el:Option Expr)(v:Value):
 analyse env c (arms r as) (elseExpr r el) v=(analyse env c as el v).map (control r) := by
 cases v <;> simp [analyse,control]
 rename_i c' j v
 by_cases h:c'=c
 · subst c';simp [find_arm];cases findArm j as <;> cases el <;> rfl
 · simp [h,control]
theorem event_control (op:Op)(vs:List Value): (Op.event op vs).map (fun p=>(p.1,control r p.2))=Op.event op vs := by
 unfold Op.event
 cases op <;> simp [Op.priced,control]
 all_goals split <;> simp [control]
#print axioms site_inj
theorem plan_eq (r:Rename)(P:Program)(c:Control)(k:List Frame):
 plan (program r P) (control r c) (k.map (frame r))=planning r (plan P c k) := by
 cases c with
 | enter v=>simp only [plan,control,planning,entry_site];rfl
 | eval env e=>
   cases e <;> simp [plan,control,expr,planning,frame,exprs]
   rename_i s i
   cases env[i]? <;> rfl
 | obtain env s op done todo=>
   cases todo with
   | cons e es=>simp [plan,control,exprs,planning,frame]
   | nil=>
     simp only [control,exprs,plan]
     have h:=event_control (r:=r) op done
     cases he:op.event done with
     | none=>rfl
     | some p=>rcases p with ⟨q,c⟩;simp [he] at h;simp [planning,h]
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
     | child env s op done todo=>rfl
     | arms env c as el=>
       simp only [control,List.map_cons,frame,plan,analyse_eq]
       cases ha:analyse env c as el v <;> rfl
theorem visit_eq (r:Rename)(s:Site)(t:List Event):
 visitOf (site r s) (t.map (event r))=visitOf s t := by
 unfold visitOf
 induction t with
 | nil=>rfl
 | cons e es ih=>simp [List.countP_cons,event,site_inj] at *; exact ih
theorem hits_eq (r:Rename)(σ:Schedule)(s:Site)(v:Nat)(a:After):
 (schedule r σ).hits (site r s) v a=σ.hits s v a := by
 cases σ <;> simp [schedule,Schedule.hits,interrupt,site_inj]
theorem pay_eq (r:Rename)(σ:Schedule)(s:Site)(q:Quote)(c:Control)(k:List Frame)(b:Pair)(t:List Event):
 pay (schedule r σ) (site r s) q (control r c) (k.map (frame r)) b (t.map (event r))=
 next r (pay σ s q c k b t) := by
 unfold pay
 simp only [visit_eq,hits_eq]
 by_cases h0:σ.hits s (visitOf s t) .beforeQuote=true <;>
 by_cases hw:b.W<q.work <;>
 by_cases hc:b.C<q.cons <;>
 by_cases hh:σ.hits s (visitOf s t) .hold=true <;>
 by_cases hm:σ.hits s (visitOf s t) .commit=true <;>
 simp only [h0,hw,hc,hh,hm,ite_true,ite_false]
 all_goals try rfl
 all_goals cases σ <;> rfl

theorem step_eq (r:Rename)(P:Program)(σ:Schedule)(c:Config):
 step (program r P) (schedule r σ) (config r c)=next r (step P σ c) := by
 unfold step
 change (match plan (program r P) (control r c.control) (c.stack.map (frame r)) with
 | .move c' k=>Next.go ⟨c',k,c.bal,c.trace.map (event r)⟩
 | .pay s q c' k=>pay (schedule r σ) s q c' k c.bal (c.trace.map (event r))
 | .halt e=>Next.stop ⟨e,c.bal,c.trace.map (event r)⟩)=_
 rw [plan_eq]
 cases he:plan P c.control c.stack <;> simp [planning,next,config,outcome,pay_eq]
theorem reach_rename (r:Rename){P σ c d}(h:Reach P σ c d):
 Reach (program r P) (schedule r σ) (config r c) (config r d) := by
 induction h with
 | refl=>exact .refl _
 | step h1 h2 ih=>apply Reach.step _ ih;rw [step_eq,h1];rfl
theorem runs_rename (r:Rename){P σ x k o}(h:Runs P σ x k o):
 Runs (program r P) (schedule r σ) x k (outcome r o) := by
 obtain ⟨c,h1,h2⟩:=h
 refine ⟨config r c,reach_rename r h1,?_⟩
 rw [step_eq,h2];rfl
theorem price_rename (r:Rename)(t:List Event):total (t.map (event r))=total t := by
 induction t with
 | nil=>rfl
 | cons a as ih=>simp [total,event,ih]
#print axioms plan_eq
#print axioms step_eq
#print axioms runs_rename
#print axioms price_rename
end LoomE4.Names635
namespace LoomE4.Names635
theorem reach_back (r:Rename){P σ a d}
 (h:Reach (program r P) (schedule r σ) a d):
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
 (h:Runs (program r P) (schedule r σ) x k o):
 ∃ p,Runs P σ x k p ∧ o=outcome r p := by
 obtain ⟨d,hr,hs⟩:=h
 obtain ⟨c,hc,hd⟩:=reach_back r hr (start x k) rfl
 rw [hd,step_eq] at hs
 cases he:step P σ c with
 | go a=>rw [he] at hs;cases hs
 | stop p=>
   rw [he] at hs
   exact ⟨p,⟨c,hc,he⟩,by simpa [next] using (Next.stop.inj hs).symm⟩
#print axioms runs_back
end LoomE4.Names635
