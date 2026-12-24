import Shelf4.Loops
import Shelf4.Inequalities.Program
import Shelf4.Inequalities.Math
/-
What each definition of program 24 returns: two numbers whose difference is a sum, or a yes exactly if something holds.
A sum of products with signs is kept as two sums p and q of naturals, the products above 0 and those below; it is p − q.
-/
namespace LoomE4.Inequalities

/-- A number with a sign, as the program writes it: `signed.0(u)` is u and `signed.1(u)` is −u. -/
def IsNum (v : Value) : Prop := ∃ j u, j < 2 ∧ v = .case ⟨"signed", 2⟩ j (.nat u)
/-- The whole number that v stands for; 0 if it stands for none. -/
def int : Value → Int
  | .case _ 0 (.nat u) => u
  | .case _ _ (.nat u) => -u
  | _ => 0
/-- The tuple of two naturals p and q with p − q = z. -/
def Pair2 (z : Int) (w : Value) : Prop := ∃ p q : Nat, w = .tuple [.nat p, .nat q] ∧ (p : Int) - q = z
/-- Fields 0 and 1 of w are naturals. -/
def Two (w : Value) : Prop := ∃ p q : Nat, w⟦0⟧ = .nat p ∧ w⟦1⟧ = .nat q
theorem two_none : ¬ Two .none := by simp [Two, Value.none, option, getEvent]
theorem two_tuple {x y : Value} : Two (.tuple [x, y]) ↔ ∃ p q, x = .nat p ∧ y = .nat q := by simp [Two, get_nat]

/-- f 0 + … + f (n-1) for whole numbers -/
def isum (n : Nat) (f : Nat → Int) : Int := match n with
  | 0 => 0
  | n + 1 => isum n f + f n
theorem isum_rat {n : Nat} {f : Nat → Int} : ((isum n f : Int) : Rat) = sum n fun j => (f j : Rat) := by
  induction n with
  | zero => rfl
  | succ n ih => rw [isum, sum, Rat.intCast_add, ih]

theorem add_is {x y : Value} {n} : (primEvent .add x y).2 = .nat n ↔ ∃ a b, x = .nat a ∧ y = .nat b ∧ a + b = n := by
  cases x <;> cases y <;> simp [primEvent, Value.none, option]
theorem mul_is {x y : Value} {n} : (primEvent .mul x y).2 = .nat n ↔ ∃ a b, x = .nat a ∧ y = .nat b ∧ a * b = n := by
  cases x <;> cases y <;> simp [primEvent, Value.none, option]
theorem mul_nat {x y : Nat} : (primEvent .mul (.nat x) (.nat y)).2 = .nat (x * y) := rfl
theorem cmp_zero {i : Nat} {a b c : Option Value} : cmp (.nat (i + 1)) (.nat 0) a b c = c := by simp [cmp]
theorem cmp_00 {a b c : Option Value} : cmp (.nat 0) (.nat 0) a b c = b := by simp [cmp]

/-! ## The sums -/

theorem minus_two {b d : Value} (h : Is Two (program.value 0 [b, d])) : IsNum b ∧ ∃ m, d = .nat m := by
  revert h
  rw [value_plain (e := minusBody) rfl rfl, minusBody]; reads
  rw [is_onCase two_none]
  rintro ⟨j, v, rfl, h⟩
  split at h
  · subst_vars; rw [is_some, two_tuple] at h
    obtain ⟨_, _, _, h⟩ := h; obtain ⟨a, m, rfl, rfl, _⟩ := mul_is.1 h; exact ⟨⟨0, a, by omega, rfl⟩, m, rfl⟩
  · split at h
    · subst_vars; rw [is_some, two_tuple] at h
      obtain ⟨_, _, h, _⟩ := h; obtain ⟨a, m, rfl, rfl, _⟩ := mul_is.1 h; exact ⟨⟨1, a, by omega, rfl⟩, m, rfl⟩
    · exact absurd h is_none
theorem minus_value {b : Value} {m : Nat} (h : IsNum b) : Is (Pair2 (-(int b * m))) (program.value 0 [b, .nat m]) := by
  obtain ⟨j, u, hj, rfl⟩ := h
  rw [value_plain (e := minusBody) rfl rfl, minusBody]; reads
  have : j = 0 ∨ j = 1 := by omega
  rcases this with rfl | rfl
  · exact ⟨_, rfl, 0, u * m, rfl, by simp [int]⟩
  · exact ⟨_, rfl, u * m, 0, rfl, by simp [int, Int.neg_mul]⟩

