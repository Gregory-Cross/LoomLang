import LinearSigned651
namespace LoomE4.Linear651
open LinearGraph651 LinearSigned651
open Signed641 (S)
set_option maxRecDepth 100000
set_option maxHeartbeats 50000000
set_option linter.unusedSimpArgs false

def zeroS : S := .pos 0
def rowV (r:List S):Value:=.tuple (r.map enc)
def matV (rs:List (List S)):Value:=.tuple (rs.map rowV)
def nthS (r:List S)(i:Nat):S:=r.getD i zeroS
def nthR (rs:List (List S))(i:Nat):List S:=rs.getD i []

theorem getRow (r:List S)(i:Nat)(hi:i<r.length):
 (getEvent (rowV r) (.nat i)).2=enc (nthS r i) := by
 have hm:i<(r.map enc).length:=by simpa using hi
 simp [rowV,getEvent,List.getElem?_eq_getElem hm,List.getElem?_eq_getElem hi,nthS,List.getD_eq_getElem?_getD]
theorem getMat (rs:List (List S))(i:Nat)(hi:i<rs.length):
 (getEvent (matV rs) (.nat i)).2=rowV (nthR rs i) := by
 have hm:i<(rs.map rowV).length:=by simpa using hi
 simp [matV,getEvent,List.getElem?_eq_getElem hm,List.getElem?_eq_getElem hi,nthR,List.getD_eq_getElem?_getD]

theorem value_from_computes {f:Nat}{vs:List Value}{v:Value}{p:Pair}{d:Def}{e:Expr}
 (hd:program.defs[f]?=some d)(hb:d.body=.plain e)(h:Computes program vs e v p):
 program.value f vs=some v := by
 apply value_iff.mpr
 apply Gives.plain hd hb
 obtain ⟨t',ht⟩:=h [] ⟨0,0⟩ []
 have ha:Answer program (.ret v) [] v := ⟨v,.ret,rfl⟩
 have hb':Answer program (.eval vs e) [] v := back_reach ht ha
 obtain ⟨u,hu,he⟩:=hb'
 change u=v at he
 exact he ▸ hu
theorem valFrom (n:Nat):program.value 0 [.nat n]=some (enc (Signed641.fromNat n)) :=
 value_from_computes rfl rfl (from_body n)
theorem valAdd (x y:S):program.value 5 [enc x,enc y]=some (enc (Signed641.add x y)) :=
 value_from_computes rfl rfl (add_body x y)
theorem valMul (x y:S):program.value 7 [enc x,enc y]=some (enc (Signed641.multiply x y)) :=
 value_from_computes rfl rfl (multiply_body x y)
theorem valCmp (x y:S):program.value 8 [enc x,enc y]=some (.case order (Signed641.compare x y) .empty) :=
 value_from_computes rfl rfl (compare_body x y)

def rowAcc (r w:List S):Nat→S→S
 | 0,s=>s
 | i+1,s=>rowAcc r w i (Signed641.add s (Signed641.multiply (nthS r i) (nthS w i)))
def colAcc (rs:List (List S))(w:List S)(j:Nat):Nat→S→S
 | 0,s=>s
 | i+1,s=>colAcc rs w j i (Signed641.add s (Signed641.multiply (nthS (nthR rs i) j) (nthS w i)))

theorem row_value (r w:List S)(i:Nat)(hr:i≤r.length)(hw:i≤w.length)(s:S):
 program.value 24 [rowV r,rowV w,.nat i,enc s]=some (enc (rowAcc r w i s)) := by
 induction i generalizing s with
 | zero=>rw [value_plain (d:=def_rowDot) rfl rfl];rfl
 | succ i ih=>
   rw [value_plain (d:=def_rowDot) rfl rfl]
   have gr:=getRow r i (by omega)
   have gw:=getRow w i (by omega)
   simp [body_rowDot,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,gr,gw,valMul,valAdd,rowAcc,ih (by omega) (by omega)]
theorem col_value (rs:List (List S))(w:List S)(j i:Nat)(hr:i≤rs.length)(hw:i≤w.length)
 (hc:∀ k<i,j<(nthR rs k).length)(s:S):
 program.value 25 [matV rs,rowV w,.nat j,.nat i,enc s]=some (enc (colAcc rs w j i s)) := by
 induction i generalizing s with
 | zero=>rw [value_plain (d:=def_colDot) rfl rfl];rfl
 | succ i ih=>
   rw [value_plain (d:=def_colDot) rfl rfl]
   have gm:=getMat rs i (by omega)
   have gr:=getRow (nthR rs i) j (hc i (by omega))
   have gw:=getRow w i (by omega)
   simp [body_colDot,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,gm,gr,gw,valMul,valAdd,colAcc,ih (by omega) (by omega) (fun k hk=>hc k (by omega))]

#print axioms value_from_computes
#print axioms row_value
#print axioms col_value
end LoomE4.Linear651
