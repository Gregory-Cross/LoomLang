import Shelf.Poly.Program
import Shelf.Reading
namespace LoomE3.Poly12
open Generated
set_option maxRecDepth 10000
set_option maxHeartbeats 12000000

inductive ZRow where
  | pos : Nat → ZRow
  | neg : Nat → ZRow
  deriving DecidableEq
def zval : ZRow → Value
  | .pos n => .case ⟨"zrow",2⟩ 0 (.nat n)
  | .neg n => .case ⟨"zrow",2⟩ 1 (.nat n)
def zint : ZRow → Int
  | .pos n => Int.ofNat n
  | .neg n => - (Int.ofNat n + 1)
def zsize : ZRow → Nat
  | .pos n => n
  | .neg n => n+1
def zmixed (x y : Nat) : ZRow := if x ≤ y then .neg (y-x) else .pos (x-y-1)
def zadd : ZRow → ZRow → ZRow
  | .pos x, .pos y => .pos (x+y)
  | .pos x, .neg y => zmixed x y
  | .neg x, .pos y => zmixed y x
  | .neg x, .neg y => .neg (x+y+1)

theorem zsize_math (a : ZRow) : Int.ofNat (zsize a) = if 0 ≤ zint a then zint a else -zint a := by
  cases a <;> simp [zsize,zint] <;> omega

theorem zmixed_math (x y : Nat) : zint (zmixed x y) = Int.ofNat x - (Int.ofNat y+1) := by
  unfold zmixed
  split <;> simp [zint] <;> omega

theorem zadd_math (a b : ZRow) : zint (zadd a b) = zint a + zint b := by
  cases a <;> cases b <;> simp only [zadd,zmixed_math] <;> simp [zint] <;> omega

theorem sizeVal (a : ZRow) : program.value 0 [zval a] = some (.nat (zsize a)) := by
  cases a <;> rw [size_value,body_size] <;> simp [zval,zsize,ev,evArms,evElse,evs,add_nat]

theorem mixedVal (x y : Nat) : program.value 1 [.nat x,.nat y] = some (zval (zmixed x y)) := by
  rw [mixed_value,body_mixed]
  read
  simp only [cmp_nat]
  by_cases h : x < y
  · simp [h,zmixed,Nat.le_of_lt h,zval,ev,evArms,evs,sub_nat]
  · by_cases k : x = y
    · subst y; simp [zmixed,zval,ev,evArms,evs,sub_nat]
    · have hh : ¬ x ≤ y := by omega
      simp [h,k,hh,zmixed,zval,ev,evArms,evs,sub_nat]

theorem addVal (a b : ZRow) : program.value 2 [zval a,zval b] = some (zval (zadd a b)) := by
  cases a <;> cases b <;> rw [add_value,body_add] <;>
    simp [zval,zadd,ev,evArms,evElse,evs,add_nat,mixedVal]

def ofInt : Int → ZRow
  | .ofNat n => .pos n
  | .negSucc n => .neg n

def z (i : Int) : Value := zval (ofInt i)

@[simp] theorem zint_ofInt (i : Int) : zint (ofInt i) = i := by
  cases i <;> rfl

@[simp] theorem ofInt_zint (a : ZRow) : ofInt (zint a) = a := by
  cases a <;> rfl

theorem addIntVal (i j : Int) : program.value 2 [z i,z j] = some (z (i+j)) := by
  have h : zint (zadd (ofInt i) (ofInt j))=i+j := by simp [zadd_math]
  rw [z,z,addVal,← h,z,ofInt_zint]

theorem sizeIntVal (i : Int) : program.value 0 [z i] = some (.nat i.natAbs) := by
  cases i <;> simp [z,ofInt,sizeVal,zsize,Int.natAbs]

end LoomE3.Poly12
