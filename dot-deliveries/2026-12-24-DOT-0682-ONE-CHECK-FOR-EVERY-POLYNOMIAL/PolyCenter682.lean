import PolyGraph682
namespace LoomE4.Poly682
set_option maxRecDepth 100000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false

@[simp] theorem orderIndex0 (x y : Nat) :
  (0 = (if x<y then 0 else if x=y then 1 else 2)) ↔ x<y := by
  by_cases h:x<y <;> by_cases he:x=y <;> simp [h,he]
@[simp] theorem orderIndex1 (x y : Nat) :
  (1 = (if x<y then 0 else if x=y then 1 else 2)) ↔ x=y := by
  by_cases h:x<y <;> by_cases he:x=y <;> simp [h,he] at * <;> omega
@[simp] theorem orderIndex2 (x y : Nat) :
  (2 = (if x<y then 0 else if x=y then 1 else 2)) ↔ y<x := by
  by_cases h:x<y
  · have hh:¬y<x := by omega
    simp [h,hh]
  · by_cases he:x=y
    · simp [h,he]
    · have hh:y<x := by omega
      simp [h,he,hh]

@[simp] theorem oneChoice (p:Prop) [Decidable p] : (1:Nat) ≠ (if p then 0 else 2) := by split <;> decide

abbrev Center := Nat × Nat × Nat
def out (r : Center) : Value := .tuple [.nat r.1,.nat r.2.1,.nat r.2.2]
def centerCode (P T M B H : Nat) : Nat → Center
  | 0 => (0,0,1)
  | k+1 =>
      let x:=P%T
      let t:=centerCode (P/T) T M B H k
      if t.2.2=1 then
        if M<2*x then
          if H<M-x then (0,0,0) else (B*t.1,M-x+B*t.2.1,1)
        else
          if H<x then (0,0,0) else (x+B*t.1,B*t.2.1,1)
      else (0,0,0)
theorem centerValue (P k T M B H : Nat) :
  program.value 14 [.nat P,.nat k,.nat T,.nat M,.nat B,.nat H] =
  some (out (centerCode P T M B H k)) := by
  induction k generalizing P with
  | zero =>
    rw [value_plain (d:=def_center) rfl rfl]
    simp [body_center,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,centerCode,out]
  | succ k ih =>
    rw [value_plain (d:=def_center) rfl rfl]
    have h := ih (P/T)
    simp [body_center,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,getEvent,divmodOf,centerCode,out,h,Nat.succ_eq_add_one]
    by_cases ht : (centerCode (P/T) T M B H k).2.2=1 <;>
      by_cases hx:M<2*(P%T) <;> by_cases hy:H<M-P%T <;> by_cases hz:H<P%T <;>
      simp only [ht,hx,hy,hz,if_true,if_false,if_pos,if_neg] <;> simp [ht]

def groupCode (P d T M H B N : Nat) : Nat :=
  if d=0 then 1 else
  let z:=centerCode P T M B H (d+1)
  if z.2.2=0 then 1 else
  if z.2.1<z.1 then if N%(z.1-z.2.1)=0 then 0 else 1 else 0

theorem groupValue (P d T M H B N : Nat) :
  program.value 15 [.nat P,.nat d,.nat T,.nat M,.nat H,.nat B,.nat N] =
  some (.nat (groupCode P d T M H B N)) := by
  rw [value_plain (d:=def_group) rfl rfl]
  simp [body_group,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,getEvent,divmodOf,groupCode,centerValue,out]
  by_cases hd:d=0 <;> by_cases hflag:(centerCode P T M B H (d+1)).2.2=0 <;>
    by_cases hpos:(centerCode P T M B H (d+1)).2.1<(centerCode P T M B H (d+1)).1 <;>
    by_cases hrem:N%((centerCode P T M B H (d+1)).1-(centerCode P T M B H (d+1)).2.1)=0 <;> simp only [hd,hflag,hpos,hrem,if_true,if_false,if_pos,if_neg]

theorem groupNondiv (P d T M H B N : Nat) (hd:d>0)
    (hflag:(centerCode P T M B H (d+1)).2.2≠0)
    (h:program.value 15 [.nat P,.nat d,.nat T,.nat M,.nat H,.nat B,.nat N]=some (.nat 1)) :
    let z:=centerCode P T M B H (d+1)
    z.2.1<z.1 ∧ N%(z.1-z.2.1)≠0 := by
  rw [groupValue] at h
  have h0:d≠0:=by omega
  simp only [groupCode,h0,if_false,hflag,Option.some.injEq,Value.nat.injEq] at h
  split at h <;> simp_all

#print axioms centerValue
#print axioms groupValue
#print axioms groupNondiv
end LoomE4.Poly682
