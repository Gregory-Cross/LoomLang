import LoomE3.Run
namespace LoomE3.Prefix635
set_option maxHeartbeats 30000000
set_option maxRecDepth 100000
set_option linter.unusedSimpArgs false
mutual
def closed (n:Nat):Expr→Bool
 | .loc .. | .lit ..=>true
 | .letIn _ a b | .prim _ _ a b | .get _ a b=>closed n a && closed n b
 | .call _ f es=>decide (f<n) && closedList n es
 | .tup _ es=>closedList n es
 | .cas _ _ _ e | .len _ e=>closed n e
 | .caseOf _ e _ as el=>closed n e && closedArms n as && closedElse n el
def closedList (n:Nat):List Expr→Bool
 | []=>true
 | e::es=>closed n e && closedList n es
def closedArms (n:Nat):List (Nat×Expr)→Bool
 | []=>true
 | (_,e)::es=>closed n e && closedArms n es
def closedElse (n:Nat):Option Expr→Bool
 | none=>true
 | some e=>closed n e
end
def closedBody (n:Nat):Body→Bool
 | .plain e=>closed n e
 | .ruled rs=>rs.all (fun r=>closed n r.body)
def Closed (P:Program):Prop:=P.entry<P.defs.length ∧ ∀ d∈P.defs,closedBody P.defs.length d.body=true
def opClosed (n:Nat):Op→Bool
 | .call f=>decide (f<n)
 | _=>true
def ctrClosed (n:Nat):Control→Bool
 | .enter _ | .ret _=>true
 | .eval _ e=>closed n e
 | .obtain _ _ op _ todo=>opClosed n op && closedList n todo
 | .transfer f _=>decide (f<n)
def frameClosed (n:Nat):Frame→Bool
 | .letBody _ e=>closed n e
 | .child _ _ op _ todo=>opClosed n op && closedList n todo
 | .arms _ _ as el=>closedArms n as && closedElse n el
def stackClosed (n:Nat)(k:List Frame):Bool:=k.all (frameClosed n)
def configClosed (n:Nat)(c:Config):Prop:=ctrClosed n c.control=true ∧ stackClosed n c.stack=true
def planClosed (n:Nat):Plan→Prop
 | .move c k | .pay _ _ c k=>ctrClosed n c=true ∧ stackClosed n k=true
 | .halt _=>True
theorem find_closed (n j:Nat)(as:List (Nat×Expr))(e:Expr)(h:closedArms n as=true)(hf:findArm j as=some e):closed n e=true := by
 induction as with
 | nil=>simp [findArm] at hf
 | cons a as ih=>
   rcases a with ⟨i,b⟩
   simp only [closedArms,Bool.and_eq_true] at h
   simp only [findArm] at hf
   split at hf
   · cases hf;exact h.1
   · exact ih h.2 hf
theorem analyse_closed {n env c as el v nc}(ha:closedArms n as=true)(he:closedElse n el=true)(h:analyse env c as el v=some nc):ctrClosed n nc=true := by
 cases v with
 | nat a=>cases h;rfl
 | tuple vs=>cases h;rfl
 | case c' j p=>
  simp only [analyse] at h
  split at h
  · cases hf:findArm j as <;> simp [hf] at h
    · cases el <;> simp at h
      cases h;exact he
    · cases h;exact find_closed n _ _ _ ha hf
  · cases h;rfl
theorem match_closed (n:Nat)(rs:List Rule)(vs bs:List Value)(e:Expr)(hr:rs.all (fun r=>closed n r.body)=true)(hm:firstMatch rs vs=some (bs,e)):closed n e=true := by
 induction rs with
 | nil=>simp [firstMatch] at hm
 | cons r rs ih=>
   simp only [List.all_cons,Bool.and_eq_true] at hr
   simp only [firstMatch] at hm
   split at hm
   · cases hm;exact hr.1
   · exact ih hr.2 hm
theorem event_closed (n:Nat)(op:Op)(vs:List Value)(q:Quote)(c:Control)(ho:opClosed n op=true)(he:op.event vs=some (q,c)):ctrClosed n c=true := by
 unfold Op.event Op.priced at he
 cases op <;> simp at he
 all_goals try (rcases he with ⟨_,rfl⟩; exact ho)
 all_goals repeat' split at he
 all_goals try contradiction
 all_goals simp at he
 all_goals obtain ⟨_,hc,_⟩:=he; rw [←hc.2];rfl
