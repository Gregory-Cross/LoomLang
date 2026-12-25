import CountV672
namespace LoomE3.Plan667
open ShelfPlanar Common646 Tariff663
set_option maxRecDepth 30000
set_option maxHeartbeats 40000000
set_option linter.unusedSimpArgs false

def rows672 (R:List (List Nat)):Value:=.tuple (R.map fun r=>.tuple (r.map Value.nat))
def row672 (R:List (List Nat))(i:Nat):List Nat:=R[i]?.getD []
def head672 (R:List (List Nat))(i:Nat):Nat:=(row672 R i).headD 0
theorem getRows672 (R:List (List Nat))(i:Nat)(hi:i<R.length):
 getEvent (rows672 R) (.nat i)=(.known .getInside (2+bits i) 0,.tuple ((row672 R i).map Value.nat)):=by
 simp [rows672,row672,getEvent,List.getElem?_eq_getElem hi,List.getElem?_eq_getElem (show i<(R.map (fun r=>Value.tuple (r.map Value.nat))).length by simpa using hi)]
theorem getHead672 (R:List (List Nat))(i:Nat)(h:row672 R i≠[]):
 getEvent (.tuple ((row672 R i).map Value.nat)) (.nat 0)=(.known .getInside (2+bits 0) 0,.nat (head672 R i)):=by
 unfold head672
 cases hh:row672 R i with
 | nil=>contradiction
 | cons x xs=>rfl
theorem head_width672 (R:List (List Nat))(i B:Nat)(hi:i<R.length)
 (h:row672 R i≠[])(hw:∀ r∈R,∀ x∈r,bits x≤B):bits (head672 R i)≤B:=by
 have hr:row672 R i∈R:=by simpa [row672,List.getElem?_eq_getElem hi] using List.getElem_mem hi
 apply hw _ hr
 unfold head672
 cases hh:row672 R i with
 | nil=>contradiction
 | cons x xs=>simp
def countFOracle672 (B rt i c:Nat)(A:List (Nat×Nat))(D F:List (List Nat))(v:Value):Oracle:=fun f vs=>
 if f=9 then some (flag (decide ((atEdge A (head672 D (head672 F i))).1=rt)),P B 4)
 else if f=3 then some (v,P B (34*(F.length-(i+1))+4))
 else none

