import Height692
namespace LoomE4.Poly682.Height692
open Poly685.Height

/-- Proposed exact natural routine for changed checker. This is a mathematical
helper, not an adopted changed E4 program. -/
def heightNat (a V:Nat):Nat→Nat
 | 0=>V
 | d+1=>(a+1)*heightNat (a+1) (2*V) d+V
def coarseNat (A n:Nat):Nat:=
  heightNat (2*A+1) (2*(2*A+1+n)^n) (n/2)
theorem heightNat_eq (a V d:Nat):(heightNat a V d:Int)=height a V d:=by
 induction d generalizing a V with
 | zero=>rfl
 | succ d ih=>
   simp [heightNat,height,ih,Int.natCast_add,Int.natCast_mul]
theorem coarseNat_eq (A n:Nat):(coarseNat A n:Int)=coarseH A n:=by
 unfold coarseNat coarseH
 rw [heightNat_eq]
 simp
#print axioms heightNat_eq
#print axioms coarseNat_eq
end LoomE4.Poly682.Height692
