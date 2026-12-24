/-
What a yes of program 24 means, and why one evaluation is enough. Nothing here speaks of Loom.
-/
namespace LoomE4.Squares
attribute [local instance] Lean.Grind.Semiring.natCast Lean.Grind.Ring.intCast

/-- A term: (a, b, e) is the monomial with the exponents e, a − b times. -/
abbrev Term := Nat × Nat × List Nat
abbrev Poly := List Term

section
variable {R : Type} [Lean.Grind.CommRing R]

/-- xᵢ^e₀ · xᵢ₊₁^e₁ · … A variable without an exponent doesn't occur. -/
def mono (x : Nat → R) : Nat → List Nat → R
  | _, [] => 1
  | i, n :: e => x i ^ n * mono x (i + 1) e

/-- The value of the polynomial where variable i has the value x i. -/
def eval (x : Nat → R) : Poly → R
  | [] => 0
  | (a, b, e) :: p => ((a : R) - (b : R)) * mono x 0 e + eval x p

/-- Σ w · q² -/
def sumSquares (x : Nat → R) : List (Nat × Poly) → R
  | [] => 0
  | (w, q) :: W => (w : R) * (eval x q * eval x q) + sumSquares x W

/-! ## One evaluation at a large power of two decides whether all coefficients agree -/

/-- Σ c · f m over a list of pairs (c, m). -/
def total (f : Nat → R) : List (Int × Nat) → R
  | [] => 0
  | (c, m) :: L => (c : R) * f m + total f L
end

/-- Σ |c| -/
def size : List (Int × Nat) → Nat
  | [] => 0
  | (c, _) :: L => c.natAbs + size L

/-- The pairs with m = 0, added up; and the others, with m − 1. -/
def low : List (Int × Nat) → Int
  | [] => 0
  | (c, 0) :: L => c + low L
  | (_, _ + 1) :: L => low L
def high : List (Int × Nat) → List (Int × Nat)
  | [] => []
  | (_, 0) :: L => high L
  | (c, m + 1) :: L => (c, m) :: high L

theorem low_high_size (L : List (Int × Nat)) : (low L).natAbs + size (high L) ≤ size L := by
  induction L with
  | nil => simp [low, high, size]
  | cons h L ih => obtain ⟨c, _ | m⟩ := h <;> simp only [low, high, size] <;> omega

section
variable {R : Type} [Lean.Grind.CommRing R]
theorem total_split (f : Nat → R) (L : List (Int × Nat)) : total f L = (low L : R) * f 0 + total (fun m => f (m + 1)) (high L) := by
  induction L with
  | nil => simp only [total, low, high, Lean.Grind.Ring.intCast_zero]; grind
  | cons h L ih =>
    obtain ⟨c, _ | m⟩ := h <;> simp only [total, low, high, ih, Lean.Grind.Ring.intCast_add] <;> grind
end

theorem total_shift (B : Int) (L : List (Int × Nat)) : total (fun m => B ^ (m + 1)) L = B * total (fun m => B ^ m) L := by
  induction L with
  | nil => simp [total]
  | cons h L ih => simp only [total]; rw [ih]; grind

/-- If Σ |c| is less than B and Σ c·Bᵐ = 0, then the c of each m add up to 0; so Σ c·f m = 0 for every f. -/
theorem all_zero {R : Type} [Lean.Grind.CommRing R] {B : Nat} (n : Nat) : ∀ {L : List (Int × Nat)}, (∀ x, x ∈ L → x.2 < n) → size L < B → total (fun m => (B : Int) ^ m) L = 0 →
    ∀ f : Nat → R, total f L = 0 := by
  induction n with
  | zero =>
    intro L h _ _ f
    cases L with
    | nil => rfl
    | cons x L => exact absurd (h x (by simp)) (by omega)
  | succ n ih =>
    intro L h hs h0 f
    have hsize := low_high_size L
    rw [total_split, total_shift] at h0
    simp only [Int.pow_zero, Int.mul_one] at h0
    have hlow : low L = 0 := by
      have hd : (B : Int) ∣ low L := ⟨- total (fun m => (B : Int) ^ m) (high L), by rw [Int.mul_neg]; simp only [Int.cast_id] at h0; omega⟩
      exact Int.eq_zero_of_dvd_of_natAbs_lt_natAbs hd (by simp; omega)
    have hhigh : total (fun m => (B : Int) ^ m) (high L) = 0 := by
      rw [hlow] at h0
      simp only [Int.cast_id, Int.zero_add] at h0
      rcases Int.mul_eq_zero.1 h0 with h | h
      · omega
      · exact h
    rw [total_split, hlow, ih ?_ (by omega) hhigh]
    · simp only [Lean.Grind.Ring.intCast_zero]; grind
    · intro x hx
      clear hsize h0 hlow hhigh hs ih f
      induction L with
      | nil => cases hx
      | cons y L ih' =>
        obtain ⟨c, _ | m⟩ := y
        · exact ih' (fun x hx => h x (List.mem_cons_of_mem _ hx)) hx
        · rcases List.mem_cons.1 hx with rfl | hx
          · have := h (c, m + 1) (by simp); simpa using this
          · exact ih' (fun x hx => h x (List.mem_cons_of_mem _ hx)) hx

