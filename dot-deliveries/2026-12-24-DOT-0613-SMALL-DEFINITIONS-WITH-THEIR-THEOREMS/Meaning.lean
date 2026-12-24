import Drawer
namespace LoomE4.Drawer613
set_option maxRecDepth 10000
set_option maxHeartbeats 10000000
set_option linter.unusedSimpArgs false
def binary (f : Nat→Nat→Value) (a b:Value):Value :=
 match a,b with | .nat x,.nat y=>f x y | _,_=>.none
def unary (f:Nat→Value) (a:Value):Value := match a with | .nat x=>f x | _=>.none

theorem ev_eq (name:String) (call:Nat→List Value→Option Value) (a b:Value):
    ev call [a,b] (body_eq name)=some (binary (fun x y=>yes (if x=y then 1 else 0)) a b) := by
  cases a <;> cases b <;> try rfl
  rename_i x y
  by_cases h:x<y
  · simp [body_eq,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,h,Nat.ne_of_lt h,Nat.le_of_lt h,Nat.not_le_of_gt h,Nat.min_def,Nat.max_def]
  · by_cases he:x=y
    · subst y; simp [body_eq,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,Nat.min_def,Nat.max_def]
    · have hy:y<x := by omega
      simp [body_eq,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,h,he,hy,Nat.le_of_lt hy,Nat.not_le_of_gt hy,Nat.min_def,Nat.max_def]
theorem contextual_eq (P:Program) (f:Nat) (name:String) (a b:Value)
    (hd:P.defs[f]?=some (def_eq name)) :
    P.value f [a,b]=some (binary (fun x y=>yes (if x=y then 1 else 0)) a b) := by
  rw [value_plain hd rfl]
  exact ev_eq name P.value a b

theorem ev_lt (name:String) (call:Nat→List Value→Option Value) (a b:Value):
    ev call [a,b] (body_lt name)=some (binary (fun x y=>yes (if x<y then 1 else 0)) a b) := by
  cases a <;> cases b <;> try rfl
  rename_i x y
  by_cases h:x<y
  · simp [body_lt,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,h,Nat.ne_of_lt h,Nat.le_of_lt h,Nat.not_le_of_gt h,Nat.min_def,Nat.max_def]
  · by_cases he:x=y
    · subst y; simp [body_lt,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,Nat.min_def,Nat.max_def]
    · have hy:y<x := by omega
      simp [body_lt,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,h,he,hy,Nat.le_of_lt hy,Nat.not_le_of_gt hy,Nat.min_def,Nat.max_def]
theorem contextual_lt (P:Program) (f:Nat) (name:String) (a b:Value)
    (hd:P.defs[f]?=some (def_lt name)) :
    P.value f [a,b]=some (binary (fun x y=>yes (if x<y then 1 else 0)) a b) := by
  rw [value_plain hd rfl]
  exact ev_lt name P.value a b

theorem ev_le (name:String) (call:Nat→List Value→Option Value) (a b:Value):
    ev call [a,b] (body_le name)=some (binary (fun x y=>yes (if x≤y then 1 else 0)) a b) := by
  cases a <;> cases b <;> try rfl
  rename_i x y
  by_cases h:x<y
  · simp [body_le,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,h,Nat.ne_of_lt h,Nat.le_of_lt h,Nat.not_le_of_gt h,Nat.min_def,Nat.max_def]
  · by_cases he:x=y
    · subst y; simp [body_le,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,Nat.min_def,Nat.max_def]
    · have hy:y<x := by omega
      simp [body_le,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,h,he,hy,Nat.le_of_lt hy,Nat.not_le_of_gt hy,Nat.min_def,Nat.max_def]
theorem contextual_le (P:Program) (f:Nat) (name:String) (a b:Value)
    (hd:P.defs[f]?=some (def_le name)) :
    P.value f [a,b]=some (binary (fun x y=>yes (if x≤y then 1 else 0)) a b) := by
  rw [value_plain hd rfl]
  exact ev_le name P.value a b

theorem ev_min (name:String) (call:Nat→List Value→Option Value) (a b:Value):
    ev call [a,b] (body_min name)=some (binary (fun x y=>yes (min x y)) a b) := by
  cases a <;> cases b <;> try rfl
  rename_i x y
  by_cases h:x<y
  · simp [body_min,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,h,Nat.ne_of_lt h,Nat.le_of_lt h,Nat.not_le_of_gt h,Nat.min_def,Nat.max_def]
  · by_cases he:x=y
    · subst y; simp [body_min,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,Nat.min_def,Nat.max_def]
    · have hy:y<x := by omega
      simp [body_min,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,h,he,hy,Nat.le_of_lt hy,Nat.not_le_of_gt hy,Nat.min_def,Nat.max_def]
