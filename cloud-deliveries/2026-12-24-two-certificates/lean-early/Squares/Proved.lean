import Shelf4.Squares.Program
import Shelf4.Squares.Meaning
import Shelf4.Back
/-
Program 24: a run that returns 1 got a polynomial that is the given sum of squares. For every input, of whatever kind.
-/
namespace LoomE4.Squares
open Back

/-! ## The input as a value -/
def expVal (e : List Nat) : Value := .tuple (e.map .nat)
def termVal (u : Term) : Value := .tuple [.nat u.1, .nat u.2.1, expVal u.2.2]
def polyVal (p : Poly) : Value := .tuple (p.map termVal)
def squareVal (r : Nat × Poly) : Value := .tuple [.nat r.1, .nat 0, polyVal r.2]
/-- Two sizes, the polynomial, and the squares with their weights. -/
def input (h s : Nat) (P : Poly) (W : List (Nat × Poly)) : Value := .tuple [.nat h, .nat s, polyVal P, .tuple (W.map squareVal)]

/-! ## Sums from the last place down -/
theorem place_snoc (t : Nat) (e : List Nat) (d : Nat) : place t (e ++ [d]) = place t e + d * t ^ e.length := by
  induction e with
  | nil => simp [place]
  | cons n e ih => simp only [List.cons_append, place, ih, List.length_cons, Nat.pow_succ]; grind
section
variable (s t : Nat)
theorem sumA_snoc (p : Poly) (a b : Nat) (e : List Nat) : sumA s t (p ++ [(a, b, e)]) = sumA s t p + a * 2 ^ (s * place t e) := by
  induction p with
  | nil => simp [sumA]
  | cons u p ih => obtain ⟨a', b', e'⟩ := u; simp only [List.cons_append, sumA, ih]; omega
theorem sumB_snoc (p : Poly) (a b : Nat) (e : List Nat) : sumB s t (p ++ [(a, b, e)]) = sumB s t p + b * 2 ^ (s * place t e) := by
  induction p with
  | nil => simp [sumB]
  | cons u p ih => obtain ⟨a', b', e'⟩ := u; simp only [List.cons_append, sumB, ih]; omega
theorem sumC_snoc (p : Poly) (a b : Nat) (e : List Nat) : sumC (p ++ [(a, b, e)]) = sumC p + (a + b) := by
  induction p with
  | nil => simp [sumC]
  | cons u p ih => obtain ⟨a', b', e'⟩ := u; simp only [List.cons_append, sumC, ih]; omega
theorem allA_snoc (W : List (Nat × Poly)) (w : Nat) (q : Poly) : allA s t (W ++ [(w, q)]) = allA s t W + w * (sumA s t q * sumB s t q + sumA s t q * sumB s t q) := by
  induction W with
  | nil => simp [allA]
  | cons r W ih => obtain ⟨w', q'⟩ := r; simp only [List.cons_append, allA, ih]; omega
theorem allB_snoc (W : List (Nat × Poly)) (w : Nat) (q : Poly) : allB s t (W ++ [(w, q)]) = allB s t W + w * (sumA s t q * sumA s t q + sumB s t q * sumB s t q) := by
  induction W with
  | nil => simp [allB]
  | cons r W ih => obtain ⟨w', q'⟩ := r; simp only [List.cons_append, allB, ih]; omega
theorem allC_snoc (W : List (Nat × Poly)) (w : Nat) (q : Poly) : allC (W ++ [(w, q)]) = allC W + w * (sumC q * sumC q) := by
  induction W with
  | nil => simp [allC]
  | cons r W ih => obtain ⟨w', q'⟩ := r; simp only [List.cons_append, allC, ih]; omega
end

theorem of_add {x y : Value} {n : Nat} (h : (primEvent .add x y).2 = .nat n) : ∃ a b, x = .nat a ∧ y = .nat b ∧ n = a + b := by
  obtain ⟨a, b, rfl, rfl⟩ := of_op (by decide) (by decide) h; exact ⟨a, b, rfl, rfl, (Value.nat.inj h).symm⟩
theorem of_mul {x y : Value} {n : Nat} (h : (primEvent .mul x y).2 = .nat n) : ∃ a b, x = .nat a ∧ y = .nat b ∧ n = a * b := by
  obtain ⟨a, b, rfl, rfl⟩ := of_op (by decide) (by decide) h; exact ⟨a, b, rfl, rfl, (Value.nat.inj h).symm⟩