theorem countF_call672 (B rt:Nat)(A:List (Nat×Nat))(D F:List (List Nat))(i c:Nat)
 (hB:bits 2≤B)(hr:bits rt≤B)(hm:bits F.length≤B)(hi:i≤F.length)
 (hc:bits (c+(F.length-i))≤B)
 (ha:∀ e∈A,bits e.1≤B ∧ bits e.2≤B)
 (hd:∀ r∈D,∀ x∈r,bits x≤B)(hf:∀ r∈F,∀ x∈r,bits x≤B)
 (hpaths:∀ j<F.length,row672 F j≠[] ∧ head672 F j<D.length ∧ row672 D (head672 F j)≠[] ∧ head672 D (head672 F j)<A.length):
 ∃ z:Nat,z≤c+(F.length-i) ∧ BCall program 3 [graphV A,rows672 D,rows672 F,.nat F.length,.nat rt,.nat i,.nat c] (.nat z) (P B (34*(F.length-i)+4)):=by
 have h1:1≤B:=by simp [bits] at hB;omega
 have h01:bits 1≤B:=Nat.le_trans (bits_mono (by omega : 1≤2)) hB
 have hw:bits i≤B:=Nat.le_trans (bits_mono hi) hm
 have hcw:bits c≤B:=Nat.le_trans (bits_mono (by omega : c≤c+(F.length-i))) hc
 by_cases hlt:i<F.length
 · have hneq:i≠F.length:=by omega
   have hnext:i+1≤F.length:=by omega
   have hwp:bits (i+1)≤B:=Nat.le_trans (bits_mono hnext) hm
   obtain ⟨hfne,hiD,hdne,hiA⟩:=hpaths i hlt
   have hDwidth:=head_width672 F i B hlt hfne hf
   have hAwidth:=head_width672 D (head672 F i) B hiD hdne hd
   obtain ⟨hA1,hA2⟩:=edge_width A (head672 D (head672 F i)) B hiA ha
   have hgetD:(.known .getInside (2+bits (head672 F i)) 0:Quote).price≤cap B:=by simp [Quote.known,Quote.price,cap,Pair.le_def];omega
   have hgetA:(.known .getInside (2+bits (head672 D (head672 F i))) 0:Quote).price≤cap B:=by simp [Quote.known,Quote.price,cap,Pair.le_def];omega
   have hget:(.known .getInside (2+bits i) 0:Quote).price≤cap B:=by simp [Quote.known,Quote.price,cap,Pair.le_def];omega
   have h00:bits 0≤B:=Nat.le_trans (bits_mono (by omega : 0≤2)) hB
   have hget0:(.known .getInside (2+bits 0) 0:Quote).price≤cap B:=by simp [Quote.known,Quote.price,cap,Pair.le_def];omega
   have haddi:=adds (B:=B) hw h01 (show bits (i+1)≤B+1 by omega)
   have hca:bits (c+1)≤B:=Nat.le_trans (bits_mono (by omega : c+1≤c+(F.length-i))) hc
   have haddc:=adds (B:=B) hcw h01 (show bits (c+1)≤B+1 by omega)
   have heq:=eq_call h1 hA1 hr
   have hM:F.length-i=F.length-(i+1)+1:=by omega
   by_cases hgood:(atEdge A (head672 D (head672 F i))).1=rt
   · have hrc:bits (c+1+(F.length-(i+1)))≤B:=by rwa [show c+1+(F.length-(i+1))=c+(F.length-i) by omega]
     obtain ⟨z,hz,hrec⟩:=countF_call672 B rt A D F (i+1) (c+1) hB hr hm hnext hrc ha hd hf hpaths
     refine ⟨z,by omega,from_call (e:=countFBody) rfl ?_⟩
     apply from_eval (t:=tariff B) (o:=countFOracle672 B rt i c A D F (.nat z)) (fuel:=40)
     · simp [countFBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,flag,countFOracle672,getRows672 F i hlt,getRows672 D (head672 F i) hiD,getHead672 F i hfne,getHead672 D (head672 F i) hdne,getGraph A (head672 D (head672 F i)) hiA,get_first672,fixed,emit,cons,outArgs,seq,app,nil,tariff,hlt,hneq,hgood] <;>rfl
     · simp only [checks_cons,checks_nil,checks_append,Ask.ok]
       simp [flag,yes,no,truth,Value.empty,hgood] at heq
       repeat' first | exact loc_cap _ | exact lit_cap _ | exact call_cap _ | exact compares h1 hw hm | exact hget | exact hgetA | exact hgetD | exact hget0 | exact heq | exact haddi | exact haddc | exact hrec | trivial | constructor
     · rfl
     · rw [hM];simp [P,times,Pair.le_def,Nat.add_mul,Nat.mul_succ,Nat.mul_add] <;>omega
   · have hrc:bits (c+(F.length-(i+1)))≤B:=Nat.le_trans (bits_mono (by omega : c+(F.length-(i+1))≤c+(F.length-i))) hc
     obtain ⟨z,hz,hrec⟩:=countF_call672 B rt A D F (i+1) c hB hr hm hnext hrc ha hd hf hpaths
     refine ⟨z,by omega,from_call (e:=countFBody) rfl ?_⟩
     apply from_eval (t:=tariff B) (o:=countFOracle672 B rt i c A D F (.nat z)) (fuel:=40)
     · simp [countFBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,flag,countFOracle672,getRows672 F i hlt,getRows672 D (head672 F i) hiD,getHead672 F i hfne,getHead672 D (head672 F i) hdne,getGraph A (head672 D (head672 F i)) hiA,get_first672,fixed,emit,cons,outArgs,seq,app,nil,tariff,hlt,hneq,hgood] <;>rfl
     · simp only [checks_cons,checks_nil,checks_append,Ask.ok]
       simp [flag,yes,no,truth,Value.empty,hgood] at heq
       repeat' first | exact loc_cap _ | exact lit_cap _ | exact call_cap _ | exact compares h1 hw hm | exact hget | exact hgetA | exact hgetD | exact hget0 | exact heq | exact haddi | exact hrec | trivial | constructor
     · rfl
     · rw [hM];simp [P,times,Pair.le_def,Nat.add_mul,Nat.mul_succ,Nat.mul_add] <;>omega
 · have h_eq:i=F.length:=by omega
   subst i
   refine ⟨c,by omega,from_call (e:=countFBody) rfl ?_⟩
   apply from_eval (t:=tariff B) (o:=fun _ _=>none) (fuel:=40)
   · simp [countFBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,fixed,emit,cons,outArgs,seq,app,nil,tariff] <;>rfl
   · simp only [checks_cons,checks_nil,Ask.ok]
     exact ⟨loc_cap _,loc_cap _,compares h1 hm hm,loc_cap _,trivial⟩
   · rfl
   · simp [P,times,Pair.le_def,Nat.mul_succ] <;>omega
termination_by F.length-i
decreasing_by all_goals omega
#print axioms countF_call672
end LoomE3.Plan667
