import Init
namespace Quadratic678
def gap (X Y r : Nat) : Prop := X<Y ∨ Y+r*r<X ∧ X<Y+(r+1)*(r+1)
theorem noSquare (X Y r m : Nat) (h : gap X Y r) : X ≠ Y+m*m := by
  intro he
  rcases h with h|⟨hl,hu⟩
  · omega
  · by_cases hmr:m≤r
    · have hmul := Nat.mul_le_mul hmr hmr
      omega
    · have hmr' : r+1≤m := by omega
      have hmul := Nat.mul_le_mul hmr' hmr'
      omega

theorem discriminantIdentity (a b c d : Nat) (x : Int)
    (h : x*x+((a:Int)-b)*x+((c:Int)-d)=0) :
    ((a*a+b*b+4*d : Nat):Int) =
    ((2*(a*b)+4*c : Nat):Int) + (2*x+((a:Int)-b))*(2*x+((a:Int)-b)) := by
  simp only [Int.natCast_add,Int.natCast_mul,Int.reduceOfNat]
  grind

theorem noIntegerRoot (a b c d r : Nat)
    (h:gap (a*a+b*b+4*d) (2*(a*b)+4*c) r) (x:Int) :
    x*x+((a:Int)-b)*x+((c:Int)-d) ≠ 0 := by
  intro he
  have hs := discriminantIdentity a b c d x he
  let t := 2*x+((a:Int)-b)
  change (↑(a*a+b*b+4*d):Int) = ↑(2*(a*b)+4*c)+t*t at hs
  have hz:0≤t*t := by
    by_cases h0:0≤t
    · exact Int.mul_nonneg h0 h0
    · exact Int.mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)
  have hcast := Int.eq_natAbs_of_nonneg hz
  rw [Int.natAbs_mul] at hcast
  rw [hcast] at hs
  have hn : a*a+b*b+4*d=2*(a*b)+4*c+t.natAbs*t.natAbs := by
    omega
  exact noSquare _ _ r _ h hn

theorem noReducedRationalRoot (a b c d r : Nat)
    (h:gap (a*a+b*b+4*d) (2*(a*b)+4*c) r)
    (num:Int) (den:Nat) (hd:0<den) (hc:Nat.Coprime den num.natAbs) :
    num*num+((a:Int)-b)*num*den+((c:Int)-d)*den*den ≠ 0 := by
  intro hr
  have hdiv : (den:Int) ∣ num*num := by
    refine ⟨-(((a:Int)-b)*num+((c:Int)-d)*den),?_⟩
    grind
  have hnat : den ∣ num.natAbs*num.natAbs := by
    simpa [Int.natAbs_mul] using (Int.natAbs_dvd_natAbs.mpr hdiv)
  have hv := hc.dvd_of_dvd_mul_right hnat
  have hone : den=1 := by
    unfold Nat.Coprime at hc
    rwa [Nat.gcd_eq_left hv] at hc
  subst den
  apply noIntegerRoot a b c d r h num
  simpa using hr

#print axioms noSquare
#print axioms discriminantIdentity
#print axioms noIntegerRoot
#print axioms noReducedRationalRoot
end Quadratic678
