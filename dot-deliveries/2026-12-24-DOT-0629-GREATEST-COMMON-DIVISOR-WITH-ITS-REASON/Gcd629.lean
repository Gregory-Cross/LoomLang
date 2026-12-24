import Init

namespace Gcd629

def balance (a b g s u v : Nat) : Prop :=
  (s = 0 ∧ a*u = b*v + g) ∨ (s = 1 ∧ b*v = a*u + g)

instance (a b g s u v : Nat) : Decidable (balance a b g s u v) := by
  unfold balance
  infer_instance

def cert (a b g s u v : Nat) : Bool :=
  if g = 0 then decide (a = 0 ∧ b = 0)
  else decide (a % g = 0 ∧ b % g = 0 ∧ balance a b g s u v)

theorem exact (a b g s u v : Nat) :
    cert a b g s u v = true ↔
      (g = 0 ∧ a = 0 ∧ b = 0) ∨
      (g ≠ 0 ∧ g ∣ a ∧ g ∣ b ∧ balance a b g s u v) := by
  by_cases h : g = 0 <;> simp [cert,h,Nat.dvd_iff_mod_eq_zero]
 
theorem witness (a b : Nat) : ∃ s u v, balance a b (a.gcd b) s u v := by
  induction a, b using Nat.gcd.induction with
  | H0 b =>
    exact ⟨1,0,1,Or.inr ⟨rfl, by simp⟩⟩
  | H1 a b _ ih =>
    obtain ⟨s,u,v,hh⟩ := ih
    rw [Nat.gcd_rec]
    have d := congrArg (fun t : Nat => t*u) (Nat.mod_add_div b a)
    simp only [Nat.add_mul, Nat.mul_assoc] at d
    rcases hh with h | h
    · refine ⟨1,v + (b/a)*u,u,Or.inr ⟨rfl,?_⟩⟩
      rw [Nat.mul_add]
      have h' := h.2
      omega
    · refine ⟨0,v + (b/a)*u,u,Or.inl ⟨rfl,?_⟩⟩
      rw [Nat.mul_add]
      have h' := h.2
      omega
 
theorem sound (h : cert a b g s u v = true) : g = a.gcd b := by
  rcases (exact a b g s u v).mp h with ⟨rfl,rfl,rfl⟩ | ⟨_,ha,hb,bal⟩
  · rfl
  apply Nat.dvd_antisymm (Nat.dvd_gcd ha hb)
  have l := Nat.dvd_mul_right_of_dvd (Nat.gcd_dvd_left a b) u
  have r := Nat.dvd_mul_right_of_dvd (Nat.gcd_dvd_right a b) v
  rcases bal with ⟨_,e⟩ | ⟨_,e⟩
  · exact (Nat.dvd_add_iff_right r).mpr (e ▸ l)
  · exact (Nat.dvd_add_iff_right l).mpr (e ▸ r)
 
theorem complete (a b : Nat) : ∃ s u v, cert a b (a.gcd b) s u v = true := by
  by_cases z : a.gcd b = 0
  · obtain ⟨rfl,rfl⟩ := Nat.gcd_eq_zero_iff.mp z
    exact ⟨0,0,0,rfl⟩
  obtain ⟨s,u,v,h⟩ := witness a b
  exact ⟨s,u,v,(exact a b _ s u v).mpr
    (Or.inr ⟨z,Nat.gcd_dvd_left a b,Nat.gcd_dvd_right a b,h⟩)⟩
 
theorem returns_no_iff (a b g s u v : Nat) :
    cert a b g s u v = false ↔ ¬ ((g = 0 ∧ a = 0 ∧ b = 0) ∨
       (g ≠ 0 ∧ g ∣ a ∧ g ∣ b ∧ balance a b g s u v)) := by
  rw [← exact]
  cases cert a b g s u v <;> simp
 
def fraction (a b s u v : Nat) : Bool :=
  decide (0 < b) && cert a b 1 s u v
 
theorem fraction_exact (a b s u v : Nat) :
    fraction a b s u v = true ↔ 0 < b ∧ balance a b 1 s u v := by
  rw [fraction, Bool.and_eq_true, exact]
  simp
 
theorem fraction_sound (h : fraction a b s u v = true) :
    0 < b ∧ a.gcd b = 1 := by
  rw [fraction, Bool.and_eq_true] at h
  exact ⟨of_decide_eq_true h.1, (sound h.2).symm⟩
 