/-! ## The exponents as the digits of one number -/

/-- e₀ + e₁·t + e₂·t² + … -/
def place (t : Nat) : List Nat → Nat
  | [] => 0
  | n :: e => n + t * place t e

section
variable {R : Type} [Lean.Grind.CommRing R]
/-- The monomial whose exponents are the first k digits of m in base t. -/
def digits (x : Nat → R) (t : Nat) : Nat → Nat → Nat → R
  | 0, _, _ => 1
  | k + 1, i, m => x i ^ (m % t) * digits x t k (i + 1) (m / t)

theorem digits_zero (x : Nat → R) (t k i : Nat) : digits x t k i 0 = 1 := by
  induction k generalizing i with
  | zero => rfl
  | succ k ih => simp only [digits, Nat.zero_mod, Nat.zero_div, ih]; grind

theorem digits_place {x : Nat → R} {t : Nat} : ∀ {k i : Nat} {e : List Nat}, e.length ≤ k → (∀ n, n ∈ e → n < t) → digits x t k i (place t e) = mono x i e
  | k, i, [], _, _ => digits_zero x t k i
  | 0, _, _ :: _, h, _ => by simp at h
  | k + 1, i, n :: e, h, hd => by
    have hn := hd n (by simp)
    simp only [digits, place, mono, Nat.add_mul_mod_self_left, Nat.mod_eq_of_lt hn, Nat.add_mul_div_left _ _ (show 0 < t by omega), Nat.div_eq_of_lt hn, Nat.zero_add]
    rw [digits_place (by simpa using h) fun m hm => hd m (List.mem_cons_of_mem _ hm)]

