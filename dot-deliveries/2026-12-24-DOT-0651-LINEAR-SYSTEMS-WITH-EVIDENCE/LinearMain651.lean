import LinearCheck651
namespace LoomE4.Linear651
open LinearGraph651 LinearSigned651
open Signed641 (S Good value)
set_option maxRecDepth 100000
set_option maxHeartbeats 60000000
set_option linter.unusedSimpArgs false

def inputV (n:Nat)(rs:List (List S))(D t:Nat)(w:List S)(d:Nat):Value:=
 .tuple [.nat n,matV rs,.nat D,.nat t,rowV w,.nat d]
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

theorem main_yes_value (n:Nat)(rs:List (List S))(D d:Nat)(w:List S)
 (hD:D>0)(hd:d>0)(hr:RowShape rs n)(hw:w.length=n)(hg:VecGood w):
 program.value 28 [inputV n rs D 1 w d]=some (.nat (yesCode rs w n d rs.length)) := by
 rw [value_plain (d:=def_main) rfl rfl]
 have vr:=rows_value rs n rs.length (by omega) hr
 have vw:=vec_value w n (by omega) hg
 have vy:=yes_rows_value rs w n d rs.length (by omega) (by omega) (fun j hj=>by rw [(hr j hj).1];omega)
 have hD0:D≠0:=by omega
 have hd0:d≠0:=by omega
 simp only [rowV,matV] at vr vw vy
 simp [body_main,inputV,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,getEvent,lengthEvent,rowV,matV,vr,vw,vy,hw,hD0,hd0]

def rhsBad (rs:List (List S))(w:List S)(n:Nat):Prop :=
 Signed641.compare (colAcc rs w n rs.length zeroS) zeroS≠1
def noAnswer (rs:List (List S))(w:List S)(n:Nat):Nat:=
 if noCode rs w rs.length n=1 then if Signed641.compare (colAcc rs w n rs.length zeroS) zeroS=1 then 0 else 2 else 0

theorem main_no_value (n:Nat)(rs:List (List S))(D d:Nat)(w:List S)
 (hD:D>0)(hd:d>0)(hr:RowShape rs n)(hw:w.length=rs.length)(hg:VecGood w):
 program.value 28 [inputV n rs D 2 w d]=some (.nat (noAnswer rs w n)) := by
 rw [value_plain (d:=def_main) rfl rfl]
 have vr:=rows_value rs n rs.length (by omega) hr
 have vw:=vec_value w rs.length (by omega) hg
 have vn:=no_cols_value rs w rs.length n (by omega) (by omega) (fun k hk j hj=>by rw [(hr k hk).1];omega)
 have vc:=col_value rs w n rs.length (by omega) (by omega) (fun k hk=>by rw [(hr k hk).1];omega) zeroS
 have hD0:D≠0:=by omega
 have hd0:d≠0:=by omega
 simp only [rowV,matV,zeroS] at vr vw vn vc
 by_cases h:noCode rs w rs.length n=1 <;>
 by_cases h2:Signed641.compare (colAcc rs w n rs.length zeroS) zeroS=1 <;>
 simp only [zeroS] at h2 <;>
 simp [body_main,inputV,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,getEvent,lengthEvent,rowV,matV,vr,vw,vn,vc,valFrom,valCmp,zeroS,Signed641.fromNat,hw,hD0,hd0,h,h2,noAnswer,eq_comm] <;> split <;> decide

-- Actual Runs with returned verdict on correctly shaped canonical input.
def Aint (rs:List (List S))(i j:Nat):Int:=value (nthS (nthR rs i) j)
def wint (w:List S)(j:Nat):Int:=value (nthS w j)
theorem yes_run_sound (n:Nat)(rs:List (List S))(D d:Nat)(w:List S)
 (hD:D>0)(hd:d>0)(hr:RowShape rs n)(hw:w.length=n)(hg:VecGood w)
 {k:Pair}{o:Outcome}(run:Runs program none (inputV n rs D 1 w d) k o)
 (ret:o.result=.returned (.nat 1)):
 LinearWitness.SolvesInt rs.length n (Aint rs) (fun i=>Aint rs i n) (fun j=>(wint w j:Rat)/(d:Rat)) := by
 have hv:=value_of_run run ret
 have hh:=main_yes_value n rs D d w hD hd hr hw hg
 change program.value 28 [inputV n rs D 1 w d]=some (.nat 1) at hv
 have hc:yesCode rs w n d rs.length=1:=by simpa using hh.symm.trans hv
 apply LinearWitness.positiveWitness_sound _ _ _ _ _ _ (by omega)
 exact yes_code_sound rs w n d rs.length hc
theorem no_run_sound (n:Nat)(rs:List (List S))(D d:Nat)(w:List S)
 (hD:D>0)(hd:d>0)(hr:RowShape rs n)(hw:w.length=rs.length)(hg:VecGood w)
 {k:Pair}{o:Outcome}(run:Runs program none (inputV n rs D 2 w d) k o)
 (ret:o.result=.returned (.nat 2)):
 ¬∃ x:Nat→Rat, LinearWitness.SolvesInt rs.length n (Aint rs) (fun i=>Aint rs i n) x := by
 have hv:=value_of_run run ret
 have hh:=main_no_value n rs D d w hD hd hr hw hg
 change program.value 28 [inputV n rs D 2 w d]=some (.nat 2) at hv
 have hc:noAnswer rs w n=2:=by simpa using hh.symm.trans hv
 have h1:noCode rs w rs.length n=1 := by
   by_cases h:noCode rs w rs.length n=1
   · exact h
   · simp [noAnswer,h] at hc
 have h2:Signed641.compare (colAcc rs w n rs.length zeroS) zeroS≠1 := by
   intro h;simp [noAnswer,h1,h] at hc
 apply LinearWitness.negativeWitness_sound _ _ _ _ (wint w)
 · intro j hj
   have ha:=no_code_sound rs w rs.length n h1 j hj
   simpa [Aint,wint,Int.mul_comm] using ha
 · intro hh
   apply h2
   apply (cmp_eq_one _ _ (col_good _ _ _ _ _ (by simp [zeroS,Signed641.Good,Signed641.fromNat])) (by simp [zeroS,Signed641.Good,Signed641.fromNat])).2
   have hh':LinearWitness.sumN rs.length (fun k=>value (nthS (nthR rs k) n)*value (nthS w k))=0:=by
     simpa [Aint,wint,Int.mul_comm] using hh
   rw [col_math,hh']; simp [zeroS,Signed641.value,Signed641.fromNat]
#print axioms sig_value
#print axioms cell_value
#print axioms vec_value
#print axioms rows_value
#print axioms main_yes_value
#print axioms main_no_value
#print axioms yes_run_sound
#print axioms no_run_sound
end LoomE4.Linear651