theorem plan_closed (P:Program)(hP:Closed P)(c:Control)(k:List Frame)
 (hc:ctrClosed P.defs.length c=true)(hk:stackClosed P.defs.length k=true):
 planClosed P.defs.length (plan P c k) := by
 cases c with
 | enter v=>simp [plan,planClosed,ctrClosed,hP.1,hk]
 | eval env e=>
   cases e <;> simp [plan,planClosed,ctrClosed,closed,closedList,stackClosed,frameClosed,opClosed] at hc ⊢
   all_goals try (simp_all only [Bool.and_eq_true,stackClosed,List.all_cons,frameClosed,opClosed])
   all_goals try (simpa [stackClosed,frameClosed,opClosed] using hk)
   all_goals try (rename_i s i;cases env[i]? <;> simp [planClosed,ctrClosed,stackClosed,hk])
   all_goals try (simpa [stackClosed,frameClosed,opClosed] using hk)

 | obtain env s op done es=>
   simp only [ctrClosed,Bool.and_eq_true] at hc
   cases es with
   | cons e es=>simp [closedList,Bool.and_eq_true] at hc; simp [plan,planClosed,ctrClosed,stackClosed,frameClosed,hc];simpa [stackClosed,frameClosed] using hk
   | nil=>
     simp only [plan]
     split
     · rename_i q c he
       exact ⟨event_closed _ op done q c hc.1 he,hk⟩
     · trivial
 | transfer f vs=>
   simp only [plan]
   cases he:P.defs[f]? with
   | none=>trivial
   | some d=>
     obtain ⟨hf,hd_eq⟩:=List.getElem?_eq_some_iff.mp he
     have hd:=hP.2 d (by rw [←hd_eq]; exact List.getElem_mem hf)
     cases hb:d.body with
     | plain e=>simp only [hb,planClosed,ctrClosed];exact ⟨by simpa [closedBody,hb] using hd,hk⟩
     | ruled rs=>
       simp only [hb]
       cases hm:firstMatch rs vs with
       | none=>trivial
       | some pair=>rcases pair with ⟨bs,e⟩;exact ⟨match_closed _ rs vs bs e (by simpa [closedBody,hb] using hd) hm,hk⟩
 | ret v=>
   cases k with
   | nil=>trivial
   | cons f fs=>
     simp only [stackClosed,List.all_cons,Bool.and_eq_true] at hk
     cases f with
     | letBody env e=>exact ⟨hk.1,hk.2⟩
     | child env s op done todo=>exact ⟨hk.1,hk.2⟩
     | arms env c as el=>
       simp only [plan]
       cases ha:analyse env c as el v with
       | none=>trivial
       | some nc=>
         simp only [frameClosed,Bool.and_eq_true] at hk
         exact ⟨analyse_closed hk.1.1 hk.1.2 ha,hk.2⟩
#print axioms plan_closed
end LoomE3.Prefix635
namespace LoomE3.Prefix635
def extend (P:Program)(ds:List Def):Program:={P with defs:=P.defs++ds}
theorem prefix_lookup (P:Program)(ds:List Def)(f:Nat)(hf:f<P.defs.length):(extend P ds).defs[f]?=P.defs[f]? := by simp [extend,List.getElem?_append_left hf]
theorem prefix_entry (P:Program)(ds:List Def)(h:Closed P):(extend P ds).entrySite=P.entrySite := by
 unfold Program.entrySite
 have he:(extend P ds).entry=P.entry:=rfl
 rw [he,prefix_lookup P ds P.entry h.1]
theorem plan_prefix (P:Program)(ds:List Def)(hP:Closed P)(c:Control)(k:List Frame)(hc:ctrClosed P.defs.length c=true):
 plan (extend P ds) c k=plan P c k := by
 cases c with
 | enter v=>simp only [plan,prefix_entry P ds hP];rfl
 | transfer f vs=>
   have hf:f<P.defs.length:=by simpa [ctrClosed] using hc
   simp only [plan,prefix_lookup P ds f hf]
 | eval env e=>cases e <;> rfl
 | obtain env s op done todo=>cases todo <;> rfl
 | ret v=>cases k with | nil=>rfl | cons f fs=>cases f <;> rfl
