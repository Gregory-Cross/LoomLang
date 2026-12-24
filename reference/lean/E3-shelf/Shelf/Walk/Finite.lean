import Shelf.Walk.Guard
import Shelf.Walk.Follow
import Shelf.Walk.LocalEdge
import Shelf.Walk.Negative
namespace LoomE3.ShortestShelf
open CertifiedWalk
open Edges
set_option maxRecDepth 30000
set_option maxHeartbeats 2000000
set_option linter.unusedSimpArgs false
def localGoodBool (q:Input) (e:Edges.Edge) : Bool :=
  localBool (q.S[e.u-1]?.getD 0) (q.S[e.v-1]?.getD 0) (q.T[e.u-1]?.getD 0) (q.T[e.v-1]?.getD 0)
    (q.P[e.u-1]?.getD (0,0)) (q.P[e.v-1]?.getD (0,0)) e
theorem localValues (q:Input) (hf:HasFields q) :
  ∀ e∈q.G, program.value 10 [e.value,maskVal q.S,maskVal q.T,potsVal q.P] =
    some (Edges.bool (localGoodBool q e)) := by
  intro e he
  obtain ⟨su,sv,tu,tv,u,v,hsu,hsv,htu,htv,hpu,hpv⟩:=hf e he
  have h:=finiteEdge_value q e su sv tu tv u v hsu hsv htu htv hpu hpv
  unfold ck at hsu hsv htu htv
  simpa [localGoodBool,hsu,hsv,htu,htv,hpu,hpv] using h
theorem localGoods (q:Input) (hf:HasFields q) (h:q.G.all (localGoodBool q)=true) :
    ∀ e∈q.G, LocalGood q e := by
  intro e he
  obtain ⟨su,sv,tu,tv,u,v,hsu,hsv,htu,htv,hpu,hpv⟩:=hf e he
  apply localBool_sound q e su sv tu tv u v hsu hsv htu htv hpu hpv
  unfold ck at hsu hsv htu htv
  simpa [localGoodBool,hsu,hsv,htu,htv,hpu,hpv] using List.all_eq_true.1 h e he
def maskOK (q:Input) (A:List Nat) : Bool := (A.length==q.n) && A.all (maskGood)
def potOK (q:Input) : Bool := (q.P.length==q.n) && q.P.all (potGood)
def guardsOK (q:Input) : Bool := maskOK q q.S && (maskOK q q.T && potOK q)
def endpointOK (q:Input) : Bool :=
  (q.S[q.s-1]?.getD 0 == 1) && (q.S[q.t-1]?.getD 0 == 1) &&
  (q.T[q.s-1]?.getD 0 == 1) && (q.T[q.t-1]?.getD 0 == 1) &&
  ((q.P[q.s-1]?.getD (0,0)).1 == 0) && ((q.P[q.s-1]?.getD (0,0)).2 == 0)
def walkEnd (q:Input) : Option (Nat×Nat×Nat) :=
  if q.ids.length≤q.n-1 then followIds q.G q.ids q.s 0 0 else none
def tailValue (q:Input) : Value :=
  match walkEnd q with
  | none => Value.none
  | some (v,x,y) =>
    let p := q.P[q.t-1]?.getD (0,0)
    if v=q.t ∧ x+p.2=y+p.1 then finiteResult p.1 p.2 else Edges.no

