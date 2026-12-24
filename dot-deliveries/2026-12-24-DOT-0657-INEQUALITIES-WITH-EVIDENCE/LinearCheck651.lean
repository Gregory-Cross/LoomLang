import LinearDots651
import LinearWitness
namespace LoomE4.Linear651
open LinearGraph651 LinearSigned651
open Signed641 (S Good value)
set_option maxRecDepth 100000
set_option maxHeartbeats 50000000
set_option linter.unusedSimpArgs false

def yesCode (rs:List (List S))(w:List S)(n d:Nat):Nat→Nat
 | 0=>1
 | i+1=>if Signed641.compare (rowAcc (nthR rs i) w n zeroS)
     (Signed641.multiply (nthS (nthR rs i) n) (Signed641.fromNat d))=1 then yesCode rs w n d i else 0
def noCode (rs:List (List S))(w:List S)(m:Nat):Nat→Nat
 | 0=>1
 | j+1=>if Signed641.compare (colAcc rs w j m zeroS) zeroS=1 then noCode rs w m j else 0

theorem yes_rows_value (rs:List (List S))(w:List S)(n d i:Nat)
 (hr:i≤rs.length)(hw:n≤w.length)(hc:∀ j<i,n<(nthR rs j).length):
 program.value 26 [matV rs,rowV w,.nat n,.nat d,.nat i]=some (.nat (yesCode rs w n d i)) := by
 induction i with
 | zero=>rw [value_plain (d:=def_yesRows) rfl rfl];rfl
 | succ i ih=>
   rw [value_plain (d:=def_yesRows) rfl rfl]
   have gm:=getMat rs i (by omega)
   have gr:=getRow (nthR rs i) n (hc i (by omega))
   have hv:=row_value (nthR rs i) w n (by have h:=hc i (by omega);omega) hw zeroS
   have hy:=ih (by omega) (fun j hj=>hc j (by omega))
   by_cases h:Signed641.compare (rowAcc (nthR rs i) w n zeroS) (Signed641.multiply (nthS (nthR rs i) n) (Signed641.fromNat d))=1 <;>
     simp only [zeroS,Signed641.fromNat] at hv h <;>
     simp [body_yesRows,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,gm,gr,hv,hy,valFrom,valMul,valCmp,zeroS,yesCode,h,Signed641.fromNat,eq_comm]

theorem no_cols_value (rs:List (List S))(w:List S)(m i:Nat)
 (hr:m≤rs.length)(hw:m≤w.length)(hc:∀ k<m,∀ j<i,j<(nthR rs k).length):
 program.value 27 [matV rs,rowV w,.nat m,.nat i]=some (.nat (noCode rs w m i)) := by
 induction i with
 | zero=>rw [value_plain (d:=def_noCols) rfl rfl];rfl
 | succ i ih=>
   rw [value_plain (d:=def_noCols) rfl rfl]
   have hv:=col_value rs w i m hr hw (fun k hk=>hc k hk i (by omega)) zeroS
   have hy:=ih (fun k hk j hj=>hc k hk j (by omega))
   by_cases h:Signed641.compare (colAcc rs w i m zeroS) zeroS=1 <;>
     simp only [zeroS,Signed641.fromNat] at hv h <;>
     simp [body_noCols,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,hv,hy,valFrom,valCmp,zeroS,noCode,h,Signed641.fromNat,eq_comm]

theorem row_math (r w:List S)(i:Nat)(s:S):value (rowAcc r w i s)=
 value s+LinearWitness.sumN i (fun j=>value (nthS r j)*value (nthS w j)) := by
 induction i generalizing s with
 | zero=>simp [rowAcc,LinearWitness.sumN]
 | succ i ih=>simp [rowAcc,LinearWitness.sumN,ih,Signed641.add_value,Signed641.multiply_value,Int.add_assoc,Int.add_comm,Int.add_left_comm]
