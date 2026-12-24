import CircuitValidate627
import CostRun623
namespace LoomE4.Circuit627
open Network (linked ebit lbit onOrder)
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000
set_option linter.unusedSimpArgs false
theorem run_length (all:Nat)(gs:List Gate)(cols:List Nat):
 (maskRun all cols gs).length=cols.length+gs.length := by
 induction gs generalizing cols with
 | nil=>simp [maskRun]
 | cons g gs ih=>rw [maskRun,ih];simp [maskStep];omega
theorem head_out (n:Nat)(gs:List Gate)(hn:0<n):
 (getEvent (linked (maskRun (allMask n) (initMasks n) gs)) (.nat 0)).2=.nat (packedOut n gs) := by
 have hlen:=run_length (allMask n) gs (initMasks n)
 have hi:(initMasks n).length=n:=by simp [initMasks]
 unfold packedOut
 cases he:maskRun (allMask n) (initMasks n) gs with
 | nil=>simp [he,hi] at hlen;omega
 | cons v vs=>rfl
def answerMask (n mask:Nat):Value := if mask=0 then yes else no (Network.findMask n mask 0)
def answer (n:Nat)(a b:List Gate):Value := answerMask n (packedOut n a ^^^ packedOut n b)
theorem answer_sem (n mask:Nat):
 program.value 21 [.nat mask,.nat (2^n)]=some (answerMask n mask) := by
 readC val_canswer body_canswer
 by_cases hz:mask=0
 · simp [Network.ebit_nat,hz,answerMask,yes]
 · simp only [Network.ebit_nat,hz,ite_false,Nat.reduceEqDiff]
   rw [findC];simp [answerMask,hz,no]
theorem crun_sem (n:Nat)(a b:List Gate)(hn:0<n)(ha:validAt n a)(hb:validAt n b):
 program.value 22 [.nat n,gatesVal a,gatesVal b,.nat a.length,.nat b.length]=some (answer n a b) := by
 readC val_crun body_crun
 have hinput:=input_start n
 change program.value 19 [.nat 0,.nat n,.nat (2^n),.tuple []]=some (linked (initMasks n)) at hinput
 rw [hinput]
 simp only [Option.bind_some]
 have hi:(initMasks n).length=n:=by simp [initMasks]
 have hga:=gates_sem n (allMask n) [] a (initMasks n) (by simpa using hi) (by simpa using ha)
 have hgb:=gates_sem n (allMask n) [] b (initMasks n) (by simpa using hi) (by simpa using hb)
 simp only [List.nil_append,List.length_nil,Nat.add_zero] at hga hgb
 change (program.value 20 [.nat n,gatesVal a,.nat a.length,.nat 0,linked (initMasks n),.nat (allMask n)]).bind _=_
 rw [hga]
 simp only [Option.bind_some,head_out n a hn]
 unfold allMask at hgb
 rw [hgb]
 have hbo := head_out n b hn
 unfold allMask at hbo
 simp only [Option.bind_some,hbo,Network.bxor_nat]
 exact answer_sem n _
theorem check_typed (n:Nat)(a b:List Gate)(hn:0<n)(ha:validAt n a)(hb:validAt n b):
 program.value 23 [question n a b]=some (answer n a b) := by
 readC val_circuit body_circuit
 simp only [question,gatesVal,lengthEvent,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,List.length_cons,List.length_nil,List.length_map,Network.ebit_nat,Network.lbit_nat,ite_true,hn]
 have hva:=gateValid_sem n [] (a.map gateVal)
 have hvb:=gateValid_sem n [] (b.map gateVal)
 simp only [List.nil_append,List.length_nil,Nat.add_zero,List.length_map,raw_encode n a ha,raw_encode n b hb,ite_true] at hva hvb
 rw [hva]
 simp only [Option.bind_some,Network.guard_nat,ite_true]
 rw [hvb]
 simp only [Option.bind_some,Network.guard_nat,ite_true]
 exact crun_sem n a b hn ha hb
theorem answer_yes_iff (n:Nat)(a b:List Gate):
 answer n a b=yes ↔ ∀ j<2^n,bitOut n j a=bitOut n j b := by
 constructor
 · intro h
   by_cases he:packedOut n a=packedOut n b
   · exact (equal_iff n a b).1 he
   · obtain ⟨j,hj,hfind,hdiff⟩:=mismatch n a b he
     have hz:packedOut n a ^^^ packedOut n b≠0:=by
       intro hh;apply he
       have hEq:=congrArg (fun x=>x^^^packedOut n b) hh
       simpa [Nat.xor_assoc] using hEq
     simp [answer,answerMask,hz,no,yes] at h
 · intro h
   have he:=(equal_iff n a b).2 h
   simp [answer,answerMask,he]
theorem answer_no (n:Nat)(a b:List Gate)(j:Nat)(h:answer n a b=no j):
 j<2^n ∧ bitOut n j a≠bitOut n j b := by
 by_cases he:packedOut n a=packedOut n b
 · simp [answer,answerMask,he,yes,no] at h
 · have hz:packedOut n a ^^^ packedOut n b≠0:=by
     intro hh;apply he
     have hEq:=congrArg (fun x=>x^^^packedOut n b) hh
     simpa [Nat.xor_assoc] using hEq
   obtain ⟨k,hk,hfind,hdiff⟩:=mismatch n a b he
   have hj:Network.findMask n (packedOut n a ^^^ packedOut n b) 0=j:=by simpa [answer,answerMask,hz,no] using h
   rw [hfind] at hj;subst j
   exact ⟨hk,hdiff⟩
theorem typed_returns (n:Nat)(a b:List Gate)(hn:0<n)(ha:validAt n a)(hb:validAt n b):∃ p,Returns program (question n a b) (answer n a b) p :=
 returns_of_value (check_typed n a b hn ha hb)
theorem run_typed {σ k o v}(n:Nat)(a b:List Gate)(hn:0<n)(ha:validAt n a)(hb:validAt n b)
 (h:Runs program σ (question n a b) k o)(hr:o.result=.returned v):v=answer n a b :=
 Option.some.inj ((value_of_run h hr).symm.trans (check_typed n a b hn ha hb))
def exactPrice (n:Nat)(a b:List Gate)(hn:0<n)(ha:validAt n a)(hb:validAt n b):Pair :=
 (Price623.exact program (question n a b) ⟨answer n a b,typed_returns n a b hn ha hb⟩).2
theorem exact_whole (n:Nat)(a b:List Gate)(hn:0<n)(ha:validAt n a)(hb:validAt n b):
 Returns program (question n a b) (answer n a b) (exactPrice n a b hn ha hb) := by
 obtain ⟨p,hp⟩:=typed_returns n a b hn ha hb
 have hh:=Price623.exact_eq program (question n a b) ⟨answer n a b,typed_returns n a b hn ha hb⟩ _ _ hp
 unfold exactPrice;rw [hh];exact hp
#print axioms check_typed
#print axioms answer_yes_iff
#print axioms answer_no
#print axioms exact_whole
end LoomE4.Circuit627
