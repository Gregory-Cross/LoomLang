import LinearCheck651
namespace LoomE4.Linear651
open LinearGraph651 LinearSigned651
open Signed641 (S Good value)
set_option maxRecDepth 100000
set_option maxHeartbeats 60000000
set_option linter.unusedSimpArgs false

def RowShape (rs:List (List S))(n:Nat):Prop:=
 ∀ j<rs.length,(nthR rs j).length=n+1 ∧ ∀ i<(nthR rs j).length,Good (nthS (nthR rs j) i)
def VecGood (w:List S):Prop:=∀ i<w.length,Good (nthS w i)

theorem sig_value (x:S)(h:Good x):
 program.value 20 [enc x]=some (.nat 1) := by
 rw [value_plain (d:=def_sigOK) rfl rfl]
 cases x with
 | pos n=>simp [body_sigOK,enc,signedChoice,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty]
 | neg n=>
   have hn:n>0:=h
   have hz:n≠0:=by omega
   simp [body_sigOK,enc,signedChoice,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,hz]
theorem cell_value (x:S)(h:Good x):
 program.value 21 [enc x]=some (.nat 1) := by
 rw [value_plain (d:=def_cellOK) rfl rfl]
 simp [body_cellOK,ev,evs,sig_value x h]

theorem vec_value (w:List S)(i:Nat)(hi:i≤w.length)(hg:VecGood w):
 program.value 22 [rowV w,.nat i]=some (.nat 1) := by
 induction i with
 | zero=>rw [value_plain (d:=def_vecOK) rfl rfl];rfl
 | succ i ih=>
   rw [value_plain (d:=def_vecOK) rfl rfl]
   have getw:=getRow w i (by omega)
   have cell:=cell_value (nthS w i) (hg i (by omega))
   have hv:=ih (by omega)
   simp [body_vecOK,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,getw,cell,hv]

theorem rows_value (rs:List (List S))(n i:Nat)(hi:i≤rs.length)(h:RowShape rs n):
 program.value 23 [matV rs,.nat n,.nat i]=some (.nat 1) := by
 induction i with
 | zero=>rw [value_plain (d:=def_rowsOK) rfl rfl];rfl
 | succ i ih=>
   rw [value_plain (d:=def_rowsOK) rfl rfl]
   have gm:=getMat rs i (by omega)
   have hl: (nthR rs i).length=n+1:=(h i (by omega)).1
   have gv:=vec_value (nthR rs i) (n+1) (by omega) (h i (by omega)).2
   have hv:=ih (by omega)
   simp only [rowV,matV] at gv hv gm
   simp [body_rowsOK,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,gm,gv,hv,lengthEvent,rowV,matV,hl]


#print axioms rows_value
#print axioms vec_value
end LoomE4.Linear651
