import Shelf.Poly.Signed
import Shelf.Poly.NatRemainder
import Shelf.Reading
namespace LoomE3.Poly12
open Generated
set_option maxRecDepth 10000
set_option maxHeartbeats 12000000

def remZ (a : ZRow) (p : Nat) : Nat :=
  match a with
  | .pos n => n%p
  | .neg n => if (n+1)%p=0 then 0 else p-(n+1)%p

theorem remZVal (a : ZRow) (p : Nat) (hp:0<p) :
    program.value 23 [zval a,.nat p] = some (.nat (remZ a p)) := by
  rw [f_remint_value,body_f_remint]
  read
  simp only [sizeVal,Option.bind_some,qRemVal _ p hp]
  cases a with
  | pos a => simp [zval,zsize,remZ,ev,evArms,evElse,onCase]
  | neg a =>
    simp [zval,zsize,remZ,ev,evArms,evElse,evs,onCase,cmp_nat,sub_nat,primEvent,orderOf]
    by_cases h:(a+1)%p=0 <;> simp [h]

theorem remZ_math (a : ZRow) (p : Nat) :
    remZ a p = (zint a % (p:Int)).toNat := by
  cases a with
  | pos n => rfl
  | neg n =>
    change (if (n+1)%p=0 then 0 else p-(n+1)%p) =
      ((- ((n:Int)+1)) % (p:Int)).toNat
    rw [Int.neg_emod,← Int.natCast_add_one]
    have he : (p:Int) ∣ ((n+1:Nat):Int) ↔ (n+1)%p=0 := by
      rw [Int.dvd_iff_emod_eq_zero]
      change (↑((n+1)%p) : Int) = 0 ↔ (n+1)%p=0
      exact Int.ofNat_eq_zero
    by_cases h:(n+1)%p=0
    · rw [if_pos h,if_pos (he.mpr h)]
      rfl
    · rw [if_neg h,if_neg (fun hh => h (he.mp hh)),← Int.natCast_emod]
      change p-(n+1)%p = ((p:Int) - (↑((n+1)%p):Int)).toNat
      exact (Int.toNat_sub p ((n+1)%p)).symm
theorem remIntVal (a:Int) (p:Nat) (hp:0<p) :
    program.value 23 [z a,.nat p] = some (.nat ((a % Int.ofNat p).toNat)) := by
  rw [z,remZVal _ p hp,remZ_math,zint_ofInt]
  rfl
#print axioms remIntVal
end LoomE3.Poly12