def finiteTailBody : Expr := (.caseOf ⟨"finite","s033"⟩ (.call ⟨"finite","s034"⟩ 8 [(.get ⟨"finite","s035"⟩ (.loc ⟨"finite","s036"⟩ 5) (.prim ⟨"finite","s037"⟩ .sub (.loc ⟨"finite","s038"⟩ 10) (.lit ⟨"finite","s039"⟩ (.nat 1)))), (.lit ⟨"finite","s040"⟩ (.nat 1))]) truth [(0, (.lit ⟨"finite","s041"⟩ (.case truth 0 (.tuple [])))), (1, (.caseOf ⟨"finite","s042"⟩ (.call ⟨"finite","s043"⟩ 8 [(.get ⟨"finite","s044"⟩ (.loc ⟨"finite","s045"⟩ 6) (.prim ⟨"finite","s046"⟩ .sub (.loc ⟨"finite","s047"⟩ 12) (.lit ⟨"finite","s048"⟩ (.nat 1)))), (.lit ⟨"finite","s049"⟩ (.nat 1))]) truth [(0, (.lit ⟨"finite","s050"⟩ (.case truth 0 (.tuple [])))), (1, (.caseOf ⟨"finite","s051"⟩ (.call ⟨"finite","s052"⟩ 8 [(.get ⟨"finite","s053"⟩ (.loc ⟨"finite","s054"⟩ 6) (.prim ⟨"finite","s055"⟩ .sub (.loc ⟨"finite","s056"⟩ 12) (.lit ⟨"finite","s057"⟩ (.nat 1)))), (.lit ⟨"finite","s058"⟩ (.nat 1))]) truth [(0, (.lit ⟨"finite","s059"⟩ (.case truth 0 (.tuple [])))), (1, (.caseOf ⟨"finite","s060"⟩ (.call ⟨"finite","s061"⟩ 8 [(.get ⟨"finite","s062"⟩ (.loc ⟨"finite","s063"⟩ 7) (.prim ⟨"finite","s064"⟩ .sub (.loc ⟨"finite","s065"⟩ 14) (.lit ⟨"finite","s066"⟩ (.nat 1)))), (.lit ⟨"finite","s067"⟩ (.nat 1))]) truth [(0, (.lit ⟨"finite","s068"⟩ (.case truth 0 (.tuple [])))), (1, (.caseOf ⟨"finite","s069"⟩ (.call ⟨"finite","s070"⟩ 8 [(.get ⟨"finite","s071"⟩ (.get ⟨"finite","s072"⟩ (.loc ⟨"finite","s073"⟩ 7) (.prim ⟨"finite","s074"⟩ .sub (.loc ⟨"finite","s075"⟩ 14) (.lit ⟨"finite","s076"⟩ (.nat 1)))) (.lit ⟨"finite","s077"⟩ (.nat 0))), (.lit ⟨"finite","s078"⟩ (.nat 0))]) truth [(0, (.lit ⟨"finite","s079"⟩ (.case truth 0 (.tuple [])))), (1, (.caseOf ⟨"finite","s080"⟩ (.call ⟨"finite","s081"⟩ 8 [(.get ⟨"finite","s082"⟩ (.get ⟨"finite","s083"⟩ (.loc ⟨"finite","s084"⟩ 8) (.prim ⟨"finite","s085"⟩ .sub (.loc ⟨"finite","s086"⟩ 15) (.lit ⟨"finite","s087"⟩ (.nat 1)))) (.lit ⟨"finite","s088"⟩ (.nat 1))), (.lit ⟨"finite","s089"⟩ (.nat 0))]) truth [(0, (.lit ⟨"finite","s090"⟩ (.case truth 0 (.tuple [])))), (1, (.caseOf ⟨"finite","s091"⟩ (.call ⟨"finite","s092"⟩ 5 [(.loc ⟨"finite","s093"⟩ 13), (.loc ⟨"finite","s094"⟩ 15), (.lit ⟨"finite","s095"⟩ (.nat 0)), (.loc ⟨"finite","s096"⟩ 11), (.loc ⟨"finite","s097"⟩ 10), (.loc ⟨"finite","s098"⟩ 9)]) truth [(0, (.lit ⟨"finite","s099"⟩ (.case truth 0 (.tuple [])))), (1, (.letIn ⟨"finite","s100"⟩ (.get ⟨"finite","s101"⟩ (.loc ⟨"finite","s102"⟩ 10) (.prim ⟨"finite","s103"⟩ .sub (.loc ⟨"finite","s104"⟩ 18) (.lit ⟨"finite","s105"⟩ (.nat 1)))) (.letIn ⟨"finite","s106"⟩ (.call ⟨"finite","s107"⟩ 1 [(.loc ⟨"finite","s108"⟩ 15), (.loc ⟨"finite","s109"⟩ 17), (.get ⟨"finite","s110"⟩ (.loc ⟨"finite","s111"⟩ 20) (.lit ⟨"finite","s112"⟩ (.nat 4))), (.prim ⟨"finite","s113"⟩ .sub (.loc ⟨"finite","s114"⟩ 16) (.lit ⟨"finite","s115"⟩ (.nat 1))), (.loc ⟨"finite","s116"⟩ 18)]) (.caseOf ⟨"finite","s117"⟩ (.caseOf ⟨"finite","s118"⟩ (.call ⟨"finite","s119"⟩ 8 [(.len ⟨"finite","s120"⟩ (.loc ⟨"finite","s121"⟩ 0)), (.lit ⟨"finite","s122"⟩ (.nat 3))]) truth [(0, (.lit ⟨"finite","s123"⟩ (.case truth 0 (.tuple [])))), (1, (.caseOf ⟨"finite","s124"⟩ (.call ⟨"finite","s125"⟩ 8 [(.get ⟨"finite","s126"⟩ (.loc ⟨"finite","s127"⟩ 1) (.lit ⟨"finite","s128"⟩ (.nat 0))), (.loc ⟨"finite","s129"⟩ 21)]) truth [(0, (.lit ⟨"finite","s130"⟩ (.case truth 0 (.tuple [])))), (1, (.lit ⟨"finite","s131"⟩ (.case truth 1 (.tuple []))))] none))] none) truth [(0, (.lit ⟨"finite","s132"⟩ (.case truth 0 (.tuple [])))), (1, (.caseOf ⟨"finite","s133"⟩ (.call ⟨"finite","s134"⟩ 8 [(.prim ⟨"finite","s135"⟩ .add (.get ⟨"finite","s136"⟩ (.loc ⟨"finite","s137"⟩ 1) (.lit ⟨"finite","s138"⟩ (.nat 1))) (.get ⟨"finite","s139"⟩ (.loc ⟨"finite","s140"⟩ 2) (.lit ⟨"finite","s141"⟩ (.nat 1)))), (.prim ⟨"finite","s142"⟩ .add (.get ⟨"finite","s143"⟩ (.loc ⟨"finite","s144"⟩ 1) (.lit ⟨"finite","s145"⟩ (.nat 2))) (.get ⟨"finite","s146"⟩ (.loc ⟨"finite","s147"⟩ 2) (.lit ⟨"finite","s148"⟩ (.nat 0))))]) truth [(0, (.lit ⟨"finite","s149"⟩ (.case truth 0 (.tuple [])))), (1, (.cas ⟨"finite","s150"⟩ ⟨"shortest",1⟩ 0 (.loc ⟨"finite","s151"⟩ 3)))] none))] none))))] none))] none))] none))] none))] none))] none))] none)
def finiteTailEnv (q:Input) : List Value :=
  [.empty,.empty,.empty,potsVal q.P,maskVal q.T,maskVal q.S,.empty]++q.args
