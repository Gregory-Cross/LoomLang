import MixedSound657
namespace LoomE4.Linear651
open LinearGraph651 LinearSigned651
open Signed641 (S Good value)
set_option maxRecDepth 100000
set_option maxHeartbeats 70000000
set_option linter.unusedSimpArgs false

def input657 (n:Nat)(rs:List (List S))(D:Nat)(ts:List Nat)(tag:Nat)(w:List S)(d:Nat):Value:=
 .tuple [.nat n,matV rs,.nat D,relV ts,.nat tag,rowV w,.nat d]

theorem main_mixed_yes (n:Nat)(rs:List (List S))(D d:Nat)(ts:List Nat)(w:List S)
 (hD:D>0)(hd:d>0)(hr:RowShape rs n)(ht:ts.length=rs.length)(hT:validR ts)(hw:w.length=n)(hg:VecGood w):
 program.value 36 [input657 n rs D ts 1 w d]=some (.nat (yesMixed rs ts w n d rs.length)) := by
 rw [value_plain (d:=def_ineqMain) rfl rfl]
 have vr:=rows_value rs n rs.length (by omega) hr
 have vt:=rel_ok ts rs.length (by omega) hT
 have vw:=vec_value w n (by omega) hg
 have vy:=yes_mixed_value rs ts w n d rs.length (by omega) (by omega) (by omega) (fun j hj=>by rw [(hr j hj).1];omega)
 have hD0:D≠0:=by omega
 have hd0:d≠0:=by omega
 simp only [rowV,matV,relV] at vr vt vw vy
 simp [body_ineqMain,input657,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,getEvent,lengthEvent,rowV,matV,relV,vr,vt,vw,vy,hw,ht,hD0,hd0]

theorem main_mixed_no (n:Nat)(rs:List (List S))(D d:Nat)(ts:List Nat)(w:List S)
 (hD:D>0)(hd:d>0)(hr:RowShape rs n)(ht:ts.length=rs.length)(hT:validR ts)(hw:w.length=rs.length)(hg:VecGood w):
 program.value 36 [input657 n rs D ts 2 w d]=some (.nat (noMixed rs ts w n rs.length)) := by
 rw [value_plain (d:=def_ineqMain) rfl rfl]
 have vr:=rows_value rs n rs.length (by omega) hr
 have vt:=rel_ok ts rs.length (by omega) hT
 have vw:=vec_value w rs.length (by omega) hg
 have vn:=mixed_no_value rs ts w n rs.length (by omega) (by omega) (by omega) (fun j hj=>by rw [(hr j hj).1];omega)
 have hD0:D≠0:=by omega
 have hd0:d≠0:=by omega
 simp only [rowV,matV,relV] at vr vt vw vn
 simp [body_ineqMain,input657,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,getEvent,lengthEvent,rowV,matV,relV,vr,vt,vw,vn,hw,ht,hD0,hd0]

def A657 (rs:List (List S))(i j:Nat):Int:=value (nthS (nthR rs i) j)
def w657 (w:List S)(j:Nat):Int:=value (nthS w j)
theorem yes_run_657 (n:Nat)(rs:List (List S))(D d:Nat)(ts:List Nat)(w:List S)
 (hD:D>0)(hd:d>0)(hr:RowShape rs n)(ht:ts.length=rs.length)(hT:validR ts)(hw:w.length=n)(hg:VecGood w)
 {k:Pair}{o:Outcome}(run:Runs program none (input657 n rs D ts 1 w d) k o)
 (ret:o.result=.returned (.nat 1)):
 MixedWitness.SolvesInt rs.length n (nthT ts) (A657 rs) (fun i=>A657 rs i n) (fun j=>(w657 w j:Rat)/(d:Rat)) := by
 have hv:=value_of_run run ret
 have hh:=main_mixed_yes n rs D d ts w hD hd hr ht hT hw hg
 change program.value 36 [input657 n rs D ts 1 w d]=some (.nat 1) at hv
 have hc:yesMixed rs ts w n d rs.length=1:=by simpa using hh.symm.trans hv
 apply MixedWitness.positiveWitness_int _ _ _ _ _ _ _ (by omega)
 exact yes_mixed_math rs ts w n d rs.length (fun j hj=>hT j (by omega)) hc

theorem no_run_657 (n:Nat)(rs:List (List S))(D d:Nat)(ts:List Nat)(w:List S)
 (hD:D>0)(hd:d>0)(hr:RowShape rs n)(ht:ts.length=rs.length)(hT:validR ts)(hw:w.length=rs.length)(hg:VecGood w)
 {k:Pair}{o:Outcome}(run:Runs program none (input657 n rs D ts 2 w d) k o)
 (ret:o.result=.returned (.nat 2)):
 ¬∃ x:Nat→Rat, MixedWitness.SolvesInt rs.length n (nthT ts) (A657 rs) (fun i=>A657 rs i n) x := by
 have hv:=value_of_run run ret
 have hh:=main_mixed_no n rs D d ts w hD hd hr ht hT hw hg
 change program.value 36 [input657 n rs D ts 2 w d]=some (.nat 2) at hv
 have hc:noMixed rs ts w n rs.length=2:=by simpa using hh.symm.trans hv
 have hf:flags ts w rs.length≠0:=by intro hz;simp [noMixed,hz] at hc
 have hn:noCode rs w rs.length n=1:=by
   by_cases h:noCode rs w rs.length n=1
   · exact h
   · simp [noMixed,hf,h] at hc
 have hcontra:contra (colAcc rs w n rs.length zeroS) (flags ts w rs.length)=2:=by simpa [noMixed,hf,hn] using hc
 have hflags:=flags_math ts w rs.length (fun j hj=>hT j (by omega)) (fun j hj=>hg j (by omega)) hf
 apply MixedWitness.negativeWitness_int _ _ _ _ _ (w657 w)
 · exact hflags.1
 · intro j hj
   have ha:=no_code_sound rs w rs.length n hn j hj
   simpa [A657,w657,Int.mul_comm] using ha
 · have hright:=contra_math _ _ (col_good _ _ _ _ _ zero_good) hcontra
   rw [col_math,zero_value,Int.zero_add] at hright
   rcases hright with hneg|⟨he,hf2⟩
   · left;simpa [A657,w657,Int.mul_comm] using hneg
   · right;exact ⟨by simpa [A657,w657,Int.mul_comm] using he,hflags.2 hf2⟩
#print axioms main_mixed_yes
#print axioms main_mixed_no
#print axioms yes_run_657
#print axioms no_run_657
end LoomE4.Linear651
