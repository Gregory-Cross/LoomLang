import Tariff646
namespace LoomE3.Code646
open Common646 ShelfCode
set_option maxRecDepth 30000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false
theorem loc_tariff (B:Nat)(s:Site):tariff B s localQuote=u:=rfl
theorem lit_tariff (B:Nat)(s:Site):tariff B s literalQuote=u:=rfl
theorem call_tariff (B:Nat)(s:Site):tariff B s callQuote=u:=rfl
theorem add_tariff (B x y:Nat)(s:Site):tariff B s (addQuote x y)=aB B:=rfl
theorem get_tariff (B i:Nat)(s:Site):tariff B s (.known .getInside (2+bits i) 0)=gB B:=rfl

theorem weight_call (B n i a:Nat)(w:List Nat)(hw:w.length=n)(hbits:∀ b∈w,b≤1)
 (hi:i≤n)(ha:a≤i)(hn:bits n≤B)(hB:1≤B):
 ∃ v≤n,BCall program 9 [rowV w,.nat n,.nat i,.nat a] (.nat v) (sumB (n-i+1) (phaseWeight B)):=by
 induction hh:n-i generalizing i a with
 | zero=>
   have heq:i=n:=by omega
   subst i
   have hu:eval (tariff B) (fun _ _=>none) [rowV w,.nat n,.nat n,.nat a] 40 weightBody =
      some (⟨.nat a,u+u+qB B+u,[.charge localQuote u,.charge localQuote u,.charge (compareQuote n n) (qB B),.charge localQuote u]⟩:Out):=by
     simp [weightBody,eval,args,primEvent,orderOf,analyse,findArm,order,Value.empty,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff]
   refine ⟨a,ha,weightDef,weightBody,[rowV w,.nat n,.nat n,.nat a],rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
   have hj:=eval_sound program _ _ _ _ _ _ hu (by simp only [checks_cons,checks_nil,Ask.ok]; exact ⟨leR _,leR _,cmpQ_bound hn hn,leR _,trivial⟩)
   have hg:(u+u+qB B+u)≤sumB (n-n+1) (phaseWeight B):=by simp [u,sumB,phaseWeight,Pair.le_def];omega
   simpa using hj.weaken hg
 | succ k ih=>
   have hlt:i<n:=by omega
   have hk:n-(i+1)=k:=by omega
   have hwi:i<w.length:=hw ▸ hlt
   have hb:atN w i≤1:=by
     unfold atN
     rw [List.getElem?_eq_getElem hwi]
     exact hbits _ (List.getElem_mem hwi)
   have hnext:bits (i+1)≤B:=Nat.le_trans (bits_mono (by omega : i+1≤n)) hn
   have hcur:bits i≤B:=Nat.le_trans (bits_mono hi) hn
   have hab:bits a≤B:=Nat.le_trans (bits_mono (by omega : a≤n)) hn
   have hab2:bits (a+atN w i)≤B:=Nat.le_trans (bits_mono (by omega : a+atN w i≤n)) hn
   have hbW:bits (atN w i)≤B:=Nat.le_trans (bits_mono hb) hB
   obtain ⟨v,hvn,hr⟩:=ih (i+1) (a+atN w i) (by omega) (by omega) hk
   let r:Pair:=sumB (n-(i+1)+1) (phaseWeight B)
   let o:Oracle:=fun _ _=>some (.nat v,r)
   let aout:Out:=⟨.nat v,
     u+u+qB B+(u+u+(u+u+aB B)+(u+(u+u+gB B)+aB B)+u+r),
     [.charge localQuote u,.charge localQuote u,.charge (compareQuote i n) (qB B),
     .charge localQuote u,.charge localQuote u,.charge localQuote u,.charge literalQuote u,.charge (addQuote i 1) (aB B),
     .charge localQuote u,.charge localQuote u,.charge localQuote u,.charge (.known .getInside (2+bits i) 0) (gB B),.charge (addQuote a (atN w i)) (aB B),
     .charge callQuote u,.invoke 9 [rowV w,.nat n,.nat (i+1),.nat (a+atN w i)] (.nat v) r]⟩
   have hv:eval (tariff B) o [rowV w,.nat n,.nat i,.nat a] 40 weightBody=some aout:=by
     simp [weightBody,eval,args,primEvent,orderOf,analyse,findArm,order,Value.empty,fixed,emit,cons,outArgs,seq,cmp_tariff,o,aout,r,app,nil,u,hlt,loc_tariff,lit_tariff,call_tariff,add_tariff,get_tariff,get_row w i hwi]
     apply Pair.ext' <;> simp <;> omega
   have hck:Checks program aout.asks:=by
     simp only [aout,checks_cons,checks_nil,Ask.ok]
     repeat' first | (simpa [r,hk] using hr) | exact cmpQ_bound hcur hn | exact add_bound hcur hB hnext | exact add_bound hab hbW hab2 | exact leR _ | apply And.intro | exact True.intro
     all_goals simp [Quote.price,Quote.known,gB,Pair.le_def] <;> omega
   refine ⟨v,hvn,weightDef,weightBody,[rowV w,.nat n,.nat i,.nat a],rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
   have h:=eval_sound program _ _ _ _ _ _ hv hck
   apply h.weaken
   simp only [aout,r]
   rw [hk,sumB_succ (k+1)]
   simp [phaseWeight,sumB,u,qB,aB,gB,Pair.le_def,Nat.add_mul]
   omega
#print axioms weight_call
end LoomE3.Code646
