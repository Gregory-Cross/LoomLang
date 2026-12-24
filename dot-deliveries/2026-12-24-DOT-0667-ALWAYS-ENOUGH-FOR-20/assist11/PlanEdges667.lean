import PlanEdge667
namespace LoomE3.Plan667
open ShelfPlanar Common646 Tariff663
set_option maxRecDepth 30000
set_option maxHeartbeats 40000000
set_option linter.unusedSimpArgs false
def good (n:Nat)(e:Nat×Nat):Bool:=decide (e.1<n ∧ e.2<n)
def atEdge (G:List (Nat×Nat))(i:Nat):Nat×Nat:=G[i]?.getD (0,0)
def edgesOracle (B n i:Nat)(G:List (Nat×Nat))(v:Value):Oracle:=fun f vs =>
 if f=7 then some (flag (good n (atEdge G i)),P B 27)
 else if f=8 then some (v,P B (42*(G.length-(i+1))+4))
 else none
theorem getGraph (G:List (Nat×Nat))(i:Nat)(hi:i<G.length):
 getEvent (graphV G) (.nat i)=(.known .getInside (2+bits i) 0,edgeV (atEdge G i)):=by
 simp [graphV,atEdge,getEvent,List.getElem?_eq_getElem hi,List.getElem?_eq_getElem (show i<(G.map edgeV).length by simpa using hi)]
theorem edge_width (G:List (Nat×Nat))(i B:Nat)(hi:i<G.length)
 (h:∀ e∈G,bits e.1≤B ∧ bits e.2≤B):bits (atEdge G i).1≤B ∧ bits (atEdge G i).2≤B:=by
 simpa [atEdge,List.getElem?_eq_getElem hi] using h G[i] (List.getElem_mem hi)
theorem edges_call (B n:Nat)(G:List (Nat×Nat))(i:Nat)
 (hB:bits 2≤B)(hn:bits n≤B)(hm:bits G.length≤B)(hi:i≤G.length)
 (he:∀ e∈G,bits e.1≤B ∧ bits e.2≤B):
 ∃ v,BCall program 8 [graphV G,.nat n,.nat G.length,.nat i] v (P B (42*(G.length-i)+4)):=by
 have h1:1≤B:=by simp [bits] at hB;omega
 have hw:bits i≤B:=Nat.le_trans (bits_mono hi) hm
 by_cases hlt:i<G.length
 · have hneq:i≠G.length:=by omega
   have hnext:i+1≤G.length:=by omega
   have hwp:bits (i+1)≤B:=Nat.le_trans (bits_mono hnext) hm
   obtain ⟨v,hv⟩:=edges_call B n G (i+1) hB hn hm hnext he
   obtain ⟨ha,hb⟩:=edge_width G i B hlt he
   have hc:=edge_call hB ha hb hn
   have hget:(.known .getInside (2+bits i) 0:Quote).price≤cap B:=by simp [Quote.known,Quote.price,cap,Pair.le_def];omega
   have hadd:=adds (B:=B) hw (Nat.le_trans (bits_mono (by omega : 1≤2)) hB) (show bits (i+1)≤B+1 by omega)
   have hM:G.length-i=G.length-(i+1)+1:=by omega
   by_cases hgood:(atEdge G i).1<n ∧ (atEdge G i).2<n
   · refine ⟨v,from_call (e:=edgesValidBody) rfl ?_⟩
     apply from_eval (t:=tariff B) (o:=edgesOracle B n i G v) (fuel:=40)
     · simp [edgesValidBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,flag,edgesOracle,good,getGraph,edgeV,fixed,emit,cons,outArgs,seq,app,nil,tariff,hlt,hneq,hgood] <;>rfl
     · simp only [checks_cons,checks_nil,checks_append,Ask.ok]
       simp [flag,yes,no,truth,Value.empty,hgood] at hc
       repeat' first | exact loc_cap _ | exact lit_cap _ | exact call_cap _ | exact compares h1 hw hm | exact hget | exact hc | exact hadd | exact hv | trivial | constructor
     · rfl
     · rw [hM];simp [P,times,Pair.le_def,Nat.add_mul,Nat.mul_succ,Nat.mul_add] <;> omega
   · refine ⟨no,from_call (e:=edgesValidBody) rfl ?_⟩
     apply from_eval (t:=tariff B) (o:=edgesOracle B n i G v) (fuel:=40)
     · simp [edgesValidBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,flag,edgesOracle,good,getGraph,edgeV,fixed,emit,cons,outArgs,seq,app,nil,tariff,hlt,hneq,hgood] <;>rfl
     · simp only [checks_cons,checks_nil,checks_append,Ask.ok]
       simp [flag,yes,no,truth,Value.empty,hgood] at hc
       repeat' first | exact loc_cap _ | exact lit_cap _ | exact call_cap _ | exact compares h1 hw hm | exact hget | exact hc | trivial | constructor
     · rfl
     · rw [hM];simp [P,times,Pair.le_def,Nat.add_mul,Nat.mul_succ,Nat.mul_add] <;> omega
 · have h_eq:i=G.length:=by omega
   subst i
   refine ⟨yes,from_call (e:=edgesValidBody) rfl ?_⟩
   apply from_eval (t:=tariff B) (o:=fun _ _=>none) (fuel:=40)
   · simp [edgesValidBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,fixed,emit,cons,outArgs,seq,app,nil,tariff] <;>rfl
   · simp only [checks_cons,checks_nil,Ask.ok]
     exact ⟨loc_cap _,loc_cap _,compares h1 hm hm,lit_cap _,trivial⟩
   · rfl
   · simp [P,times,Pair.le_def,Nat.mul_succ] <;> omega
termination_by G.length-i
decreasing_by omega
#print axioms edges_call
end LoomE3.Plan667
