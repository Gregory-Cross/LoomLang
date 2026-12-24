import FractionDivide647
namespace LoomE4.FractionSigned647
open FractionGraph647
open Signed641 (S)
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000

/-- At the callee transfer boundary, p is the exact additional committed debit.
The argument expressions and caller's written call have already paid.
Even with an arbitrary existing stack and trace, the body leaves precisely b. -/
def Called (f:Nat)(vs:List Value)(out:Value)(p:Pair):Prop :=
 ∀ (k:List Frame)(b:Pair)(t:List Event), ∃ t',
 Reach program none ⟨.transfer f vs,k,b+p,t⟩ ⟨.ret out,k,b,t'⟩ ∧ total t'=total t+p

theorem called_of_computes {f:Nat}{vs:List Value}{out:Value}{p:Pair}{d:Def}{e:Expr}
 (hd:program.defs[f]?=some d)(hb:d.body=.plain e)(h:Computes program vs e out p):
 Called f vs out p := by
 intro k b t
 obtain ⟨t',ht⟩:=h k b t
 have hp:plan program (.transfer f vs) k=.move (.eval vs e) k := by simp [plan,hd,hb]
 have hr:=reach_move hp ht
 refine ⟨t',hr,?_⟩
 have ha:=reach_account hr
 apply Pair.ext'
 · have hW:=congrArg Pair.W ha
   simp only [Pair.add_W] at hW ⊢
   omega
 · have hC:=congrArg Pair.C ha
   simp only [Pair.add_C] at hC ⊢
   omega

theorem called_from (n:Nat):
 Called 0 [.nat n] (enc (Signed641.fromNat n)) (fromCost n) ∧
 Signed641.Good (Signed641.fromNat n) ∧ Signed641.value (Signed641.fromNat n)=(n:Int) :=
 ⟨called_of_computes rfl rfl (from_body n),Signed641.fromNat_good n,Signed641.fromNat_value n⟩
theorem called_negative (n:Nat):
 Called 1 [.nat n] (enc (Signed641.negative n)) (negCost n) ∧
 Signed641.Good (Signed641.negative n) ∧ Signed641.value (Signed641.negative n)= -(n:Int) :=
 ⟨called_of_computes rfl rfl (neg_body n),Signed641.negative_good n,Signed641.negative_value n⟩
theorem called_negate (x:S):
 Called 2 [enc x] (enc (Signed641.negate x)) (flipCost x) ∧
 Signed641.Good (Signed641.negate x) ∧ Signed641.value (Signed641.negate x)= -Signed641.value x :=
 ⟨called_of_computes rfl rfl (negate_body x),Signed641.negate_good x,Signed641.negate_value x⟩
theorem called_abs (x:S):
 Called 3 [enc x] (.nat (Signed641.value x).natAbs) absCost := by
 rw [←Signed641.abs_value]
 exact called_of_computes rfl rfl (abs_body x)
theorem called_difference (a b:Nat):
 Called 4 [.nat a,.nat b] (enc (Signed641.difference a b)) (diffCost a b) ∧
 Signed641.Good (Signed641.difference a b) ∧ Signed641.value (Signed641.difference a b)=(a:Int)-(b:Int) :=
 ⟨called_of_computes rfl rfl (diff_body a b),Signed641.difference_good a b,Signed641.difference_value a b⟩
theorem called_add (a b:S):
 Called 5 [enc a,enc b] (enc (Signed641.add a b)) (sumCost a b) ∧
 Signed641.Good (Signed641.add a b) ∧ Signed641.value (Signed641.add a b)=Signed641.value a+Signed641.value b :=
 ⟨called_of_computes rfl rfl (add_body a b),Signed641.add_good a b,Signed641.add_value a b⟩
theorem called_subtract (a b:S):
 Called 6 [enc a,enc b] (enc (Signed641.subtract a b)) (subtractCost a b) ∧
 Signed641.Good (Signed641.subtract a b) ∧ Signed641.value (Signed641.subtract a b)=Signed641.value a-Signed641.value b :=
 ⟨called_of_computes rfl rfl (subtract_body a b),Signed641.subtract_good a b,Signed641.subtract_value a b⟩
theorem called_multiply (a b:S):
 Called 7 [enc a,enc b] (enc (Signed641.multiply a b)) (productCost a b) ∧
 Signed641.Good (Signed641.multiply a b) ∧ Signed641.value (Signed641.multiply a b)=Signed641.value a*Signed641.value b :=
 ⟨called_of_computes rfl rfl (multiply_body a b),Signed641.multiply_good a b,Signed641.multiply_value a b⟩
theorem called_compare (a b:S)(ha:Signed641.Good a)(hb:Signed641.Good b):
 Called 8 [enc a,enc b] (.case order (Signed641.orderInt (Signed641.value a) (Signed641.value b)) .empty) (compareCost a b) := by
 rw [←Signed641.compare_value a b ha hb]
 exact called_of_computes rfl rfl (compare_body a b)
theorem called_divide (a:S)(d:Nat)(hd:0<d):
 Called 9 [enc a,.nat d] (divideOut a d) (divideCost a d) ∧
 Signed641.Good (Signed641.dividePositive a d).1 ∧
 Signed641.value (Signed641.dividePositive a d).1 = (Signed641.value a).ediv (d:Int) ∧
 ((Signed641.dividePositive a d).2:Int) = (Signed641.value a).emod (d:Int) := by
 exact ⟨called_of_computes rfl rfl (divide_body a d),Signed641.divide_good a d,(Signed641.divide_value a d hd).1,(Signed641.divide_value a d hd).2⟩

#print axioms called_of_computes
#print axioms called_from
#print axioms called_negative
#print axioms called_negate
#print axioms called_abs
#print axioms called_difference
#print axioms called_add
#print axioms called_subtract
#print axioms called_multiply
#print axioms called_compare
#print axioms called_divide
end LoomE4.FractionSigned647