theorem of_shl {x y : Value} {n : Nat} (h : (primEvent .shl x y).2 = .nat n) : ∃ a b, x = .nat a ∧ y = .nat b ∧ n = a * 2 ^ b := by
  obtain ⟨a, b, rfl, rfl⟩ := of_op (by decide) (by decide) h; exact ⟨a, b, rfl, rfl, by rw [← Nat.shiftLeft_eq]; exact (Value.nat.inj h).symm⟩

/-- A list one longer, and what it says of places. -/
theorem snoc_places {α : Type} {f : α → Value} {v : Value} {xs : List α} {x : α} (h : ∀ i y, xs[i]? = some y → fld v i = f y)
    (hx : fld v xs.length = f x) : ∀ i y, (xs ++ [x])[i]? = some y → fld v i = f y := by
  intro i y hy
  rcases Nat.lt_trichotomy i xs.length with hi | rfl | hi
  · rw [List.getElem?_append_left hi] at hy; exact h i y hy
  · rw [List.getElem?_append_right (by omega)] at hy; simp at hy; rw [← hy]; exact hx
  · rw [List.getElem?_eq_none (by simp; omega)] at hy; cases hy

/-! ## From the answer back -/

theorem place_back {e : Value} {b t : Nat} : ∀ {j n z : Nat}, program.value 0 [e, .nat j, .nat b, .nat t, .nat n] = some (.nat z) →
    ∃ es : List Nat, es.length = j ∧ (∀ i d, es[i]? = some d → fld e i = .nat d) ∧ (∀ d, d ∈ es → d < b) ∧ z = n * t ^ j + place t es := by
  intro j
  induction j with
  | zero =>
    intro n z h
    body val_place body_place h
    obtain ⟨_, _, e1, e2, ⟨_, h⟩ | ⟨h0, _⟩⟩ := of_same h nat_ne
    · cases h; exact ⟨[], rfl, by simp, by simp, by simp [place]⟩
    · cases e1; cases e2; exact absurd rfl h0
  | succ j ih =>
    intro n z h
    body val_place body_place h
    obtain ⟨_, _, e1, e2, ⟨h0, _⟩ | ⟨_, h⟩⟩ := of_same h nat_ne
    · cases e1; cases e2; omega
    obtain ⟨d, _, hd, e3, ⟨hlt, h⟩ | ⟨_, h⟩⟩ := of_less h nat_ne
    · cases e3
      rw [hd] at h
      simp only [mul_nat, add_nat] at h
      obtain ⟨es, hl, hp, hb, rfl⟩ := ih h
      refine ⟨es ++ [d], by simp [hl], snoc_places hp (by rw [hl]; exact hd), ?_, ?_⟩
      · intro x hx
        rcases List.mem_append.1 hx with hx | hx
        · exact hb x hx
        · simp only [List.mem_singleton] at hx; omega
      · rw [place_snoc, hl, Nat.pow_succ]; grind
    · exact absurd (Option.some.inj h) (by simp)

/-- The number of fields, if there is one: then the value is a tuple. -/
theorem exps_back {e : Value} {b t z : Nat} (h : program.value 0 [e, (lengthEvent e).2, .nat b, .nat t, .nat 0] = some (.nat z)) :
    ∃ es, e = expVal es ∧ (∀ d, d ∈ es → d < b) ∧ z = place t es := by
  cases e with
  | tuple vs =>
    obtain ⟨es, hl, hp, hb, rfl⟩ := place_back (j := vs.length) h
    exact ⟨es, by rw [all_fields hl hp]; rfl, hb, by omega⟩
  | nat _ =>
    body val_place body_place h
    obtain ⟨_, _, e, _⟩ := of_same h nat_ne; exact absurd e.symm nat_ne
  | case _ _ _ =>
    body val_place body_place h
    obtain ⟨_, _, e, _⟩ := of_same h nat_ne; exact absurd e.symm nat_ne

/-- A value of three fields. -/
theorem of_three {r : Value} (h : (lengthEvent r).2 = .nat 3) : r = .tuple [fld r 0, fld r 1, fld r 2] := by
  obtain ⟨vs, rfl, hl⟩ := length_nat.1 h
  rcases vs with _ | ⟨u, _ | ⟨v, _ | ⟨w, _ | ⟨z, vs⟩⟩⟩⟩ <;> simp at hl
  rfl

