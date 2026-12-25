import Height685
import Point682
namespace Poly685.Height
open LoomE3.ShelfPrime.Roots680

theorem pow_le_base (a b:Int)(h0:0≤a)(hab:a≤b)(n:Nat):a^n≤b^n:=by
 induction n with
 | zero=>simp
 | succ n ih=>
   rw [Int.pow_succ,Int.pow_succ]
   have h1:=Int.mul_le_mul_of_nonneg_right ih h0
   have h2 : b^n*a≤b^n*b := Int.mul_le_mul_of_nonneg_left hab (Int.pow_nonneg (show 0≤b by omega))
   exact Int.le_trans h1 h2

/-- A coarse coefficient bound from consecutive integer evaluation points.
Works without complex numbers; the factor-product premise is pointwise
ordinary evaluation identity. It is not the tighter existing checker H. -/
theorem coarse_factor_height (D c:Int)(hD:0≤D)(fcoeff cs:List Int)(h:(cs.length)≤fcoeff.length)
 (hf:Poly682.Point.Bounded D fcoeff)(g:Int→Int)
 (hprod:∀ t:Int,t^fcoeff.length+Poly682.Point.eval t fcoeff=eval t (c::cs)*g t):
 Bounded (height (2*D+1) (2*((2*D+1+(fcoeff.length:Int))^fcoeff.length)) cs.length) (c::cs):=by
 let a:=2*D+1
 let V:=2*((a+(fcoeff.length:Int))^fcoeff.length)
 have ha:0<a:=by dsimp [a];omega
 have hV:0≤V:=Int.mul_nonneg (by decide) (Int.pow_nonneg (by dsimp [a];omega))
 let F:Int→Int:=fun t=>t^fcoeff.length+Poly682.Point.eval t fcoeff
 apply conditional_factor_height a c V cs F g (by omega) hV
 · intro i hi
   have hB:0<a+(i:Int):=by omega
   have hsmall:2*D<a+(i:Int):=by dsimp [a];omega
   have hhalf:=Poly682.Point.halfBound (a+i) D hB hD hsmall fcoeff hf
   have hp:=pow_le_base (a+(i:Int)) (a+(fcoeff.length:Int)) (by omega) (by omega) fcoeff.length
   have hpos:0<(a+(i:Int))^fcoeff.length:=Int.pow_pos hB
   unfold Within F V
   omega
 · intro i hi
   have hB:0<a+(i:Int):=by omega
   have hsmall:2*D<a+(i:Int):=by dsimp [a];omega
   have hhalf:=Poly682.Point.halfBound (a+i) D hB hD hsmall fcoeff hf
   have hpos:0<(a+(i:Int))^fcoeff.length:=Int.pow_pos hB
   unfold F
   omega
 · intro i hi
   exact hprod (a+i)
#print axioms coarse_factor_height
end Poly685.Height