theorem step_prefix (P:Program)(ds:List Def)(hP:Closed P)(σ:Schedule)(c:Config)(hc:configClosed P.defs.length c):
 step (extend P ds) σ c=step P σ c := by unfold step;rw [plan_prefix P ds hP _ _ hc.1]
theorem pay_go_closed {n σ s q c k b t d}(h:pay σ s q c k b t=.go d)
 (hc:ctrClosed n c=true)(hk:stackClosed n k=true):configClosed n d := by
 unfold pay at h
 by_cases h0:σ.hits s (visitOf s t) .beforeQuote=true <;>
 by_cases hw:b.W<q.work <;>
 by_cases hC:b.C<q.cons <;>
 by_cases hh:σ.hits s (visitOf s t) .hold=true <;>
 by_cases hm:σ.hits s (visitOf s t) .commit=true <;>
 simp only [h0,hw,hC,hh,hm,ite_true,ite_false] at h
 all_goals try contradiction
 all_goals try (cases σ <;> contradiction)
 all_goals cases h
 all_goals simpa [configClosed] using And.intro hc hk

theorem step_closed (P:Program)(hP:Closed P)(σ:Schedule)(c d:Config)
 (hc:configClosed P.defs.length c)(hs:step P σ c=.go d):configClosed P.defs.length d := by
 have hp:=plan_closed P hP c.control c.stack hc.1 hc.2
 unfold step at hs
 cases he:plan P c.control c.stack with
 | halt e=>rw [he] at hs;cases hs
 | move c' k=>rw [he] at hs hp;cases hs;exact hp
 | pay s q c' k=>rw [he] at hs hp;exact pay_go_closed hs hp.1 hp.2
theorem prefix_reach (P:Program)(ds:List Def)(hP:Closed P)(σ:Schedule){c d}
 (h:Reach P σ c d)(hc:configClosed P.defs.length c):
 Reach (extend P ds) σ c d ∧ configClosed P.defs.length d := by
 induction h with
 | refl=>exact ⟨.refl _,hc⟩
 | step h1 h2 ih=>
   have hc':=step_closed P hP σ _ _ hc h1
   obtain ⟨h',hd⟩:=ih hc'
   exact ⟨.step ((step_prefix P ds hP σ _ hc).trans h1) h',hd⟩
theorem prefix_reach_back (P:Program)(ds:List Def)(hP:Closed P)(σ:Schedule){c d}
 (h:Reach (extend P ds) σ c d)(hc:configClosed P.defs.length c):
 Reach P σ c d ∧ configClosed P.defs.length d := by
 induction h with
 | refl=>exact ⟨.refl _,hc⟩
 | step h1 h2 ih=>
   rw [step_prefix P ds hP σ _ hc] at h1
   have hc':=step_closed P hP σ _ _ hc h1
   obtain ⟨h',hd⟩:=ih hc'
   exact ⟨.step h1 h',hd⟩
theorem start_closed (P:Program)(x:Value)(k:Pair):configClosed P.defs.length (start x k) := by simp [configClosed,start,ctrClosed,stackClosed]
theorem prefix_runs (P:Program)(ds:List Def)(hP:Closed P)(σ:Schedule)(x:Value)(k:Pair)(o:Outcome):
 Runs (extend P ds) σ x k o ↔ Runs P σ x k o := by
 constructor
 · rintro ⟨d,hr,hs⟩
   obtain ⟨h,hd⟩:=prefix_reach_back P ds hP σ hr (start_closed P x k)
   exact ⟨d,h,(step_prefix P ds hP σ d hd).symm.trans hs⟩
 · rintro ⟨d,hr,hs⟩
   obtain ⟨h,hd⟩:=prefix_reach P ds hP σ hr (start_closed P x k)
   exact ⟨d,h,(step_prefix P ds hP σ d hd).trans hs⟩
#print axioms plan_prefix
#print axioms step_prefix
#print axioms prefix_runs
end LoomE3.Prefix635
