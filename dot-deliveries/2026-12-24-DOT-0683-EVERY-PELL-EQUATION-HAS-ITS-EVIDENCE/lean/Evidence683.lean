import PeriodExists683
namespace LoomE3.Pell683
open Pell Pell501
set_option maxRecDepth 20000
set_option maxHeartbeats 4000000

def rowsFrom683 (d s i:Nat):Nat→List Row
 | 0=>[]
 | k+1=>data (state d s (i+1))::rowsFrom683 d s (i+1) k

theorem rows_length683 (d s i k:Nat):(rowsFrom683 d s i k).length=k:=by
 induction k generalizing i with
 | zero=>rfl
 | succ k ih=>simp [rowsFrom683,ih]

theorem row_next683 (d s i:Nat)(hf:floorBound d s):
 rowOK d s (state d s i) (data (state d s (i+1))):=by
 let u:=state d s i
 let v:=state d s (i+1)
 have hu:=floorInvariant d s i hf
 have hv:=floorInvariant d s (i+1) hf
 have h:=stepIdentity683 d s u hf hu
 change v.m+u.m=u.z*u.a ∧ d=v.m*v.m+u.z*v.z at h
 change v.m≤s ∧ 0<v.z ∧ 0<v.a ∧ v.m+u.m=u.a*u.z ∧
   d=v.m*v.m+u.z*v.z ∧ v.a*v.z≤s+v.m ∧ s+v.m<(v.a+1)*v.z
 exact ⟨hv.2.1,hv.1,hv.2.2.2.1,by simpa [Nat.mul_comm] using h.1,h.2,hv.2.2.2.2.1,hv.2.2.2.2.2.1⟩

theorem checked_generated683 (d s i k:Nat)(hf:floorBound d s)(hk:0<k)
 (hfinal:data (state d s (i+k))=(s,1,2*s))
 (hin:∀ j,0<j→j<k→(state d s (i+j)).z≠1):
 checkedRows d s (state d s i) (rowsFrom683 d s i k):=by
 induction k generalizing i with
 | zero=>omega
 | succ k ih=>
   cases k with
   | zero=>
     change rowOK d s (state d s i) (data (state d s (i+1))) ∧ data (state d s (i+1))=(s,1,2*s)
     exact ⟨row_next683 d s i hf,hfinal⟩
   | succ k=>
     change rowOK d s (state d s i) (data (state d s (i+1))) ∧
       1<(state d s (i+1)).z ∧
       checkedRows d s (state d s (i+1)) (rowsFrom683 d s (i+1) (k+1))
     have hz:0<(state d s (i+1)).z:=(floorInvariant d s (i+1) hf).1
     have h1:=hin 1 (by omega) (by omega)
     refine ⟨row_next683 d s i hf,by omega,ih (i+1) (by omega) ?_ ?_⟩
     · have he:i+1+(k+1)=i+(k+1+1):=by omega
       rwa [he]
     · intro j hj hjk
       have he:i+1+j=i+(j+1):=by omega
       rw [he]
       exact hin (j+1) (by omega) (by omega)

theorem generated_complete683 (d s L:Nat)(hf:floorBound d s)(hc:complete d s L):
 checkedRows d s (start s) (rowsFrom683 d s 0 L):=by
 apply checked_generated683 d s 0 L hf hc.1
 · simpa using hc.2.1
 · intro j hj hjL
   simpa using hc.2.2 j hj hjL

def properSolution683 (d x y:Nat):Prop:=
 0<x ∧ 0<y ∧ x*x=d*y*y+1 ∧
 ∀ X Y:Nat,0<Y→X*X=d*Y*Y+1→y≤Y ∧ x≤X

theorem evidence_exists683 (d:Nat)(hn:∀ s:Nat,s*s≠d):
 ∃ s x y rs, floorBound d s ∧ checkedRows d s (start s) rs ∧
   answer d s rs.length=(x,y) ∧ rs.length<2*d ∧ properSolution683 d x y:=by
 obtain ⟨s,hf⟩:=floor_exists683 d hn
 obtain ⟨L,hbound,hc⟩:=complete_exists683 d s hf
 let rs:=rowsFrom683 d s 0 L
 have hrows:checkedRows d s (start s) rs:=generated_complete683 d s L hf hc
 have hlen:rs.length=L:=rows_length683 d s 0 L
 have hbl:=cap_lt683 hf
 rcases ha:answer d s rs.length with ⟨x,y⟩
 exact ⟨s,x,y,rs,hf,hrows,ha,by omega,checkedAnswerSmallest d s x y rs hf hrows ha⟩
#print axioms checked_generated683
#print axioms evidence_exists683
end LoomE3.Pell683