theorem fraction_complete (hb : 0 < b) (hg : a.gcd b = 1) :
    ∃ s u v, fraction a b s u v = true := by
  obtain ⟨s,u,v,h⟩ := witness a b
  exact ⟨s,u,v,(fraction_exact ..).mpr ⟨hb,hg ▸ h⟩⟩
 
def inverse (a m x q : Nat) : Bool :=
  decide (1 < m ∧ x < m) && cert a m 1 0 x q
 
theorem inverse_exact (a m x q : Nat) : inverse a m x q = true ↔
    1 < m ∧ x < m ∧ a*x = m*q + 1 := by
  rw [inverse, Bool.and_eq_true, exact]
  simp [balance, and_assoc]
 
theorem inverse_sound (h : inverse a m x q = true) :
    1 < m ∧ x < m ∧ (a*x) % m = 1 ∧ a.gcd m = 1 := by
  have ⟨hm,hx,e⟩ := (inverse_exact ..).mp h
  rw [inverse, Bool.and_eq_true] at h
  refine ⟨hm,hx,?_,(sound h.2).symm⟩
  rw [e,Nat.add_mod]
  simp [Nat.mod_eq_of_lt hm]
 
theorem inverse_complete (hm : 1 < m) (hx : x < m) (hr : (a*x)%m = 1) :
    inverse a m x ((a*x)/m) = true := by
  have e := Nat.mod_add_div (a*x) m
  rw [hr, Nat.add_comm] at e
  exact (inverse_exact ..).mpr ⟨hm,hx,e.symm⟩
 
-- Short signed-algebra assumptions requested by the card, not a Loom tariff.
theorem move_left (x y g : Int) : x-y = g ↔ x = y+g := by omega
theorem move_right (x y g : Int) : -x+y = g ↔ y = x+g := by omega
theorem integer_cancel (a b q u v : Int) :
    (b-a*q)*u + a*v = b*u + a*(v-q*u) := by
  rw [Int.sub_mul,Int.mul_sub,Int.mul_assoc]
  omega
 
-- The two-counter allowance proof for any finite successful path.
abbrev Bill := Nat × Nat

def invoice : List Bill → Bill
  | [] => (0,0)
  | (w,c)::xs => (w+(invoice xs).1,c+(invoice xs).2)

def affordable : List Bill → Nat → Nat → Prop
  | [], _, _ => True
  | (w,c)::xs, W, C => w ≤ W ∧ c ≤ C ∧ affordable xs (W-w) (C-c)

theorem allowance_exact (xs : List Bill) (W C : Nat) :
    affordable xs W C ↔ (invoice xs).1 ≤ W ∧ (invoice xs).2 ≤ C := by
  induction xs generalizing W C with
  | nil => simp [affordable,invoice]
  | cons h t ih =>
    obtain ⟨w,c⟩ := h
    simp only [affordable,invoice,ih]
    omega

-- PROPOSED counterfactual predicate with signed coefficients.
def signedCert (a b g : Nat) (u v : Int) : Bool :=
  if g = 0 then decide (a = 0 ∧ b = 0)
  else decide (a % g = 0 ∧ b % g = 0 ∧ (a:Int)*u + (b:Int)*v = (g:Int))

theorem signed_sound (h : signedCert a b g u v = true) : g = a.gcd b := by
  by_cases z : g = 0
  · have hz : a = 0 ∧ b = 0 := by simpa [signedCert,z] using h
    simp [z,hz.1,hz.2]
  have k : a % g = 0 ∧ b % g = 0 ∧ (a:Int)*u + (b:Int)*v = (g:Int) := by
    simpa [signedCert,z] using h
  apply Nat.dvd_antisymm (Nat.dvd_gcd (Nat.dvd_of_mod_eq_zero k.1) (Nat.dvd_of_mod_eq_zero k.2.1))
  apply Int.ofNat_dvd.mp
  rw [←k.2.2]
  exact Int.dvd_add
    (Int.dvd_trans (Int.gcd_dvd_left (a:Int) (b:Int)) (Int.dvd_mul_right _ _))
    (Int.dvd_trans (Int.gcd_dvd_right (a:Int) (b:Int)) (Int.dvd_mul_right _ _))

#print axioms exact
#print axioms sound
#print axioms complete
#print axioms returns_no_iff
#print axioms fraction_sound
#print axioms fraction_complete
#print axioms inverse_sound
#print axioms inverse_complete
#print axioms move_left
#print axioms move_right
#print axioms integer_cancel
#print axioms allowance_exact
#print axioms signed_sound

end Gcd629
