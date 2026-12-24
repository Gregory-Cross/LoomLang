import Shape657
namespace LoomE4.Linear651
open LinearGraph651 LinearSigned651
open Signed641 (S Good value)
set_option maxRecDepth 100000
set_option maxHeartbeats 70000000
set_option linter.unusedSimpArgs false

def relV (rs:List Nat):Value:=.tuple (rs.map Value.nat)
def nthT (rs:List Nat)(i:Nat):Nat:=rs.getD i 0
theorem getRel (rs:List Nat)(i:Nat)(hi:i<rs.length):
 (getEvent (relV rs) (.nat i)).2=.nat (nthT rs i) := by
 have hm:i<(rs.map Value.nat).length:=by simpa using hi
 simp [relV,getEvent,List.getElem?_eq_getElem hm,List.getElem?_eq_getElem hi,nthT,List.getD_eq_getElem?_getD]
def validR (rs:List Nat):Prop:=∀ j<rs.length,nthT rs j≤2

theorem rel_ok (ts:List Nat)(i:Nat)(hi:i≤ts.length)(ht:validR ts): program.value 29 [relV ts,.nat i]=some (.nat 1) := by
 induction i with
 | zero=>rw [value_plain (d:=def_relOK) rfl rfl];rfl
 | succ i ih=>
   rw [value_plain (d:=def_relOK) rfl rfl]
   have hg:=getRel ts i (by omega)
   have h:=ht i (by omega)
   have hv:=ih (by omega)
   by_cases h2:nthT ts i=2 <;>
   simp [body_relOK,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,hg,hv,h2,show ¬2<nthT ts i by omega,show nthT ts i<2 ∨ nthT ts i=2 by omega] <;> omega

def pass (t:Nat)(a b:S):Nat :=
 if Signed641.compare a b=0 then if t=2 then 0 else 1 else
 if Signed641.compare a b=1 then if t=1 then 0 else 1 else 0

theorem pass_value (t:Nat)(a b:S):
 program.value 30 [.nat t,enc a,enc b]=some (.nat (pass t a b)) := by
 rw [value_plain (d:=def_relPass) rfl rfl]
 by_cases h0:Signed641.compare a b=0 <;> by_cases h1:Signed641.compare a b=1 <;>
 by_cases h2:t=2 <;> by_cases h3:t=1 <;>
 simp [body_relPass,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,valCmp,pass,h0,h1,h2,h3,eq_comm] <;> (try split) <;> (try split) <;> simp_all <;> omega

def yesMixed (rs:List (List S))(ts:List Nat)(w:List S)(n d:Nat):Nat→Nat
 | 0=>1
 | i+1=>if pass (nthT ts i) (rowAcc (nthR rs i) w n zeroS) (Signed641.multiply (nthS (nthR rs i) n) (Signed641.fromNat d))=1 then yesMixed rs ts w n d i else 0

theorem yes_mixed_value (rs:List (List S))(ts:List Nat)(w:List S)(n d i:Nat)
 (hr:i≤rs.length)(ht:i≤ts.length)(hw:n≤w.length)(hc:∀ j<i,n<(nthR rs j).length):
 program.value 31 [matV rs,relV ts,rowV w,.nat n,.nat d,.nat i]=some (.nat (yesMixed rs ts w n d i)) := by
 induction i with
 | zero=>rw [value_plain (d:=def_mixedRows) rfl rfl];rfl
 | succ i ih=>
   rw [value_plain (d:=def_mixedRows) rfl rfl]
   have gm:=getMat rs i (by omega)
   have gt:=getRel ts i (by omega)
   have gr:=getRow (nthR rs i) n (hc i (by omega))
   have hv:=row_value (nthR rs i) w n (by have h:=hc i (by omega);omega) hw zeroS
   have hy:=ih (by omega) (by omega) (fun j hj=>hc j (by omega))
   have hp:=pass_value (nthT ts i) (rowAcc (nthR rs i) w n zeroS) (Signed641.multiply (nthS (nthR rs i) n) (Signed641.fromNat d))
   by_cases h:pass (nthT ts i) (rowAcc (nthR rs i) w n zeroS) (Signed641.multiply (nthS (nthR rs i) n) (Signed641.fromNat d))=1 <;>
     simp only [zeroS,Signed641.fromNat] at hv hp h <;>
     simp [body_mixedRows,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,gm,gt,gr,hv,hy,hp,valFrom,valMul,zeroS,yesMixed,h,Signed641.fromNat,eq_comm] <;> split <;> omega

