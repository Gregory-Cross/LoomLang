import LoomE4.Width
/-
How long the numbers of program 10 can get, for rows that are right or wrong. p and q of the loop start with 0 and 1, and one row
makes a·p + p′ of them, at most (a + 1) times the larger of the two before. So they stay below the product of all a + 1, the first
of them for a0.
-/
namespace LoomE4.PellBound

abbrev Row := Nat × Nat × Nat
def rowV (r : Row) : Value := .tuple [.nat r.1, .nat r.2.1, .nat r.2.2]
def rowsV (rs : List Row) : List Value := rs.map rowV
def RowFits (B : Nat) (r : Row) : Prop := bits r.1 ≤ B ∧ bits r.2.1 ≤ B ∧ bits r.2.2 ≤ B

/-- The state of the loop before row i. M bounds the two p and the two q. Nothing says that the rows before were right. -/
structure State (B d a0 : Nat) (rows : List Row) (M mp dp ap p2 p1 q2 q1 odd : Nat) : Prop where
  hB : 3 ≤ B
  hd : bits d ≤ B
  ha0 : bits a0 ≤ B
  hL : bits rows.length ≤ B
  hrows : ∀ r ∈ rows, RowFits B r
  hmp : bits mp ≤ B
  hdp : bits dp ≤ B
  hap : bits ap ≤ B
  hodd : odd ≤ 1
  hp2 : p2 ≤ M
  hp1 : p1 ≤ M
  hq2 : q2 ≤ M
  hq1 : q1 ≤ M

theorem mul_width {B K a p : Nat} (ha : bits a ≤ B) (hp : bits p ≤ K) : bits (a * p) ≤ B + K := by
  have h : bits (a * p) ≤ bits a + bits p := (lt_two_pow_iff_bits_le (by have := bits_pos a; omega)).1 lt_two_pow_mul
  omega
theorem add_width {B a p : Nat} (ha : bits a ≤ B) (hp : bits p ≤ B) : bits (a + p) ≤ B + 1 := by
  have h : bits (a + p) ≤ addHi (bits a) (bits p) := (add_range a p).2
  unfold addHi at h
  omega

theorem step_le {M a p p' : Nat} (hp : p ≤ M) (hp' : p' ≤ M) : a * p + p' ≤ M * (a + 1) := by
  have h := Nat.mul_le_mul_left a hp
  rw [Nat.mul_add, Nat.mul_comm M]
  omega

theorem State.seed {B d a0 : Nat} {rows : List Row} (hB : 3 ≤ B) (hd : bits d ≤ B) (ha0 : bits a0 ≤ B) (hL : bits rows.length ≤ B)
    (hrows : ∀ r ∈ rows, RowFits B r) : State B d a0 rows 1 0 1 a0 0 1 1 0 0 := by
  have h0 : bits 0 = 1 := by decide
  have h1 : bits 1 = 1 := by decide
  exact ⟨hB, hd, ha0, hL, hrows, by omega, by omega, ha0, by omega, by omega, by omega, by omega, by omega⟩

theorem State.next {B d a0 : Nat} {rows : List Row} {M mp dp ap p2 p1 q2 q1 odd : Nat} (h : State B d a0 rows M mp dp ap p2 p1 q2 q1 odd)
    {m z a : Nat} (hrow : (m, z, a) ∈ rows) : State B d a0 rows (M * (ap + 1)) m z a p1 (ap * p1 + p2) q1 (ap * q1 + q2) (1 - odd) := by
  obtain ⟨hm, hz, ha⟩ := h.hrows (m, z, a) hrow
  have hM : M ≤ M * (ap + 1) := Nat.le_mul_of_pos_right _ (by omega)
  exact ⟨h.hB, h.hd, h.ha0, h.hL, h.hrows, hm, hz, ha, by omega, Nat.le_trans h.hp1 hM, step_le h.hp1 h.hp2, Nat.le_trans h.hq1 hM, step_le h.hq1 h.hq2⟩

/-- All numbers that one turn of the loop pays for: what it is given, and each product and sum, also those that are made before a row is refused. -/
def loopTemps (d a0 L i mp dp ap p2 p1 q2 q1 odd m z a : Nat) : List Nat :=
  [0, 1, 2, 3, d, a0, L, i, mp, dp, ap, p2, p1, q2, q1, odd, m, z, a, m + mp, ap * dp, m * m, dp * z, m * m + dp * z, a * z, a0 + m, a + 1, (a + 1) * z,
   ap * p1, ap * q1, ap * p1 + p2, ap * q1 + q2, 1 - odd, i + 1, a0 + a0]

theorem State.temps {B d a0 : Nat} {rows : List Row} {i M mp dp ap p2 p1 q2 q1 odd : Nat} (h : State B d a0 rows M mp dp ap p2 p1 q2 q1 odd)
    {m z a : Nat} (hi : i < rows.length) (hrow : (m, z, a) ∈ rows) :
    ∀ v ∈ loopTemps d a0 rows.length i mp dp ap p2 p1 q2 q1 odd m z a, bits v ≤ max (2 * B + 2) (bits (M * (ap + 1))) := by
  obtain ⟨hm, hz, ha⟩ := h.hrows (m, z, a) hrow
  simp only at hm hz ha
  have hB := h.hB
  have h0 : bits 0 = 1 := by decide
  have h1 : bits 1 = 1 := by decide
  have h2 : bits 2 = 2 := by decide
  have h3 : bits 3 = 2 := by decide
  have h1' : bits 1 ≤ B := by omega
  have t1 := add_width hm h.hmp
  have t2 := mul_width h.hap h.hdp
  have t3 := mul_width hm hm
  have t4 := mul_width h.hdp hz
  have t5 := add_width t3 t4
  have t6 := mul_width ha hz
  have t7 := add_width h.ha0 hm
  have t8 := add_width ha h1'
  have t9 := mul_width t8 hz
  have t10 := add_width h.ha0 h.ha0
  have hd := h.hd
  have ha0 := h.ha0
  have hL := h.hL
  have hmp := h.hmp
  have hdp := h.hdp
  have hap := h.hap
  have i1 := bits_mono (Nat.le_of_lt hi)
  have i2 := bits_mono (show i + 1 ≤ rows.length from hi)
  have o1 := bits_mono h.hodd
  have o2 := bits_mono (show 1 - odd ≤ 1 by omega)
  have big : ∀ v, v ≤ M * (ap + 1) → bits v ≤ max (2 * B + 2) (bits (M * (ap + 1))) := fun v hv => Nat.le_trans (bits_mono hv) (Nat.le_max_right _ _)
  have hM : M ≤ M * (ap + 1) := Nat.le_mul_of_pos_right _ (by omega)
  have s1 : ap * p1 + p2 ≤ M * (ap + 1) := step_le h.hp1 h.hp2
  have s2 : ap * q1 + q2 ≤ M * (ap + 1) := step_le h.hq1 h.hq2
  have b1 := big _ (Nat.le_trans h.hp2 hM)
  have b2 := big _ (Nat.le_trans h.hp1 hM)
  have b3 := big _ (Nat.le_trans h.hq2 hM)
  have b4 := big _ (Nat.le_trans h.hq1 hM)
  have b5 := big _ (Nat.le_trans (Nat.le_add_right _ _) s1)
  have b6 := big _ (Nat.le_trans (Nat.le_add_right _ _) s2)
  have b7 := big _ s1
  have b8 := big _ s2
  clear big
  simp only [loopTemps, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true, and_true]
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;>
    first | assumption | omega
end LoomE4.PellBound
