import Init
import Init.Omega

/- Core-only arithmetic fragments, not an E4 Returns/source linkage theorem. -/
namespace InequalityAllowance

def bits (n : Nat) := n.log2 + 1
def p (a b : Nat) := bits (2 * (a + b + 2))

theorem bits_pos (n : Nat) : 0 < bits n := by simp [bits]
theorem bounded (n : Nat) : n < 2 ^ bits n := Nat.lt_log2_self

theorem width_of_lt {n h : Nat} (hpos : 0 < h) (hlt : n < 2^h) : bits n ≤ h := by
  by_cases z : n = 0
  · subst n
    simp only [bits, Nat.log2_zero, Nat.zero_add]; omega
  · have q := (Nat.log2_lt z).2 hlt
    unfold bits
    omega

theorem bits_mono {a b : Nat} (h : a ≤ b) : bits a ≤ bits b :=
  width_of_lt (bits_pos b) (Nat.lt_of_le_of_lt h (bounded b))

theorem param_bound {H a b : Nat} (ha : a ≤ H) (hb : b ≤ H) :
    p a b ≤ bits (4*H+4) := by
  unfold p
  apply bits_mono
  omega

theorem product_lt {a b t : Nat} (ha : bits a ≤ t) (hb : bits b ≤ t) :
    a*b < 2^(2*t) := by
  have al := Nat.lt_of_lt_of_le (bounded a)
    (Nat.pow_le_pow_right (n := 2) (by decide) ha)
  have bl := Nat.lt_of_lt_of_le (bounded b)
    (Nat.pow_le_pow_right (n := 2) (by decide) hb)
  have h : a*b < (2^t)*(2^t) :=
    Nat.mul_lt_mul_of_lt_of_lt al bl
  rwa [← Nat.pow_add, ← Nat.two_mul] at h

theorem accumulator_lt {init P : Nat} (hi : init < P) (xs : List Nat)
    (h : ∀ x ∈ xs, x < P) : init + xs.sum < (xs.length+1)*P := by
  induction xs with
  | nil => simpa using hi
  | cons x xs ih =>
    have h0 := h x (by simp)
    have ht := ih (fun a ha => h a (by simp [ha]))
    simp only [List.sum_cons, List.length_cons]
    rw [Nat.add_mul]
    omega

theorem acc_width {init B J : Nat} (hi : init < 2^(2*B)) (xs : List Nat)
    (h : ∀ x ∈ xs, x < 2^(2*B)) (hlen : xs.length+1 ≤ J) :
    bits (init + xs.sum) ≤ 2*B + bits J := by
  have hs := accumulator_lt hi xs h
  have ht := Nat.mul_le_mul_right (2^(2*B)) hlen
  have hp : J * 2^(2*B) < 2 ^ (2*B + bits J) := by
    rw [Nat.pow_add, Nat.mul_comm J]
    exact Nat.mul_lt_mul_of_pos_left (bounded J) (Nat.two_pow_pos _)
  apply width_of_lt (by have := bits_pos J; omega)
  exact Nat.lt_trans (Nat.lt_of_lt_of_le hs ht) hp

/- Exact numeric E4 mul price as a width expression, and its uniform cap. -/
def mulW (a b : Nat) := a*b + 5*(a+b) + 8*p a b
def mulCap (B : Nat) := B*B + 10*B + 8*bits (4*B+4)
theorem mul_allowance {a b B : Nat} (ha : a ≤ B) (hb : b ≤ B) :
    mulW a b ≤ mulCap B := by
  have hab := Nat.mul_le_mul ha hb
  have hp := param_bound ha hb
  unfold mulW mulCap
  omega

theorem mul_cells {a b B : Nat} (ha : bits a ≤ B) (hb : bits b ≤ B) :
    bits (a*b) ≤ 2*B :=
  width_of_lt (by have := bits_pos a; omega) (product_lt ha hb)

theorem add_allowance {a b H : Nat} (ha : a ≤ H) (hb : b ≤ H) :
  a+b+3*(max a b+1)+4*p a b ≤ 5*H+4*bits (4*H+4)+3 := by
  have hp := param_bound ha hb
  have hm : max a b ≤ H := by omega
  omega

theorem sub_allowance {a b H : Nat} (ha : a ≤ H) (hb : b ≤ H) :
  a+b+a+2*(max a b+1)+4*p a b ≤ 5*H+4*bits (4*H+4)+2 := by
  have hp := param_bound ha hb
  have hm : max a b ≤ H := by omega
  omega

theorem compare_allowance {a b H u : Nat} (ha : a ≤ H) (hb : b ≤ H)
    (hu : u ≤ 2*max a b) :
  a+b+4+4*p a b+u ≤ 4*H+4*bits (4*H+4)+4 := by
  have hp := param_bound ha hb
  have hm : max a b ≤ H := by omega
  omega

theorem sum_le_weight (xs : List Nat) (k : Nat)
    (hh : ∀ v ∈ xs, v ≤ k) : xs.sum ≤ xs.length*k := by
  induction xs with
  | nil => simp
  | cons a as ih =>
    have ha := hh a (by simp)
    have ht := ih (fun b hb => hh b (by simp [hb]))
    simp only [List.sum_cons, List.length_cons]
    rw [Nat.add_mul]
    omega

#print axioms product_lt
#print axioms accumulator_lt
#print axioms acc_width
#print axioms mul_allowance
#print axioms mul_cells
#print axioms add_allowance
#print axioms sub_allowance
#print axioms compare_allowance
#print axioms sum_le_weight
end InequalityAllowance