def weight (t:Nat)(a:S):Nat :=
 if t=2 then 1 else if Signed641.compare a zeroS=0 then 0 else if Signed641.compare a zeroS=1 then 1 else if Signed641.compare a zeroS=2 then if t=1 then 2 else 1 else 0

theorem one_weight_value (t:Nat)(a:S):program.value 32 [.nat t,enc a]=some (.nat (weight t a)) := by
 rw [value_plain (d:=def_oneWeight) rfl rfl]
 by_cases ht:t=2 <;> by_cases h0:Signed641.compare a zeroS=0 <;> by_cases h1:Signed641.compare a zeroS=1 <;> by_cases h2:Signed641.compare a zeroS=2 <;> by_cases ht1:t=1 <;>
 simp only [zeroS] at h0 h1 h2 <;>
 simp [body_oneWeight,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,valFrom,valCmp,weight,zeroS,Signed641.fromNat,ht,h0,h1,h2,ht1,eq_comm] <;> (try split) <;> (try split) <;> simp_all <;> omega

def flags (ts:List Nat)(w:List S):Nat→Nat
 | 0=>1
 | i+1=>let a:=weight (nthT ts i) (nthS w i);let b:=flags ts w i;if a=0 then 0 else if b=0 then 0 else if a=2 then 2 else b

theorem flags_value (ts:List Nat)(w:List S)(i:Nat)(ht:i≤ts.length)(hw:i≤w.length):program.value 33 [relV ts,rowV w,.nat i]=some (.nat (flags ts w i)) := by
 induction i with
 | zero=>rw [value_plain (d:=def_weightFlags) rfl rfl];rfl
 | succ i ih=>
   rw [value_plain (d:=def_weightFlags) rfl rfl]
   have gt:=getRel ts i (by omega)
   have gw:=getRow w i (by omega)
   have hv:=ih (by omega) (by omega)
   have ha:=one_weight_value (nthT ts i) (nthS w i)
   by_cases h:weight (nthT ts i) (nthS w i)=0 <;>
   by_cases hb:flags ts w i=0 <;>
   by_cases h2:weight (nthT ts i) (nthS w i)=2 <;>
   simp [body_weightFlags,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,gt,gw,hv,ha,flags,h,hb,h2,eq_comm] <;> split <;> omega

def contra (a:S)(f:Nat):Nat:=if Signed641.compare a zeroS=0 then 2 else if Signed641.compare a zeroS=1 then if f=2 then 2 else 0 else 0

theorem contra_value (a:S)(f:Nat):program.value 34 [enc a,.nat f]=some (.nat (contra a f)) := by
 rw [value_plain (d:=def_contradicts) rfl rfl]
 by_cases h0:Signed641.compare a zeroS=0 <;> by_cases h1:Signed641.compare a zeroS=1 <;> by_cases hf:f=2 <;>
 simp only [zeroS] at h0 h1 <;>
 simp [body_contradicts,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,valFrom,valCmp,zeroS,Signed641.fromNat,contra,h0,h1,hf,eq_comm] <;> (try split) <;> (try split) <;> simp_all <;> omega

def noMixed (rs:List (List S))(ts:List Nat)(w:List S)(n m:Nat):Nat:=let f:=flags ts w m;if f=0 then 0 else if noCode rs w m n=1 then contra (colAcc rs w n m zeroS) f else 0

theorem mixed_no_value (rs:List (List S))(ts:List Nat)(w:List S)(n m:Nat)
 (hr:m≤rs.length)(ht:m≤ts.length)(hw:m≤w.length)(hc:∀ j<m,n<(nthR rs j).length):
 program.value 35 [matV rs,relV ts,rowV w,.nat n,.nat m]=some (.nat (noMixed rs ts w n m)) := by
 rw [value_plain (d:=def_mixedNo) rfl rfl]
 have hf:=flags_value ts w m ht hw
 have hn:=no_cols_value rs w m n hr hw (fun k hk j hj=>by have h:=hc k hk;omega)
 have hv:=col_value rs w n m hr hw hc zeroS
 have hcc:=contra_value (colAcc rs w n m zeroS) (flags ts w m)
 simp only [zeroS] at hv hcc
 by_cases h:flags ts w m=0 <;> by_cases h2:noCode rs w m n=1 <;>
 simp [body_mixedNo,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,hf,hn,hv,hcc,valFrom,zeroS,Signed641.fromNat,noMixed,h,h2,eq_comm] <;> split <;> omega

#print axioms rel_ok
#print axioms pass_value
#print axioms yes_mixed_value
#print axioms one_weight_value
#print axioms flags_value
#print axioms contra_value
#print axioms mixed_no_value
end LoomE4.Linear651
