import Concrete
namespace PolyMath
open EuclidPrime SubsetDegrees

def listedProduct : List (List Nat) → List Nat
  | [] => [1]
  | a::as => mul a (listedProduct as)

theorem listedProduct_mk {p:Nat} (hp:PrimeInverse.Prime p) (fs:List (List Nat)) :
    SubsetDegrees.prod (domain hp) (fs.map (mk p))=mk p (listedProduct fs) := by
  induction fs with
  | nil=>rfl
  | cons a as ih =>
    change mulQ (mk p a) (SubsetDegrees.prod (domain hp) (as.map (mk p)))=mk p (mul a (listedProduct as))
    rw [ih,mul_mk]

/-- Concrete coefficient-polynomial Euclid lemma, modulo every prime. -/
theorem prime_divides_product {p:Nat} (hp:PrimeInverse.Prime p) {a b c:P p}
    (ha:EuclidPrime.Irred (euclid hp) a)
    (h:EuclidPrime.Dvd (euclid hp) a (mulQ b c)) :
    EuclidPrime.Dvd (euclid hp) a b ∨ EuclidPrime.Dvd (euclid hp) a c :=
  irreducible_prime (euclid hp) ha h

/-- The least theorem needed: every monic divisor of a monic polynomial
    presented as a product of monic irreducibles has degree in the subset
    sums of the LISTED PLACES. No irreducible factor uniqueness assumed. -/
theorem factor_degrees_mod_prime {p:Nat} (hp:PrimeInverse.Prime p)
    (f g:List Nat) (fs:List (List Nat))
    (hf:Monic p f) (hg:Monic p g)
    (hprod:Congruent p f (listedProduct fs))
    (hfs:∀a∈fs,Monic p a ∧ EuclidPrime.Irred (euclid hp) (mk p a))
    (hD:Factor p f g) :
    Chosen (fs.map fun a=>degQ (mk p a)) (degQ (mk p g)) := by
  obtain ⟨h,hh⟩:=hD
  have hmul : Congruent p f (mul g h) := congruent_trans hh (mul_comm p h g)
  have hm : Monic p h := monic_quotient hp.1 hg (monic_congr hmul hf)
  have he : SubsetDegrees.prod (domain hp) (fs.map (mk p))=mulQ (mk p g) (mk p h) := by
    rw [listedProduct_mk,mul_mk]
    exact mk_eq.mpr (congruent_trans (congruent_symm hprod) hmul)
  have hfs' : ∀a∈fs.map (mk p), (domain hp).monic a ∧ EuclidPrime.Irred (domain hp).R a := by
    intro a ha
    rcases List.mem_map.mp ha with ⟨b,hb,rfl⟩
    exact ⟨(monic_mk b).mpr (hfs b hb).1,(hfs b hb).2⟩
  have hs := degree_of_divisor (domain hp) (fs.map (mk p)) (mk p g) (mk p h)
    hfs' ((monic_mk g).mpr hg) ((monic_mk h).mpr hm) he
  rw [List.map_map] at hs
  exact hs

#print axioms factor_degrees_mod_prime
#print axioms prime_divides_product
end PolyMath
