import Init
namespace EuclidPrime
/-- Exactly the algebraic obligations needed by the Euclidean-divisibility proof.
    These are premises, not axioms. For polynomials they are discharged by
    formal coefficient arithmetic and division with invertible leading term. -/
structure Euclid (A : Type) where
  zero : A
  one : A
  add : A → A → A
  sub : A → A → A
  mul : A → A → A
  deg : A → Nat
  mul_comm : ∀ x y, mul x y=mul y x
  mul_assoc : ∀ x y z, mul (mul x y) z=mul x (mul y z)
  mul_one : ∀ x, mul x one=x
  mul_zero : ∀ x, mul x zero=zero
  add_zero : ∀ x, add x zero=x
  mul_add : ∀ x y z, mul x (add y z)=add (mul x y) (mul x z)
  mul_sub : ∀ x y z, mul x (sub y z)=sub (mul x y) (mul x z)
  add_sub_left : ∀ x y, sub (add x y) x=y
  division : ∀ a b, b≠zero → ∃ q r, a=add (mul b q) r ∧ (r=zero ∨ deg r<deg b)

variable {A:Type} (R:Euclid A)
def Dvd (a b:A) : Prop := ∃ t, b=R.mul a t
def Unit (a:A) : Prop := ∃ t, R.mul a t=R.one
def Irred (a:A) : Prop :=
  a≠R.zero ∧ ¬Unit R a ∧ ∀ b c, a=R.mul b c → Unit R b ∨ Unit R c

theorem dvd_refl (a:A) : Dvd R a a := ⟨R.one,(R.mul_one a).symm⟩
theorem dvd_zero (a:A) : Dvd R a R.zero := ⟨R.zero,(R.mul_zero a).symm⟩
theorem dvd_trans {a b c:A} (h:Dvd R a b) (k:Dvd R b c) : Dvd R a c := by
  rcases h with ⟨u,rfl⟩
  rcases k with ⟨v,rfl⟩
  exact ⟨R.mul u v,R.mul_assoc a u v⟩
theorem dvd_mul_right {a b:A} (c:A) (h:Dvd R a b) : Dvd R a (R.mul b c) := by
  rcases h with ⟨u,rfl⟩
  exact ⟨R.mul u c,R.mul_assoc a u c⟩
theorem dvd_mul_left {a b:A} (c:A) (h:Dvd R a b) : Dvd R a (R.mul c b) := by
  rw [R.mul_comm c b]; exact dvd_mul_right R c h
theorem dvd_add {a b c:A} (h:Dvd R a b) (k:Dvd R a c) : Dvd R a (R.add b c) := by
  rcases h with ⟨u,rfl⟩
  rcases k with ⟨v,rfl⟩
  exact ⟨R.add u v,(R.mul_add a u v).symm⟩
theorem dvd_sub {a b c:A} (h:Dvd R a b) (k:Dvd R a c) : Dvd R a (R.sub b c) := by
  rcases h with ⟨u,rfl⟩
  rcases k with ⟨v,rfl⟩
  exact ⟨R.sub u v,(R.mul_sub a u v).symm⟩

/-- Euclidean gcd with a scaled common divisor property. This replaces the
    usual explicit Bezout coefficients. It yields exactly what is needed by
    irreducible-divides-product, without unique factorization. -/
theorem gcdScaled (a b : A) :
    ∃ d, Dvd R d a ∧ Dvd R d b ∧
      ∀ (s t:A), Dvd R t (R.mul s a) → Dvd R t (R.mul s b) → Dvd R t (R.mul s d) := by
  classical
  by_cases h:b=R.zero
  · subst b
    exact ⟨a,dvd_refl R a,dvd_zero R a,fun _ _ h _ => h⟩
  · rcases R.division a b h with ⟨q,r,ha,hr⟩
    rcases hr with hr|hr
    · subst r
      have hd : Dvd R b a := ⟨q,by rw [ha,R.add_zero]⟩
      exact ⟨b,hd,dvd_refl R b,fun _ _ _ h => h⟩
    · rcases gcdScaled b r with ⟨d,hb,hrd,hscaled⟩
      have hda : Dvd R d a := by rw [ha]; exact dvd_add R (dvd_mul_right R q hb) hrd
      refine ⟨d,hda,hb,?_⟩
      intro s t hsa hsb
      have hfirst : Dvd R t (R.mul s (R.mul b q)) := by
        rw [←R.mul_assoc]; exact dvd_mul_right R q hsb
      have hrem : R.mul s r=R.sub (R.mul s a) (R.mul s (R.mul b q)) := by
        rw [ha,R.mul_add,R.add_sub_left]
      exact hscaled s t hsb (hrem ▸ dvd_sub R hsa hfirst)
termination_by R.deg b
decreasing_by exact hr

/-- Euclid's lemma for irreducible elements, assuming the supplied division
    algorithm. No product factorization existence or uniqueness premise. -/
theorem irreducible_prime {p a b:A} (hp:Irred R p) (h:Dvd R p (R.mul a b)) :
    Dvd R p a ∨ Dvd R p b := by
  rcases gcdScaled R p a with ⟨d,hdp,hda,hs⟩
  rcases hdp with ⟨k,hpk⟩
  rcases hp.2.2 d k hpk with hdunit|hkunit
  · right
    rcases hdunit with ⟨u,hu⟩
    have h1 : Dvd R p (R.mul b p) := dvd_mul_left R b (dvd_refl R p)
    have h2 : Dvd R p (R.mul b a) := by rw [R.mul_comm]; exact h
    have h3 := hs b p h1 h2
    have h4 := dvd_mul_right R u h3
    rw [R.mul_assoc,hu,R.mul_one] at h4
    exact h4
  · left
    rcases hkunit with ⟨u,hu⟩
    have hpd : Dvd R p d := ⟨u,by rw [hpk,R.mul_assoc,hu,R.mul_one]⟩
    exact dvd_trans R hpd hda

#print axioms gcdScaled
#print axioms irreducible_prime
end EuclidPrime
