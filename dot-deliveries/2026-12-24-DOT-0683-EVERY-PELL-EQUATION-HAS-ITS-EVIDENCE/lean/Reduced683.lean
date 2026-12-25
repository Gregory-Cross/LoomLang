import Shelf.Pell.Period
namespace LoomE3.Pell683
open Pell Pell501
set_option maxRecDepth 20000
set_option maxHeartbeats 4000000

def samePair (u v:State):Prop:=u.m=v.m ∧ u.z=v.z

theorem floor_exists683 (d:Nat)(hn:∀ s:Nat,s*s≠d):∃ s,floorBound d s:=by
 have hw:∀ n:Nat,∃ s:Nat,s*s≤n ∧ n<(s+1)*(s+1):=by
   intro n
   induction n with
   | zero=>exact ⟨0,by decide,by decide⟩
   | succ n ih=>
     obtain ⟨s,hlo,hhi⟩:=ih
     by_cases h:n+1<(s+1)*(s+1)
     · exact ⟨s,by omega,h⟩
     · have hh: (s+1)*(s+1)<(s+1+1)*(s+1+1):=Nat.mul_self_lt_mul_self (by omega)
       exact ⟨s+1,by omega,by omega⟩
 obtain ⟨s,hlo,hhi⟩:=hw d
 exact ⟨s,by have:=hn s; exact ⟨by omega,hhi⟩⟩

theorem root_pos683 {d s:Nat}(hf:floorBound d s):0<s:=by
 cases s with
 | zero=>simp [floorBound] at hf <;> omega
 | succ s=>omega

theorem floor_div683 (s:Nat)(u:State)(hz:0<u.z)
 (hl:u.a*u.z≤s+u.m)(hh:s+u.m<(u.a+1)*u.z):u.a=(s+u.m)/u.z:=by
 have ha: u.a≤(s+u.m)/u.z:=(Nat.le_div_iff_mul_le hz).2 hl
 have hb: (s+u.m)/u.z<u.a+1:=(Nat.div_lt_iff_lt_mul hz).2 hh
 omega

theorem stepIdentity683 (d s:Nat)(u:State)(hf:floorBound d s)(hu:floorInv d s u):
 let v:=next d s u
 v.m+u.m=u.z*u.a ∧ d=v.m*v.m+u.z*v.z:=by
 intro v
 obtain ⟨hsub,hm,hz,hzb,he⟩:=floorExact d s u hf hu
 have hM2:=Nat.mul_self_le_mul_self hm
 change v.m*v.m≤s*s at hM2
 change d-v.m*v.m=u.z*v.z at he
 have hd:=hf.1
 refine ⟨?_,by omega⟩
 change u.z*u.a-u.m+u.m=u.z*u.a
 exact Nat.sub_add_cancel hsub

theorem reducedNext683 (d s:Nat)(u:State)(hf:floorBound d s)(hu:floorInv d s u):
 s<(next d s u).m+(next d s u).z:=by
 let v:=next d s u
 have hvM: v.m≤s:=(floorExact d s u hf hu).2.1
 have hstep:=stepIdentity683 d s u hf hu
 change v.m+u.m=u.z*u.a ∧ d=v.m*v.m+u.z*v.z at hstep
 have hM:=hu.2.1
 have ha:=hu.2.2.2.1
 have hz: u.z≤v.m+s:=by
   have h:=Nat.mul_le_mul_left u.z ha
   rw [Nat.mul_one,←hstep.1] at h
   omega
 change s<v.m+v.z
 by_cases h:s<v.m+v.z
 · exact h
 · have hZ:v.z≤s-v.m:=by omega
   have hprod:=Nat.mul_le_mul hz hZ
   have hsquare:(v.m+s)*(s-v.m)+v.m*v.m=s*s:=by
     apply Int.ofNat_inj.mp
     simp only [Int.natCast_mul,Int.natCast_add,Int.natCast_sub hvM]
     grind only
   have hd:=hf.1
   omega

theorem reducedAt683 (d s i:Nat)(hf:floorBound d s)(hi:0<i):
 s<(state d s i).m+(state d s i).z:=by
 cases i with
 | zero=>omega
 | succ j=>exact reducedNext683 d s (state d s j) hf (floorInvariant d s j hf)

theorem positive_m683 (d s i:Nat)(hf:floorBound d s)(hi:0<i):0<(state d s i).m:=by
 have hr:=reducedAt683 d s i hf hi
 have hz: (state d s i).z≤s+(state d s i).m:=(floorInvariant d s i hf).2.2.1
 omega