theorem col_math (rs:List (List S))(w:List S)(j i:Nat)(s:S):value (colAcc rs w j i s)=
 value s+LinearWitness.sumN i (fun k=>value (nthS (nthR rs k) j)*value (nthS w k)) := by
 induction i generalizing s with
 | zero=>simp [colAcc,LinearWitness.sumN]
 | succ i ih=>simp [colAcc,LinearWitness.sumN,ih,Signed641.add_value,Signed641.multiply_value,Int.add_assoc,Int.add_comm,Int.add_left_comm]
theorem row_good (r w:List S)(i:Nat)(s:S)(hs:Good s):Good (rowAcc r w i s) := by
 induction i generalizing s with
 | zero=>exact hs
 | succ i ih=>exact ih _ (Signed641.add_good _ _)
theorem col_good (rs:List (List S))(w:List S)(j i:Nat)(s:S)(hs:Good s):Good (colAcc rs w j i s) := by
 induction i generalizing s with
 | zero=>exact hs
 | succ i ih=>exact ih _ (Signed641.add_good _ _)

theorem cmp_eq_one (x y:S)(hx:Good x)(hy:Good y):
 Signed641.compare x y=1 ↔ value x=value y := by
 rw [Signed641.compare_value x y hx hy]
 unfold Signed641.orderInt
 by_cases h:value x<value y
 · simp [h,show value x≠value y by omega]
 · by_cases h2:value x=value y <;> simp [h,h2]

theorem yes_code_sound (rs:List (List S))(w:List S)(n d i:Nat)
 (h:yesCode rs w n d i=1):
 ∀ j<i, LinearWitness.sumN n (fun k=>value (nthS (nthR rs j) k)*value (nthS w k)) =
 (d:Int)*value (nthS (nthR rs j) n) := by
 induction i with
 | zero=>intro j hj;omega
 | succ i ih=>
   have hc:Signed641.compare (rowAcc (nthR rs i) w n zeroS) (Signed641.multiply (nthS (nthR rs i) n) (Signed641.fromNat d))=1:=by
     by_cases hn:Signed641.compare (rowAcc (nthR rs i) w n zeroS) (Signed641.multiply (nthS (nthR rs i) n) (Signed641.fromNat d))=1
     · exact hn
     · simp [yesCode,hn] at h
   have hi:=ih (by simpa [yesCode,hc] using h)
   intro j hj
   by_cases he:j=i
   · subst j
     have heq: value (rowAcc (nthR rs i) w n zeroS)=value (Signed641.multiply (nthS (nthR rs i) n) (Signed641.fromNat d)) :=
       (cmp_eq_one _ _ (row_good _ _ _ _ (by simp [zeroS,Signed641.Good,Signed641.fromNat])) (Signed641.multiply_good _ _)).1 hc
     rw [row_math,Signed641.multiply_value,Signed641.fromNat_value] at heq
     simpa [zeroS,Signed641.fromNat,Signed641.value,Int.zero_add,Int.mul_comm] using heq
   · exact hi j (by omega)

theorem no_code_sound (rs:List (List S))(w:List S)(m i:Nat)(h:noCode rs w m i=1):
 ∀ j<i, LinearWitness.sumN m (fun k=>value (nthS (nthR rs k) j)*value (nthS w k))=0 := by
 induction i with
 | zero=>intro j hj;omega
 | succ i ih=>
   have hc:Signed641.compare (colAcc rs w i m zeroS) zeroS=1:=by
     by_cases hn:Signed641.compare (colAcc rs w i m zeroS) zeroS=1
     · exact hn
     · simp [noCode,hn] at h
   have hi:=ih (by simpa [noCode,hc] using h)
   intro j hj
   by_cases he:j=i
   · subst j
     have heq: value (colAcc rs w i m zeroS)=value zeroS :=
       (cmp_eq_one _ _ (col_good _ _ _ _ _ (by simp [zeroS,Signed641.Good,Signed641.fromNat])) (by simp [zeroS,Signed641.Good,Signed641.fromNat])).1 hc
     rw [col_math] at heq
     simpa [zeroS,Signed641.fromNat,Signed641.value,Int.zero_add] using heq
   · exact hi j (by omega)

#print axioms yes_rows_value
#print axioms no_cols_value
#print axioms yes_code_sound
#print axioms no_code_sound

end LoomE4.Linear651
