import PackedColour
import PlainColour
namespace LoomE4
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
def eq626 (a b : Value) : Bool := match a,b with | .nat x,.nat y => x==y | _,_ => false
def lt626 (a b : Value) : Bool := match a,b with | .nat x,.nat y => x<y | _,_ => false
def flag626 (b : Bool) : Value := .nat (if b then 1 else 0)
theorem packed_eq (a b : Value) :
  PackedColour.program.value 0 [(primEvent .compare a b).2]=some (flag626 (eq626 a b)) := by
  rw [PackedColour.val_eqResult,PackedColour.rules_eqResult]
  cases a <;> cases b <;> simp [primEvent,orderOf,order,firstMatch,fitHead,Pattern.fit,Value.none,Value.empty,option,eq626,flag626,ev]
  rename_i a b
  by_cases h:a=b
  · subst b; simp [ev]
  · have hb : (a==b)=false := by simpa [beq_iff_eq] using h
    by_cases hl:a<b <;> simp [hl,h,hb,ev]
theorem packed_lt (a b : Value) :
  PackedColour.program.value 1 [(primEvent .compare a b).2]=some (flag626 (lt626 a b)) := by
  rw [PackedColour.val_ltResult,PackedColour.rules_ltResult]
  cases a <;> cases b <;> simp [primEvent,orderOf,order,firstMatch,fitHead,Pattern.fit,Value.none,Value.empty,option,lt626,flag626,ev]
  rename_i a b
  by_cases h:a=b
  · subst b; simp [ev]
  · by_cases hl:a<b <;> simp [hl,h,ev]
theorem plain_eq (a b : Value) :
  PlainColour.program.value 0 [(primEvent .compare a b).2]=some (flag626 (eq626 a b)) := by
  rw [PlainColour.val_eqResult,PlainColour.rules_eqResult]
  cases a <;> cases b <;> simp [primEvent,orderOf,order,firstMatch,fitHead,Pattern.fit,Value.none,Value.empty,option,eq626,flag626,ev]
  rename_i a b
  by_cases h:a=b
  · subst b; simp [ev]
  · have hb : (a==b)=false := by simpa [beq_iff_eq] using h
    by_cases hl:a<b <;> simp [hl,h,hb,ev]
theorem plain_lt (a b : Value) :
  PlainColour.program.value 1 [(primEvent .compare a b).2]=some (flag626 (lt626 a b)) := by
  rw [PlainColour.val_ltResult,PlainColour.rules_ltResult]
  cases a <;> cases b <;> simp [primEvent,orderOf,order,firstMatch,fitHead,Pattern.fit,Value.none,Value.empty,option,lt626,flag626,ev]
  rename_i a b
  by_cases h:a=b
  · subst b; simp [ev]
  · by_cases hl:a<b <;> simp [hl,h,ev]
theorem packed_edge (g : Value) (i j : Nat) :
  PackedColour.program.value 2 [g,.nat i,.nat j] =
    some ((primEvent .band ((primEvent .shr (getEvent g (.nat i)).2 (.nat j)).2) (.nat 1)).2) := by
  rw [PackedColour.val_edge,PackedColour.body_edge]; rfl
theorem plain_edge (g : Value) (i j : Nat) :
  PlainColour.program.value 2 [g,.nat i,.nat j] =
    some ((getEvent (getEvent g (.nat i)).2 (.nat j)).2) := by
  rw [PlainColour.val_edge,PlainColour.body_edge];rfl
#print axioms packed_eq
#print axioms packed_lt
#print axioms plain_eq
#print axioms plain_lt
#print axioms packed_edge
#print axioms plain_edge
end LoomE4
