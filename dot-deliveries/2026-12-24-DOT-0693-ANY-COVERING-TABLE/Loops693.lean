import Row693
namespace Cover693
open LoomE4
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000

theorem all_value (a b M:Nat)(rs:List CoverFib690.Row)(k:Nat)(hk:k≤rs.length):
 program.value 2 [.nat a,.nat b,.nat M,rowsV rs,.nat k]=some (boolV (scanRows a b M rs k)):=by
 induction k with
 | zero=>rw [value_plain (e:=allBody) rfl rfl];rfl
 | succ k ih=>
   have hlt:k<rs.length:=by omega
   let r:=rs[k]
   have hr:rs[k]?=some r:=List.getElem?_eq_getElem hlt
   have hK:k≤rs.length:=by omega
   have hrec:=ih hK
   simp only [rowsV,boolV,yes,no,truth,Value.empty] at hrec
   rw [value_plain (e:=allBody) rfl rfl]
   have hn:k+1≠0:=by omega
   have hrow:program.value 1 [.nat a,.nat b,.nat M,.nat r.p,.nat r.r,.nat r.s]=some (boolV (rowB a b M r)):=by
     obtain ⟨p,r',s⟩:=r
     exact row_value a b M p r' s
   by_cases h:rowB a b M r=true
   · simp [litY,litN,allBody,gate,prim,loc,nat,ev,evs,evArms,evElse,call,field,get,minusOne,primEvent,orderOf,order,truth,Value.empty,hn,rowsV,rowV,getEvent,List.getElem?_map,hr,hrow,hrec,boolV,h,scanRows,yes,no,Nat.not_lt_zero]
   · simp [litY,litN,allBody,gate,prim,loc,nat,ev,evs,evArms,evElse,call,field,get,minusOne,primEvent,orderOf,order,truth,Value.empty,hn,rowsV,rowV,getEvent,List.getElem?_map,hr,hrow,boolV,h,scanRows,yes,no,Nat.not_lt_zero]

theorem has_value (rs:List CoverFib690.Row)(i k:Nat)(hk:k≤rs.length):
 program.value 3 [rowsV rs,.nat i,.nat k]=some (boolV (hasRest rs i k)):=by
 induction k with
 | zero=>rw [value_plain (e:=hasBody) rfl rfl];rfl
 | succ k ih=>
   have hlt:k<rs.length:=by omega
   let r:=rs[k]
   have hr:rs[k]?=some r:=List.getElem?_eq_getElem hlt
   have hK:k≤rs.length:=by omega
   have hrec:=ih hK
   simp only [rowsV,boolV,yes,no,truth,Value.empty] at hrec
   rw [value_plain (e:=hasBody) rfl rfl]
   have hn:k+1≠0:=by omega
   by_cases h:i%r.s=r.r
   · have hlt':¬i%r.s<r.r:=by omega
     simp [litY,litN,hasBody,gate,prim,loc,nat,ev,evs,evArms,evElse,call,field,get,minusOne,rem,primEvent,orderOf,order,truth,Value.empty,hn,rowsV,rowV,getEvent,divmodOf,List.getElem?_map,hr,h,boolV,hlt',hasRest,yes,no,Nat.not_lt_zero]
   · by_cases hlt':i%r.s<r.r
     all_goals simp [litY,litN,hasBody,gate,prim,loc,nat,ev,evs,evArms,evElse,call,field,get,minusOne,rem,primEvent,orderOf,order,truth,Value.empty,hn,rowsV,rowV,getEvent,divmodOf,List.getElem?_map,hr,h,hrec,boolV,hlt',hasRest,yes,no,Nat.not_lt_zero]

theorem cover_value (rs:List CoverFib690.Row)(L k:Nat)(hL:L≤rs.length):
 program.value 4 [rowsV rs,.nat L,.nat k]=some (boolV (cover rs L k)):=by
 induction k with
 | zero=>rw [value_plain (e:=coverBody) rfl rfl];rfl
 | succ k ih=>
   rw [value_plain (e:=coverBody) rfl rfl]
   have hn:k+1≠0:=by omega
   have hhas:=has_value rs k L hL
   by_cases h:hasRest rs k L=true
   all_goals simp [litY,litN,coverBody,gate,prim,loc,nat,ev,evs,evArms,evElse,call,minusOne,primEvent,orderOf,order,truth,Value.empty,hn,hhas,ih,h,boolV,cover,yes,no,Nat.not_lt_zero]

theorem main_value (a b M:Nat)(rs:List CoverFib690.Row):
 program.value 5 [input a b M rs]=some (boolV (generalCheck a b M rs)):=by
 rw [value_plain (e:=mainBody) rfl rfl]
 have hall:=all_value a b M rs rs.length (Nat.le_refl _)
 have hcover:=cover_value rs rs.length M (Nat.le_refl _)
 simp only [rowsV,boolV,yes,no,truth,Value.empty] at hall hcover
 by_cases hM:0<M
 · have hne:M≠0:=by omega
   by_cases h:scanRows a b M rs rs.length=true
   all_goals simp [litY,litN,mainBody,gate,prim,loc,nat,ev,evs,evArms,evElse,call,inp,get,len,primEvent,orderOf,order,truth,Value.empty,input,rowsV,getEvent,lengthEvent,hM,hne,hall,hcover,h,boolV,generalCheck,yes,no,Nat.not_lt_zero]
 · have hz:M=0:=by omega
   subst M
   rfl

theorem typed_yes_sound {a b M rs}(h:program.value 5 [input a b M rs]=some yes)(n:Nat):
 ¬CoverFib690.PrimeNat (CoverFib690.term a b n):=by
 rw [main_value] at h
 cases hB:generalCheck a b M rs
 · simp [hB,boolV,yes,no] at h
 · exact general_no_prime hB n

theorem typed_run_sound {a b M rs σ k o}
 (h:Runs program σ (input a b M rs) k o)(hy:o.result=.returned yes)(n:Nat):
 ¬CoverFib690.PrimeNat (CoverFib690.term a b n):=
 typed_yes_sound (value_of_run h hy) n

#print axioms typed_run_sound
end Cover693