theorem contextual_min (P:Program) (f:Nat) (name:String) (a b:Value)
    (hd:P.defs[f]?=some (def_min name)) :
    P.value f [a,b]=some (binary (fun x y=>yes (min x y)) a b) := by
  rw [value_plain hd rfl]
  exact ev_min name P.value a b

theorem ev_max (name:String) (call:Nat→List Value→Option Value) (a b:Value):
    ev call [a,b] (body_max name)=some (binary (fun x y=>yes (max x y)) a b) := by
  cases a <;> cases b <;> try rfl
  rename_i x y
  by_cases h:x<y
  · simp [body_max,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,h,Nat.ne_of_lt h,Nat.le_of_lt h,Nat.not_le_of_gt h,Nat.min_def,Nat.max_def]
  · by_cases he:x=y
    · subst y; simp [body_max,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,Nat.min_def,Nat.max_def]
    · have hy:y<x := by omega
      simp [body_max,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,h,he,hy,Nat.le_of_lt hy,Nat.not_le_of_gt hy,Nat.min_def,Nat.max_def]
theorem contextual_max (P:Program) (f:Nat) (name:String) (a b:Value)
    (hd:P.defs[f]?=some (def_max name)) :
    P.value f [a,b]=some (binary (fun x y=>yes (max x y)) a b) := by
  rw [value_plain hd rfl]
  exact ev_max name P.value a b

theorem ev_mul (name:String) (call:Nat→List Value→Option Value) (a b:Value):
    ev call [a,b] (body_mul name)=some (binary (fun x y=>yes (x*y)) a b) := by
  cases a <;> cases b <;> try rfl
  rename_i x y
  by_cases h:x<y
  · by_cases hz:y=0 <;> simp [body_mul,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,h,hz,Nat.ne_of_lt h,Nat.le_of_lt h,Nat.min_def,Nat.max_def,Value.none,getEvent,divmodOf,option,Value.empty] <;> try omega
  · by_cases he:x=y
    · subst y; by_cases hz:x=0 <;> simp [body_mul,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,h,hz,Nat.min_def,Nat.max_def,Value.none,getEvent,divmodOf,option,Value.empty] <;> try omega
    · by_cases hz:y=0 <;> simp [body_mul,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,h,he,hz,Nat.min_def,Nat.max_def,Value.none,getEvent,divmodOf,option,Value.empty,Nat.le_of_lt (Nat.lt_of_le_of_ne (Nat.le_of_not_gt h) (Ne.symm he))] <;> try omega <;> (have hx:x≠0 := by omega; simp [hx])
  all_goals try omega
  all_goals simp_all [Nat.le_iff_lt_or_eq, Nat.min_def,Nat.max_def]
theorem contextual_mul (P:Program) (f:Nat) (name:String) (a b:Value)
    (hd:P.defs[f]?=some (def_mul name)) :
    P.value f [a,b]=some (binary (fun x y=>yes (x*y)) a b) := by
  rw [value_plain hd rfl]
  exact ev_mul name P.value a b

theorem ev_quotient (name:String) (call:Nat→List Value→Option Value) (a b:Value):
    ev call [a,b] (body_quotient name)=some (binary (fun x y=>if y=0 then .none else yes (x/y)) a b) := by
  cases a <;> cases b <;> try rfl
  rename_i x y
  by_cases h:x<y
  · by_cases hz:y=0 <;> simp [body_quotient,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,h,hz,Nat.ne_of_lt h,Nat.le_of_lt h,Nat.min_def,Nat.max_def,Value.none,getEvent,divmodOf,option,Value.empty] <;> try omega
  · by_cases he:x=y
    · subst y; by_cases hz:x=0 <;> simp [body_quotient,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,h,hz,Nat.min_def,Nat.max_def,Value.none,getEvent,divmodOf,option,Value.empty] <;> try omega
    · by_cases hz:y=0 <;> simp [body_quotient,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,h,he,hz,Nat.min_def,Nat.max_def,Value.none,getEvent,divmodOf,option,Value.empty,Nat.le_of_lt (Nat.lt_of_le_of_ne (Nat.le_of_not_gt h) (Ne.symm he))] <;> try omega <;> (have hx:x≠0 := by omega; simp [hx])
  all_goals try omega
  all_goals simp_all [Nat.le_iff_lt_or_eq, Nat.min_def,Nat.max_def]
theorem contextual_quotient (P:Program) (f:Nat) (name:String) (a b:Value)
    (hd:P.defs[f]?=some (def_quotient name)) :
    P.value f [a,b]=some (binary (fun x y=>if y=0 then .none else yes (x/y)) a b) := by
  rw [value_plain hd rfl]
  exact ev_quotient name P.value a b

