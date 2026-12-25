import CountV672
namespace LoomE3.Plan667
open ShelfPlanar Common646 Tariff663
set_option maxRecDepth 30000
set_option maxHeartbeats 40000000
set_option linter.unusedSimpArgs false

def countEOracle672 (B rt i c:Nat)(A G:List (Nat×Nat))(v:Value):Oracle:=fun f vs=>
 if f=9 then some (flag (decide ((atEdge A (atEdge G i).1).1=rt)),P B 4)
 else if f=2 then some (v,P B (29*(G.length-(i+1))+4))
 else none

theorem countE_call672 (B rt:Nat)(A G:List (Nat×Nat))(i c:Nat)
 (hB:bits 2≤B)(hr:bits rt≤B)(hm:bits G.length≤B)(hi:i≤G.length)
 (hc:bits (c+(G.length-i))≤B)
 (he:∀ e∈G,bits e.1≤B ∧ bits e.2≤B)
 (ha:∀ e∈A,bits e.1≤B ∧ bits e.2≤B)
 (hinside:∀ e∈G,e.1<A.length):
 ∃ z:Nat,z≤c+(G.length-i) ∧ BCall program 2 [graphV A,graphV G,.nat G.length,.nat rt,.nat i,.nat c] (.nat z) (P B (29*(G.length-i)+4)):=by
 have h1:1≤B:=by simp [bits] at hB;omega
 have h01:bits 1≤B:=Nat.le_trans (bits_mono (by omega : 1≤2)) hB
 have hw:bits i≤B:=Nat.le_trans (bits_mono hi) hm
 have hcw:bits c≤B:=Nat.le_trans (bits_mono (by omega : c≤c+(G.length-i))) hc
 by_cases hlt:i<G.length
 · have hneq:i≠G.length:=by omega
   have hnext:i+1≤G.length:=by omega
   have hwp:bits (i+1)≤B:=Nat.le_trans (bits_mono hnext) hm
   obtain ⟨hG1,hG2⟩:=edge_width G i B hlt he
   have hiA : (atEdge G i).1 < A.length := by
     simpa [atEdge,List.getElem?_eq_getElem hlt] using hinside G[i] (List.getElem_mem hlt)
   obtain ⟨hA1,hA2⟩:=edge_width A (atEdge G i).1 B hiA ha
   have hgetA:(.known .getInside (2+bits (atEdge G i).1) 0:Quote).price≤cap B:=by simp [Quote.known,Quote.price,cap,Pair.le_def];omega
   have hget:(.known .getInside (2+bits i) 0:Quote).price≤cap B:=by simp [Quote.known,Quote.price,cap,Pair.le_def];omega
   have h00:bits 0≤B:=Nat.le_trans (bits_mono (by omega : 0≤2)) hB
   have hget0:(.known .getInside (2+bits 0) 0:Quote).price≤cap B:=by simp [Quote.known,Quote.price,cap,Pair.le_def];omega
   have haddi:=adds (B:=B) hw h01 (show bits (i+1)≤B+1 by omega)
   have hca:bits (c+1)≤B:=Nat.le_trans (bits_mono (by omega : c+1≤c+(G.length-i))) hc
   have haddc:=adds (B:=B) hcw h01 (show bits (c+1)≤B+1 by omega)
   have heq:=eq_call h1 hA1 hr
   have hM:G.length-i=G.length-(i+1)+1:=by omega
   by_cases hgood:(atEdge A (atEdge G i).1).1=rt
   · have hrc:bits (c+1+(G.length-(i+1)))≤B:=by rwa [show c+1+(G.length-(i+1))=c+(G.length-i) by omega]
     obtain ⟨z,hz,hrec⟩:=countE_call672 B rt A G (i+1) (c+1) hB hr hm hnext hrc he ha hinside
     refine ⟨z,by omega,from_call (e:=countEBody) rfl ?_⟩
     apply from_eval (t:=tariff B) (o:=countEOracle672 B rt i c A G (.nat z)) (fuel:=40)
     · simp [countEBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,flag,countEOracle672,getGraph G i hlt,getGraph A (atEdge G i).1 hiA,get_first672,fixed,emit,cons,outArgs,seq,app,nil,tariff,hlt,hneq,hgood] <;>rfl
     · simp only [checks_cons,checks_nil,checks_append,Ask.ok]
       simp [flag,yes,no,truth,Value.empty,hgood] at heq
       repeat' first | exact loc_cap _ | exact lit_cap _ | exact call_cap _ | exact compares h1 hw hm | exact hget | exact hgetA | exact hget0 | exact heq | exact haddi | exact haddc | exact hrec | trivial | constructor
     · rfl
     · rw [hM];simp [P,times,Pair.le_def,Nat.add_mul,Nat.mul_succ,Nat.mul_add] <;>omega
   · have hrc:bits (c+(G.length-(i+1)))≤B:=Nat.le_trans (bits_mono (by omega : c+(G.length-(i+1))≤c+(G.length-i))) hc
     obtain ⟨z,hz,hrec⟩:=countE_call672 B rt A G (i+1) c hB hr hm hnext hrc he ha hinside
     refine ⟨z,by omega,from_call (e:=countEBody) rfl ?_⟩
     apply from_eval (t:=tariff B) (o:=countEOracle672 B rt i c A G (.nat z)) (fuel:=40)
     · simp [countEBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,flag,countEOracle672,getGraph G i hlt,getGraph A (atEdge G i).1 hiA,get_first672,fixed,emit,cons,outArgs,seq,app,nil,tariff,hlt,hneq,hgood] <;>rfl
     · simp only [checks_cons,checks_nil,checks_append,Ask.ok]
       simp [flag,yes,no,truth,Value.empty,hgood] at heq
       repeat' first | exact loc_cap _ | exact lit_cap _ | exact call_cap _ | exact compares h1 hw hm | exact hget | exact hgetA | exact hget0 | exact heq | exact haddi | exact hrec | trivial | constructor
     · rfl
     · rw [hM];simp [P,times,Pair.le_def,Nat.add_mul,Nat.mul_succ,Nat.mul_add] <;>omega
 · have h_eq:i=G.length:=by omega
   subst i
   refine ⟨c,by omega,from_call (e:=countEBody) rfl ?_⟩
   apply from_eval (t:=tariff B) (o:=fun _ _=>none) (fuel:=40)
   · simp [countEBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,fixed,emit,cons,outArgs,seq,app,nil,tariff] <;>rfl
   · simp only [checks_cons,checks_nil,Ask.ok]
     exact ⟨loc_cap _,loc_cap _,compares h1 hm hm,loc_cap _,trivial⟩
   · rfl
   · simp [P,times,Pair.le_def,Nat.mul_succ] <;>omega
termination_by G.length-i
decreasing_by all_goals omega
#print axioms countE_call672
end LoomE3.Plan667
