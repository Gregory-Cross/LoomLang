import PolyArithmetic682
import PolyTrial682
import PolyCenter682
import PolySubsets685
namespace LoomE4.Poly682.Guards
open LoomE4.Poly682 LoomE4.Poly682.Arithmetic
set_option maxRecDepth 100000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false

def ord (x y : Nat) : Nat := if x<y then 0 else if x=y then 1 else 2
/-- Single-arm order branch with a default, actual source semantics; branch payload is empty. -/
def branch (j : Nat) (x y : Value) (a b : Option Value) : Option Value :=
  match x,y with
  | .nat x,.nat y => if j=ord x y then a else b
  | _,_ => some .none

theorem ev_branch {call : Nat→List Value→Option Value} {env : List Value}
    {s s' : Site} {l r a b : Expr} {j : Nat} :
    ev call env (.caseOf s (.prim s' .compare l r) ⟨"order",3⟩ [(j,a)] (some b)) =
    (ev call env l).bind fun x => (ev call env r).bind fun y =>
      branch j x y (ev call (.tuple [] :: env) a) (ev call env b) := by
  rw [ev,ev]
  cases h1:ev call env l <;> cases h2:ev call env r <;> try rfl
  rename_i x y
  cases x <;> cases y <;> try rfl

@[simp] theorem ord0 (x y:Nat) : 0=ord x y ↔ x<y := ai0 x y
@[simp] theorem ord1 (x y:Nat) : 1=ord x y ↔ x=y := ai1 x y
@[simp] theorem ord2 (x y:Nat) : 2=ord x y ↔ y<x := ai2 x y
@[simp] theorem branch_nat (j x y:Nat) (a b:Option Value) :
  branch j (.nat x) (.nat y) a b = if j=ord x y then a else b := rfl
@[simp] theorem guard_value (o y:Option Value) :
  (o.bind fun x => branch 1 x (.nat 1) y (some (.nat 0)))=some (.nat 1) ↔
   o=some (.nat 1) ∧ y=some (.nat 1) := by
  cases o with
  | none => simp
  | some x =>
    cases x <;> simp [branch,ord,Value.none,option]
    rename_i x
    by_cases h:x=1 <;> simp [h]
@[simp] theorem self_guard (x:Value) (a:Option Value) :
  branch 1 x x a (some (.nat 0))=some (.nat 1) ↔ (∃ n,x=.nat n) ∧ a=some (.nat 1) := by
  cases x <;> simp [branch,ord,Value.none,option]
@[simp] theorem nat1_ne_none : (Value.none)≠.nat 1 := by simp [Value.none]

theorem max2Value (x y:Nat) :
  program.value 2 [.nat x,.nat y]=some (.nat (max x y)) := by
  rw [value_plain (d:=def_max2) rfl rfl]
  by_cases h:x<y
  · have hh:x≤y:=by omega
    simp [body_max2,ev_branch,ev,ord,branch,h,Nat.max_eq_right hh]
  · have hh:y≤x:=by omega
    simp [body_max2,ev_branch,ev,ord,branch,h,Nat.max_eq_left hh,az]

def maxDigCode (x y T a:Nat) : Nat→Nat
  | 0 => a
  | k+1 => maxDigCode (x/T) (y/T) T (max a (max (x%T) (y%T))) k

theorem maxDigValue (x y k T a : Nat) :
  program.value 3 [.nat x,.nat y,.nat k,.nat T,.nat a]=some (.nat (maxDigCode x y T a k)) := by
  induction k generalizing x y a with
  | zero =>
    rw [value_plain (d:=def_maxDig) rfl rfl]
    simp [body_maxDig,ev_branch,ev,evs,ord,branch,maxDigCode]
  | succ k ih =>
    rw [value_plain (d:=def_maxDig) rfl rfl]
    simp [body_maxDig,ev_branch,ev,evs,ord,branch,getEvent,divmodOf,primEvent,maxDigCode,max2Value,ih]

theorem primeTrial (p j:Nat) (hj:0<j)
  (h:program.value 6 [.nat p,.nat j]=some (.nat 1)) :
  ∀ d:Nat, j≤d → d*d≤p → p%d≠0 := by
  intro d hd hd2
  have hj2 : j*j≤p := Nat.le_trans (Nat.mul_le_mul hd hd) hd2
  have hn:¬p<j*j := by omega
  by_cases he:p%j=0
  · rw [value_plain (d:=def_prime) rfl rfl] at h
    simp [body_prime,ev_branch,ev,evs,branch,ord,primEvent,divmodOf,getEvent,hn,he,az,orderOf,order,Value.empty,evArms,evElse] at h
  · have hnxt:program.value 6 [.nat p,.nat (j+1)]=some (.nat 1) := by
      rw [value_plain (d:=def_prime) rfl rfl] at h
      simpa [body_prime,ev_branch,ev,evs,branch,ord,primEvent,divmodOf,getEvent,hn,he,az,orderOf,order,Value.empty,evArms,evElse] using h
    by_cases hde:d=j
    · simpa [hde] using he
    · exact primeTrial p (j+1) (by omega) hnxt d (by omega) hd2
termination_by p+1-j
decreasing_by
  have hjle:j≤p := Nat.le_trans (by have := Nat.mul_le_mul_left j (show 1≤j by omega); simpa using this) hj2
  omega

#print axioms ev_branch
#print axioms guard_value
#print axioms self_guard
#print axioms max2Value
#print axioms maxDigValue
#print axioms primeTrial
end LoomE4.Poly682.Guards
