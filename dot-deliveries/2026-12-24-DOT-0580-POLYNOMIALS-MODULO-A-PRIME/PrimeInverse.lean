import Init
namespace PrimeInverse
def Prime (p : Nat) : Prop := 1<p ∧ ∀ d:Nat, d∣p → d=1 ∨ d=p

/-- Integer Bezout by the natural Euclidean recursion. -/
theorem bezout (a b : Nat) : ∃ u v : Int, (a.gcd b : Int) = u*(a:Int)+v*(b:Int) := by
  by_cases h:a=0
  · subst a; exact ⟨0,1,by simp⟩
  · rcases bezout (b%a) a with ⟨u,v,hb⟩
    refine ⟨v-u*(b/a:Nat), u, ?_⟩
    rw [Nat.gcd_rec]
    have he : (b:Int)=((b%a:Nat):Int)+(a:Int)*((b/a:Nat):Int) := by
      exact_mod_cast (Nat.mod_add_div b a).symm
    rw [hb]
    rw [he]
    simp only [Int.sub_mul,Int.mul_add]
    rw [show u * ((b/a:Nat):Int) * (a:Int) = u * ((a:Int) * ((b/a:Nat):Int)) by ac_rfl]
    omega
termination_by a
decreasing_by exact Nat.mod_lt _ (by omega)

/-- Prime premise used only to force the gcd of a nonzero residue and p to 1. -/
theorem gcd_one {p a : Nat} (hp:Prime p) (ha:0<a) (hb:a<p) : a.gcd p=1 := by
  rcases hp.2 _ (Nat.gcd_dvd_right a p) with h|h
  · exact h
  · have h' : p∣a := h ▸ Nat.gcd_dvd_left a p
    have hl := Nat.le_of_dvd ha h'
    omega

theorem inverse {p a : Nat} (hp:Prime p) (ha:0<a) (hb:a<p) :
    ∃ b:Nat, b<p ∧ (a*b)%p=1 := by
  rcases bezout a p with ⟨u,v,h⟩
  rw [gcd_one hp ha hb] at h
  have hp0 : (p:Int) ≠ 0 := by
    have := hp.1; omega
  let b := (u%(p:Int)).toNat
  have hbcast : (b:Int)=u%(p:Int) := Int.toNat_of_nonneg (Int.emod_nonneg _ hp0)
  refine ⟨b, ?_, ?_⟩
  · have hlt := Int.emod_lt_of_pos u (show 0<(p:Int) by have := hp.1; omega)
    omega
  · have hm := congrArg (fun x:Int=>x%(p:Int)) h
    change (1:Int)%(p:Int) = (u*(a:Int)+v*(p:Int))%(p:Int) at hm
    rw [Int.emod_eq_of_lt (by decide : (0:Int)≤1) (by have := hp.1; omega : (1:Int)<(p:Int))] at hm
    rw [Int.add_emod,Int.mul_emod v (p:Int) (p:Int),Int.emod_self,Int.mul_zero,Int.zero_emod,Int.add_zero,Int.emod_emod] at hm
    rw [Int.mul_emod u (a:Int) (p:Int),← hbcast,Int.emod_eq_of_lt (by omega : (0:Int) ≤ (a:Int)) (by omega : (a:Int)<(p:Int))] at hm
    rw [Int.mul_comm,← Int.natCast_mul,← Int.natCast_emod] at hm
    omega

/-- Nonzero product of two nonzero residues: derived from inverse, no field axiom. -/
theorem no_zero_divisors {p a b:Nat} (hp:Prime p) (ha:0<a) (hA:a<p) (hb:0<b) (hB:b<p) :
    (a*b)%p ≠ 0 := by
  intro hz
  rcases inverse hp ha hA with ⟨u,hu,hinv⟩
  have h1 : (a*u*b)%p = b := by
    rw [Nat.mul_mod (a*u) b p,hinv,Nat.one_mul,Nat.mod_mod,Nat.mod_eq_of_lt hB]
  have h2 : (a*u*b)%p = 0 := by
    rw [show a*u*b=a*b*u by ac_rfl,Nat.mul_mod (a*b) u p,hz,Nat.zero_mul,Nat.zero_mod]
  omega
#print axioms bezout
#print axioms inverse
#print axioms no_zero_divisors
end PrimeInverse