theorem prior_den683 (d s:Nat)(u v:State)(hf:floorBound d s)
 (hu:floorInv d s u)(hv:floorInv d s v)
 (he:samePair (next d s u) (next d s v)):u.z=v.z:=by
 obtain ⟨em,ez⟩:=he
 obtain ⟨_,huE⟩:=stepIdentity683 d s u hf hu
 obtain ⟨_,hvE⟩:=stepIdentity683 d s v hf hv
 rw [em,ez] at huE
 have hprod:u.z*(next d s v).z=v.z*(next d s v).z:=by omega
 have hz : 0<(next d s v).z:=(floorExact d s v hf hv).2.2.1
 rw [Nat.mul_comm u.z,Nat.mul_comm v.z] at hprod
 exact Nat.eq_of_mul_eq_mul_left hz hprod

theorem prior_a683 (d s:Nat)(u:State)(hf:floorBound d s)
 (hu:floorInv d s u)(hr:s<u.m+u.z):
 u.a=(s+(next d s u).m)/u.z:=by
 have hmul: (next d s u).m+u.m=u.z*u.a:=(stepIdentity683 d s u hf hu).1
 have hlo:u.a*u.z≤s+(next d s u).m:=by
   rw [Nat.mul_comm,←hmul]
   have hm:=hu.2.1
   omega
 have hhi:s+(next d s u).m<(u.a+1)*u.z:=by
   rw [Nat.add_mul,Nat.one_mul,Nat.mul_comm u.a,←hmul]
   omega
 have hle: u.a≤(s+(next d s u).m)/u.z:=(Nat.le_div_iff_mul_le hu.1).2 hlo
 have hlt: (s+(next d s u).m)/u.z<u.a+1:=(Nat.div_lt_iff_lt_mul hu.1).2 hhi
 omega

theorem prior_pair683 (d s:Nat)(u v:State)(hf:floorBound d s)
 (hu:floorInv d s u)(hv:floorInv d s v)(hru:s<u.m+u.z)(hrv:s<v.m+v.z)
 (he:samePair (next d s u) (next d s v)):samePair u v:=by
 have hz:=prior_den683 d s u v hf hu hv he
 have hau:=prior_a683 d s u hf hu hru
 have hav:=prior_a683 d s v hf hv hrv
 have em:=he.1
 rw [em,hz,←hav] at hau
 have hmU: (next d s u).m+u.m=u.z*u.a:=(stepIdentity683 d s u hf hu).1
 have hmV: (next d s v).m+v.m=v.z*v.a:=(stepIdentity683 d s v hf hv).1
 rw [em,hz,hau] at hmU
 exact ⟨by omega,hz⟩

theorem repeat_to_one683 (d s L i:Nat)(hf:floorBound d s)
 (he:samePair (state d s (i+1)) (state d s (L+i+1))):
 samePair (state d s 1) (state d s (L+1)):=by
 induction i with
 | zero=>exact he
 | succ i ih=>
   apply ih
   change samePair (next d s (state d s (i+1))) (next d s (state d s (L+i+1))) at he
   exact prior_pair683 d s _ _ hf (floorInvariant d s (i+1) hf)
     (floorInvariant d s (L+i+1) hf) (reducedAt683 d s (i+1) hf (by omega))
     (reducedAt683 d s (L+i+1) hf (by omega)) he

theorem repeat_hit683 (d s L i:Nat)(hf:floorBound d s)
 (he:samePair (state d s (i+1)) (state d s (L+i+1))):
 (state d s L).z=1:=by
 have hh:=repeat_to_one683 d s L i hf he
 change samePair (next d s (state d s 0)) (next d s (state d s L)) at hh
 have h:=prior_den683 d s _ _ hf (floorInvariant d s 0 hf) (floorInvariant d s L hf) hh
 exact h.symm

theorem denom_one_data683 (d s i:Nat)(hf:floorBound d s)(hi:0<i)
 (hz:(state d s i).z=1):data (state d s i)=(s,1,2*s):=by
 let u:=state d s i
 have hr:=reducedAt683 d s i hf hi
 have hu:=floorInvariant d s i hf
 have hm:u.m=s:=by
   have hm0:=hu.2.1
   change u.m≤s at hm0
   change s<u.m+u.z at hr
   change u.z=1 at hz
   omega
 have ha:=floor_div683 s u hu.1 hu.2.2.2.2.1 hu.2.2.2.2.2.1
 change data u=(s,1,2*s)
 change u.z=1 at hz
 simp [data,hm,hz,ha]
 omega
#print axioms floor_exists683
#print axioms reducedAt683
#print axioms repeat_hit683
#print axioms denom_one_data683
end LoomE3.Pell683
