import Shelf.Poly.ModNat
namespace LoomE3.Poly12
open Generated
set_option linter.unusedSimpArgs false

/-- For all values, including p=0 or noncanonical residues, own exact expression equations. -/
theorem rawModAdd (a b p : Value) :
    program.value 32 [a,b,p] =
      let s := (primEvent .add a b).2
      cmp s p (some s) (some (primEvent .sub s p).2) (some (primEvent .sub s p).2) := by
  rw [f_addmod_value,body_f_addmod]; read

theorem rawModSub (a b p : Value) :
    program.value 33 [a,b,p] =
      cmp a b (some (primEvent .sub (primEvent .add a p).2 b).2)
        (some (primEvent .sub a b).2) (some (primEvent .sub a b).2) := by
  rw [f_submod_value,body_f_submod];read

theorem rawModMul (a b p : Value) :
    program.value 34 [a,b,p] =
      let r := (program.value 34 [a,(primEvent .sub b (.nat 1)).2,p]).bind fun w => program.value 32 [a,w,p]
      cmp b (.nat 0) r (some (.nat 0)) r := by
  rw [f_mmul_value,body_f_mmul];read
  cases program.value 34 [a,(primEvent .sub b (.nat 1)).2,p] <;> rfl

theorem rawZeros (k : Value) :
    program.value 30 [k] =
      let r := (program.value 30 [(primEvent .sub k (.nat 1)).2]).bind fun w => some (.tuple [.nat 0,w])
      cmp k (.nat 0) r (some .empty) r := by
  rw [f_zeros_value,body_f_zeros];read
  cases program.value 30 [(primEvent .sub k (.nat 1)).2] <;> rfl

theorem zeroMulAny (a p : Value) : program.value 34 [a,.nat 0,p] = some (.nat 0) := by rw [rawModMul]; rfl

theorem malformedMulAny (a b p : Value) (h : ¬ ∃ n, b = .nat n) :
    program.value 34 [a,b,p] = some .none := by rw [rawModMul]; cases b <;> simp_all [cmp]
end LoomE3.Poly12
