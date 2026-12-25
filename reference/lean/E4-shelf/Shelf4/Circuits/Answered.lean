import Shelf4.Circuits.Input
/-
The whole program, for an input of any kind: yes, no with an input, or not a question.
-/
namespace LoomE4.Circuits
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
def outcome (x:Value) (w:Value):Prop :=
 w=invalid ∨ ∃ n a b,x=question n a b ∧ 0<n ∧ validAt n a ∧ validAt n b ∧ w=answer n a b
theorem raw_total (x:Value):∃ w,program.value 23 [x]=some w ∧ outcome x w := by
 cases x with
 | nat a=>exact ⟨invalid,by readC val_circuit body_circuit;rfl,Or.inl rfl⟩
 | case c j p=>exact ⟨invalid,by readC val_circuit body_circuit;rfl,Or.inl rfl⟩
 | tuple vs=>
   by_cases h:vs.length=3
   · obtain ⟨x,y,z,rfl⟩:∃ x y z,vs=[x,y,z] := by
       rcases vs with _|⟨a,_|⟨b,_|⟨c,_|⟨d,rest⟩⟩⟩⟩ <;> simp at h ⊢
     cases x <;> cases y <;> cases z
     all_goals try (refine ⟨invalid,?_,Or.inl rfl⟩; readC val_circuit body_circuit; simp [lengthEvent,getEvent,ebit,lbit,invalid,Network.onOrder,Value.none]; done)
     rename_i n as bs
     by_cases hn:0<n
     · by_cases ha:rawValid n as=true
       · by_cases hb:rawValid n bs=true
         · obtain ⟨a,rfl,hva⟩:=raw_extract n as ha
           obtain ⟨b,rfl,hvb⟩:=raw_extract n bs hb
           exact ⟨answer n a b,check_typed n a b hn hva hvb,Or.inr ⟨n,a,b,rfl,hn,hva,hvb,rfl⟩⟩
         · refine ⟨invalid,?_,Or.inl rfl⟩
           readC val_circuit body_circuit
           have hva:=gateValid_sem n [] as
           have hvb:=gateValid_sem n [] bs
           simp [ha,hb] at hva hvb
           simp [lengthEvent,getEvent,Network.ebit_nat,Network.lbit_nat,hn,hva,hvb,invalid];rfl
       · refine ⟨invalid,?_,Or.inl rfl⟩
         readC val_circuit body_circuit
         have hva:=gateValid_sem n [] as
         simp [ha] at hva
         simp [lengthEvent,getEvent,Network.ebit_nat,Network.lbit_nat,hn,hva,invalid];rfl
     · have hz:n=0:=by omega
       subst n
       exact ⟨invalid,by readC val_circuit body_circuit;rfl,Or.inl rfl⟩
   · refine ⟨invalid,?_,Or.inl rfl⟩
     readC val_circuit body_circuit
     simp [lengthEvent,Network.ebit_nat,h,invalid]
theorem raw_returns (x:Value):∃ w p,Returns program x w p := by
 obtain ⟨w,h,_⟩:=raw_total x
 obtain ⟨p,hp⟩:=returns_of_value h
 exact ⟨w,p,hp⟩
theorem raw_run {x σ k o w}(h:Runs program σ x k o)(hr:o.result=.returned w):outcome x w := by
 obtain ⟨v,hv,ho⟩:=raw_total x
 have he:=Option.some.inj ((value_of_run h hr).symm.trans hv)
 simpa [he] using ho
theorem answer_ne_invalid (n:Nat)(a b:List Gate):answer n a b≠invalid := by
 unfold answer answerMask
 split <;> simp [yes,no,invalid]
theorem invalid_iff (x:Value)(w:Value)(h:program.value 23 [x]=some w):
 w=invalid ↔ ¬∃ n a b,x=question n a b ∧ 0<n ∧ validAt n a ∧ validAt n b := by
 constructor
 · intro hw
   rintro ⟨n,a,b,rfl,hn,ha,hb⟩
   exact answer_ne_invalid n a b ((Option.some.inj ((check_typed n a b hn ha hb).symm.trans h)).trans hw)
 · intro hv
   obtain ⟨v,he,ho⟩:=raw_total x
   have hvw:=Option.some.inj (he.symm.trans h)
   rcases ho with hi|⟨n,a,b,hq,hn,ha,hb,_⟩
   · exact hvw.symm.trans hi
   · exact (hv ⟨n,a,b,hq,hn,ha,hb⟩).elim
theorem no_exists_iff (n:Nat)(a b:List Gate):
 (∃ j,answer n a b=no j) ↔ ∃ j<2^n,bitOut n j a≠bitOut n j b := by
 constructor
 · rintro ⟨j,h⟩
   obtain ⟨hj,hd⟩:=answer_no n a b j h
   exact ⟨j,hj,hd⟩
 · rintro ⟨j,hj,hd⟩
   have hz:packedOut n a ^^^ packedOut n b≠0:=by
     intro hh
     have hEq:=congrArg (fun x=>x^^^packedOut n b) hh
     have he:packedOut n a=packedOut n b:=by simpa [Nat.xor_assoc] using hEq
     exact hd ((equal_iff n a b).1 he j hj)
   exact ⟨Network.findMask n (packedOut n a ^^^ packedOut n b) 0,by simp [answer,answerMask,hz,no]⟩

/-! ## The theorems about runs, in ordinary words -/

/-- The last line of a circuit, if x says what the input lines carry. -/
def lastLine (n : Nat) (x : Nat → Bool) (gs : List Gate) : Bool :=
  (boolRun ((List.range n).map x).reverse gs).headD false

