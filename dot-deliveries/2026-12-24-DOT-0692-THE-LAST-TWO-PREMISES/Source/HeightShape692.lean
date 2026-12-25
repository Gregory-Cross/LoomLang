import HeightNat692
namespace LoomE4.Poly682.Height692
open LoomE4.Poly682.Final LoomE4.Poly682.Main LoomE4.Poly682.Packed LoomE4.Poly682.Subsets
open LoomE4.Poly682.Arithmetic LoomE4.Poly682.Appearance689 LoomE4.Poly682
open Poly685.Height
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000
/-- Source numerical coefficient height, but under a replacement coarse H formula.
This does not prove the current tighter H and is not a theorem about a modified evaluator. -/
theorem coarse_height_from_digits (n p a Fp Fm:Nat)
    (hp:2≤p)(ha:0<a)
    (hFp:digitsCode Fp (sourceT n p a) (sourceM p a) 1 n=1)
    (hFm:digitsCode Fm (sourceT n p a) (sourceM p a) 0 n=1)
    (q r:List Int)(hf:Factors (fcoeff Fp Fm (sourceT n p a) (n+1)) q r)
    (hsmall: q.length-1≤n/2):
    Bounded (coarseH (sourceA n p a Fp Fm) n) q:=by
 let A:=sourceA n p a Fp Fm
 let T:=sourceT n p a
 let M:=sourceM p a
 have hM:1<M:=Nat.one_lt_pow (by omega) (by omega)
 have hT:1<T:=by
   have h1:M≤M*M:=by simpa using Nat.mul_le_mul_left M (show 1≤M by omega)
   have h2:M*M≤(n+1)*(M*M):=by simpa using Nat.mul_le_mul_right (M*M) (show 1≤n+1 by omega)
   have hh:T=(n+1)*(M*M)+1:=rfl
   omega
 have hsplit:=monic_split Fp Fm T M n hT hFp hFm
 let f:=fcoeff Fp Fm T n
 have hflen:f.length=n:=fcoeff_len _ _ _ _
 have hbound:Bounded A f:=by
   have hh:=source_coeffs_bound n p a Fp Fm
   change Bounded A (fcoeff Fp Fm T (n+1)) at hh
   rw [hsplit] at hh
   intro x hx;exact hh x (List.mem_append_left _ hx)
 have hq:=hf.1.1
 cases hrev:q.reverse with
 | nil=>
   have he:=congrArg List.length hrev
   simp only [List.length_reverse,List.length_nil] at he
   omega
 | cons c cs=>
   have hcs:cs.length=q.length-1:=by have he:=congrArg List.length hrev;simp at he;omega
   have hg (t:Int): t^f.length+Poly682.Point.eval t f=
       LoomE3.ShelfPrime.Roots680.eval t (c::cs)*evalI t r:=by
     rw [←hrev,eval_reverse,eval_low_point]
     have hh:=factors_eval t _ q r hf
     rw [hsplit,eval_append] at hh
     change evalI t f + t^f.length*evalI t [1] = evalI t q*evalI t r at hh
     have h1:evalI t [1]=1:=by simp [evalI]
     rw [h1,Int.mul_one,Int.add_comm] at hh
     exact hh
   have hH:=coarse_factor_height A c (by omega) f cs (by omega) hbound (fun t=>evalI t r) hg
   have hmono:=height_mono (2*(A:Int)+1) (2*(2*(A:Int)+1+(n:Int))^n) cs.length (n/2) (by omega)
     (Int.mul_nonneg (by decide) (Int.pow_nonneg (by omega))) (by omega)
   rw [←hrev,hflen] at hH
   intro x hx
   obtain ⟨hlo,hhi⟩:=hH x (List.mem_reverse.mpr hx)
   change -(height (2*(A:Int)+1) (2*(2*(A:Int)+1+(n:Int))^n) (n/2))≤x ∧ x≤height (2*(A:Int)+1) (2*(2*(A:Int)+1+(n:Int))^n) (n/2)
   omega

#print axioms coarse_height_from_digits
end LoomE4.Poly682.Height692
