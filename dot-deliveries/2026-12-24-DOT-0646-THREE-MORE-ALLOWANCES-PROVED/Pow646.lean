import Tariff646
namespace LoomE3.Code646
open Common646 ShelfCode
set_option maxRecDepth 30000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false
def powOracle (B m i a:Nat):Oracle := fun f vs=>
 if f=14 then some (.nat (a*2^(m-i)),sumB (m-i+1) (phasePow B)) else none
theorem pow_call (B m i a:Nat)(hi:i≤m)(hm:bits m≤B)(ha:bits (a*2^(m-i))≤B)(hB:1≤B):
 BCall program 14 [.nat m,.nat i,.nat a] (.nat (a*2^(m-i))) (sumB (m-i+1) (phasePow B)):=by
 induction hh:m-i generalizing i a with
 | zero=>
   have heq:i=m:=by omega
   subst i
   have hu:eval (tariff B) (fun _ _=>none) [.nat m,.nat m,.nat a] 40 pow2Body =
      some (⟨.nat a,u+u+qB B+u,[.charge localQuote u,.charge localQuote u,.charge (compareQuote m m) (qB B),.charge localQuote u]⟩:Out):=by
     simp [pow2Body,eval,args,primEvent,orderOf,analyse,findArm,order,Value.empty,fixed,emit,cons,outArgs,seq,cmp_tariff,u,show tariff B ⟨"pow2","s2"⟩ localQuote = u by rfl,show tariff B ⟨"pow2","s3"⟩ localQuote = u by rfl,show tariff B ⟨"pow2","s12"⟩ localQuote = u by rfl]
   refine ⟨pow2Def,pow2Body,[.nat m,.nat m,.nat a],rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
   have hj:=eval_sound program _ _ _ _ _ _ hu (by simp only [checks_cons,checks_nil,Ask.ok]; exact ⟨leR _,leR _,cmpQ_bound hm hm,leR _,trivial⟩)
   have hg:(u+u+qB B+u)≤sumB (m-m+1) (phasePow B):=by simp [u,sumB,phasePow,Pair.le_def];omega
   simpa using hj.weaken hg
 | succ k ih=>
   have hlt:i<m:=by omega
   have hk:m-(i+1)=k:=by omega
   have he:a*2^(m-i)=(a+a)*2^(m-(i+1)):=by rw [hh,hk,Nat.pow_succ,Nat.add_mul,←Nat.mul_assoc]; omega
   have hb:bits ((a+a)*2^(m-(i+1)))≤B:=by rw [←he];exact ha
   have hnext:bits (i+1)≤B:=Nat.le_trans (bits_mono (by omega : i+1≤m)) hm
   have hcur:bits i≤B:=Nat.le_trans (bits_mono hi) hm
   have hab:bits a≤B:=by
     apply Nat.le_trans (bits_mono _) ha
     have hp:0<2^(m-i):=Nat.pow_pos (by decide)
     exact Nat.le_mul_of_pos_right _ hp
   have hab2:bits (a+a)≤B:=by
     apply Nat.le_trans (bits_mono _) hb
     have hp:0<2^(m-(i+1)):=Nat.pow_pos (by decide)
     exact Nat.le_mul_of_pos_right _ hp
   have hr:=ih (i+1) (a+a) (by omega) hb hk
   let r:Pair:=sumB (m-(i+1)+1) (phasePow B)
   let o:=powOracle B m (i+1) (a+a)
   let aout:Out:=⟨.nat ((a+a)*2^(m-(i+1))),
     u+u+qB B+(u+(u+u+aB B)+(u+u+aB B)+u+r),
     [.charge localQuote u,.charge localQuote u,.charge (compareQuote i m) (qB B),
     .charge localQuote u,.charge localQuote u,.charge literalQuote u,.charge (addQuote i 1) (aB B),
     .charge localQuote u,.charge localQuote u,.charge (addQuote a a) (aB B),
     .charge callQuote u,.invoke 14 [.nat m,.nat (i+1),.nat (a+a)] (.nat ((a+a)*2^(m-(i+1)))) r]⟩
   have hv:eval (tariff B) o [.nat m,.nat i,.nat a] 40 pow2Body=some aout:=by
     simp [pow2Body,eval,args,primEvent,orderOf,analyse,findArm,order,Value.empty,fixed,emit,cons,outArgs,seq,cmp_tariff,powOracle,o,aout,r,app,nil,u,hlt,show ∀ s,tariff B s localQuote=u by intro; rfl,show ∀ s,tariff B s literalQuote=u by intro; rfl,show ∀ s,tariff B s callQuote=u by intro; rfl,show ∀ s x y,tariff B s (addQuote x y)=aB B by intros; rfl]
     apply Pair.ext' <;> simp <;> omega
   have hck:Checks program aout.asks:=by
     simp only [aout,checks_cons,checks_nil,Ask.ok]
     repeat' first | (simpa [r,hk] using hr) | exact cmpQ_bound hcur hm | exact add_bound hcur hB hnext | exact add_bound hab hab hab2 | exact leR _ | apply And.intro | exact True.intro
   refine ⟨pow2Def,pow2Body,[.nat m,.nat i,.nat a],rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
   have h:=eval_sound program _ _ _ _ _ _ hv hck
   change BExpr program [.nat m,.nat i,.nat a] pow2Body (.nat ((a+a)*2^(m-(i+1)))) aout.b at h
   rw [←he,hh] at h
   apply h.weaken
   simp only [aout,r]
   rw [hk,sumB_succ (k+1)]
   simp [phasePow,sumB,u,qB,aB,Pair.le_def,Nat.add_mul]
   omega
#print axioms pow_call
end LoomE3.Code646
