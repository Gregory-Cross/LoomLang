import Shelf4.FromFile.Prime
import Shelf4.FromFile.Pell
/- `prime_file` and `pell_file` say no more than their last line: the same holds for any bytes at all and without a yes. What binds the numbers to the file is `says08`, `says10`
and the theorems for any file. In reference/lean/E4-shelf: lake env lean THIS. -/
open LoomE4 LoomE4.Written
theorem prime_idle (bytes : ByteArray) {o : Outcome} (_ : FileRuns bytes o) : LoomE3.ShelfPrime.PrimeNat 7 := by
  refine ⟨by decide, fun d h => ?_⟩
  have := Nat.le_of_dvd (by decide) h
  have key : ∀ d < 8, d ∣ 7 → d = 1 ∨ d = 7 := by decide
  exact key d (by omega) h
theorem pell_idle (bytes : ByteArray) {o : Outcome} (_ : FileRuns bytes o) :
    3 * 3 = 2 * 2 * 2 + 1 ∧ ∀ X Y : Nat, 0 < Y → X * X = 2 * Y * Y + 1 → 2 ≤ Y ∧ 3 ≤ X := by
  refine ⟨rfl, fun X Y h e => ?_⟩
  have hY : 2 ≤ Y := by
    rcases Nat.lt_or_ge Y 2 with h2 | h2
    · obtain rfl : Y = 1 := by omega
      have : X < 2 := Nat.lt_of_not_le fun h => by have := Nat.mul_le_mul h h; omega
      have : X = 0 ∨ X = 1 := by omega
      rcases this with rfl | rfl <;> simp at e
    · exact h2
  refine ⟨hY, Nat.le_of_not_lt fun hx => ?_⟩
  have h1 := Nat.mul_le_mul hY hY
  have h2 : X * X ≤ 2 * 2 := Nat.mul_le_mul (by omega) (by omega)
  rw [Nat.mul_assoc] at e; omega
#print axioms prime_idle
#print axioms pell_idle