/-- Digits below h add up without a carry in base 2h − 1. -/
theorem digits_add {x : Nat → R} {h : Nat} : ∀ {k i : Nat} {e f : List Nat}, e.length ≤ k → f.length ≤ k → (∀ n, n ∈ e → n < h) → (∀ n, n ∈ f → n < h) →
    digits x (h + h - 1) k i (place (h + h - 1) e + place (h + h - 1) f) = mono x i e * mono x i f
  | k, i, [], f, _, hf, _, hd => by
    simp only [place, Nat.zero_add, mono]
    rw [digits_place hf fun n hn => by have := hd n hn; omega]; grind
  | k, i, n :: e, [], he, _, hd, _ => by
    simp only [show place (h + h - 1) [] = 0 from rfl, Nat.add_zero, show mono x i [] = 1 from rfl]
    rw [digits_place he fun n hn => by have := hd n hn; omega]; grind
  | 0, _, _ :: _, _ :: _, h, _, _, _ => by simp at h
  | k + 1, i, n :: e, m :: f, he, hf, hd, hd' => by
    have hn := hd n (by simp); have hm := hd' m (by simp)
    have hs : place (h + h - 1) (n :: e) + place (h + h - 1) (m :: f) = (n + m) + (h + h - 1) * (place (h + h - 1) e + place (h + h - 1) f) := by
      simp only [place, Nat.mul_add]; omega
    have hlt : n + m < h + h - 1 := by omega
    rw [hs]
    simp only [digits, mono, Nat.add_mul_mod_self_left, Nat.mod_eq_of_lt hlt, Nat.add_mul_div_left _ _ (show 0 < h + h - 1 by omega), Nat.div_eq_of_lt hlt, Nat.zero_add]
    rw [digits_add (by simpa using he) (by simpa using hf) (fun m hm => hd m (List.mem_cons_of_mem _ hm)) fun m hm => hd' m (List.mem_cons_of_mem _ hm)]
    grind
end

/-! ## P − Σ w · q² as one list of pairs -/

def coeff (u : Term) : Int := (u.1 : Int) - (u.2.1 : Int)

/-- P -/
def flat (t : Nat) (p : Poly) : List (Int × Nat) := p.map fun u => (coeff u, place t u.2.2)
/-- − w · u · q -/
def row (t w : Nat) (u : Term) (q : Poly) : List (Int × Nat) := q.map fun v => (-(w * (coeff u * coeff v)), place t u.2.2 + place t v.2.2)
/-- − w · p · q -/
def product (t w : Nat) (q : Poly) : Poly → List (Int × Nat)
  | [] => []
  | u :: p => row t w u q ++ product t w q p
def rest (t : Nat) : List (Nat × Poly) → List (Int × Nat)
  | [] => []
  | (w, q) :: W => product t w q q ++ rest t W

/-- Σ g u, each with its coefficient. -/
def weigh {R : Type} [Lean.Grind.CommRing R] (g : Term → R) : Poly → R
  | [] => 0
  | u :: p => (coeff u : R) * g u + weigh g p

section
variable {R : Type} [Lean.Grind.CommRing R] {f : Nat → R} {g : Term → R} {t : Nat}
theorem total_append (L M : List (Int × Nat)) : total f (L ++ M) = total f L + total f M := by
  induction L with
  | nil => simp only [List.nil_append, total]; grind
  | cons x L ih => simp only [List.cons_append, total, ih]; grind

theorem total_flat {p : Poly} (h : ∀ u, u ∈ p → f (place t u.2.2) = g u) : total f (flat t p) = weigh g p := by
  induction p with
  | nil => rfl
  | cons u p ih =>
    simp only [flat, List.map_cons, total, weigh, h u (by simp)]
    have := ih fun v hv => h v (List.mem_cons_of_mem _ hv)
    simp only [flat] at this
    rw [this]

theorem total_row {w : Nat} {u : Term} {q : Poly} (h : ∀ v, v ∈ q → f (place t u.2.2 + place t v.2.2) = g u * g v) :
    total f (row t w u q) = - ((w : R) * ((coeff u : R) * g u * weigh g q)) := by
  induction q with
  | nil => simp only [row, List.map_nil, total, weigh]; grind
  | cons v q ih =>
    have ih := ih fun v hv => h v (List.mem_cons_of_mem _ hv)
    simp only [row] at ih
    simp only [row, List.map_cons, total, weigh, h v (by simp), ih, Lean.Grind.Ring.intCast_neg, Lean.Grind.Ring.intCast_mul, Lean.Grind.Ring.intCast_natCast]
    grind

theorem total_product {w : Nat} {q p : Poly} (h : ∀ u, u ∈ p → ∀ v, v ∈ q → f (place t u.2.2 + place t v.2.2) = g u * g v) :
    total f (product t w q p) = - ((w : R) * (weigh g p * weigh g q)) := by
  induction p with
  | nil => simp only [product, total, weigh]; grind
  | cons u p ih =>
    rw [product, total_append, total_row (h u (by simp)), ih fun v hv => h v (List.mem_cons_of_mem _ hv), weigh]
    grind

/-- Σ w · (Σ g over q)² -/
def weighAll (g : Term → R) : List (Nat × Poly) → R
  | [] => 0
  | (w, q) :: W => (w : R) * (weigh g q * weigh g q) + weighAll g W

theorem total_rest {W : List (Nat × Poly)} (h : ∀ r, r ∈ W → ∀ u, u ∈ r.2 → ∀ v, v ∈ r.2 → f (place t u.2.2 + place t v.2.2) = g u * g v) :
    total f (rest t W) = - weighAll g W := by
  induction W with
  | nil => simp only [rest, total, weighAll]; grind
  | cons r W ih =>
    obtain ⟨w, q⟩ := r
    rw [rest, total_append, total_product (h (w, q) (by simp)), ih fun v hv => h v (List.mem_cons_of_mem _ hv), weighAll]
    grind

theorem weigh_eval (x : Nat → R) (p : Poly) : weigh (fun u => mono x 0 u.2.2) p = eval x p := by
  induction p with
  | nil => rfl
  | cons u p ih =>
    obtain ⟨a, b, e⟩ := u
    simp only [weigh, eval, ih, coeff, Lean.Grind.Ring.intCast_sub, Lean.Grind.Ring.intCast_natCast]
theorem weigh_squares (x : Nat → R) (W : List (Nat × Poly)) : weighAll (fun u => mono x 0 u.2.2) W = sumSquares x W := by
  induction W with
  | nil => rfl
  | cons r W ih => simp only [weighAll, sumSquares, ih, weigh_eval]
end

/-! ## What the program adds up -/

def sumA (s t : Nat) : Poly → Nat
  | [] => 0
  | (a, _, e) :: p => a * 2 ^ (s * place t e) + sumA s t p
def sumB (s t : Nat) : Poly → Nat
  | [] => 0
  | (_, b, e) :: p => b * 2 ^ (s * place t e) + sumB s t p
def sumC : Poly → Nat
  | [] => 0
  | (a, b, _) :: p => a + b + sumC p
def allA (s t : Nat) : List (Nat × Poly) → Nat
  | [] => 0
  | (w, q) :: W => w * (sumA s t q * sumB s t q + sumA s t q * sumB s t q) + allA s t W
def allB (s t : Nat) : List (Nat × Poly) → Nat
  | [] => 0
  | (w, q) :: W => w * (sumA s t q * sumA s t q + sumB s t q * sumB s t q) + allB s t W
def allC : List (Nat × Poly) → Nat
  | [] => 0
  | (w, q) :: W => w * (sumC q * sumC q) + allC W

theorem size_append (L M : List (Int × Nat)) : size (L ++ M) = size L + size M := by
  induction L with
  | nil => simp [size]
  | cons x L ih => simp only [List.cons_append, size, ih]; omega
theorem coeff_abs (u : Term) : (coeff u).natAbs ≤ u.1 + u.2.1 := by unfold coeff; omega
theorem size_flat (t : Nat) (p : Poly) : size (flat t p) ≤ sumC p := by
  induction p with
  | nil => simp [flat, size, sumC]
  | cons u p ih =>
    obtain ⟨a, b, e⟩ := u
    have := coeff_abs (a, b, e)
    simp only [flat] at ih this
    simp only [flat, List.map_cons, size, sumC]; omega
theorem size_row (t w : Nat) (u : Term) (q : Poly) : size (row t w u q) ≤ w * ((u.1 + u.2.1) * sumC q) := by
  induction q with
  | nil => simp [row, size]
  | cons v q ih =>
    obtain ⟨a, b, e⟩ := u; obtain ⟨c, d, f⟩ := v
    have h := Nat.mul_le_mul (coeff_abs (a, b, e)) (coeff_abs (c, d, f))
    have h := Nat.mul_le_mul_left w h
    simp only [row] at ih h
    simp only [row, List.map_cons, size, sumC, Int.natAbs_neg, Int.natAbs_mul, Int.natAbs_natCast]
    rw [Nat.mul_add, Nat.mul_add]; omega
theorem size_product (t w : Nat) (q p : Poly) : size (product t w q p) ≤ w * (sumC p * sumC q) := by
  induction p with
  | nil => simp [product, size]
  | cons u p ih =>
    obtain ⟨a, b, e⟩ := u
    have : size (row t w (a, b, e) q) ≤ w * ((a + b) * sumC q) := size_row t w (a, b, e) q
    rw [product, size_append, sumC, Nat.add_mul, Nat.mul_add]; omega
theorem size_rest (t : Nat) (W : List (Nat × Poly)) : size (rest t W) ≤ allC W := by
  induction W with
  | nil => simp [rest, size]
  | cons r W ih =>
    obtain ⟨w, q⟩ := r
    have := size_product t w q q
    rw [rest, size_append, allC]; omega

theorem own (c : Int) : (IntCast.intCast c : Int) = c := rfl
theorem weigh_point (s t : Nat) (p : Poly) : weigh (fun u => ((2 ^ s : Nat) : Int) ^ place t u.2.2) p = (sumA s t p : Int) - (sumB s t p : Int) := by
  induction p with
  | nil => rfl
  | cons u p ih =>
    obtain ⟨a, b, e⟩ := u
    have h : ((2 ^ s : Nat) : Int) ^ place t e = ((2 ^ (s * place t e) : Nat) : Int) := by rw [← Int.natCast_pow, ← Nat.pow_mul]
    simp only [weigh, ih, coeff, sumA, sumB, h, own, Int.natCast_add, Int.natCast_mul]
    grind
theorem weigh_all_point (s t : Nat) (W : List (Nat × Poly)) :
    weighAll (fun u => ((2 ^ s : Nat) : Int) ^ place t u.2.2) W = (allB s t W : Int) - (allA s t W : Int) := by
  induction W with
  | nil => rfl
  | cons r W ih =>
    obtain ⟨w, q⟩ := r
    simp only [weighAll, ih, weigh_point, allA, allB, Int.natCast_add, Int.natCast_mul]
    show (w : Int) * _ + _ = _
    grind

/-! ## The two theorems -/

/-- The exponents of p are below n. -/
def Below (n : Nat) (p : Poly) : Prop := ∀ u, u ∈ p → ∀ k, k ∈ u.2.2 → k < n

theorem long_enough (L : List (List Nat)) : ∃ k, ∀ e, e ∈ L → e.length ≤ k := by
  induction L with
  | nil => exact ⟨0, by simp⟩
  | cons e L ih =>
    obtain ⟨k, hk⟩ := ih
    refine ⟨max e.length k, fun f hf => ?_⟩
    rcases List.mem_cons.1 hf with rfl | hf
    · omega
    · have := hk f hf; omega
theorem all_below (L : List (Int × Nat)) : ∃ n, ∀ x, x ∈ L → x.2 < n := by
  induction L with
  | nil => exact ⟨0, by simp⟩
  | cons e L ih =>
    obtain ⟨k, hk⟩ := ih
    refine ⟨max (e.2 + 1) k, fun f hf => ?_⟩
    rcases List.mem_cons.1 hf with rfl | hf
    · omega
    · have := hk f hf; omega

/-- **One evaluation is enough.** If both sides agree at the point 2ˢ, 2^(s·t), 2^(s·t²), …, and 2ˢ is larger than all coefficients together, then
they agree everywhere: at every point of every commutative ring. -/
theorem agree {h s : Nat} {P : Poly} {W : List (Nat × Poly)} (hP : Below (h + h - 1) P) (hW : ∀ r, r ∈ W → Below h r.2)
    (hs : sumC P + allC W < 2 ^ s) (he : sumA s (h + h - 1) P + allA s (h + h - 1) W = sumB s (h + h - 1) P + allB s (h + h - 1) W)
    {R : Type} [Lean.Grind.CommRing R] (x : Nat → R) : eval x P = sumSquares x W := by
  let t := h + h - 1
  let L := flat t P ++ rest t W
  obtain ⟨n, hn⟩ := all_below L
  obtain ⟨k, hk⟩ := long_enough ((P ++ W.flatMap fun r => r.2).map fun u => u.2.2)
  have lP : ∀ u, u ∈ P → u.2.2.length ≤ k := fun u hu => hk _ (List.mem_map.2 ⟨u, by simp [hu], rfl⟩)
  have lW : ∀ r, r ∈ W → ∀ u, u ∈ r.2 → u.2.2.length ≤ k := fun r hr u hu =>
    hk _ (List.mem_map.2 ⟨u, by simp only [List.mem_append, List.mem_flatMap]; exact .inr ⟨r, hr, hu⟩, rfl⟩)
  have hsize : size L < 2 ^ s := by
    have := size_flat t P; have := size_rest t W
    rw [size_append]; omega
  have hpoint : total (fun m => ((2 ^ s : Nat) : Int) ^ m) L = 0 := by
    rw [total_append, total_flat (g := fun u => ((2 ^ s : Nat) : Int) ^ place t u.2.2) fun _ _ => rfl,
      total_rest (g := fun u => ((2 ^ s : Nat) : Int) ^ place t u.2.2) fun _ _ u _ v _ => Int.pow_add _ _ _, weigh_point, weigh_all_point]
    simp only [t]; omega
  have := all_zero n hn hsize hpoint (digits x t k 0)
  rw [total_append, total_flat (g := fun u => mono x 0 u.2.2) fun u hu => digits_place (lP u hu) (hP u hu),
    total_rest (g := fun u => mono x 0 u.2.2) fun r hr u hu v hv => digits_add (lW r hr u hu) (lW r hr v hv) (hW r hr u hu) (hW r hr v hv),
    weigh_eval, weigh_squares] at this
  grind

section
open Std Lean.Grind
variable {R : Type} [CommRing R] [LE R] [LT R] [LawfulOrderLT R] [IsLinearOrder R] [OrderedRing R]
theorem square_nonneg (a : R) : 0 ≤ a * a := by
  rcases IsLinearOrder.le_total (0 : R) a with h | h
  · exact OrderedRing.mul_nonneg h h
  · exact OrderedRing.mul_nonneg_of_nonpos_of_nonpos h h
/-- A sum of squares with weights from ℕ is never negative, in any ordered ring: the whole numbers, the fractions, the real numbers. -/
theorem squares_nonneg (x : Nat → R) (W : List (Nat × Poly)) : 0 ≤ sumSquares x W := by
  induction W with
  | nil => simp only [sumSquares]; grind
  | cons r W ih =>
    obtain ⟨w, q⟩ := r
    have h := OrderedRing.mul_nonneg (OrderedRing.natCast_nonneg (R := R) (a := w)) (square_nonneg (eval x q))
    simp only [sumSquares]; grind
end
end LoomE4.Squares
