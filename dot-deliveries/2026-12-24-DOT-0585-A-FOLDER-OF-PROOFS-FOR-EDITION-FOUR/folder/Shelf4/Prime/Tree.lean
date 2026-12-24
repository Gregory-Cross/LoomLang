import Shelf4.Prime.Arithmetic
import Shelf4.Prime.Lucas
/-
Which certificates `rows` and `prime` accept, first as equations of the program (`rows_iff`, `prime_iff`), then as `Good`: a certificate
is accepted exactly if it is right, and a right one shows that its number is prime.
-/
namespace LoomE4.ShelfPrime
open LoomE3.ShelfPrime

theorem rows_def (vs) : program.value 4 vs = ev program.value vs rowsBody := value_plain rfl rfl
theorem prime_def (vs) : program.value 5 vs = ev program.value vs primeBody := value_plain rfl rfl

/-- The comparisons and guards of `rows` and `prime` as statements. -/
macro "judge" loc:(Lean.Parser.Tactic.location)? : tactic => `(tactic| simp only [is_cmp not_yes_none,
  is_test not_yes_none (mt is_some.1 not_yes_no), is_guard not_yes_none (mt is_some.1 not_yes_no), is_onCase not_yes_none,
  is_some, not_yes_no, yes_yes, tag_lt, tag_eq, tag_gt, tag_le, tag_ne, tag_ge, length_nat, add_nat, sub_nat, Value.nat.injEq,
  exists_and_left, exists_eq_left', exists_eq_left, and_false, and_true, false_or, or_false, Nat.zero_le, true_and,
  Option.bind_some] $[$loc]?)

/-- When `rows` accepts from row i on: at the end if the product is n − 1, and before it if row i is right and the rest is accepted. -/
theorem rows_iff (n lim g : Nat) (fs : List Value) (i prev acc : Nat) (hn : 1 < n) (hg : g < n) (ha : acc ≤ lim) :
    Is Yes (program.value 4 [.nat n, .nat lim, .nat g, .tuple fs, .nat i, .nat prev, .nat acc, .nat fs.length]) ↔
      i = fs.length ∧ acc = lim ∨
      ∃ q k t c, fs[i]? = some (.tuple [.nat q, .nat k, .nat t, c]) ∧ prev < q ∧ q < n ∧ 0 < k ∧ k ≤ lim ∧ 0 < t ∧ t ≤ lim ∧
        q * t = lim ∧ Is Yes (program.value 5 [.nat q, c]) ∧ g ^ t % n ≠ 1 ∧ 0 < capped lim acc q k ∧
        Is Yes (program.value 4 [.nat n, .nat lim, .nat g, .tuple fs, .nat (i + 1), .nat q, .nat (capped lim acc q k), .nat fs.length]) := by
  rw [rows_def,rowsBody,Generated.body_rows]
  read
  judge
  by_cases hi : i < fs.length
  · have hf : fs[i]? = some fs[i] := List.getElem?_eq_getElem hi
    have hw : (getEvent (.tuple fs) (.nat i)).2 = fs[i] := by rw [get_nat, hf]; rfl
    simp only [hw, hf, hi, Nat.ne_of_lt hi, false_and, or_false, false_or, true_and]
    generalize fs[i] = w
    constructor
    · intro h
      obtain ⟨_, ⟨vs, rfl, rfl⟩, h4, q, hq, k, hk, t, ht, h⟩ := h
      obtain ⟨a, b, c, d, rfl⟩ : ∃ a b c d, vs = [a, b, c, d] := by
        rcases vs with _ | ⟨a, _ | ⟨b, _ | ⟨c, _ | ⟨d, _ | ⟨e, vs⟩⟩⟩⟩⟩ <;> simp at h4 ⊢
      cases hq; cases hk; cases ht
      refine ⟨q, k, t, d, rfl, ?_⟩
      simp only [getEvent, List.getElem?_cons_zero, List.getElem?_cons_succ, mul_value] at h
      judge at h
      obtain ⟨hq, h⟩ := h
      simp only [pow_value hg hn, prod_value lim acc q k ha (Nat.zero_lt_of_lt hq)] at h
      judge at h
      exact ⟨hq, h⟩
    · rintro ⟨q, k, t, c, ⟨⟩, hq, h⟩
      refine ⟨4, ⟨_, rfl, rfl⟩, rfl, ?_⟩
      simp only [getEvent, List.getElem?_cons_zero, List.getElem?_cons_succ, mul_value, pow_value hg hn,
        prod_value lim acc q k ha (Nat.zero_lt_of_lt hq)]
      judge
      exact ⟨hq, h⟩
  · simp [hi]

/-- When `prime` accepts a certificate c for n. -/
theorem prime_iff (n : Nat) (c : Value) : Is Yes (program.value 5 [.nat n, c]) ↔
    n = 2 ∧ c = .case ⟨"pcert", 2⟩ 0 (.tuple []) ∨
    ∃ g fs, c = .case ⟨"pcert", 2⟩ 1 (.tuple [.nat g, .tuple fs]) ∧ 2 < n ∧ 1 < g ∧ g < n ∧ 0 < fs.length ∧
      Is Yes (program.value 4 [.nat n, .nat (n - 1), .nat g, .tuple fs, .nat 0, .nat 1, .nat 1, .nat fs.length]) ∧
      g ^ (n - 1) % n = 1 := by
  rw [prime_def,primeBody,Generated.body_prime]
  read
  judge
  constructor
  · rintro ⟨h1, j, v, rfl, h⟩
    split at h
    · subst_vars
      judge at h
      obtain ⟨h2, _, ⟨vs, rfl, rfl⟩, h⟩ := h
      exact .inl ⟨h2, by rw [List.length_eq_zero_iff.1 h]⟩
    · split at h
      · subst_vars
        judge at h
        obtain ⟨h2, _, ⟨vs, rfl, rfl⟩, hl, g, hg, h⟩ := h
        obtain ⟨a, b, rfl⟩ : ∃ a b, vs = [a, b] := by
          rcases vs with _ | ⟨a, _ | ⟨b, _ | ⟨c, vs⟩⟩⟩ <;> simp at hl ⊢
        cases hg
        simp only [get_first, get_second] at h
        judge at h
        obtain ⟨hg1, hgn, _, ⟨fs, rfl, rfl⟩, h⟩ := h
        simp only [lengthEvent, pow_value hgn h1] at h
        judge at h
        obtain ⟨_, ⟨_, ⟨⟩, rfl⟩, h⟩ := h
        exact .inr ⟨g, fs, rfl, h2, hg1, hgn, h⟩
      · exact absurd h is_none
  · rintro (⟨rfl, rfl⟩ | ⟨g, fs, rfl, h2, hg1, hgn, h⟩)
    · refine ⟨by omega, 0, _, rfl, ?_⟩
      simp only [ite_true]
      judge
      exact ⟨0, ⟨[], rfl, rfl⟩, rfl⟩
    · refine ⟨by omega, 1, _, rfl, ?_⟩
      simp only [Nat.reduceEqDiff, ite_true, ite_false, get_first, get_second, pow_value hgn (by omega : 1 < n)]
      judge
      exact ⟨h2, 2, ⟨_, rfl, rfl⟩, rfl, hg1, hgn, _, ⟨_, rfl, rfl⟩, _, ⟨_, rfl, rfl⟩, h⟩

/-! ## Right certificates -/

mutual
/-- c is a right certificate for n. Either n = 2 and c is the leaf; or n > 2 and c holds a number g between 1 and n with
g^(n−1) = 1 modulo n, and at least one row, all of them right. -/
inductive Good : Nat → Value → Prop where
  | leaf : Good 2 (.case ⟨"pcert", 2⟩ 0 (.tuple []))
  | node {n g fs} : 2 < n → 1 < g → g < n → 0 < fs.length → GoodRows n g fs 0 1 1 → g ^ (n - 1) % n = 1 →
      Good n (.case ⟨"pcert", 2⟩ 1 (.tuple [.nat g, .tuple fs]))
/-- The rows fs from number i on are right, if `prev` was the last q and acc the product of the q^k before. A row is ⟨q, k, t, c⟩ with
q·t = n − 1 and g^t ≠ 1 modulo n, and c is a right certificate for q. The q rise, and the product of all q^k is n − 1. -/
inductive GoodRows : Nat → Nat → List Value → Nat → Nat → Nat → Prop where
  | done {n g fs prev} : GoodRows n g fs fs.length prev (n - 1)
  | next {n g fs i prev acc q k t c} : fs[i]? = some (.tuple [.nat q, .nat k, .nat t, c]) → prev < q → 0 < k → q * t = n - 1 →
      g ^ t % n ≠ 1 → Good q c → acc * q ^ k ≤ n - 1 → GoodRows n g fs (i + 1) q (acc * q ^ k) → GoodRows n g fs i prev acc
end

/-- What the program tests beside this follows: q, k and t are less than n, and t and the product aren't 0. -/
theorem row_bounds {n q k t acc : Nat} (hn : 1 < n) (hq : 1 < q) (ha : 0 < acc) (ht : q * t = n - 1) (hk : acc * q ^ k ≤ n - 1) :
    q < n ∧ k ≤ n - 1 ∧ 0 < t ∧ t ≤ n - 1 ∧ 0 < acc * q ^ k := by
  have h0 : 0 < t := Nat.pos_of_ne_zero fun h => by subst h; omega
  have h1 : q * 1 ≤ q * t := Nat.mul_le_mul_left q h0
  have h2 : 1 * t ≤ q * t := Nat.mul_le_mul_right t (by omega)
  have h3 : k < q ^ k := Nat.lt_pow_self hq
  have h4 : 1 * q ^ k ≤ acc * q ^ k := Nat.mul_le_mul_right _ ha
  omega

theorem rows_good {n g : Nat} {fs : List Value} (hn : 1 < n) (hg : g < n)
    (child : ∀ q c, q < n → Is Yes (program.value 5 [.nat q, c]) → Good q c) (i prev acc : Nat) (hp : 0 < prev) (ha : acc ≤ n - 1)
    (h : Is Yes (program.value 4 [.nat n, .nat (n - 1), .nat g, .tuple fs, .nat i, .nat prev, .nat acc, .nat fs.length])) :
    GoodRows n g fs i prev acc := by
  rcases (rows_iff n (n - 1) g fs i prev acc hn hg ha).1 h with ⟨rfl, rfl⟩ | ⟨q, k, t, c, hr, h1, h2, h3, h4, h5, h6, h7, h8, h9, h10, h11⟩
  · exact .done
  · have hi : i < fs.length := (List.getElem?_eq_some_iff.1 hr).1
    have hc : acc * q ^ k ≤ n - 1 := by unfold capped at h10; split at h10 <;> omega
    rw [show capped (n - 1) acc q k = acc * q ^ k from ite_eq_left hc] at h11
    exact .next hr h1 h3 h7 h9 (child q c h2 h8) hc (rows_good hn hg child (i + 1) q _ (by omega) hc h11)
termination_by fs.length - i

theorem good_of_yes (n : Nat) (c : Value) (h : Is Yes (program.value 5 [.nat n, c])) : Good n c := by
  rcases (prime_iff n c).1 h with ⟨rfl, rfl⟩ | ⟨g, fs, rfl, h1, h2, h3, h4, h5, h6⟩
  · exact .leaf
  · exact .node h1 h2 h3 h4 (rows_good (by omega) h3 (fun q c _ h => good_of_yes q c h) 0 1 1 (by omega) (by omega) h5) h6
termination_by n

/-- A right certificate shows that n is prime. -/
theorem good_prime {n c} (h : Good n c) : PrimeNat n := by
  refine Good.rec (motive_1 := fun n _ _ => PrimeNat n)
    (motive_2 := fun n g _ _ _ acc _ => ∃ rs, (∀ r ∈ rs, FactorOK n g r) ∧ acc * product rs = n - 1) twoPrime ?_ ?_ ?_ h
  · intro n g fs h1 _ _ _ _ h6 ⟨rs, hr, hp⟩
    exact lucas (by omega) rs hr (by omega) h6
  · intro n g fs prev; exact ⟨[], by simp, by simp [product]⟩
  · intro n g fs i prev acc q k t c _ _ _ ht hu _ _ _ hq ⟨rs, hr, hp⟩
    refine ⟨⟨q, k, t⟩ :: rs, fun r h => ?_, by rw [product, ← Nat.mul_assoc, hp]⟩
    rcases List.mem_cons.1 h with rfl | h
    · exact ⟨hq, ht, hu⟩
    · exact hr r h

/-- And `prime` accepts it. -/
theorem yes_of_good {n c} (h : Good n c) : Is Yes (program.value 5 [.nat n, c]) := by
  refine Good.rec (motive_1 := fun n c _ => Is Yes (program.value 5 [.nat n, c]))
    (motive_2 := fun n g fs i prev acc _ => 1 < n → g < n → 0 < prev → 0 < acc → acc ≤ n - 1 →
      Is Yes (program.value 4 [.nat n, .nat (n - 1), .nat g, .tuple fs, .nat i, .nat prev, .nat acc, .nat fs.length])) ?_ ?_ ?_ ?_ h
  · exact (prime_iff _ _).2 (.inl ⟨rfl, rfl⟩)
  · intro n g fs h1 h2 h3 h4 _ h6 ih
    exact (prime_iff _ _).2 (.inr ⟨g, fs, rfl, h1, h2, h3, h4, ih (by omega) h3 (by omega) (by omega) (by omega), h6⟩)
  · intro n g fs prev hn hg _ _ ha
    exact (rows_iff _ _ _ _ _ _ _ hn hg ha).2 (.inl ⟨rfl, rfl⟩)
  · intro n g fs i prev acc q k t c hr hp hk ht hu _ hc _ ihc ihr hn hg hp0 ha0 ha
    obtain ⟨b1, b2, b3, b4, b5⟩ := row_bounds hn (by omega) ha0 ht hc
    have e : capped (n - 1) acc q k = acc * q ^ k := ite_eq_left hc
    refine (rows_iff _ _ _ _ _ _ _ hn hg ha).2 (.inr ⟨q, k, t, c, hr, hp, b1, hk, b2, b3, b4, ht, ihc, hu, ?_⟩)
    rw [e]
    exact ⟨b5, ihr hn hg (by omega) b5 hc⟩

end LoomE4.ShelfPrime