theorem finite_prefix (q:Input) :
    program.value 9 q.args = if guardsOK q then ev program.value (finiteTailEnv q) finiteTailBody else some Edges.no := by
  rw [finite_def,finiteBody]
  rw [guard_if (b:=true) (by change program.value 8 [.nat 5,.nat 5]=_; exact eq_value 5 5)]
  simp only [Bool.true_eq,ite_true]
  rw [let_value (v:=maskVal q.S) (by rfl)]
  rw [let_value (v:=maskVal q.T) (by rfl)]
  rw [let_value (v:=potsVal q.P) (by rfl)]
  have hS:=mask_value q.S q.n
  change program.value 15 [maskVal q.S,.nat q.n]=some (Edges.bool (maskOK q q.S)) at hS
  rw [guard_if (b:=maskOK q q.S) (by change program.value 15 [maskVal q.S,.nat q.n]=_; exact hS)]
  by_cases hs:maskOK q q.S=true
  · rw [ite_eq_left hs]
    have hT:=mask_value q.T q.n
    change program.value 15 [maskVal q.T,.nat q.n]=some (Edges.bool (maskOK q q.T)) at hT
    rw [guard_if (b:=maskOK q q.T) (by change program.value 15 [maskVal q.T,.nat q.n]=_; exact hT)]
    by_cases ht:maskOK q q.T=true
    · rw [ite_eq_left ht]
      have hP:=pot_value q.P q.n
      change program.value 20 [potsVal q.P,.nat q.n]=some (Edges.bool (potOK q)) at hP
      rw [guard_if (b:=potOK q) (by change program.value 20 [potsVal q.P,.nat q.n]=_; exact hP)]
      by_cases hp:potOK q=true
      · rw [ite_eq_left hp]; simp only [guardsOK,hs,ht,hp,Bool.and_true,ite_true]; rfl
      · rw [ite_eq_right hp]; simp [guardsOK,hs,ht,hp]; rfl
    · rw [ite_eq_right ht]; simp [guardsOK,hs,ht]; rfl
  · rw [ite_eq_right hs]; simp [guardsOK,hs]; rfl
theorem finite_guard_false (q:Input) (h:guardsOK q=false) :
    program.value 9 q.args = some Edges.no := by rw [finite_prefix,h]; rfl
