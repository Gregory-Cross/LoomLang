import Lean
namespace SOSWidth

-- This is an arithmetic invariant for the exact graph's reverse digit loop.
-- The accumulator is n; each next digit d replaces n by t*n+d.
theorem place_initial (t : Nat) : 0 + 1 ≤ t^0 := by simp

theorem place_step {t n d r : Nat}
    (hn : n+1 ≤ t^r) (hd : d<t) :
    n*t+d+1 ≤ t^(r+1) := by
  have hmul := Nat.mul_le_mul_right t hn
  rw [Nat.add_mul, Nat.one_mul] at hmul
  rw [Nat.pow_succ]
  omega

theorem place_mul_step {t n d r : Nat}
    (hn : n+1 ≤ t^r) (hd : d<t) :
    n*t ≤ t^(r+1)-1 := by
  have hh := place_step hn hd
  omega

-- Horner loop starting in zero, consuming the supplied digits in processing order.
def horner (t : Nat) (n : Nat) : List Nat → Nat
  | [] => n
  | d::ds => horner t (n*t+d) ds

theorem horner_bound (t : Nat) (digits : List Nat) (n r : Nat)
    (hn : n+1 ≤ t^r) (hd : ∀ d ∈ digits, d<t) :
    horner t n digits + 1 ≤ t^(r+digits.length) := by
  induction digits generalizing n r with
  | nil => simpa [horner] using hn
  | cons d ds ih =>
    have hstep := place_step hn (hd d (by simp))
    have htail : ∀ e ∈ ds, e < t := by
      intro e he
      exact hd e (by simp [he])
    have hh := ih (n*t+d) (r+1) hstep htail
    simpa [horner, Nat.add_assoc, Nat.add_comm, Nat.add_left_comm] using hh

theorem placed_bound (t N : Nat) (digits : List Nat)
    (ht : 1≤t) (hlen : digits.length ≤ N) (hd : ∀ d ∈ digits, d<t) :
    horner t 0 digits ≤ t^N-1 := by
  have hb := horner_bound t digits 0 0 (place_initial t) hd
  simp only [Nat.zero_add] at hb
  have hp : t^digits.length ≤ t^N := Nat.pow_le_pow_right (by omega) hlen
  omega

theorem index_bound {t N sigma z : Nat}
    (hz : z≤t^N-1) :
    sigma*z≤sigma*(t^N-1) := Nat.mul_le_mul_left sigma hz

-- A pair of nonnegative coefficient sums, with total G of a processed prefix.
-- M = 2^E. A term consists of its two coefficient parts (a,b), and
-- both shifted by the same factor f ≤ M.
theorem poly_step {A B G a b f M : Nat}
    (h : A+B ≤ G*M) (hf : f≤M) :
    (A+a*f)+(B+b*f) ≤ (G+(a+b))*M := by
  have ha := Nat.mul_le_mul_left a hf
  have hb := Nat.mul_le_mul_left b hf
  rw [Nat.add_mul, Nat.add_mul]
  omega

theorem poly_left {A B G M : Nat} (h : A+B ≤ G*M) : A≤G*M := by omega
theorem poly_right {A B G M : Nat} (h : A+B ≤ G*M) : B≤G*M := by omega

theorem poly_square {A B G M : Nat} (h : A+B ≤ G*M) :
    (A+B)*(A+B) ≤ (G*G)*(M*M) := by
  calc
    (A+B)*(A+B) ≤ (G*M)*(G*M) := Nat.mul_le_mul h h
    _ = (G*G)*(M*M) := by ac_rfl

-- Uniform magnitude to bit-width bridge under the frozen bound:
-- K < 2^b0, multiplier 2^(2E). Values bounded by K · 2^(2E) fit b0+2E.
theorem magnitude_width {x K b0 E : Nat}
    (hx : x ≤ K*2^(2*E)) (hk : K < 2^b0) :
    x < 2^(b0+2*E) := by
  rw [Nat.pow_add]
  have hm := Nat.mul_lt_mul_of_pos_right hk (Nat.two_pow_pos (2*E))
  exact Nat.lt_of_le_of_lt hx hm

-- A remaining coefficient budget H; debit one term from that budget.
theorem poly_budget_step {A B C H a b E K u : Nat}
    (hm : A+B+H*2^E ≤ K*2^(2*E))
    (hc : C+H ≤ K) (hcoeff : a+b ≤ H) (hu : u≤E) :
    (A+a*2^u)+(B+b*2^u)+(H-(a+b))*2^E ≤ K*2^(2*E) ∧
    C+a+b+(H-(a+b)) ≤ K := by
  have hf : 2^u ≤ 2^E := Nat.pow_le_pow_right (by decide) hu
  have hA := Nat.mul_le_mul_left a hf
  have hB := Nat.mul_le_mul_left b hf
  have heq : H = (a+b)+(H-(a+b)) := by omega
  have hmeq := congrArg (fun n : Nat => n*2^E) heq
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

theorem square_budget_step {A B H G w a b E K : Nat}
    (hm : A+B+H*2^(2*E) ≤ K*2^(2*E))
    (hcoeff : w*(G*G) ≤ H) (h : a+b ≤ G*2^E) :
    (A+w*(a*b+a*b))+(B+w*(a*a+b*b))+
      (H-w*(G*G))*2^(2*E) ≤ K*2^(2*E) := by
  have hp := Nat.mul_le_mul_left w (weighted_products h)
  rw [Nat.mul_add, ← Nat.mul_assoc] at hp
  have heq : H = w*(G*G)+(H-w*(G*G)) := by omega
  have hmeq := congrArg (fun n : Nat => n*2^(2*E)) heq
  rw [Nat.add_mul] at hmeq
  omega

#print axioms poly_budget_step
#print axioms weighted_products
#print axioms square_budget_step
#print axioms placed_bound
#print axioms poly_step
#print axioms poly_square
#print axioms magnitude_width
end SOSWidth
