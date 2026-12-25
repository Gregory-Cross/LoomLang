import CountV672
namespace LoomE3.Plan667
open ShelfPlanar Common646 Tariff663
set_option maxRecDepth 30000
set_option maxHeartbeats 40000000
set_option linter.unusedSimpArgs false

def eulerLoopOracle672 (B i n rootK:Nat)(A:List (Nat×Nat))(ok:Bool)(w:Value):Oracle:=fun f vs=>
 if f=9 then some (flag (decide ((atEdge A i).1=i)),P B 4)
 else if f=11 then some (flag ok,P B rootK)
 else if f=10 then some (w,P B ((34+rootK)*(n-(i+1))+4))
 else none
theorem eulerLoop_call672 (B rootK i m nh:Nat)(A:List (Nat×Nat))(G H D:Value)
 (hB:bits 2≤B)(hn:bits A.length≤B)(hi:i≤A.length)
 (ha:∀ e∈A,bits e.1≤B ∧ bits e.2≤B)
 (hroot:∀ j<A.length,∃ b:Bool,BCall program 11 [graphV A,G,H,D,.nat A.length,.nat m,.nat nh,.nat j] (flag b) (P B rootK)):
 ∃ v,BCall program 10 [graphV A,G,H,D,.nat A.length,.nat m,.nat nh,.nat i] v
 (P B ((34+rootK)*(A.length-i)+4)):=by
 have h1:1≤B:=by simp [bits] at hB;omega
 have h01:bits 1≤B:=Nat.le_trans (bits_mono (by omega : 1≤2)) hB
 have hw:bits i≤B:=Nat.le_trans (bits_mono hi) hn
 by_cases hlt:i<A.length
 · have hneq:i≠A.length:=by omega
   have hnext:i+1≤A.length:=by omega
   have hwp:bits (i+1)≤B:=Nat.le_trans (bits_mono hnext) hn
   obtain ⟨hA1,hA2⟩:=edge_width A i B hlt ha
   have heq:=eq_call h1 hA1 hw
   have hget:(.known .getInside (2+bits i) 0:Quote).price≤cap B:=by simp [Quote.known,Quote.price,cap,Pair.le_def];omega
   have h00:bits 0≤B:=Nat.le_trans (bits_mono (by omega : 0≤2)) hB
   have hget0:(.known .getInside (2+bits 0) 0:Quote).price≤cap B:=by simp [Quote.known,Quote.price,cap,Pair.le_def];omega
   have hadd:=adds hw h01 (show bits (i+1)≤B+1 by omega)
   have hM:A.length-i=A.length-(i+1)+1:=by omega
   obtain ⟨w,hwrec⟩:=eulerLoop_call672 B rootK (i+1) m nh A G H D hB hn hnext ha hroot
   by_cases hgood:(atEdge A i).1=i
   · obtain ⟨ok,hcheck⟩:=hroot i hlt
     cases ok with
     | false=>
       refine ⟨no,from_call (e:=eulerBody) rfl ?_⟩
       apply from_eval (t:=tariff B) (o:=eulerLoopOracle672 B i A.length rootK A false w) (fuel:=60)
       · simp [eulerBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,flag,eulerLoopOracle672,getGraph A i hlt,get_first672,fixed,emit,cons,outArgs,seq,app,nil,tariff,hlt,hneq,hgood] <;>rfl
       · simp only [checks_cons,checks_nil,checks_append,Ask.ok]
         simp [flag,yes,no,truth,Value.empty,hgood] at heq hcheck
         repeat' first | exact loc_cap _ | exact lit_cap _ | exact call_cap _ | exact compares h1 hw hn | exact hget | exact hget0 | exact heq | exact hcheck | trivial | constructor
       · rfl
       · rw [hM];simp [P,times,Pair.le_def,Nat.add_mul,Nat.mul_add,Nat.mul_succ] <;>omega
     | true=>
       refine ⟨w,from_call (e:=eulerBody) rfl ?_⟩
       apply from_eval (t:=tariff B) (o:=eulerLoopOracle672 B i A.length rootK A true w) (fuel:=60)
       · simp [eulerBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,flag,eulerLoopOracle672,getGraph A i hlt,get_first672,fixed,emit,cons,outArgs,seq,app,nil,tariff,hlt,hneq,hgood] <;>rfl
       · simp only [checks_cons,checks_nil,checks_append,Ask.ok]
         simp [flag,yes,no,truth,Value.empty,hgood] at heq hcheck
         repeat' first | exact loc_cap _ | exact lit_cap _ | exact call_cap _ | exact compares h1 hw hn | exact hget | exact hget0 | exact heq | exact hcheck | exact hadd | exact hwrec | trivial | constructor
       · rfl
       · rw [hM];simp [P,times,Pair.le_def,Nat.add_mul,Nat.mul_add,Nat.mul_succ] <;>omega
   · refine ⟨w,from_call (e:=eulerBody) rfl ?_⟩
     apply from_eval (t:=tariff B) (o:=eulerLoopOracle672 B i A.length rootK A false w) (fuel:=60)
     · simp [eulerBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,flag,eulerLoopOracle672,getGraph A i hlt,get_first672,fixed,emit,cons,outArgs,seq,app,nil,tariff,hlt,hneq,hgood] <;>rfl
     · simp only [checks_cons,checks_nil,checks_append,Ask.ok]
       simp [flag,yes,no,truth,Value.empty,hgood] at heq
       repeat' first | exact loc_cap _ | exact lit_cap _ | exact call_cap _ | exact compares h1 hw hn | exact hget | exact hget0 | exact heq | exact hadd | exact hwrec | trivial | constructor
     · rfl
     · rw [hM];simp [P,times,Pair.le_def,Nat.add_mul,Nat.mul_add,Nat.mul_succ] <;>omega
 · have he:i=A.length:=by omega
   subst i
   refine ⟨yes,from_call (e:=eulerBody) rfl ?_⟩
   apply from_eval (t:=tariff B) (o:=fun _ _=>none) (fuel:=40)
   · simp [eulerBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,fixed,emit,cons,outArgs,seq,app,nil,tariff] <;>rfl
   · simp only [checks_cons,checks_nil,Ask.ok]
     exact ⟨loc_cap _,loc_cap _,compares h1 hn hn,lit_cap _,trivial⟩
   · rfl
   · simp [P,times,Pair.le_def,Nat.mul_succ] <;>omega
termination_by A.length-i
decreasing_by omega
#print axioms eulerLoop_call672
end LoomE3.Plan667
