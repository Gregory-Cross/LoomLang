import CountE672
import CountF672
namespace LoomE3.Plan667
open ShelfPlanar Common646 Tariff663
set_option maxRecDepth 30000
set_option maxHeartbeats 40000000
set_option linter.unusedSimpArgs false

def eulerAnswer672 (v e h:Nat):Value:=
 if e=0 then if v=1 then flag (decide (h=0)) else no
 else flag (decide (v+h=e+2))
def eulerOracle672 (B n m nh v e h:Nat):Oracle:=fun f vs=>
 if f=4 then some (.nat v,P B (24*n+4))
 else if f=2 then some (.nat e,P B (29*m+4))
 else if f=3 then some (.nat h,P B (34*nh+4))
 else if f=9 then match vs with
   | [.nat x,.nat y]=>some (flag (decide (x=y)),P B 4)
   | _=>none
 else none
theorem eulerRoot_call672 (B rt:Nat)(A G:List (Nat×Nat))(D F:List (List Nat))
 (hB:bits 2≤B)(hr:bits rt≤B)(hn:bits A.length≤B)(hm:bits G.length≤B)(hfLen:bits F.length≤B)
 (hsum:bits (A.length+F.length)≤B)(he2:bits (G.length+2)≤B)
 (ha:∀ e∈A,bits e.1≤B ∧ bits e.2≤B)(hg:∀ e∈G,bits e.1≤B ∧ bits e.2≤B)
 (hd:∀ r∈D,∀ x∈r,bits x≤B)(hf:∀ r∈F,∀ x∈r,bits x≤B)
 (hinside:∀ e∈G,e.1<A.length)
 (hpaths:∀ j<F.length,row672 F j≠[] ∧ head672 F j<D.length ∧ row672 D (head672 F j)≠[] ∧ head672 D (head672 F j)<A.length):
 ∃ z,BCall program 11 [graphV A,graphV G,rows672 F,rows672 D,.nat A.length,.nat G.length,.nat F.length,.nat rt] z
 (P B (55+24*A.length+29*G.length+34*F.length)) ∧ (z=yes ∨ z=no):=by
 have h1:1≤B:=by simp [bits] at hB;omega
 have h01:bits 1≤B:=Nat.le_trans (bits_mono (by omega : 1≤2)) hB
 have h00:bits 0≤B:=Nat.le_trans (bits_mono (by omega : 0≤2)) hB
 obtain ⟨v,hv,hvc⟩:=countV_call672 B rt A 0 0 hB hr hn (by omega) (by simpa using hn) ha
 obtain ⟨e,he,hec⟩:=countE_call672 B rt A G 0 0 hB hr hm (by omega) (by simpa using hm) hg ha hinside
 obtain ⟨h,hh,hhc⟩:=countF_call672 B rt A D F 0 0 hB hr hfLen (by omega) (by simpa using hfLen) ha hd hf hpaths
 simp only [Nat.sub_zero,Nat.zero_add] at hv he hh hvc hec hhc
 have hvB:bits v≤B:=Nat.le_trans (bits_mono hv) hn
 have heB:bits e≤B:=Nat.le_trans (bits_mono he) hm
 have hhB:bits h≤B:=Nat.le_trans (bits_mono hh) hfLen
 have hvh:bits (v+h)≤B:=Nat.le_trans (bits_mono (by omega : v+h≤A.length+F.length)) hsum
 have he2B:bits (e+2)≤B:=Nat.le_trans (bits_mono (by omega : e+2≤G.length+2)) he2
 have hed0:=eq_call h1 heB h00
 have hv1:=eq_call h1 hvB h01
 have hh0:=eq_call h1 hhB h00
 have hve:=eq_call h1 hvh he2B
 have hadd1:=adds hvB hhB (show bits (v+h)≤B+1 by omega)
 have hadd2:=adds heB hB (show bits (e+2)≤B+1 by omega)
 refine ⟨eulerAnswer672 v e h,from_call (e:=eulerRootBody) rfl ?_,?_⟩
 swap
 · unfold eulerAnswer672
   split <;> try split <;> simp [flag] <;> split <;> simp
 by_cases hz:e=0
 · by_cases hvo:v=1
   · by_cases hho:h=0
     all_goals
      apply from_eval (t:=tariff B) (o:=eulerOracle672 B A.length G.length F.length v e h) (fuel:=70)
      · simp [eulerRootBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,flag,eulerOracle672,fixed,emit,cons,outArgs,seq,app,nil,tariff,hz,hvo,hho] <;>rfl
      · simp only [checks_cons,checks_nil,checks_append,Ask.ok]
        simp [flag,yes,no,truth,Value.empty,hz,hvo,hho] at hed0 hv1 hh0
        repeat' first | exact loc_cap _ | exact lit_cap _ | exact call_cap _ | exact hvc | exact hec | exact hhc | exact hed0 | exact hv1 | exact hh0 | trivial | constructor
      · simp [eulerAnswer672,flag,yes,no,truth,Value.empty,hz,hvo,hho]
      · simp [P,times,Pair.le_def,Nat.add_mul,Nat.mul_add] <;>omega
   · apply from_eval (t:=tariff B) (o:=eulerOracle672 B A.length G.length F.length v e h) (fuel:=70)
     · simp [eulerRootBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,flag,eulerOracle672,fixed,emit,cons,outArgs,seq,app,nil,tariff,hz,hvo] <;>rfl
     · simp only [checks_cons,checks_nil,checks_append,Ask.ok]
       simp [flag,yes,no,truth,Value.empty,hz,hvo] at hed0 hv1
       repeat' first | exact loc_cap _ | exact lit_cap _ | exact call_cap _ | exact hvc | exact hec | exact hhc | exact hed0 | exact hv1 | trivial | constructor
     · simp [eulerAnswer672,flag,yes,no,truth,Value.empty,hz,hvo]
     · simp [P,times,Pair.le_def,Nat.add_mul,Nat.mul_add] <;>omega
 · by_cases hveq:v+h=e+2
   all_goals
    apply from_eval (t:=tariff B) (o:=eulerOracle672 B A.length G.length F.length v e h) (fuel:=70)
    · simp [eulerRootBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,no,yes,flag,eulerOracle672,fixed,emit,cons,outArgs,seq,app,nil,tariff,hz,hveq] <;>rfl
    · simp only [checks_cons,checks_nil,checks_append,Ask.ok]
      simp [flag,yes,no,truth,Value.empty,hz,hveq] at hed0 hve
      repeat' first | exact loc_cap _ | exact lit_cap _ | exact call_cap _ | exact hvc | exact hec | exact hhc | exact hed0 | exact hve | exact hadd1 | exact hadd2 | trivial | constructor
    · simp [eulerAnswer672,flag,yes,no,truth,Value.empty,hz,hveq]
    · simp [P,times,Pair.le_def,Nat.add_mul,Nat.mul_add] <;>omega
#print axioms eulerRoot_call672
end LoomE3.Plan667
