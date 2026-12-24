import Common663
import Tariff646
namespace LoomE3.Code646
open Common646 ShelfCode
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false
theorem pow_again (B m i a:Nat)(hi:i≤m)(hm:bits m≤B)(ha:bits (a*2^(m-i))≤B)(hB:1≤B):
 BCall program 14 [.nat m,.nat i,.nat a] (.nat (a*2^(m-i))) (sumB (m-i+1) (phasePow B)) := by
 induction hh:m-i generalizing i a with
 | zero =>
   have heq:i=m:=by omega
   subst i
   refine BCall.plain rfl rfl ?_
   have h1:=cmpQ_bound hm hm
   refine no_call (by simp [sums,pow2Body,eval,primEvent,orderOf,analyse,findArm,order,Value.empty,fixed,emit,cons,outArgs]; exact ⟨rfl,rfl⟩) ?_
   simp [seq,exactTariff,phasePow,sumB,u,localQuote,literalQuote,callQuote,Quote.known,qB,aB,Pair.le_def,show ∀ q:Quote,q.price=⟨q.work,q.cons⟩ from fun _=>rfl] at *
   omega
 | succ k ih =>
   have hlt:i<m:=by omega
   have hk:m-(i+1)=k:=by omega
   have he:a*2^(m-i)=(a+a)*2^(m-(i+1)):=by rw [hh,hk,Nat.pow_succ,Nat.add_mul,←Nat.mul_assoc];omega
   have hb:bits ((a+a)*2^(m-(i+1)))≤B:=by rw [←he];exact ha
   have hnext:bits (i+1)≤B:=Nat.le_trans (bits_mono (by omega : i+1≤m)) hm
   have hc:bits i≤B:=Nat.le_trans (bits_mono hi) hm
   have hab:bits a≤B:=Nat.le_trans (bits_mono (Nat.le_mul_of_pos_right a (Nat.pow_pos (by decide)))) ha
   have hab2:bits (a+a)≤B:=Nat.le_trans (bits_mono (Nat.le_mul_of_pos_right (a+a) (Nat.pow_pos (by decide)))) hb
   have hr:=ih (i+1) (a+a) (by omega) hb hk
   refine BCall.plain rfl rfl ?_
   have h1:=cmpQ_bound hc hm
   have h2:=add_bound hc hB hnext
   have h3:=add_bound hab hab hab2
   refine one_call hr (by simp [sums,pow2Body,eval,args,primEvent,orderOf,analyse,findArm,order,only,Value.empty,fixed,emit,cons,outArgs,nil,hlt,hk,←he];exact ⟨rfl,rfl⟩) ?_
   simp [seq,app,exactTariff,phasePow,sumB,u,localQuote,literalQuote,callQuote,Quote.known,qB,aB,Pair.le_def,show ∀ q:Quote,q.price=⟨q.work,q.cons⟩ from fun _=>rfl] at *
   rw [hh,hk] at *
   omega
#print axioms pow_again
end LoomE3.Code646
