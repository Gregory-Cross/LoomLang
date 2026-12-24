import RupGraph660
import Refutation660
namespace LoomE4.Rup660
open RupGraph660 Refutation660
set_option maxRecDepth 100000
set_option maxHeartbeats 70000000
set_option linter.unusedSimpArgs false

def rowV (c:List Nat):Value:=.tuple (c.map Value.nat)
def tableV (cs:List (List Nat)):Value:=.tuple (cs.map rowV)
def atN (c:List Nat)(i:Nat):Nat:=c.getD i 0
def atR (cs:List (List Nat))(i:Nat):List Nat:=cs.getD i []
theorem get_row (c:List Nat)(i:Nat)(hi:i<c.length):(getEvent (rowV c) (.nat i)).2=.nat (atN c i) := by
 have h:i<(c.map Value.nat).length:=by simpa using hi
 simp [rowV,getEvent,atN,List.getElem?_eq_getElem h,List.getElem?_eq_getElem hi,List.getD_eq_getElem?_getD]
theorem get_table (cs:List (List Nat))(i:Nat)(hi:i<cs.length):(getEvent (tableV cs) (.nat i)).2=rowV (atR cs i) := by
 have h:i<(cs.map rowV).length:=by simpa using hi
 simp [tableV,getEvent,atR,List.getElem?_eq_getElem h,List.getElem?_eq_getElem hi,List.getD_eq_getElem?_getD]
theorem mask_bit (m l:Nat):(m &&& (1 <<< l)=0) ↔ m.testBit l=false := by
 constructor
 · intro h
   have q:=congrArg (fun n:Nat=>n.testBit l) h
   simp [Nat.testBit_and,Nat.shiftLeft_eq,Nat.testBit_two_pow] at q
   exact q
 · intro h
   apply Nat.eq_of_testBit_eq
   intro j
   by_cases he:l=j
   · subst j;simp [Nat.testBit_and,Nat.shiftLeft_eq,Nat.testBit_two_pow,h]
   · simp [Nat.testBit_and,Nat.shiftLeft_eq,Nat.testBit_two_pow,he]

def vClause (c:List Nat)(n:Nat):Nat→Nat
 | 0=>1
 | i+1=>if atN c i<n+n then vClause c n i else 0
def vTable (cs:List (List Nat))(n:Nat):Nat→Nat
 | 0=>1
 | i+1=>if vClause (atR cs i) n (atR cs i).length=1 then vTable cs n i else 0

theorem clause_value (c:List Nat)(n i:Nat)(hi:i≤c.length):
 program.value 0 [rowV c,.nat n,.nat i]=some (.nat (vClause c n i)) := by
 induction i with
 | zero=>rw [value_plain (d:=def_validClause) rfl rfl];rfl
 | succ i ih=>
   rw [value_plain (d:=def_validClause) rfl rfl]
   have g:=get_row c i (by omega)
   have hv:=ih (by omega)
   by_cases h:atN c i<n+n <;>
     simp [body_validClause,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,g,hv,vClause,h,eq_comm] <;> split <;> omega

theorem table_value (cs:List (List Nat))(n i:Nat)(hi:i≤cs.length):
 program.value 1 [tableV cs,.nat n,.nat i]=some (.nat (vTable cs n i)) := by
 induction i with
 | zero=>rw [value_plain (d:=def_validTable) rfl rfl];rfl
 | succ i ih=>
   rw [value_plain (d:=def_validTable) rfl rfl]
   have g:=get_table cs i (by omega)
   have hc:=clause_value (atR cs i) n (atR cs i).length (by omega)
   have hv:=ih (by omega)
   simp only [rowV] at g hc
   by_cases h:vClause (atR cs i) n (atR cs i).length=1 <;>
     simp [body_validTable,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,g,hv,hc,vTable,h,rowV,lengthEvent,eq_comm] <;> split <;> omega

def assumeCode (c:List Nat):Nat→Nat→Nat
 | 0,m=>m
 | i+1,m=>assumeCode c i (setBit m (atN c i ^^^ 1))
theorem assume_value (c:List Nat)(i m:Nat)(hi:i≤c.length):
 program.value 2 [rowV c,.nat i,.nat m]=some (.nat (assumeCode c i m)) := by
 induction i generalizing m with
 | zero=>rw [value_plain (d:=def_assume) rfl rfl];rfl
 | succ i ih=>
   rw [value_plain (d:=def_assume) rfl rfl]
   have g:=get_row c i (by omega)
   have hv:=ih (setBit m (atN c i ^^^ 1)) (by omega)
   simp only [setBit] at hv
   simp [body_assume,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,g,hv,assumeCode,setBit]

theorem atN_mem (c:List Nat)(i:Nat)(hi:i<c.length):atN c i∈c := by
 simp [atN,List.getD_eq_getElem?_getD,List.getElem?_eq_getElem hi,List.getElem_mem]
theorem atR_mem (cs:List (List Nat))(i:Nat)(hi:i<cs.length):atR cs i∈cs:=by
 simp [atR,List.getD_eq_getElem?_getD,List.getElem?_eq_getElem hi,List.getElem_mem]

theorem assume_extends (a:Assignment)(c:List Nat)(i m:Nat)(hi:i≤c.length)(hm:Extends a m)(hc:¬Satisfied a c):
 Extends a (assumeCode c i m) := by
 induction i generalizing m with
 | zero=>exact hm
 | succ i ih=>
   apply ih _ (by omega)
   apply extends_setBit hm
   exact (complement_truth a (atN c i)).mpr (fun ht=>hc ⟨_,atN_mem c i (by omega),ht⟩)

#print axioms mask_bit
#print axioms clause_value
#print axioms table_value
#print axioms assume_value
#print axioms assume_extends
end LoomE4.Rup660
