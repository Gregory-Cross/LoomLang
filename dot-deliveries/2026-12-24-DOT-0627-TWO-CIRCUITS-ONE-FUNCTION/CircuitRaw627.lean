import CircuitMain627
namespace LoomE4.Circuit627
open Network (ebit lbit)
set_option maxHeartbeats 40000000
set_option maxRecDepth 100000
set_option linter.unusedSimpArgs false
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
def rawExact (x:Value):End×Pair:=Price623.exact program x (raw_returns x)
theorem raw_exact (x:Value):∃ w,Returns program x w (rawExact x).2 ∧ outcome x w := by
 obtain ⟨w,h,hout⟩:=raw_total x
 obtain ⟨p,hp⟩:=returns_of_value h
 have he:=Price623.exact_eq program x (raw_returns x) w p hp
 unfold rawExact
 rw [he]
 exact ⟨w,hp,hout⟩
theorem raw_run {x σ k o w}(h:Runs program σ x k o)(hr:o.result=.returned w):outcome x w := by
 obtain ⟨v,hv,ho⟩:=raw_total x
 have he:=Option.some.inj ((value_of_run h hr).symm.trans hv)
 simpa [he] using ho
#print axioms raw_total
#print axioms raw_exact
#print axioms raw_run
end LoomE4.Circuit627
namespace LoomE4.Circuit627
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
#print axioms invalid_iff
end LoomE4.Circuit627
