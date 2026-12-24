import RupValues660
import Scan660
namespace LoomE4.Rup660
open RupGraph660 Refutation660
set_option maxRecDepth 100000
set_option maxHeartbeats 70000000
set_option linter.unusedSimpArgs false

def pairV (p:Nat×Nat):Value:=.tuple [.nat p.1,.nat p.2]
theorem evSub (a b:Nat):(primEvent .sub (.nat a) (.nat b)).2=.nat (a-b) := rfl
theorem evAnd (a b:Nat):(primEvent .band (.nat a) (.nat b)).2=.nat (a&&&b) := rfl
theorem evShl (a b:Nat):(primEvent .shl (.nat a) (.nat b)).2=.nat (a<<<b) := rfl
theorem evXor (a b:Nat):(primEvent .bxor (.nat a) (.nat b)).2=.nat (a^^^b) := rfl
theorem evCmp0 (a:Nat):(primEvent .compare (.nat a) (.nat 0)).2=.case order (if a=0 then 1 else 2) Value.empty := by
 simp [primEvent,orderOf,order,Value.empty]
theorem scan_value (c:List Nat)(i m k u:Nat)(hi:i≤c.length):
 program.value 3 [rowV c,.nat i,.nat m,.nat k,.nat u]=some (pairV (scanCode c i m k u)) := by
 induction i generalizing k u with
 | zero=>rw [value_plain (d:=def_scan) rfl rfl];rfl
 | succ i ih=>
   rw [value_plain (d:=def_scan) rfl rfl]
   have g:=get_row c i (by omega)
   have hv:=ih k u (by omega)
   have hw:=ih 1 (atN c i) (by omega)
   simp only [atN,Refutation660.nth,List.getD_eq_getElem?_getD] at g hv hw
   simp only [body_scan,ev,evs,evArms,evElse,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some,evSub,evAnd,evShl,evXor,evCmp0,Nat.add_sub_cancel,Nat.succ_ne_zero,if_neg,if_pos,order,Value.empty,g]
   by_cases h1:m.testBit ((c[i]?.getD 0))=true
   · have h1a:¬(m &&& (1 <<< (c[i]?.getD 0))=0):=by
       intro hh;have hb:=(mask_bit m ((c[i]?.getD 0))).1 hh;rw [h1] at hb;contradiction
     simp [evAnd,evShl,evXor,evCmp0,order,Value.empty,g,pairV,scanCode,Refutation660.nth,h1,h1a]
   · have h1f:m.testBit ((c[i]?.getD 0))=false:=Bool.eq_false_iff.mpr h1
     have h1a: m &&& (1 <<< (c[i]?.getD 0))=0 := (mask_bit _ _).2 h1f
     by_cases h2:m.testBit ((c[i]?.getD 0) ^^^ 1)=true
     · have h2a:¬(m &&& (1 <<< ((c[i]?.getD 0) ^^^ 1))=0):=by
         intro hh;have hb:=(mask_bit m ((c[i]?.getD 0) ^^^ 1)).1 hh;rw [h2] at hb;contradiction
       simp [evAnd,evShl,evXor,evCmp0,order,Value.empty,g,hv,pairV,scanCode,Refutation660.nth,h1f,h1a,h2,h2a]
     · have h2f:m.testBit ((c[i]?.getD 0) ^^^ 1)=false:=Bool.eq_false_iff.mpr h2
       have h2a:m &&& (1 <<< ((c[i]?.getD 0) ^^^ 1))=0:=(mask_bit _ _).2 h2f
       by_cases hk:k=0 <;>
       simp [evAnd,evShl,evXor,evCmp0,order,Value.empty,g,hw,pairV,scanCode,Refutation660.nth,h1f,h1a,h2f,h2a,hk]


#print axioms scan_value
end LoomE4.Rup660
