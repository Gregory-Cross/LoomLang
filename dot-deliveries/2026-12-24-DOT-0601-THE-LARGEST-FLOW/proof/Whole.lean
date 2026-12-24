import Shelf4.Flow.MainRaw
import Shelf4.Flow.Balance
namespace LoomE4.FlowShelf
open FlowGenerated Flow16
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false
def input (n s t:Nat)(es:List Edge)(cut v:Nat):Value :=
 .tuple [.nat n,.nat s,.nat t,encEdges es,.nat cut,.nat v]
def CertGood (n s t:Nat)(es:List Edge)(cut v:Nat):Prop :=
 s<n ∧ t<n ∧ s≠t ∧ cut<(1 <<< n) ∧ side cut s=true ∧ side cut t=false ∧
 Feasible n s t v es ∧ cutCap es cut=v
theorem verify_extract {n s t c v:Nat}{xs:List Value}(hst:s≠t)
 (h:program.value 10 [.nat n,.nat s,.nat t,.tuple xs,.nat xs.length,.nat c,.nat v]=yesV) :
 ∃ es:List Edge,.tuple xs=encEdges es ∧ Feasible n s t v es ∧ cutCap es c=v := by
 rw [verify_mean,verifyR] at h
 cases hE:program.value 5 [.tuple xs,.nat xs.length,.nat n] with
 | none=>simp [hE,yesV] at h
 | some b=>
   simp only [hE,Option.bind_some,yesV,noV,pick_yes] at h
   obtain ⟨hb,h⟩:=h
   have he:program.value 5 [.tuple xs,.nat xs.length,.nat n]=some (.nat 1):=by simpa [hb] using hE
   obtain ⟨es,he,hr⟩:=allEdges_extract he
   have hx:xs=es.map encEdge:=by simpa [encEdges] using he
   subst xs
   change ((program.value 9 [encEdges es,.nat (es.map encEdge).length,.nat n,.nat s,.nat t,.nat v]).bind fun y=>
      pick y ((program.value 6 [encEdges es,.nat (es.map encEdge).length,.nat c,.nat 0]).bind fun z=>pick (eqV z (.nat v)) (some (.nat 1)) (some (.nat 0))) (some (.nat 0)))=some (.nat 1) at h
   simp only [List.length_map,balance_mean,Option.bind_some,pick_flag,cut_full,pick_yes] at h
   by_cases hbal:balanceR es s t v n=true
   · simp [hbal,eqV,flag,pick] at h
     exact ⟨es,rfl,⟨hr,balanceR_all hst hbal⟩,h⟩
   · have hb:balanceR es s t v n=false:=Bool.eq_false_iff.mpr hbal
     simp [hb] at h
theorem valueYes {x:Value}(h:program.value program.entry [x]=some (.nat 1)) :
 ∃ n s t c v:Nat,∃ es:List Edge,
 x=input n s t es c v ∧ CertGood n s t es c v ∧ Optimal n s t v es := by
 change program.value 11 [x]=yesV at h
 obtain ⟨n,s,t,c,v,xs,rfl,hs,ht,hst,hc,hS,hT,hV⟩:=main_shape h
 obtain ⟨es,he,hfe,hcap⟩:=verify_extract hst hV
 have hS':side c s=true:=by exact (Flow16.digit_one_iff c s).mp (by simpa [digit_event] using hS)
 have hT':side c t=false:=by exact (Flow16.digit_zero_iff c t).mp (by simpa [digit_event] using hT)
 exact ⟨n,s,t,c,v,es,by rw [he];rfl,⟨hs,ht,hst,hc,hS',hT',hfe,hcap⟩,certificate_optimal n s t v es c hfe hs ht hS' hT' hcap⟩
theorem ordinaryYes {x σ k o}(h:Runs program σ x k o)(hr:o.result=.returned (.nat 1)) :
 ∃ n s t c v:Nat,∃ es:List Edge,
 x=input n s t es c v ∧ CertGood n s t es c v ∧ Optimal n s t v es :=
 valueYes (value_of_run h hr)
#print axioms ordinaryYes
#print axioms valueYes
end LoomE4.FlowShelf
