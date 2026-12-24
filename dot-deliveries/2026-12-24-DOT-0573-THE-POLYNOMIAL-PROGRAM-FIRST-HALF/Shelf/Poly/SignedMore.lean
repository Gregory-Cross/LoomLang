import Shelf.Poly.Signed
import Shelf.Poly.Ladder
import Shelf.Reading
namespace LoomE3.Poly12
open Generated
set_option maxRecDepth 10000
set_option maxHeartbeats 12000000
def zorder (i j : Int) : Value :=
  .case order (if i < j then 0 else if i = j then 1 else 2) .empty
theorem cmpVal (a b : ZRow) : program.value 3 [zval a,zval b] = some (zorder (zint a) (zint b)) := by
  cases a with
  | pos a =>
    cases b with
    | pos b =>
      rw [cmp_value,body_cmp]
      simp [zval,ev,evArms,evElse,primEvent]
      change orderOf a b = zorder ((a : Int)) ((b : Int))
      unfold orderOf zorder
      by_cases h:a<b
      · rw [if_pos h,if_pos (show (a : Int) < (b : Int) by omega)]
      · rw [if_neg h,if_neg (show ¬ (a : Int) < (b : Int) by omega)]
        by_cases e:a=b
        · rw [if_pos e,if_pos (show (a : Int) = (b : Int) by omega)]
        · rw [if_neg e,if_neg (show ¬ (a : Int) = (b : Int) by omega)]
    | neg b =>
      rw [cmp_value,body_cmp]
      simp [zval,ev,evArms,evElse]
      change Value.case order 2 .empty = zorder ((a : Int)) (-((b : Int)+1))
      unfold zorder
      rw [if_neg (show ¬ (a : Int) < -((b : Int)+1) by omega),
          if_neg (show ¬ (a : Int) = -((b : Int)+1) by omega)]
  | neg a =>
    cases b with
    | pos b =>
      rw [cmp_value,body_cmp]
      simp [zval,ev,evArms,evElse]
      change Value.case order 0 .empty = zorder (-((a : Int)+1)) ((b : Int))
      unfold zorder
      rw [if_pos (show -((a : Int)+1) < (b : Int) by omega)]
    | neg b =>
      rw [cmp_value,body_cmp]
      simp [zval,ev,evArms,evElse,primEvent]
      change orderOf b a = zorder (-((a : Int)+1)) (-((b : Int)+1))
      unfold orderOf zorder
      by_cases h:b<a
      · rw [if_pos h,if_pos (show -((a : Int)+1) < -((b : Int)+1) by omega)]
      · rw [if_neg h,if_neg (show ¬ -((a : Int)+1) < -((b : Int)+1) by omega)]
        by_cases e:b=a
        · rw [if_pos e,if_pos (show -((a : Int)+1) = -((b : Int)+1) by omega)]
        · rw [if_neg e,if_neg (show ¬ -((a : Int)+1) = -((b : Int)+1) by omega)]
theorem cmpIntVal (i j : Int) : program.value 3 [z i,z j] = some (zorder i j) := by
  simp [z,cmpVal]
def zmulmix (x y : Nat) : ZRow := if x=0 then .pos 0 else .neg (x*(y+1)-1)
def zmul : ZRow → ZRow → ZRow
  | .pos x,.pos y => .pos (x*y)
  | .pos x,.neg y => zmulmix x y
  | .neg x,.pos y => zmulmix y x
  | .neg x,.neg y => .pos ((x+1)*(y+1))
theorem zmulmix_math (x y : Nat) : zint (zmulmix x y) = Int.ofNat x * -(Int.ofNat y+1) := by
  unfold zmulmix
  split
  · simp_all [zint]
  · rename_i hx
    have h : 1 ≤ x*(y+1) := Nat.one_le_iff_ne_zero.mpr (Nat.mul_ne_zero hx (by omega))
    change -(Int.ofNat (x*(y+1)-1) + 1) = Int.ofNat x * -(Int.ofNat y+1)
    have hcast : Int.ofNat (x*(y+1)-1) + 1 = Int.ofNat (x*(y+1)) := by
      change ((x*(y+1)-1 : Nat) : Int) + ((1 : Nat) : Int) = _
      rw [← Int.natCast_add]
      congr 1
      omega
    rw [hcast,Int.mul_neg]
    simp
theorem zmul_math (a b : ZRow) : zint (zmul a b) = zint a * zint b := by
  cases a <;> cases b <;> simp only [zmul,zmulmix_math] <;> simp [zint,Int.mul_comm,Int.natCast_mul,Int.natCast_add,Int.neg_mul_neg]
theorem mulmixVal (x y : Nat) : program.value 6 [.nat x,.nat y] = some (zval (zmulmix x y)) := by
  rw [mulmix_value,body_mulmix]
  read
  simp only [cmp_nat,nmulVal,add_nat,sub_nat]
  by_cases h:x=0 <;> simp [h,zmulmix,zval,ev,evArms,evs,nmulVal,add_nat,sub_nat]
theorem mulVal (a b : ZRow) : program.value 7 [zval a,zval b] = some (zval (zmul a b)) := by
  cases a <;> cases b <;> rw [mul_value,body_mul] <;>
    simp [zval,zmul,ev,evArms,evElse,evs,nmulVal,mulmixVal,add_nat]
theorem mulIntVal (i j : Int) : program.value 7 [z i,z j] = some (z (i*j)) := by
  have h : zint (zmul (ofInt i) (ofInt j))=i*j := by simp [zmul_math]
  rw [z,z,mulVal,← h,z,ofInt_zint]
#print axioms cmpIntVal
#print axioms mulIntVal
end LoomE3.Poly12
