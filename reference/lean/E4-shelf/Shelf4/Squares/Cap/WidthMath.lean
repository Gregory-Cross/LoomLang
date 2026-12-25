import LoomE4.Width
/-
How large the numbers of program 25 can get, whether the squares are right or not.
-/
namespace SOSWidth

/-- The exponents of a term as one number in base t. c = 1 for any digits below t, c = 2 for digits below half of it: then the number too stays below half. -/
theorem place_step {t n d r c : Nat} (hn : c * n + 1 ≤ t ^ r) (hd : c * d + 1 ≤ t) : c * (n * t + d) + 1 ≤ t ^ (r + 1) := by
  have hmul := Nat.mul_le_mul_right t hn
  rw [Nat.add_mul, Nat.one_mul, Nat.mul_assoc] at hmul
  rw [Nat.pow_succ, Nat.mul_add]
  omega

theorem poly_square {A B G M : Nat} (h : A+B ≤ G*M) : (A+B)*(A+B) ≤ (G*G)*(M*M) := by
  calc
    (A+B)*(A+B) ≤ (G*M)*(G*M) := Nat.mul_le_mul h h
    _ = (G*G)*(M*M) := by ac_rfl

/-- H is what the terms not yet read can add; one term is taken off it. -/
theorem poly_budget_step {A B C H a b S K u : Nat} (hm : A+B+H*2^S ≤ K*2^S) (hc : C+H ≤ K) (hcoeff : a+b ≤ H) (hu : u ≤ S) :
    (A+a*2^u)+(B+b*2^u)+(H-(a+b))*2^S ≤ K*2^S ∧ C+a+b+(H-(a+b)) ≤ K := by
  have hf : 2^u ≤ 2^S := Nat.pow_le_pow_right (by decide) hu
  have hA := Nat.mul_le_mul_left a hf
  have hB := Nat.mul_le_mul_left b hf
  have heq : H = (a+b)+(H-(a+b)) := by omega
  have hmeq := congrArg (fun n : Nat => n*2^S) heq
  rw [Nat.add_mul, Nat.add_mul] at hmeq
  constructor <;> omega

theorem weighted_pair_identity (a b : Nat) :
    (a*b+a*b)+(a*a+b*b)=(a+b)*(a+b) := by
  rw [Nat.add_mul, Nat.mul_add, Nat.mul_add, Nat.mul_comm b a]
  omega

theorem weighted_products {a b G E : Nat}
    (h : a+b ≤ G*2^E) :
    (a*b+a*b)+(a*a+b*b) ≤ G*G*2^(2*E) := by
  rw [weighted_pair_identity]
  have hh := poly_square h
  rw [← Nat.pow_add, ← Nat.two_mul] at hh
  exact hh

/-- The same for one square with its weight. -/
theorem square_budget_step {A B H G w a b S E K : Nat} (hSE : 2*S ≤ E) (hm : A+B+H*2^E ≤ K*2^E) (hcoeff : w*(G*G) ≤ H) (h : a+b ≤ G*2^S) :
    (A+w*(a*b+a*b))+(B+w*(a*a+b*b))+(H-w*(G*G))*2^E ≤ K*2^E := by
  have hp := Nat.mul_le_mul_left w (weighted_products h)
  have hf := Nat.mul_le_mul_left (w*(G*G)) (show 2^(2*S) ≤ 2^E from Nat.pow_le_pow_right (by decide) hSE)
  rw [Nat.mul_add, ← Nat.mul_assoc] at hp
  have heq : H = w*(G*G)+(H-w*(G*G)) := by omega
  have hmeq := congrArg (fun n : Nat => n*2^E) heq
  rw [Nat.add_mul] at hmeq
  omega
end SOSWidth
