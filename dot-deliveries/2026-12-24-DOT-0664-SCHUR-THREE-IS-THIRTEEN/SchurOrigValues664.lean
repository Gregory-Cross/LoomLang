import RupScanValue660
import SchurOrig664
namespace LoomE4.Rup660
open RupGraph660 Refutation660 Schur664
set_option maxRecDepth 100000
set_option maxHeartbeats 70000000
set_option linter.unusedSimpArgs false

theorem pair_count_value (c:Nat):program.value 7 [.nat c]=some (.nat (pairCountCode c)) := by
 rw [value_plain (d:=def_pairCount664) rfl rfl]
 by_cases h:c=2 <;> simp [body_pairCount664,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,pairCountCode,h,eq_comm] <;> split <;> omega

theorem orig_count_value (n c:Nat):program.value 8 [.nat n,.nat c]=some (.nat (origCountCode n c)) := by
 rw [value_plain (d:=def_origCount664) rfl rfl]
 simp [body_origCount664,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,getEvent,divmodOf,pair_count_value,origCountCode]

theorem pos_value (c i t:Nat):program.value 9 [.nat c,.nat i,.nat t]=some (.nat (pos0Code c i t)) := by
 rw [value_plain (d:=def_pos664) rfl rfl]
 simp [body_pos664,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,pos0Code,Nat.mul_comm,Nat.mul_left_comm,Nat.mul_assoc]

theorem pair_at_value (n a r k:Nat):program.value 10 [.nat n,.nat a,.nat r,.nat k]=some (pairV (pairAtCode n a r k)) := by
 induction k generalizing a r with
 | zero=>rw [value_plain (d:=def_pairAt664) rfl rfl];rfl
 | succ k ih=>
   rw [value_plain (d:=def_pairAt664) rfl rfl]
   let siz:=n+1-2*a
   have hv:=ih (a+1) (r-siz)
   dsimp [siz] at hv
   by_cases h:r<n+1-2*a <;>
   simp [body_pairAt664,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,pairAtCode,pairV,h,hv,eq_comm] <;> split <;> omega

theorem least_value (c i:Nat):program.value 11 [.nat c,.nat i]=some (rowV (atLeastCode c i)) := by
 rw [value_plain (d:=def_atLeast664) rfl rfl]
 by_cases h:c=2 <;>
 simp [body_atLeast664,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,atLeastCode,rowV,pos_value,h,eq_comm] <;> split <;> omega

theorem most_value (c i r:Nat):program.value 12 [.nat c,.nat i,.nat r]=some (rowV (atMostCode c i r)) := by
 rw [value_plain (d:=def_atMost664) rfl rfl]
 by_cases h:r=0 <;> by_cases h1:r=1 <;>
 simp [body_atMost664,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,atMostCode,rowV,pos_value,h,h1,eq_comm] <;> split <;> omega

theorem triple_value (n c r col:Nat):program.value 13 [.nat n,.nat c,.nat r,.nat col]=some (rowV (tripleCode n c r col)) := by
 rw [value_plain (d:=def_triple664) rfl rfl]
 let p:=pairAtCode n 1 r n
 have hp:=pair_at_value n 1 r n
 by_cases h:p.1=p.2 <;>
 simp [body_triple664,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,tripleCode,tripleClause,pos,neg,pos0Code,rowV,pairV,getEvent,pos_value,h,p,hp,eq_comm] <;> split <;> omega

theorem original_value (n c idx:Nat):program.value 14 [.nat n,.nat c,.nat idx]=some (rowV (origAtCode n c idx)) := by
 rw [value_plain (d:=def_origAt664) rfl rfl]
 by_cases hi:idx<n
 · simp [body_origAt664,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,origAtCode,least_value,hi,eq_comm]
 · by_cases hj:idx-n<n*pairCountCode c <;>
   simp [body_origAt664,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,origAtCode,least_value,most_value,triple_value,pair_count_value,getEvent,divmodOf,hi,hj,eq_comm] <;> (first | (intro hb;split at hb <;> omega) | (split <;> (try split) <;> simp_all)) <;> (intro hb;split at hb <;> omega)

#print axioms pair_count_value
#print axioms orig_count_value
#print axioms pos_value
#print axioms pair_at_value
#print axioms least_value
#print axioms most_value
#print axioms triple_value
#print axioms original_value
end LoomE4.Rup660