/-- One product more in a sum. `g` is what goes on with the two sums; `a` and `x` are the factors. -/
theorem term_two {a x p q : Value} {g : Value → Value → Option Value} {S : Value → Prop} (hS : ¬ S .none)
    (hg : ∀ p q, Is S (g p q) → ∃ m n, p = .nat m ∧ q = .nat n)
    (h : Is S (onCase ⟨"signed", 2⟩ a fun u j => if 0 = j then
        onCase ⟨"signed", 2⟩ x fun v j => if 0 = j then g (primEvent .add p (primEvent .mul u v).2).2 q else if 1 = j then g p (primEvent .add q (primEvent .mul u v).2).2 else none
      else if 1 = j then
        onCase ⟨"signed", 2⟩ x fun v j => if 0 = j then g p (primEvent .add q (primEvent .mul u v).2).2 else if 1 = j then g (primEvent .add p (primEvent .mul u v).2).2 q else none
      else none)) : IsNum a ∧ IsNum x ∧ ∃ m n m' n' : Nat, p = .nat m ∧ q = .nat n ∧ Is S (g (.nat m') (.nat n')) ∧ (m' : Int) - n' = m - n + int a * int x := by
  rw [is_onCase hS] at h
  obtain ⟨j, u, rfl, h⟩ := h
  have left {j k : Nat} (hj : j < 2) (hk : k < 2) {v : Value} (h : Is S (g (primEvent .add p (primEvent .mul u v).2).2 q)) (hjk : j = k) :
      IsNum (.case ⟨"signed", 2⟩ j u) ∧ IsNum (.case ⟨"signed", 2⟩ k v) ∧ ∃ m n m' n' : Nat, p = .nat m ∧ q = .nat n ∧ Is S (g (.nat m') (.nat n')) ∧
        (m' : Int) - n' = m - n + int (.case ⟨"signed", 2⟩ j u) * int (.case ⟨"signed", 2⟩ k v) := by
    obtain ⟨m', n, h1, rfl⟩ := hg _ _ h
    have h1' := h1
    obtain ⟨m, _, rfl, h2, rfl⟩ := add_is.1 h1
    obtain ⟨a, b, rfl, rfl, rfl⟩ := mul_is.1 h2
    refine ⟨⟨j, a, hj, rfl⟩, ⟨k, b, hk, rfl⟩, m, n, m + a * b, n, rfl, rfl, h1' ▸ h, ?_⟩
    have : j = 0 ∨ j = 1 := by omega
    subst hjk; rcases this with rfl | rfl <;> simp [int, Int.neg_mul_neg] <;> omega
  have right {j k : Nat} (hj : j < 2) (hk : k < 2) {v : Value} (h : Is S (g p (primEvent .add q (primEvent .mul u v).2).2)) (hjk : j ≠ k) :
      IsNum (.case ⟨"signed", 2⟩ j u) ∧ IsNum (.case ⟨"signed", 2⟩ k v) ∧ ∃ m n m' n' : Nat, p = .nat m ∧ q = .nat n ∧ Is S (g (.nat m') (.nat n')) ∧
        (m' : Int) - n' = m - n + int (.case ⟨"signed", 2⟩ j u) * int (.case ⟨"signed", 2⟩ k v) := by
    obtain ⟨m, n', rfl, h1⟩ := hg _ _ h
    have h1' := h1
    obtain ⟨n, _, rfl, h2, rfl⟩ := add_is.1 h1
    obtain ⟨a, b, rfl, rfl, rfl⟩ := mul_is.1 h2
    refine ⟨⟨j, a, hj, rfl⟩, ⟨k, b, hk, rfl⟩, m, n, m, n + a * b, rfl, rfl, h1' ▸ h, ?_⟩
    have : j = 0 ∧ k = 1 ∨ j = 1 ∧ k = 0 := by omega
    rcases this with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ <;> simp [int, Int.neg_mul, Int.mul_neg] <;> omega
  split at h
  · subst_vars; rw [is_onCase hS] at h; obtain ⟨k, v, rfl, h⟩ := h
    split at h
    · subst_vars; exact left (by omega) (by omega) h rfl
    · split at h
      · subst_vars; exact right (by omega) (by omega) h (by omega)
      · exact absurd h is_none
  · split at h
    · subst_vars; rw [is_onCase hS] at h; obtain ⟨k, v, rfl, h⟩ := h
      split at h
      · subst_vars; exact right (by omega) (by omega) h (by omega)
      · split at h
        · subst_vars; exact left (by omega) (by omega) h rfl
        · exact absurd h is_none
    · exact absurd h is_none
/-- The same forwards. -/
theorem term_value {a x : Value} (ha : IsNum a) (hx : IsNum x) (p q : Nat) (g : Value → Value → Option Value) :
    ∃ p' q' : Nat, (p' : Int) - q' = p - q + int a * int x ∧ (onCase ⟨"signed", 2⟩ a fun u j => if 0 = j then
        onCase ⟨"signed", 2⟩ x fun v j => if 0 = j then g (primEvent .add (.nat p) (primEvent .mul u v).2).2 (.nat q) else if 1 = j then g (.nat p) (primEvent .add (.nat q) (primEvent .mul u v).2).2 else none
      else if 1 = j then
        onCase ⟨"signed", 2⟩ x fun v j => if 0 = j then g (.nat p) (primEvent .add (.nat q) (primEvent .mul u v).2).2 else if 1 = j then g (primEvent .add (.nat p) (primEvent .mul u v).2).2 (.nat q) else none
      else none) = g (.nat p') (.nat q') := by
  obtain ⟨j, a, hj, rfl⟩ := ha
  obtain ⟨k, b, hk, rfl⟩ := hx
  have : j = 0 ∨ j = 1 := by omega
  have : k = 0 ∨ k = 1 := by omega
  rcases ‹j = 0 ∨ j = 1› with rfl | rfl <;> rcases ‹k = 0 ∨ k = 1› with rfl | rfl
  · exact ⟨p + a * b, q, by simp [int]; omega, rfl⟩
  · exact ⟨p, q + a * b, by simp [int, Int.mul_neg]; omega, rfl⟩
  · exact ⟨p, q + a * b, by simp [int, Int.neg_mul]; omega, rfl⟩
  · exact ⟨p + a * b, q, by simp [int, Int.neg_mul_neg]; omega, rfl⟩

theorem along_step {r x p q : Value} {i : Nat} : program.value 1 [r, x, .nat (i + 1), p, q] =
    onCase ⟨"signed", 2⟩ r⟦i⟧ fun u j => if 0 = j then
        onCase ⟨"signed", 2⟩ x⟦i⟧ fun v j => if 0 = j then program.value 1 [r, x, .nat i, (primEvent .add p (primEvent .mul u v).2).2, q]
          else if 1 = j then program.value 1 [r, x, .nat i, p, (primEvent .add q (primEvent .mul u v).2).2] else none
      else if 1 = j then
        onCase ⟨"signed", 2⟩ x⟦i⟧ fun v j => if 0 = j then program.value 1 [r, x, .nat i, p, (primEvent .add q (primEvent .mul u v).2).2]
          else if 1 = j then program.value 1 [r, x, .nat i, (primEvent .add p (primEvent .mul u v).2).2, q] else none
      else none := by
  rw [value_plain (e := alongBody) rfl rfl, alongBody]; reads
  rw [cmp_zero, sub_nat, Nat.add_sub_cancel]
theorem along_end {r x p q : Value} : program.value 1 [r, x, .nat 0, p, q] = some (.tuple [p, q]) := by
  rw [value_plain (e := alongBody) rfl rfl, alongBody]; reads; rw [cmp_00]
theorem along_two {r x : Value} {i : Nat} {p q : Value} (h : Is Two (program.value 1 [r, x, .nat i, p, q])) :
    (∃ m n, p = .nat m ∧ q = .nat n) ∧ ∀ j, j < i → IsNum r⟦j⟧ ∧ IsNum x⟦j⟧ := by
  induction i generalizing p q with
  | zero => rw [along_end, is_some, two_tuple] at h; exact ⟨h, fun _ h => by omega⟩
  | succ i ih =>
    rw [along_step] at h
    obtain ⟨ha, hx, m, n, _, _, rfl, rfl, h, _⟩ := term_two two_none (fun p q h => (ih h).1) h
    exact ⟨⟨m, n, rfl, rfl⟩, fun j hj => if e : j = i then e ▸ ⟨ha, hx⟩ else (ih h).2 j (by omega)⟩
theorem along_value {r x : Value} {i : Nat} (h : ∀ j, j < i → IsNum r⟦j⟧ ∧ IsNum x⟦j⟧) (p q : Nat) :
    Is (Pair2 (p - q + isum i fun j => int r⟦j⟧ * int x⟦j⟧)) (program.value 1 [r, x, .nat i, .nat p, .nat q]) := by
  induction i generalizing p q with
  | zero => rw [along_end]; exact ⟨_, rfl, p, q, rfl, by simp [isum]⟩
  | succ i ih =>
    have ⟨ha, hx⟩ := h i (by omega)
    obtain ⟨p', q', e, h'⟩ := term_value ha hx p q fun p q => program.value 1 [r, x, .nat i, p, q]
    rw [along_step, h', isum]
    have := ih (fun j hj => h j (by omega)) p' q'
    rw [e] at this
    rwa [show (p : Int) - q + (isum i (fun j => int r⟦j⟧ * int x⟦j⟧) + int r⟦i⟧ * int x⟦i⟧) =
      p - q + int r⟦i⟧ * int x⟦i⟧ + isum i fun j => int r⟦j⟧ * int x⟦j⟧ by omega]

theorem down_step {A y k p q : Value} {i : Nat} : program.value 2 [A, y, k, .nat (i + 1), p, q] =
    onCase ⟨"signed", 2⟩ (getEvent A⟦i⟧ k).2 fun u j => if 0 = j then
        onCase ⟨"signed", 2⟩ y⟦i⟧ fun v j => if 0 = j then program.value 2 [A, y, k, .nat i, (primEvent .add p (primEvent .mul u v).2).2, q]
          else if 1 = j then program.value 2 [A, y, k, .nat i, p, (primEvent .add q (primEvent .mul u v).2).2] else none
      else if 1 = j then
        onCase ⟨"signed", 2⟩ y⟦i⟧ fun v j => if 0 = j then program.value 2 [A, y, k, .nat i, p, (primEvent .add q (primEvent .mul u v).2).2]
          else if 1 = j then program.value 2 [A, y, k, .nat i, (primEvent .add p (primEvent .mul u v).2).2, q] else none
      else none := by
  rw [value_plain (e := downBody) rfl rfl, downBody]; reads
  rw [cmp_zero, sub_nat, Nat.add_sub_cancel]
theorem down_end {A y k p q : Value} : program.value 2 [A, y, k, .nat 0, p, q] = some (.tuple [p, q]) := by
  rw [value_plain (e := downBody) rfl rfl, downBody]; reads; rw [cmp_00]
theorem down_two {A y k : Value} {i : Nat} {p q : Value} (h : Is Two (program.value 2 [A, y, k, .nat i, p, q])) :
    (∃ m n, p = .nat m ∧ q = .nat n) ∧ ∀ j, j < i → IsNum (getEvent A⟦j⟧ k).2 ∧ IsNum y⟦j⟧ := by
  induction i generalizing p q with
  | zero => rw [down_end, is_some, two_tuple] at h; exact ⟨h, fun _ h => by omega⟩
  | succ i ih =>
    rw [down_step] at h
    obtain ⟨ha, hx, m, n, _, _, rfl, rfl, h, _⟩ := term_two two_none (fun p q h => (ih h).1) h
    exact ⟨⟨m, n, rfl, rfl⟩, fun j hj => if e : j = i then e ▸ ⟨ha, hx⟩ else (ih h).2 j (by omega)⟩
theorem down_value {A y k : Value} {i : Nat} (h : ∀ j, j < i → IsNum (getEvent A⟦j⟧ k).2 ∧ IsNum y⟦j⟧) (p q : Nat) :
    Is (Pair2 (p - q + isum i fun j => int (getEvent A⟦j⟧ k).2 * int y⟦j⟧)) (program.value 2 [A, y, k, .nat i, .nat p, .nat q]) := by
  induction i generalizing p q with
  | zero => rw [down_end]; exact ⟨_, rfl, p, q, rfl, by simp [isum]⟩
  | succ i ih =>
    have ⟨ha, hx⟩ := h i (by omega)
    obtain ⟨p', q', e, h'⟩ := term_value ha hx p q fun p q => program.value 2 [A, y, k, .nat i, p, q]
    rw [down_step, h', isum]
    have := ih (fun j hj => h j (by omega)) p' q'
    rw [e] at this
    rwa [show (p : Int) - q + (isum i (fun j => int (getEvent A⟦j⟧ k).2 * int y⟦j⟧) + int (getEvent A⟦i⟧ k).2 * int y⟦i⟧) =
      p - q + int (getEvent A⟦i⟧ k).2 * int y⟦i⟧ + isum i fun j => int (getEvent A⟦j⟧ k).2 * int y⟦j⟧ by omega]
end LoomE4.Inequalities
