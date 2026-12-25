import PolyGraph682
namespace LoomE4.Poly682.Arithmetic
open LoomE4.Poly682
set_option maxRecDepth 100000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false
@[simp] theorem ai0 (x y : Nat) :
  (0 = (if x<y then 0 else if x=y then 1 else 2)) ↔ x<y := by
  by_cases h:x<y <;> by_cases he:x=y <;> simp [h,he]
@[simp] theorem ai1 (x y : Nat) :
  (1 = (if x<y then 0 else if x=y then 1 else 2)) ↔ x=y := by
  by_cases h:x<y <;> by_cases he:x=y <;> simp [h,he] at * <;> omega
@[simp] theorem ai2 (x y : Nat) :
  (2 = (if x<y then 0 else if x=y then 1 else 2)) ↔ y<x := by
  by_cases h:x<y
  · have hh:¬y<x := by omega
    simp [h,hh]
  · by_cases he:x=y
    · simp [h,he]
    · have hh:y<x := by omega
      simp [h,he,hh]

@[simp] theorem az (p:Prop) [Decidable p] : (0:Nat) ≠ (if p then 1 else 2) := by split <;> decide

theorem powerValue (b e : Nat) : program.value 0 [.nat b,.nat e]=some (.nat (b^e)) := by
  induction e with
  | zero =>
    rw [value_plain (d:=def_power) rfl rfl]
    simp [body_power,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty]
  | succ e ih =>
    rw [value_plain (d:=def_power) rfl rfl]
    simp [body_power,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,ih,Nat.pow_succ,Nat.mul_comm]

def digitsCode (P T M z : Nat) : Nat → Nat
 | 0 => if P=z then 1 else 0
 | d+1 => if P%T<M then digitsCode (P/T) T M z d else 0
theorem digitsValue (P d T M z : Nat) :
  program.value 1 [.nat P,.nat d,.nat T,.nat M,.nat z]=some (.nat (digitsCode P T M z d)) := by
  induction d generalizing P with
  | zero =>
    rw [value_plain (d:=def_digits) rfl rfl]
    simp [body_digits,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,digitsCode]
    by_cases h:P=z <;> simp [h]
  | succ d ih =>
    rw [value_plain (d:=def_digits) rfl rfl]
    simp [body_digits,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,divmodOf,getEvent,digitsCode,ih]
    by_cases h:P%T<M <;> simp [h]
def subCode (x y T M : Nat) : Nat → Nat
 | 0 => 0
 | k+1 => (((x%T)%M+M-(y%T)%M)%M)+T*subCode (x/T) (y/T) T M k
theorem subModValue (x y k T M : Nat) :
  program.value 4 [.nat x,.nat y,.nat k,.nat T,.nat M]=some (.nat (subCode x y T M k)) := by
  induction k generalizing x y with
  | zero =>
    rw [value_plain (d:=def_subMod) rfl rfl]
    simp [body_subMod,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,subCode]
  | succ k ih =>
    rw [value_plain (d:=def_subMod) rfl rfl]
    simp [body_subMod,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,divmodOf,getEvent,subCode,ih]

theorem normValue (P k T M : Nat) :
  program.value 5 [.nat P,.nat k,.nat T,.nat M]=some (.nat (subCode P 0 T M k)) := by
  rw [value_plain (d:=def_norm) rfl rfl]
  simp [body_norm,ev,evs,subModValue]

def candidateCode (i p T : Nat) : Nat → Nat
 | 0 => 1
 | j+1 => i%p+T*candidateCode (i/p) p T j
theorem candidateValue (i j p T : Nat) :
  program.value 7 [.nat i,.nat j,.nat p,.nat T]=some (.nat (candidateCode i p T j)) := by
  induction j generalizing i with
  | zero =>
    rw [value_plain (d:=def_candidate) rfl rfl]
    simp [body_candidate,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,candidateCode]
  | succ j ih =>
    rw [value_plain (d:=def_candidate) rfl rfl]
    simp [body_candidate,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,divmodOf,getEvent,candidateCode,ih]

def evaluateCode (P T B : Nat) : Nat → Nat
 | 0 => 0
 | k+1 => P%T+B*evaluateCode (P/T) T B k
theorem evaluateValue (P k T B : Nat) :
  program.value 13 [.nat P,.nat k,.nat T,.nat B]=some (.nat (evaluateCode P T B k)) := by
  induction k generalizing P with
  | zero =>
    rw [value_plain (d:=def_evaluate) rfl rfl]
    simp [body_evaluate,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,evaluateCode]
  | succ k ih =>
    rw [value_plain (d:=def_evaluate) rfl rfl]
    simp [body_evaluate,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,divmodOf,getEvent,evaluateCode,ih]

def remainderCode (F G d T p : Nat) : Nat → Nat
 | 0 => F
 | e+1 =>
  if e+1<d then F else
  let top:=(F/(T^(e+1)))%T
  let shift:=T^(e+1-d)
  remainderCode (subCode F (top*G*shift) T p (e+2)) G d T p e

theorem remainderValue (F G e d T p : Nat) (hd:0<d) :
  program.value 8 [.nat F,.nat G,.nat e,.nat d,.nat T,.nat p] =
  some (.nat (remainderCode F G d T p e)) := by
  induction e generalizing F with
  | zero =>
    rw [value_plain (d:=def_remainder) rfl rfl]
    simp [body_remainder,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,remainderCode,hd]
  | succ e ih =>
    rw [value_plain (d:=def_remainder) rfl rfl]
    by_cases h:e+1<d
    · simp [body_remainder,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,divmodOf,getEvent,powerValue,subModValue,remainderCode,Nat.succ_eq_add_one,h]
    · simp [body_remainder,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,divmodOf,getEvent,powerValue,subModValue,remainderCode,Nat.succ_eq_add_one,h,ih]

#print axioms powerValue
#print axioms digitsValue
#print axioms subModValue
#print axioms normValue
#print axioms candidateValue
#print axioms evaluateValue
#print axioms remainderValue
end LoomE4.Poly682.Arithmetic