theorem poly_back {p : Value} {b t s : Nat} : ∀ {i : Nat} {A B C v : Value} {a' b' c' : Nat},
    program.value 1 [p, .nat i, .nat b, .nat t, .nat s, A, B, C] = some v → fld v 0 = .nat a' → fld v 1 = .nat b' → fld v 2 = .nat c' →
    ∃ (q : Poly) (a0 b0 c0 : Nat), A = .nat a0 ∧ B = .nat b0 ∧ C = .nat c0 ∧ q.length = i ∧ (∀ j u, q[j]? = some u → fld p j = termVal u) ∧ Below b q ∧
      a' = a0 + sumA s t q ∧ b' = b0 + sumB s t q ∧ c' = c0 + sumC q := by
  intro i
  induction i with
  | zero =>
    intro A B C v a' b' c' h ha hb hc
    body val_poly body_poly h
    simp only [same_nat, ite_true, Option.some.injEq] at h
    subst h
    exact ⟨[], a', b', c', ha, hb, hc, rfl, by simp, fun _ h => by simp at h, rfl, rfl, rfl⟩
  | succ i ih =>
    intro A B C v a' b' c' h ha hb hc
    have hv : v ≠ .none := by rintro rfl; exact absurd ha.symm nat_ne
    body val_poly body_poly h
    simp only [same_nat, Nat.succ_ne_zero, ite_false] at h
    obtain ⟨_, _, h3, e, ⟨h0, h⟩ | ⟨_, h⟩⟩ := of_same h hv
    · cases e; subst h0
      obtain ⟨w, hw, h⟩ := Option.bind_eq_some_iff.1 h
      obtain ⟨q, _, _, _, eA, eB, eC, hl, hp, hbel, rfl, rfl, rfl⟩ := ih h ha hb hc
      obtain ⟨a0, _, rfl, eA1, rfl⟩ := of_add eA
      obtain ⟨x, _, hx, eA2, rfl⟩ := of_shl eA1
      obtain ⟨_, z, es, rfl, rfl⟩ := of_mul eA2
      cases es
      obtain ⟨b0, _, rfl, eB1, rfl⟩ := of_add eB
      obtain ⟨y, _, hy, eB2, rfl⟩ := of_shl eB1
      cases Value.nat.inj eB2
      obtain ⟨c0, _, rfl, eC1, rfl⟩ := of_add eC
      rw [hx, hy, add_nat] at eC1
      cases Value.nat.inj eC1
      obtain ⟨es, he, heb, rfl⟩ := exps_back hw
      refine ⟨q ++ [(x, y, es)], a0, b0, c0, rfl, rfl, rfl, by simp [hl], snoc_places hp ?_, ?_, ?_, ?_, ?_⟩
      · rw [hl, of_three h3, hx, hy, he]; rfl
      · intro u hu
        rcases List.mem_append.1 hu with hu | hu
        · exact hbel u hu
        · simp only [List.mem_singleton] at hu; subst hu; exact heb
      · rw [sumA_snoc]; omega
      · rw [sumB_snoc]; omega
      · rw [sumC_snoc]; omega
    · cases Option.some.inj h; exact absurd ha.symm nat_ne

theorem whole_poly_back {p : Value} {b t s : Nat} {v : Value} {a' b' c' : Nat}
    (h : program.value 1 [p, (lengthEvent p).2, .nat b, .nat t, .nat s, .nat 0, .nat 0, .nat 0] = some v)
    (ha : fld v 0 = .nat a') (hb : fld v 1 = .nat b') (hc : fld v 2 = .nat c') :
    ∃ q, p = polyVal q ∧ Below b q ∧ a' = sumA s t q ∧ b' = sumB s t q ∧ c' = sumC q := by
  have hv : v ≠ .none := by rintro rfl; exact absurd ha.symm nat_ne
  cases p with
  | tuple vs =>
    obtain ⟨q, _, _, _, ea, eb, ec, hl, hp, hbel, rfl, rfl, rfl⟩ := poly_back (i := vs.length) h ha hb hc
    cases ea; cases eb; cases ec
    exact ⟨q, by rw [all_fields hl hp]; rfl, hbel, by omega, by omega, by omega⟩
  | nat _ =>
    body val_poly body_poly h
    obtain ⟨_, _, e, _⟩ := of_same h hv; exact absurd e.symm nat_ne
  | case _ _ _ =>
    body val_poly body_poly h
    obtain ⟨_, _, e, _⟩ := of_same h hv; exact absurd e.symm nat_ne

theorem squares_back {W : Value} {h t : Nat} : ∀ {i : Nat} {s A B C : Value},
    program.value 2 [W, .nat i, .nat h, .nat t, s, A, B, C] = some (.nat 1) →
    ∃ (V : List (Nat × Poly)) (s0 a0 b0 c0 : Nat), s = .nat s0 ∧ A = .nat a0 ∧ B = .nat b0 ∧ C = .nat c0 ∧ V.length = i ∧
      (∀ j r, V[j]? = some r → fld W j = squareVal r) ∧ (∀ r, r ∈ V → Below h r.2) ∧
      a0 + allA s0 t V = b0 + allB s0 t V ∧ c0 + allC V < 2 ^ s0 := by
  intro i
  induction i with
  | zero =>
    intro s A B C hy
    body val_squares body_squares hy
    simp only [same_nat, ite_true] at hy
    obtain ⟨_, _, e, e', ⟨h0, hz⟩ | ⟨_, hy⟩⟩ := of_same hy nat_ne
    · cases e'; subst h0
      obtain ⟨c0, s0, rfl, rfl⟩ := of_op (by decide) (by decide) e
      obtain ⟨a0, b0, rfl, rfl, ⟨rfl, _⟩ | ⟨_, hz⟩⟩ := of_same hz nat_ne
      · refine ⟨[], s0, a0, a0, c0, rfl, rfl, rfl, rfl, rfl, by simp, by simp, rfl, ?_⟩
        rw [shr_nat] at e
        have e := Value.nat.inj e
        rw [Nat.shiftRight_eq_div_pow, Nat.div_eq_zero_iff] at e
        have := Nat.two_pow_pos s0
        simp only [allC]; omega
      · exact absurd (Option.some.inj hz) (by simp)
    · exact absurd (Option.some.inj hy) (by simp)
  | succ i ih =>
    intro s A B C hy
    body val_squares body_squares hy
    simp only [same_nat, Nat.succ_ne_zero, ite_false] at hy
    obtain ⟨_, _, h3, e, ⟨h0, hy⟩ | ⟨_, hy⟩⟩ := of_same hy nat_ne
    · cases e; subst h0
      obtain ⟨_, _, h1, e, ⟨h0, hy⟩ | ⟨_, hy⟩⟩ := of_same hy nat_ne
      · cases e; subst h0
        obtain ⟨v, hv, hy⟩ := Option.bind_eq_some_iff.1 hy
        obtain ⟨V, s0, _, _, _, rfl, eA, eB, eC, hl, hp, hbel, hsum, hsize⟩ := ih hy
        obtain ⟨a0, _, rfl, eA1, rfl⟩ := of_add eA
        obtain ⟨w, _, hw, eA2, rfl⟩ := of_mul eA1
        obtain ⟨m, _, hm, eA3, rfl⟩ := of_add eA2
        rw [hm] at eA3; cases Value.nat.inj eA3
        obtain ⟨a, b, ha, hb, rfl⟩ := of_mul hm
        obtain ⟨b0, _, rfl, eB1, rfl⟩ := of_add eB
        obtain ⟨c0, _, rfl, eC1, rfl⟩ := of_add eC
        obtain ⟨_, _, hw', eC2, rfl⟩ := of_mul eC1
        rw [hw] at hw'; cases Value.nat.inj hw'
        obtain ⟨c, _, hc, hc', rfl⟩ := of_mul eC2
        rw [hc] at hc'; cases Value.nat.inj hc'
        rw [hw, ha, hb] at eB1
        simp only [mul_nat, add_nat] at eB1
        cases Value.nat.inj eB1
        obtain ⟨q, hq, hqb, rfl, rfl, rfl⟩ := whole_poly_back hv ha hb hc
        refine ⟨V ++ [(w, q)], s0, a0, b0, c0, rfl, rfl, rfl, rfl, by simp [hl], snoc_places hp ?_, ?_, ?_, ?_⟩
        · rw [hl, of_three h3, hw, h1, hq]; rfl
        · intro r hr
          rcases List.mem_append.1 hr with hr | hr
          · exact hbel r hr
          · simp only [List.mem_singleton] at hr; subst hr; exact hqb
        · rw [allA_snoc, allB_snoc]; omega
        · rw [allC_snoc]; omega
      · exact absurd (Option.some.inj hy) (by simp)
    · exact absurd (Option.some.inj hy) (by simp)

/-- What a 1 of the program says about its input, of whatever kind. -/
theorem value_one {x : Value} (hy : program.value 3 [x] = some (.nat 1)) : ∃ h s P W, x = input h s P W ∧ Below (h + h - 1) P ∧
    (∀ r, r ∈ W → Below h r.2) ∧ sumC P + allC W < 2 ^ s ∧ sumA s (h + h - 1) P + allA s (h + h - 1) W = sumB s (h + h - 1) P + allB s (h + h - 1) W := by
  body val_main body_main hy
  obtain ⟨_, _, h4, e, ⟨h0, hy⟩ | ⟨_, hy⟩⟩ := of_same hy nat_ne
  · cases e; subst h0
    obtain ⟨vs, rfl, hl⟩ := length_nat.1 h4
    obtain ⟨x0, x1, x2, x3, rfl⟩ : ∃ x0 x1 x2 x3, vs = [x0, x1, x2, x3] := by
      rcases vs with _ | ⟨u, _ | ⟨v, _ | ⟨w, _ | ⟨z, _ | ⟨z', vs⟩⟩⟩⟩⟩ <;> simp at hl
      exact ⟨_, _, _, _, rfl⟩
    simp only [show fld (.tuple [x0, x1, x2, x3]) 0 = x0 from rfl, show fld (.tuple [x0, x1, x2, x3]) 1 = x1 from rfl,
      show fld (.tuple [x0, x1, x2, x3]) 2 = x2 from rfl, show fld (.tuple [x0, x1, x2, x3]) 3 = x3 from rfl] at hy
    obtain ⟨_, h, e, rfl, ⟨_, hy⟩ | ⟨_, hy⟩⟩ := of_less hy nat_ne
    · simp only [add_nat, sub_nat] at hy
      obtain ⟨v, hv, hy⟩ := Option.bind_eq_some_iff.1 hy
      obtain ⟨W, hW⟩ : ∃ W, x3 = .tuple W := by
        cases x3 with
        | tuple W => exact ⟨W, rfl⟩
        | nat _ => body val_squares body_squares hy; obtain ⟨_, _, e, _⟩ := of_same hy nat_ne; exact absurd e.symm nat_ne
        | case _ _ _ => body val_squares body_squares hy; obtain ⟨_, _, e, _⟩ := of_same hy nat_ne; exact absurd e.symm nat_ne
      subst hW
      obtain ⟨V, s, _, _, _, rfl, ha, hb, hc, hlen, hp, hbel, hsum, hsize⟩ := squares_back (i := W.length) hy
      obtain ⟨P, rfl, hP, rfl, rfl, rfl⟩ := whole_poly_back hv ha hb hc
      exact ⟨h, s, P, V, by rw [all_fields hlen hp]; rfl, hP, hbel, hsize, hsum⟩
    · exact absurd (Option.some.inj hy) (by simp)
  · exact absurd (Option.some.inj hy) (by simp)

/-! ## The theorems about runs -/

/-- **Whoever gets a 1 can trust it.** For every input, allowance and interruption: if a run returns 1, the input is a polynomial P and a list of weights
and polynomials, and P is Σ w · q², at every point of every commutative ring. -/
theorem squaresRun {σ : Schedule} {x : Value} {g : Pair} {o : Outcome} (hrun : Runs program σ x g o) (hr : o.result = .returned (.nat 1)) :
    ∃ h s P W, x = input h s P W ∧ ∀ {R : Type} [Lean.Grind.CommRing R] (y : Nat → R), eval y P = sumSquares y W := by
  obtain ⟨h, s, P, W, hx, hP, hW, hs, he⟩ := value_one (value_of_run hrun hr)
  exact ⟨h, s, P, W, hx, fun y => agree hP hW hs he y⟩

section
open Std Lean.Grind
/-- So it is never negative, in any ordered ring: the whole numbers, the fractions, the real numbers. -/
theorem neverNegative {σ : Schedule} {h s : Nat} {P : Poly} {W : Value} {g : Pair} {o : Outcome}
    (hrun : Runs program σ (.tuple [.nat h, .nat s, polyVal P, W]) g o) (hr : o.result = .returned (.nat 1))
    {R : Type} [CommRing R] [LE R] [LT R] [LawfulOrderLT R] [IsLinearOrder R] [OrderedRing R] (y : Nat → R) : 0 ≤ eval y P := by
  obtain ⟨_, _, Q, V, hx, he⟩ := squaresRun hrun hr
  have : P = Q := by
    simp only [input, polyVal, Value.tuple.injEq, List.cons.injEq, Value.nat.injEq] at hx
    refine (List.map_inj_right fun u v huv => ?_).1 hx.2.2.1
    obtain ⟨a, b, e⟩ := u; obtain ⟨c, d, f⟩ := v
    simp only [termVal, expVal, Value.tuple.injEq, List.cons.injEq, Value.nat.injEq, and_true] at huv
    obtain ⟨rfl, rfl, h⟩ := huv
    rw [(List.map_inj_right fun _ _ h => Value.nat.inj h).1 h]
  subst this
  rw [he]; exact squares_nonneg y V
end

/-! ## Right evidence gets its 1 -/

theorem place_say {e : List Nat} {b t : Nat} (hb : ∀ d, d ∈ e → d < b) : ∀ {j n : Nat}, j ≤ e.length →
    program.value 0 [expVal e, .nat j, .nat b, .nat t, .nat n] = some (.nat (n * t ^ j + place t (e.take j))) := by
  intro j
  induction j with
  | zero => intro n _; goes val_place body_place; simp [same_nat, place]
  | succ j ih =>
    intro n hj
    have hd : e[j]? = some e[j] := List.getElem?_eq_getElem (by omega)
    goes val_place body_place
    rw [show fld (expVal e) j = .nat e[j] from fld_field hd]
    simp only [same_nat, Nat.succ_ne_zero, ite_false, less_nat, hb e[j] (List.getElem_mem _), ite_true, mul_nat, add_nat]
    rw [ih (by omega), show e.take (j + 1) = e.take j ++ [e[j]] by rw [List.take_add_one, hd]; rfl, place_snoc, List.length_take, Nat.min_eq_left (by omega),
      Nat.pow_succ]
    congr 2; grind

/-- Like take, one place more. -/
theorem take_one {α : Type} {l : List α} {i : Nat} (h : i < l.length) : l.take (i + 1) = l.take i ++ [l[i]] := by
  rw [List.take_add_one, List.getElem?_eq_getElem h]; rfl

theorem poly_say {p : Poly} {b t s : Nat} (hb : Below b p) : ∀ {i A B C : Nat}, i ≤ p.length →
    program.value 1 [polyVal p, .nat i, .nat b, .nat t, .nat s, .nat A, .nat B, .nat C] =
      some (.tuple [.nat (A + sumA s t (p.take i)), .nat (B + sumB s t (p.take i)), .nat (C + sumC (p.take i))]) := by
  intro i
  induction i with
  | zero => intro A B C _; goes val_poly body_poly; simp [same_nat, sumA, sumB, sumC]
  | succ i ih =>
    intro A B C hi
    obtain ⟨⟨x, y, e⟩, hu⟩ : ∃ u, p[i] = u := ⟨_, rfl⟩
    goes val_poly body_poly
    rw [show fld (polyVal p) i = termVal (x, y, e) from fld_field (by rw [List.getElem?_eq_getElem (by omega), hu])]
    have he : program.value 0 [expVal e, .nat e.length, .nat b, .nat t, .nat 0] = some (.nat (place t e)) := by
      rw [place_say (hb (x, y, e) (by rw [← hu]; exact List.getElem_mem _)) (Nat.le_refl _)]; simp
    have hle : (lengthEvent (expVal e)).2 = .nat e.length := by simp [expVal, lengthEvent]
    simp only [show (lengthEvent (termVal (x, y, e))).2 = .nat 3 from rfl, same_nat, Nat.succ_ne_zero, ite_false, ite_true,
      show fld (termVal (x, y, e)) 0 = .nat x from rfl, show fld (termVal (x, y, e)) 1 = .nat y from rfl, show fld (termVal (x, y, e)) 2 = expVal e from rfl,
      hle, he, Option.bind_some, mul_nat, shl_nat, add_nat, Nat.shiftLeft_eq]
    rw [ih (by omega), take_one (by omega), hu, sumA_snoc, sumB_snoc, sumC_snoc]
    simp only [Nat.add_assoc, Nat.add_comm]

theorem whole_poly_say {p : Poly} {b t s : Nat} (hb : Below b p) :
    program.value 1 [polyVal p, (lengthEvent (polyVal p)).2, .nat b, .nat t, .nat s, .nat 0, .nat 0, .nat 0] =
      some (.tuple [.nat (sumA s t p), .nat (sumB s t p), .nat (sumC p)]) := by
  rw [show (lengthEvent (polyVal p)).2 = .nat p.length by simp [polyVal, lengthEvent], poly_say hb (Nat.le_refl _)]
  simp

theorem squares_say {W : List (Nat × Poly)} {h t s : Nat} (hb : ∀ r, r ∈ W → Below h r.2) : ∀ {i A B C : Nat}, i ≤ W.length →
    A + allA s t (W.take i) = B + allB s t (W.take i) → C + allC (W.take i) < 2 ^ s →
    program.value 2 [.tuple (W.map squareVal), .nat i, .nat h, .nat t, .nat s, .nat A, .nat B, .nat C] = some (.nat 1) := by
  intro i
  induction i with
  | zero =>
    intro A B C _ hs hc
    goes val_squares body_squares
    simp only [List.take_zero, allA, allB, allC, Nat.add_zero] at hs hc
    have : C >>> s = 0 := by rw [Nat.shiftRight_eq_div_pow]; exact Nat.div_eq_of_lt hc
    simp only [same_nat, ite_true, shr_nat, this, hs]
  | succ i ih =>
    intro A B C hi hs hc
    obtain ⟨⟨w, q⟩, hu⟩ : ∃ u, W[i] = u := ⟨_, rfl⟩
    rw [take_one (by omega), hu] at hs hc
    rw [allA_snoc, allB_snoc] at hs; rw [allC_snoc] at hc
    goes val_squares body_squares
    rw [show fld (.tuple (W.map squareVal)) i = squareVal (w, q) from fld_field (by rw [List.getElem?_eq_getElem (by omega), hu])]
    simp only [show (lengthEvent (squareVal (w, q))).2 = .nat 3 from rfl, same_nat, Nat.succ_ne_zero, ite_false, ite_true,
      show fld (squareVal (w, q)) 0 = .nat w from rfl, show fld (squareVal (w, q)) 1 = .nat 0 from rfl, show fld (squareVal (w, q)) 2 = polyVal q from rfl]
    rw [whole_poly_say (hb (w, q) (by rw [← hu]; exact List.getElem_mem _))]
    simp only [Option.bind_some, show ∀ a b c : Value, fld (.tuple [a, b, c]) 0 = a from fun _ _ _ => rfl, show ∀ a b c : Value, fld (.tuple [a, b, c]) 1 = b from fun _ _ _ => rfl,
      show ∀ a b c : Value, fld (.tuple [a, b, c]) 2 = c from fun _ _ _ => rfl, mul_nat, add_nat]
    exact ih (by omega) (by omega) (by omega)

/-- At the point that the program takes, a monomial is a power of two. -/
theorem mono_point (s t : Nat) (e : List Nat) (i : Nat) : mono (fun j => ((2 ^ (s * t ^ j) : Nat) : Int)) i e = ((2 ^ (s * (t ^ i * place t e)) : Nat) : Int) := by
  induction e generalizing i with
  | nil => simp [mono, place]
  | cons n e ih =>
    simp only [mono, ih, place]
    rw [show s * (t ^ i * (n + t * place t e)) = s * t ^ i * n + s * (t ^ (i + 1) * place t e) by rw [Nat.pow_succ]; grind, Nat.pow_add _ (s * t ^ i * n),
      Nat.pow_mul _ (s * t ^ i), Int.natCast_mul, Int.natCast_pow (2 ^ (s * t ^ i)) n]
theorem eval_point (s t : Nat) (p : Poly) : eval (fun j => ((2 ^ (s * t ^ j) : Nat) : Int)) p = (sumA s t p : Int) - (sumB s t p : Int) := by
  induction p with
  | nil => rfl
  | cons u p ih =>
    obtain ⟨a, b, e⟩ := u
    simp only [eval, ih, mono_point, Nat.pow_zero, Nat.one_mul, sumA, sumB, Int.natCast_add, Int.natCast_mul]
    show ((a : Int) - (b : Int)) * _ + _ = _
    grind
theorem squares_point (s t : Nat) (W : List (Nat × Poly)) : sumSquares (fun j => ((2 ^ (s * t ^ j) : Nat) : Int)) W = (allB s t W : Int) - (allA s t W : Int) := by
  induction W with
  | nil => rfl
  | cons r W ih =>
    obtain ⟨w, q⟩ := r
    simp only [sumSquares, ih, eval_point, allA, allB, Int.natCast_add, Int.natCast_mul]
    show (w : Int) * _ + _ = _
    grind

/-- If P is Σ w · q² at all whole numbers, and the two sizes are large enough, the program returns 1 from every allowance that covers a certain price. -/
theorem accepted {h s : Nat} {P : Poly} {W : List (Nat × Poly)} (h0 : 0 < h) (hP : Below (h + h - 1) P) (hW : ∀ r, r ∈ W → Below h r.2)
    (hs : sumC P + allC W < 2 ^ s) (he : ∀ y : Nat → Int, eval y P = sumSquares y W) : ∃ p, Returns program (input h s P W) (.nat 1) p := by
  refine returns_of_value (P := program) (show program.value 3 [input h s P W] = _ from ?_)
  have hsum : sumA s (h + h - 1) P + allA s (h + h - 1) W = sumB s (h + h - 1) P + allB s (h + h - 1) W := by
    have := he fun j => ((2 ^ (s * (h + h - 1) ^ j) : Nat) : Int)
    rw [eval_point, squares_point] at this; omega
  goes val_main body_main
  simp only [show (lengthEvent (input h s P W)).2 = .nat 4 from rfl, same_nat, ite_true, show fld (input h s P W) 0 = .nat h from rfl, show fld (input h s P W) 1 = .nat s from rfl,
    show fld (input h s P W) 2 = polyVal P from rfl, show fld (input h s P W) 3 = .tuple (W.map squareVal) from rfl, less_nat, h0, add_nat, sub_nat]
  rw [whole_poly_say hP]
  simp only [Option.bind_some, show ∀ a b c : Value, fld (.tuple [a, b, c]) 0 = a from fun _ _ _ => rfl, show ∀ a b c : Value, fld (.tuple [a, b, c]) 1 = b from fun _ _ _ => rfl,
    show ∀ a b c : Value, fld (.tuple [a, b, c]) 2 = c from fun _ _ _ => rfl]
  rw [show (lengthEvent (.tuple (W.map squareVal))).2 = .nat W.length by simp [lengthEvent]]
  exact squares_say hW (Nat.le_refl _) (by simpa using hsum) (by simpa using hs)

/-- There are such sizes for every polynomial and all squares. -/
theorem sizes (P : Poly) (W : List (Nat × Poly)) : ∃ h s, 0 < h ∧ Below (h + h - 1) P ∧ (∀ r, r ∈ W → Below h r.2) ∧ sumC P + allC W < 2 ^ s := by
  have one : ∀ L : List Nat, ∃ h, ∀ n, n ∈ L → n < h := by
    intro L
    induction L with
    | nil => exact ⟨0, by simp⟩
    | cons n L ih =>
      obtain ⟨h, hh⟩ := ih
      refine ⟨max (n + 1) h, fun m hm => ?_⟩
      rcases List.mem_cons.1 hm with rfl | hm
      · omega
      · have := hh m hm; omega
  obtain ⟨h, hh⟩ := one ((P ++ W.flatMap fun r => r.2).flatMap fun u => u.2.2)
  refine ⟨h + 1, sumC P + allC W, by omega, fun u hu n hn => ?_, fun r hr u hu n hn => ?_, Nat.lt_two_pow_self⟩
  · have := hh n (List.mem_flatMap.2 ⟨u, List.mem_append_left _ hu, hn⟩); omega
  · have := hh n (List.mem_flatMap.2 ⟨u, List.mem_append_right _ (List.mem_flatMap.2 ⟨r, hr, hu⟩), hn⟩); omega

theorem admitted : program.admitted = true := by decide +kernel
theorem screened : program.screened = true := by decide +kernel
theorem ok_poly (p : Poly) : Value.ok program (polyVal p) = true := by
  simp only [polyVal, Value.ok]
  rw [Value.allOk_iff]; intro v hv
  obtain ⟨u, _, rfl⟩ := List.mem_map.1 hv
  simp [termVal, expVal, Value.ok, Value.allOk, ok_nats program]
/-- The edition lets every input of this form in, with right evidence or wrong. -/
theorem enters (h s : Nat) (P : Poly) (W : List (Nat × Poly)) : program.enters none (input h s P W) = true := by
  have hw : Value.allOk program (W.map squareVal) = true := by
    rw [Value.allOk_iff]; intro v hv
    obtain ⟨u, _, rfl⟩ := List.mem_map.1 hv
    simp [squareVal, Value.ok, Value.allOk, ok_poly]
  simp [Program.enters, admitted, screened, Program.scheduleOk, input, Value.ok, Value.allOk, ok_poly, hw]
end LoomE4.Squares