theorem ev_remainder (name:String) (call:Nat→List Value→Option Value) (a b:Value):
    ev call [a,b] (body_remainder name)=some (binary (fun x y=>if y=0 then .none else yes (x%y)) a b) := by
  cases a <;> cases b <;> try rfl
  rename_i x y
  by_cases h:x<y
  · by_cases hz:y=0 <;> simp [body_remainder,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,h,hz,Nat.ne_of_lt h,Nat.le_of_lt h,Nat.min_def,Nat.max_def,Value.none,getEvent,divmodOf,option,Value.empty] <;> try omega
  · by_cases he:x=y
    · subst y; by_cases hz:x=0 <;> simp [body_remainder,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,h,hz,Nat.min_def,Nat.max_def,Value.none,getEvent,divmodOf,option,Value.empty] <;> try omega
    · by_cases hz:y=0 <;> simp [body_remainder,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,h,he,hz,Nat.min_def,Nat.max_def,Value.none,getEvent,divmodOf,option,Value.empty,Nat.le_of_lt (Nat.lt_of_le_of_ne (Nat.le_of_not_gt h) (Ne.symm he))] <;> try omega <;> (have hx:x≠0 := by omega; simp [hx])
  all_goals try omega
  all_goals simp_all [Nat.le_iff_lt_or_eq, Nat.min_def,Nat.max_def]
theorem contextual_remainder (P:Program) (f:Nat) (name:String) (a b:Value)
    (hd:P.defs[f]?=some (def_remainder name)) :
    P.value f [a,b]=some (binary (fun x y=>if y=0 then .none else yes (x%y)) a b) := by
  rw [value_plain hd rfl]
  exact ev_remainder name P.value a b

theorem ev_bit (name:String) (call:Nat→List Value→Option Value) (a b:Value):
    ev call [a,b] (body_bit name)=some (binary (fun x y=>yes ((x>>>y)&&&1)) a b) := by
  cases a <;> cases b <;> try rfl
  rename_i x y
  by_cases h:x<y
  · by_cases hz:y=0 <;> simp [body_bit,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,h,hz,Nat.ne_of_lt h,Nat.le_of_lt h,Nat.min_def,Nat.max_def,Value.none,getEvent,divmodOf,option,Value.empty] <;> try omega
  · by_cases he:x=y
    · subst y; by_cases hz:x=0 <;> simp [body_bit,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,h,hz,Nat.min_def,Nat.max_def,Value.none,getEvent,divmodOf,option,Value.empty] <;> try omega
    · by_cases hz:y=0 <;> simp [body_bit,ev,evArms,evElse,primEvent,orderOf,order,yes,binary,h,he,hz,Nat.min_def,Nat.max_def,Value.none,getEvent,divmodOf,option,Value.empty,Nat.le_of_lt (Nat.lt_of_le_of_ne (Nat.le_of_not_gt h) (Ne.symm he))] <;> try omega <;> (have hx:x≠0 := by omega; simp [hx])
  all_goals try omega
  all_goals simp_all [Nat.le_iff_lt_or_eq, Nat.min_def,Nat.max_def]
theorem contextual_bit (P:Program) (f:Nat) (name:String) (a b:Value)
    (hd:P.defs[f]?=some (def_bit name)) :
    P.value f [a,b]=some (binary (fun x y=>yes ((x>>>y)&&&1)) a b) := by
  rw [value_plain hd rfl]
  exact ev_bit name P.value a b

theorem ev_mask (name:String) (call:Nat→List Value→Option Value) (a:Value):
    ev call [a] (body_mask name)=some (unary (fun x=>yes (2^x-1)) a) := by
  cases a <;> try rfl
  rename_i x
  simp [body_mask,ev,evArms,evElse,primEvent,orderOf,order,yes,unary,Nat.shiftLeft_eq]
  all_goals try omega
  all_goals simp_all [Nat.le_iff_lt_or_eq, Nat.min_def,Nat.max_def]
theorem contextual_mask (P:Program) (f:Nat) (name:String) (a:Value)
    (hd:P.defs[f]?=some (def_mask name)) :
    P.value f [a]=some (unary (fun x=>yes (2^x-1)) a) := by
  rw [value_plain hd rfl]
  exact ev_mask name P.value a
#print axioms contextual_eq
#print axioms contextual_lt
#print axioms contextual_le
#print axioms contextual_min
#print axioms contextual_max
#print axioms contextual_mul
#print axioms contextual_quotient
#print axioms contextual_remainder
#print axioms contextual_bit
#print axioms contextual_mask
end LoomE4.Drawer613