/-- Every choice of 0 or 1 for the n input lines is the digits of one number below 2^n. -/
theorem every_input (n : Nat) (x : Nat → Bool) : ∃ j, j < 2 ^ n ∧ ∀ i, i < n → j.testBit i = x i := by
  induction n with
  | zero => exact ⟨0, by simp, by simp⟩
  | succ n ih =>
    obtain ⟨j, hj, h⟩ := ih
    by_cases hx : x n = true
    · refine ⟨2 ^ n + j, by rw [Nat.pow_succ]; omega, fun i hi => ?_⟩
      by_cases he : i = n
      · subst he; simp [Nat.testBit_two_pow_add_eq, Nat.testBit_lt_two_pow hj, hx]
      · rw [Nat.testBit_two_pow_add_gt (by omega)]; exact h i (by omega)
    · refine ⟨j, by rw [Nat.pow_succ]; omega, fun i hi => ?_⟩
      by_cases he : i = n
      · subst he; simp [Nat.testBit_lt_two_pow hj, hx]
      · exact h i (by omega)

theorem bitOut_digits (n j : Nat) (gs : List Gate) : bitOut n j gs = lastLine n (fun i => j.testBit i) gs := rfl

theorem lastLine_same {n : Nat} {x y : Nat → Bool} (h : ∀ i, i < n → x i = y i) (gs : List Gate) : lastLine n x gs = lastLine n y gs := by
  have : (List.range n).map x = (List.range n).map y := List.map_congr_left fun i hi => h i (by simpa using hi)
  rw [lastLine, lastLine, this]

/-- **Whoever gets a yes or a no can trust it.** For every input, allowance and interruption: if a run returns yes, the input is a right question
on two circuits, and their last lines agree whatever the input lines carry. If it returns no with a number j, their last lines differ
if input line i carries digit i of j. -/
theorem circuitsRun {σ : Schedule} {x w : Value} {k : Pair} {o : Outcome} (h : Runs program σ x k o) (hr : o.result = .returned w)
    (hw : w = yes ∨ ∃ j, w = no j) :
    ∃ n a b, x = question n a b ∧ 0 < n ∧ validAt n a ∧ validAt n b ∧
      ((w = yes ∧ ∀ v, lastLine n v a = lastLine n v b) ∨
        ∃ j, w = no j ∧ j < 2 ^ n ∧ lastLine n (fun i => j.testBit i) a ≠ lastLine n (fun i => j.testBit i) b) := by
  rcases raw_run h hr with e | ⟨n, a, b, hx, hn, ha, hb, e⟩
  · rcases hw with rfl | ⟨j, rfl⟩ <;> simp [yes, no, invalid] at e
  · refine ⟨n, a, b, hx, hn, ha, hb, ?_⟩
    rcases hw with rfl | ⟨j, rfl⟩
    · refine .inl ⟨rfl, fun v => ?_⟩
      obtain ⟨j, hj, hv⟩ := every_input n v
      have := (answer_yes_iff n a b).1 e.symm j hj
      rwa [bitOut_digits, bitOut_digits, lastLine_same hv, lastLine_same hv] at this
    · exact .inr ⟨j, rfl, answer_no n a b j e.symm⟩

/-- Every right question gets one of the two answers, at some price, if nobody interrupts the run. -/
theorem answered (n : Nat) (a b : List Gate) (hn : 0 < n) (ha : validAt n a) (hb : validAt n b) :
    ∃ w p, Returns program (question n a b) w p ∧ (w = yes ∨ ∃ j, w = no j) := by
  obtain ⟨p, hp⟩ := typed_returns n a b hn ha hb
  refine ⟨_, p, hp, ?_⟩
  unfold answer answerMask
  split
  · exact .inl rfl
  · exact .inr ⟨_, rfl⟩

/-- Exactly the right questions on two circuits that agree on every input can get the yes. -/
theorem yes_iff (x : Value) : (∃ σ k o, Runs program σ x k o ∧ o.result = .returned yes) ↔
    ∃ n a b, x = question n a b ∧ 0 < n ∧ validAt n a ∧ validAt n b ∧ ∀ v, lastLine n v a = lastLine n v b := by
  constructor
  · rintro ⟨_, _, _, h, hr⟩
    obtain ⟨n, a, b, hx, hn, ha, hb, ⟨_, h⟩ | ⟨j, h, _⟩⟩ := circuitsRun h hr (.inl rfl)
    · exact ⟨n, a, b, hx, hn, ha, hb, h⟩
    · simp [yes, no] at h
  · rintro ⟨n, a, b, rfl, hn, ha, hb, h⟩
    exact value_iff_run.1 ((check_typed n a b hn ha hb).trans (congrArg some ((answer_yes_iff n a b).2 fun j _ => h _)))

theorem admitted : program.admitted = true := by decide +kernel
theorem screened : program.screened = true := by decide +kernel

theorem ok_gates (gs : List Gate) : Value.ok program (gatesVal gs) = true := by
  simp only [gatesVal, Value.ok]
  rw [Value.allOk_iff]
  intro v hv
  obtain ⟨g, _, rfl⟩ := List.mem_map.1 hv
  rfl

/-- The edition lets every question on two circuits in, right or not. -/
theorem enters (n : Nat) (a b : List Gate) : program.enters none (question n a b) = true := by
  have h := ok_gates
  simp [Program.enters, admitted, screened, Program.scheduleOk, question, Value.ok, Value.allOk, h]

end LoomE4.Circuits