theorem finite_guard_true (q:Input) (hc:checkOK q=true) (h:guardsOK q=true) :
    program.value 9 q.args =
    some (if endpointOK q && q.G.all (localGoodBool q) then tailValue q else Edges.no) := by
  have ⟨hs,ht,hp⟩ : maskOK q q.S=true ∧ maskOK q q.T=true ∧ potOK q=true := by simpa [guardsOK] using h
  have hS:q.S.length=q.n := by have := hs; simp [maskOK] at this; exact this.1
  have hT:q.T.length=q.n := by have := ht; simp [maskOK] at this; exact this.1
  have hP:q.P.length=q.n := by have := hp; simp [potOK] at this; exact this.1
  have ⟨_,hsv,htv,hg⟩ := (show (1≤q.n) ∧ isVertex q.n q.s=true ∧ isVertex q.n q.t=true ∧ q.G.all (Edges.Edge.good q.n)=true from by simpa [checkOK] using hc)
  have ⟨hsl,hsu⟩ : 1≤q.s ∧ q.s≤q.n := by simpa [isVertex] using hsv
  have ⟨htl,htu⟩ : 1≤q.t ∧ q.t≤q.n := by simpa [isVertex] using htv
  have fs:=fieldsOfGoodLengths q hg hS hT hP
  have hl:=edgesFinite_value q _ (localValues q fs) 0 (by omega)
  simp only [List.drop_zero] at hl
  have mS:=mask_value q.S q.n
  have mT:=mask_value q.T q.n
  have mP:=pot_value q.P q.n
  change program.value 15 [maskVal q.S,.nat q.n]=some (Edges.bool (maskOK q q.S)) at mS
  change program.value 15 [maskVal q.T,.nat q.n]=some (Edges.bool (maskOK q q.T)) at mT
  change program.value 20 [potsVal q.P,.nat q.n]=some (Edges.bool (potOK q)) at mP
  rw [hs] at mS; rw [ht] at mT; rw [hp] at mP
  let ss:=q.S[q.s-1]'(by omega)
  let st:=q.S[q.t-1]'(by omega)
  let ts:=q.T[q.s-1]'(by omega)
  let tt:=q.T[q.t-1]'(by omega)
  let ps:=q.P[q.s-1]'(by omega)
  let pt:=q.P[q.t-1]'(by omega)
  have hss:ck q.S q.s ss:=List.getElem?_eq_getElem (by omega)
  have hst:ck q.S q.t st:=List.getElem?_eq_getElem (by omega)
  have hts:ck q.T q.s ts:=List.getElem?_eq_getElem (by omega)
  have htt:ck q.T q.t tt:=List.getElem?_eq_getElem (by omega)
  have hps:q.P[q.s-1]?=some ps:=List.getElem?_eq_getElem (by omega)
  have hpt:q.P[q.t-1]?=some pt:=List.getElem?_eq_getElem (by omega)
  have hb:=bounded_value q.G q.ids (q.n-1) q.s
  change program.value 1 q.walkArgs = _ at hb
  have hbw: program.value 1 q.walkArgs = some (followValue (walkEnd q)) := by
    rw [hb]; unfold walkEnd; split <;> rfl
  rw [finite_prefix,h]
  simp only [Bool.true_eq,ite_true]
  rw [finiteTailBody,finiteTailEnv]
  have eSS:=eq_value ss 1
  have eST:=eq_value st 1
  have eTS:=eq_value ts 1
  have eTT:=eq_value tt 1
  have ePS:=eq_value ps.1 0
  have ePS2:=eq_value ps.2 0
  rw [guard_if (b:=ss==1) (by simp only [ev_call,evs,ev_loc,ev_lit,ev_get,ev_prim,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some,Input.args,List.cons_append,List.nil_append,sub_nat,mask_get _ _ _ hss]; exact eSS)]
  have RSS:=hss; have RST:=hst; have RTS:=hts; have RTT:=htt
  unfold ck at RSS RST RTS RTT
  simp only [endpointOK,RSS,RST,RTS,RTT,hps,hpt,Option.getD]
  by_cases H1:ss=1
  · have H1b:(ss==1)=true:=by simp [H1]
    rw [ite_eq_left H1b]
    rw [guard_if (b:=st==1) (by simp only [ev_call,evs,ev_loc,ev_lit,ev_get,ev_prim,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some,Input.args,List.cons_append,List.nil_append,sub_nat,mask_get _ _ _ hst]; exact eST)]
    by_cases H2:st=1
    · have H2b:(st==1)=true:=by simp [H2]
      rw [ite_eq_left H2b]
      rw [guard_if (b:=ts==1) (by simp only [ev_call,evs,ev_loc,ev_lit,ev_get,ev_prim,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some,Input.args,List.cons_append,List.nil_append,sub_nat,mask_get _ _ _ hts]; exact eTS)]
      by_cases H3:ts=1
      · have H3b:(ts==1)=true:=by simp [H3]
        rw [ite_eq_left H3b]
        rw [guard_if (b:=tt==1) (by simp only [ev_call,evs,ev_loc,ev_lit,ev_get,ev_prim,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some,Input.args,List.cons_append,List.nil_append,sub_nat,mask_get _ _ _ htt]; exact eTT)]
        by_cases H4:tt=1
        · have H4b:(tt==1)=true:=by simp [H4]
          rw [ite_eq_left H4b]
          rw [guard_if (b:=ps.1==0) (by simp only [ev_call,evs,ev_loc,ev_lit,ev_get,ev_prim,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some,Input.args,List.cons_append,List.nil_append,sub_nat,pot_get _ _ _ hps,pairVal,get_first]; exact ePS)]
          by_cases H5:ps.1=0
          · have H5b:(ps.1==0)=true:=by simp [H5]
            rw [ite_eq_left H5b]
            rw [guard_if (b:=ps.2==0) (by simp only [ev_call,evs,ev_loc,ev_lit,ev_get,ev_prim,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some,Input.args,List.cons_append,List.nil_append,sub_nat,pot_get _ _ _ hps,pairVal,get_second]; exact ePS2)]
            by_cases H6:ps.2=0
            · have H6b:(ps.2==0)=true:=by simp [H6]
              rw [ite_eq_left H6b]
              rw [guard_if (b:=q.G.all (localGoodBool q)) (by change program.value 5 q.edgeArgs = _; exact hl)]
              by_cases HE:q.G.all (localGoodBool q)=true
              · rw [ite_eq_left HE]
                rw [let_value (v:=pairVal pt) (by simp only [ev_get,ev_prim,ev_loc,ev_lit,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some,Input.args,List.cons_append,List.nil_append,sub_nat,pot_get _ _ _ hpt])]
                rw [let_value (v:=followValue (walkEnd q)) (by change program.value 1 q.walkArgs = _; exact hbw)]
                simp only [H1,H2,H3,H4,H5,H6,beq_self_eq_true,Bool.true_and,HE,ite_true]
                cases HW:walkEnd q with
                | none =>
                  simp [HW,followValue,tailValue,ev,guard_value,eq_none,eq_none_explicit,ev_lit,ev_call,ev_len,ev_get,ev_prim,ev_loc,evs,evArms,ev_caseForm,onCase,Edges.no,Value.none,option,truth,Value.empty,lengthEvent,Input.args]
                | some w =>
                  rcases w with ⟨v,x,y⟩
                  by_cases HV:v=q.t <;> by_cases HH:x+pt.2=y+pt.1
                  all_goals have HVb:(v==q.t)=(decide (v=q.t)) := by by_cases hh:v=q.t <;> simp [hh]
                  all_goals have HHb:(x+pt.2==y+pt.1)=(decide (x+pt.2=y+pt.1)) := by by_cases hh:x+pt.2=y+pt.1 <;> simp [hh]
                  all_goals simp (config := {maxSteps:=1000000}) [HW,followValue,tailValue,hpt,HV,HH,HVb,HHb,ev,guard_value,ev_lit,ev_call,ev_len,ev_get,ev_prim,ev_loc,evs,evArms,ev_caseForm,onCase,Edges.no,Edges.bool,Value.none,option,truth,Value.empty,len_tuple,get_nat,eq_value,add_nat,pairVal,finiteResult,Input.args]
              · rw [ite_eq_right HE]; simp [H1,H2,H3,H4,H5,H6,HE,Edges.no,Value.empty,ev_lit]
            · rw [ite_eq_right (by simpa using H6)]; simp [H1,H2,H3,H4,H5,H6,Edges.no,Value.empty,ev_lit]
          · rw [ite_eq_right (by simpa using H5)]; simp [H1,H2,H3,H4,H5,Edges.no,Value.empty,ev_lit]
        · rw [ite_eq_right (by simpa using H4)]; simp [H1,H2,H3,H4,Edges.no,Value.empty,ev_lit]
      · rw [ite_eq_right (by simpa using H3)]; simp [H1,H2,H3,Edges.no,Value.empty,ev_lit]
    · rw [ite_eq_right (by simpa using H2)]; simp [H1,H2,Edges.no,Value.empty,ev_lit]
  · rw [ite_eq_right (by simpa using H1)]; simp [H1,Edges.no,Value.empty,ev_lit]
end LoomE3.ShortestShelf
