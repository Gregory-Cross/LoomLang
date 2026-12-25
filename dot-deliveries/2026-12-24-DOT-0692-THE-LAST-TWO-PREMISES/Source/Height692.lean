import Final689
import HeightJoin685
namespace LoomE4.Poly682.Height692
open LoomE4.Poly682.Final LoomE4.Poly682.Main LoomE4.Poly682.Packed LoomE4.Poly682.Subsets
open LoomE4.Poly682.Arithmetic LoomE4.Poly682.Appearance689 LoomE4.Poly682
open Poly685.Height
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

def coarseH (A n:Nat):Int :=
  height (2*(A:Int)+1) (2*(2*(A:Int)+1+(n:Int))^n) (n/2)

theorem fcoeff_bound (P Q T k A:Nat)(hp:∀ c∈lower P T k,c≤A)
    (hq:∀ c∈lower Q T k,c≤A):Bounded A (fcoeff P Q T k):=by
 induction k generalizing P Q with
 | zero=>simp [fcoeff,Bounded]
 | succ k ih=>
   have h1:=hp (P%T) (by simp [lower])
   have h2:=hq (Q%T) (by simp [lower])
   have htail:=ih (P/T) (Q/T) (fun c hc=>hp c (by simp [lower,hc])) (fun c hc=>hq c (by simp [lower,hc]))
   intro c hc
   simp only [fcoeff,List.mem_cons] at hc
   rcases hc with rfl|hc
   · constructor <;> omega
   · exact htail _ hc

theorem source_coeffs_bound (n p a Fp Fm:Nat):Bounded (sourceA n p a Fp Fm)
    (fcoeff Fp Fm (sourceT n p a) (n+1)):=by
 obtain ⟨_,hp,hq⟩:=maxDigBound Fp Fm (sourceT n p a) 1 (n+1)
 exact fcoeff_bound _ _ _ _ _ hp hq

theorem monic_split (P Q T M n:Nat)(hT:1<T)
    (hp:digitsCode P T M 1 n=1)(hq:digitsCode Q T M 0 n=1):
    fcoeff P Q T (n+1)=fcoeff P Q T n++[1]:=by
 induction n generalizing P Q with
 | zero=>
   have hp':P=1:=by by_cases h:P=1 <;> simp_all [digitsCode]
   have hq':Q=0:=by by_cases h:Q=0 <;> simp_all [digitsCode]
   simp [fcoeff,hp',hq',Nat.mod_eq_of_lt hT]
 | succ n ih=>
   by_cases hP:P%T<M <;> by_cases hQ:Q%T<M
   · have hp':digitsCode (P/T) T M 1 n=1:=by simpa [digitsCode,hP] using hp
     have hq':digitsCode (Q/T) T M 0 n=1:=by simpa [digitsCode,hQ] using hq
     simpa [fcoeff] using congrArg (fun l=>(((P%T:Nat):Int)-((Q%T:Nat):Int))::l) (ih _ _ hp' hq')
   · simp [digitsCode,hQ] at hq
   · simp [digitsCode,hP] at hp
   · simp [digitsCode,hP] at hp

theorem eval_high_append (B:Int)(xs:List Int)(c:Int):
    LoomE3.ShelfPrime.Roots680.eval B (xs++[c]) =
      LoomE3.ShelfPrime.Roots680.eval B xs*B+c:=by
 induction xs with
 | nil=>simp [LoomE3.ShelfPrime.Roots680.eval]
 | cons x xs ih=>
   simp [LoomE3.ShelfPrime.Roots680.eval,ih,Int.pow_succ,Int.add_mul,Int.mul_assoc]
   omega

theorem eval_reverse (B:Int)(xs:List Int):
    LoomE3.ShelfPrime.Roots680.eval B xs.reverse=evalI B xs:=by
 induction xs with
 | nil=>rfl
 | cons c xs ih=>simp [List.reverse_cons,eval_high_append,evalI,ih,Int.mul_comm,Int.add_comm]

theorem eval_low_point (B:Int)(xs:List Int):Poly682.Point.eval B xs=evalI B xs:=by
 induction xs with
 | nil=>rfl
 | cons c xs ih=>simp [Poly682.Point.eval,evalI,ih]

theorem eval_append (B:Int)(xs ys:List Int):
    evalI B (xs++ys)=evalI B xs+B^xs.length*evalI B ys:=by
 induction xs with
 | nil=>simp [evalI]
 | cons c xs ih=>simp [evalI,ih,Int.pow_succ,Int.mul_add,Int.mul_assoc,Int.mul_comm,Int.mul_left_comm];omega

/-- A slightly looser closed expression using degree d≤n/2 instead of the actual d.
This helper avoids complex roots and does not change the existing checker. -/
theorem height_mono (a V:Int)(d e:Nat)(ha:0≤a)(hV:0≤V)(h:d≤e):
    height a V d≤height a V e:=by
 induction d generalizing a V e with
 | zero=>
   cases e with
   | zero=>simp [height]
   | succ e=>
     have h0:=height_nonneg (a+1) (2*V) e (by omega) (by omega)
     simp [height]
     have :=Int.mul_nonneg (show 0≤a+1 by omega) h0
     omega
 | succ d ih=>
   cases e with
   | zero=>omega
   | succ e=>
     simp [height]
     have ht:=ih (a+1) (2*V) e (by omega) (by omega) (by omega)
     have :=Int.mul_le_mul_of_nonneg_left ht (show 0≤a+1 by omega)
     omega

/-- Source numerical coefficient height, but under a replacement coarse H formula.
This does not prove the current tighter H and is not a theorem about a modified evaluator. -/
theorem source_coarse_height (n p a Fp Fm:Nat)(gs:List (Nat×Nat))
    (hm:mainFacts n p a Fp Fm (gs.map fval))
    (q r:List Int)(hf:Factors (fcoeff Fp Fm (sourceT n p a) (n+1)) q r)
    (hsmall: q.length-1≤n/2):
    Bounded (coarseH (sourceA n p a Fp Fm) n) q:=by
 let A:=sourceA n p a Fp Fm
 let T:=sourceT n p a
 let M:=sourceM p a
 have hp:2≤p:=hm.2.1
 have ha:0<a:=hm.2.2.1
 have hM:1<M:=Nat.one_lt_pow (by omega) (by omega)
 have hT:1<T:=by
   have h1:M≤M*M:=by simpa using Nat.mul_le_mul_left M (show 1≤M by omega)
   have h2:M*M≤(n+1)*(M*M):=by simpa using Nat.mul_le_mul_right (M*M) (show 1≤n+1 by omega)
   have hh:T=(n+1)*(M*M)+1:=rfl
   omega
 have hsplit:=monic_split Fp Fm T M n hT hm.2.2.2.2.2.1 hm.2.2.2.2.2.2.1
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

#print axioms fcoeff_bound
#print axioms source_coeffs_bound
#print axioms monic_split
#print axioms height_mono
#print axioms source_coarse_height
end LoomE4.Poly682.Height692
