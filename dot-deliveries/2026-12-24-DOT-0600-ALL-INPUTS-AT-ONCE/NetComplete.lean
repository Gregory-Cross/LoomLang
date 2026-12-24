import NetMain
namespace LoomE4.Net600
open _root_.Net600
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
theorem valid_from_true (n:Nat) (cs:List Cmp) (k:Nat) (hk:k≤cs.length) (hv:_root_.Net600.valid n cs):
 program.value 10 [.nat n,netVal cs,.nat cs.length,.nat k]=some (.nat 1) := by
 body_raw sem_valid frame_valid
 by_cases he:k=cs.length
 · simp [ebit,he]
 · have hkl:k<cs.length:=by omega
   simp only [ebit_nat,he,if_false,Nat.reduceEqDiff,Option.bind_some,get_net cs k hkl]
   obtain ⟨hi,hj⟩:=hv cs[k] (List.getElem_mem _)
   change (if ebit (.nat 2) (.nat 2)=1 then
     if lbit (.nat cs[k].1) (.nat cs[k].2)=1 then
       if lbit (.nat cs[k].2) (.nat n)=1 then
          program.value 10 [.nat n,netVal cs,.nat cs.length,.nat (k+1)]
       else some (.nat 0) else some (.nat 0) else some (.nat 0))=some (.nat 1)
   simp only [ebit_nat,lbit_nat,if_true,hi,hj]
   exact valid_from_true n cs (k+1) (by omega) hv
termination_by cs.length-k
decreasing_by omega
theorem check_valid_eq (n:Nat) (cs:List Cmp) (hv:_root_.Net600.valid n cs):
 program.value 16 [question n cs]=program.value 15 [.nat n,netVal cs,.nat cs.length] := by
 body_raw sem_check frame_check
 have hl:(lengthEvent (netVal cs)).2=.nat cs.length:=by simp [netVal,lengthEvent]
 have hg0:(getEvent (question n cs) (.nat 0)).2=.nat n:=rfl
 have hg1:(getEvent (question n cs) (.nat 1)).2=netVal cs:=rfl
 have hq:(lengthEvent (question n cs)).2=.nat 2:=rfl
 simp only [hq,hg0,hg1,hl]
 change (if ebit (.nat 2) (.nat 2)=1 then
   if ebit (.nat n) (.nat n)=1 then
     if ebit (.nat cs.length) (.nat cs.length)=1 then
       (program.value 10 [.nat n,netVal cs,.nat cs.length,.nat 0]).bind fun w=>onOrder (primEvent .compare w (.nat 1)).2
        (fun _=>program.value 15 [.nat n,netVal cs,.nat cs.length]) (some invalid)
     else some invalid else some invalid else some invalid)=_
 simp only [ebit_nat,if_true,valid_from_true n cs 0 (Nat.zero_le _) hv,Option.bind_some,guard_nat]
theorem typed_returns (n:Nat) (cs:List Cmp) (hv:_root_.Net600.valid n cs):
 ∃ o p, Returns program (question n cs) o p ∧
 ((o=yes ∧ (∀ xs:List Nat,xs.length=n→List.Perm (_root_.Net600.run cs xs) xs∧List.Pairwise (fun a b=>a≤b) (_root_.Net600.run cs xs))) ∨
  (∃ j,o=no j∧j<2^n∧(inputBits n j).length=n∧binary (inputBits n j)∧¬ SortedN (_root_.Net600.run cs (inputBits n j)))) := by
 obtain ⟨o,ho,hs⟩:=result_sound n cs hv
 have hvalue:program.value program.entry [question n cs]=some o:=by
   change program.value 16 [question n cs]=some o
   rw [check_valid_eq n cs hv,ho]
 obtain ⟨p,hp⟩:=returns_of_value hvalue
 exact ⟨o,p,hp,hs⟩
theorem malformed_no_claim (σ:Schedule) (v:Value) (k:Pair) (out:Outcome)
 (hr:Runs program σ v k out) (hbad:∀ n cs,v=question n cs→¬_root_.Net600.valid n cs):
 ¬∃ o,out.result=.returned o∧(o=yes∨∃ j,o=no j) := by
 rintro ⟨o,ho,ht⟩
 obtain ⟨n,cs,hv,hvalid,_⟩:=check_run_sound σ v k out hr o ho ht
 exact hbad n cs hv hvalid

#print axioms typed_returns
#print axioms malformed_no_claim
end LoomE4.Net600
