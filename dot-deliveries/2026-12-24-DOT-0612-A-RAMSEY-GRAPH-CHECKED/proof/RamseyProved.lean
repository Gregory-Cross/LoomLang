import RamseyMain
import RamseyValidation
namespace LoomE4.RamseyGenerated
open _root_.Ramsey612
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000
theorem raw_answer (v o:Value)(h:program.value 7 [v]=some o)(ha:IsAnswer o):
 ∃ n s t rs, v=input n s t rs ∧ 0<s ∧ 0<t ∧ Graph n rs ∧ o=answer n s t rs := by
 obtain ⟨n,s,t,vs,hv,hs,ht,hl,hval⟩:=raw_prefix v (by rw [h,is_some];exact ha)
 obtain ⟨rs,hrows,hg⟩:=valid_raw vs n hl hval
 have hv':v=input n s t rs:=by rw [hv,hrows];rfl
 have hmain:=main_typed n s t rs hg.1 hs ht (valid_complete rs n hg)
 rw [hv',hmain] at h
 exact ⟨n,s,t,rs,hv',hs,ht,hg,(Option.some.inj h).symm⟩
theorem run_answer {σ v k o a} (h : Runs program σ v k o)(hr:o.result=.returned a)(ha:IsAnswer a):
 ∃ n s t rs, v=input n s t rs ∧ 0<s ∧ 0<t ∧ Graph n rs ∧
 (a=yes→Bad n s t rs ∧ ∀ r,IsRamseyNumber s t r→n<r) ∧
 (∀ w,a=found 0 w→∃ xs,Spoil n rs 0 s xs∧w=maskOf xs) ∧
 (∀ w,a=found 1 w→∃ xs,Spoil n rs 1 t xs∧w=maskOf xs) := by
 obtain ⟨n,s,t,rs,hv,hs,ht,hg,he⟩:=raw_answer v a (value_of_run h hr) ha
 have hsound:=answer_sound n s t rs
 refine ⟨n,s,t,rs,hv,hs,ht,hg,?_,?_,?_⟩
 · intro hh
   have hb:=hsound.1 (he.symm.trans hh)
   exact ⟨hb,fun r hR=>ramsey_lower rs n s t r hg hb hR⟩
 · intro w hw
   exact hsound.2.1 w (he.symm.trans hw)
 · intro w hw
   exact hsound.2.2 w (he.symm.trans hw)
theorem typed_returns (n s t:Nat)(rs:List Nat)(hg:Graph n rs)(hs:0<s)(ht:0<t):
 ∃ p,Returns program (input n s t rs) (answer n s t rs) p :=
 returns_of_value (main_typed n s t rs hg.1 hs ht (valid_complete rs n hg))
#print axioms raw_answer
#print axioms run_answer
#print axioms typed_returns
end LoomE4.RamseyGenerated
