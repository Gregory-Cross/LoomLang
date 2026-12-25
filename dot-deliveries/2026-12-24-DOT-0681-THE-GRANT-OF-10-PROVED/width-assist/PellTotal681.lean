import Shelf4.Pell.Loop
import Shelf4.Pell.Main
import BoundLoop681
namespace LoomE4.ShelfPell
open Classical
open LoomE3.Pell LoomE3.Pell501 LoomE4.PellBound681
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000

/-- Existence of a value for every natural finish argument, without a
claim about price or correctness of the supplied mathematical answer. -/
theorem finish_total681 (x y p q odd mode:Nat):
 ∃ v, program.value 3 [.nat x,.nat y,.nat p,.nat q,.nat odd,.nat mode]=some v:=by
 rw [PellGenerated.finish_value,PellGenerated.body_finish]
 read
 simp only [cmp_nat,ev_cas,ev_lit,Option.bind_some,mul_value,add_nat,pair_value]
 by_cases hm:mode=0
 · subst mode
   by_cases ho:odd=0 <;> simp [ho,yes,no,alt,truth,Value.empty]
 · by_cases hm1:mode=1
   · subst mode
     by_cases ho:odd=1 <;> by_cases hx:x=p <;> by_cases hy:y=q <;> simp [ho,hx,hy,yes,no,alt,truth,Value.empty]
   · by_cases hm2:mode=2
     · subst mode
       by_cases ho:odd=0 <;> by_cases hx:x=0 <;> by_cases hy:y=0 <;> simp [ho,hx,hy,yes,no,alt,truth,Value.empty]
     · have hmgt:2<mode:=by omega
       simp [hm,hm1,hm2,show ¬mode<2 by omega,show ¬mode<1 by omega,yes,no,alt,truth,Value.empty]

/-- Actual source value equations give a terminating answer on any entered
typed row list. The recursive proof uses the strictly decreasing number
of remaining rows and never assumes that rowCheck succeeds. -/
theorem loop_value_total681 (d a0:Nat)(rows:List PellBound681.Row)
 (i mp dp ap p2 p1 q2 q1 odd mode x y:Nat)(hi:i<rows.length):
 ∃ v,program.value 4 (loopArgs d a0 (rowsV rows) i mp dp ap p2 p1 q2 q1 odd mode x y)=some v:=by
 obtain ⟨r,hr,hmem⟩:=row_from_index681 hi
 obtain ⟨m,z,a⟩:=r
 have hlookup:(rowsV rows)[i]?=some (pv (m,z,a)):=by
   simp [rowsV,List.getElem?_map,hr,rowV,pv]
 rw [loop_typed d a0 (rowsV rows) i mp dp ap p2 p1 q2 q1 odd mode x y m z a hlookup]
 unfold loopStepValue
 by_cases hc:rowCheck d a0 mp dp ap m z a
 · by_cases hl:i+1=rows.length
   · by_cases hperiod:m=a0 ∧ z=1 ∧ a=2*a0
     · obtain ⟨hm,hz,ha⟩:=hperiod
       subst m; subst z; subst a
       simpa [hc,rowsV,hl] using finish_total681 x y (ap*p1+p2) (ap*q1+q2) (1-odd) mode
     · exact ⟨no,by simp [hc,rowsV,hl,hperiod]⟩
   · by_cases hz:1<z
     · have hi':i+1<rows.length:=by omega
       simpa [hc,rowsV,hl,hz] using
         loop_value_total681 d a0 rows (i+1) m z a p1 (ap*p1+p2) q1 (ap*q1+q2) (1-odd) mode x y hi'
     · exact ⟨no,by simp [hc,rowsV,hl,hz]⟩
 · exact ⟨no,by simp [hc]⟩
termination_by rows.length-i
decreasing_by omega

def typedPellInput681 (d x y mode a0:Nat)(rows:List PellBound681.Row):Value:=
 .tuple [.nat d,.nat x,.nat y,.nat mode,.nat a0,.tuple (rowsV rows)]
theorem main_value_total681 (d x y mode a0:Nat)(rows:List PellBound681.Row):
 ∃ v,program.value 5 [typedPellInput681 d x y mode a0 rows]=some v:=by
 unfold typedPellInput681
 rw [main_typed]
 unfold mainModel
 by_cases h:mode≤2 ∧ 0<a0 ∧ floorBound d a0 ∧ 0<rows.length
 · have hpos:0<rows.length:=h.2.2.2
   simpa [rowsV,h] using loop_value_total681 d a0 rows 0 0 1 a0 0 1 1 0 0 mode x y hpos
 · exact ⟨no,by simp [rowsV,h]⟩
/-- This is actual source Returns existence, but gives no numerical
allowance bound. The price-universal theorem needs the separate proof. -/
theorem main_returns_exists681 (d x y mode a0:Nat)(rows:List PellBound681.Row):
 ∃ v p,Returns program (typedPellInput681 d x y mode a0 rows) v p:=by
 obtain ⟨v,h⟩:=main_value_total681 d x y mode a0 rows
 have hv:program.value program.entry [typedPellInput681 d x y mode a0 rows]=some v:=h
 obtain ⟨p,hp⟩:=returns_of_value hv
 exact ⟨v,p,hp⟩
#print axioms finish_total681
#print axioms loop_value_total681
#print axioms main_value_total681
#print axioms main_returns_exists681
end LoomE4.ShelfPell
