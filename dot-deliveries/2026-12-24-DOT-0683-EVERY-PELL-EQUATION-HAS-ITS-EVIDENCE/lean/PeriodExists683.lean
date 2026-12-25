import Reduced683
namespace LoomE3.Pell683
open Pell Pell501
set_option maxRecDepth 20000
set_option maxHeartbeats 4000000
/-- An elementary finite pigeonhole proof, without assuming a finite-set library. -/
theorem small_repeat683 (f:Nat→Nat)(n:Nat)(h:∀ i,i≤n→f i<n):
 ∃ i j,i<j ∧ j≤n ∧ f i=f j:=by
 induction n generalizing f with
 | zero=>have hh:=h 0 (by omega);omega
 | succ n ih=>
   by_cases he:∃ i,i<n+1 ∧ f i=f (n+1)
   · obtain ⟨i,hi,eq⟩:=he
     exact ⟨i,n+1,hi,by omega,eq⟩
   · let g:=fun i=>if f i<f (n+1) then f i else f i-1
     have hn:∀ i,i≤n→g i<n:=by
       intro i hi
       have hNe:f i≠f (n+1):=by
         intro hh
         exact he ⟨i,by omega,hh⟩
       have h1:=h i (by omega)
       have h2:=h (n+1) (by omega)
       unfold g
       split <;> omega
     obtain ⟨i,j,hi,hj,heq⟩:=ih g hn
     have hNe1:f i≠f (n+1):=by intro hh;exact he ⟨i,by omega,hh⟩
     have hNe2:f j≠f (n+1):=by intro hh;exact he ⟨j,by omega,hh⟩
     unfold g at heq
     split at heq <;> split at heq <;> exact ⟨i,j,hi,by omega,by omega⟩

def code683 (s:Nat)(u:State):Nat:=(u.m-1)*(2*s)+(u.z-1)
def cap683 (s:Nat):Nat:=s*(2*s)

theorem code_bound683 (d s i:Nat)(hf:floorBound d s)(hi:0<i):
 code683 s (state d s i)<cap683 s:=by
 let u:=state d s i
 have hMpos:=positive_m683 d s i hf hi
 have hu:=floorInvariant d s i hf
 have hM:=hu.2.1
 have hz:=hu.2.2.1
 have hZpos:=hu.1
 have hm: u.m-1+1≤s:=by
   change 0<u.m at hMpos
   change u.m≤s at hM
   omega
 have hprod:=Nat.mul_le_mul_right (2*s) hm
 rw [Nat.add_mul,Nat.one_mul] at hprod
 change u.z≤s+u.m at hz
 change 0<u.z at hZpos
 change (u.m-1)*(2*s)+(u.z-1)<s*(2*s)
 omega

theorem code_inj683 (s:Nat)(u v:State)
 (hum:0<u.m)(hvm:0<v.m)(huz:0<u.z)(hvz:0<v.z)
 (huZ:u.z≤2*s)(hvZ:v.z≤2*s)
 (he:code683 s u=code683 s v):samePair u v:=by
 unfold code683 at he
 have hm:u.m=v.m:=by
   by_cases hn:u.m=v.m
   · exact hn
   · by_cases hl:u.m<v.m
     · have h1:u.m-1+1≤v.m-1:=by omega
       have hh:=Nat.mul_le_mul_right (2*s) h1
       rw [Nat.add_mul,Nat.one_mul] at hh
       omega
     · have h1:v.m-1+1≤u.m-1:=by omega
       have hh:=Nat.mul_le_mul_right (2*s) h1
       rw [Nat.add_mul,Nat.one_mul] at hh
       omega
 rw [hm] at he
 exact ⟨hm,by omega⟩

theorem repeat_exists683 (d s:Nat)(hf:floorBound d s):
 ∃ L,0<L ∧ L≤cap683 s ∧ (state d s L).z=1:=by
 let f:=fun i=>code683 s (state d s (i+1))
 obtain ⟨i,j,hij,hj,heq⟩:=small_repeat683 f (cap683 s) (by
   intro i hi
   exact code_bound683 d s (i+1) hf (by omega))
 let u:=state d s (i+1)
 let v:=state d s (j+1)
 have hu:=floorInvariant d s (i+1) hf
 have hv:=floorInvariant d s (j+1) hf
 have hsame:samePair u v:=code_inj683 s u v
   (positive_m683 d s (i+1) hf (by omega))
   (positive_m683 d s (j+1) hf (by omega))
   hu.1 hv.1 (by have h1:=hu.2.1;have h2:=hu.2.2.1;change u.m≤s at h1;change u.z≤s+u.m at h2;omega)
   (by have h1:=hv.2.1;have h2:=hv.2.2.1;change v.m≤s at h1;change v.z≤s+v.m at h2;omega)
   heq
 let L:=j-i
 have hEq:L+i+1=j+1:=by omega
 have hsame':samePair (state d s (i+1)) (state d s (L+i+1)):=by rw [hEq];exact hsame
 exact ⟨L,by omega,by omega,repeat_hit683 d s L i hf hsame'⟩

theorem least_pos683 (P:Nat→Prop)(n:Nat)(h:∃ i,0<i ∧ i≤n ∧ P i):
 ∃ L,0<L ∧ L≤n ∧ P L ∧ ∀ j,0<j→j<L→¬P j:=by
 induction n with
 | zero=>obtain ⟨i,hi,hin,hp⟩:=h;omega
 | succ n ih=>
   by_cases hex:∃ i,0<i ∧ i≤n ∧ P i
   · obtain ⟨L,hL,hLn,hP,hmin⟩:=ih hex
     exact ⟨L,hL,by omega,hP,hmin⟩
   · obtain ⟨i,hi,hin,hp⟩:=h
     have hEq:i=n+1:=by
       by_cases heq:i=n+1
       · exact heq
       · exact False.elim (hex ⟨i,hi,by omega,hp⟩)
     exact ⟨i,hi,hin,hp,by intro j hj hjl hP;exact hex ⟨j,hj,by omega,hP⟩⟩

theorem complete_exists683 (d s:Nat)(hf:floorBound d s):
 ∃ L,L≤cap683 s ∧ complete d s L:=by
 obtain ⟨L,hL,hbound,hz,hfirst⟩:=least_pos683 (fun i=>(state d s i).z=1) (cap683 s) (repeat_exists683 d s hf)
 exact ⟨L,hbound,hL,denom_one_data683 d s L hf hL hz,hfirst⟩

theorem cap_lt683 {d s:Nat}(hf:floorBound d s):cap683 s<2*d:=by
 have h:=Nat.mul_lt_mul_of_pos_left hf.1 (by decide:0<2)
 unfold cap683
 rw [Nat.mul_comm s (2*s),Nat.mul_assoc]
 exact h
#print axioms small_repeat683
#print axioms code_inj683
#print axioms complete_exists683
#print axioms cap_lt683
end LoomE3.Pell683
