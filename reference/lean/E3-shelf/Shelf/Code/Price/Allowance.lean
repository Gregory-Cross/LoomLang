import Shelf.Code.Price.Sharp
set_option linter.all false
namespace LoomE3.CodeAllowance
open Bounds Rounds ShelfCode
set_option maxRecDepth 100000
set_option maxHeartbeats 4000000
/-- The same in one line: with B = bits(max(6, n, m, 2^m, d)), (n + 2)(2^m + 2m + 4) times a number that depends on B alone. -/
def allowance (n m d : Nat) : Pair :=
  let B := width n m d
  let k := (n + 2) * (2 ^ m + 2 * m + 4)
  ⟨k * (25 * B + 20 * bits (4 * B + 4) + 62), k * (2 * B + 7)⟩

theorem sharp_le (n m d : Nat) : sharp n m d ≤ allowance n m d := by
  have hB : 3 ≤ width n m d := Nat.le_trans (by decide : 3 ≤ bits 6) (bits_mono (Nat.le_max_left _ _))
  have hc : 5 ≤ bits (4 * width n m d + 4) := Nat.le_trans (by decide : 5 ≤ bits 16) (bits_mono (by omega))
  unfold sharp allowance
  dsimp only
  generalize width n m d = B at *
  simp only [mainBill, matrixBill, matrixScanBill, matrixScanOwn, vecBill, vecScanBill, vecScanOwn, wordProofBill, wordBill, wordOwn, colBill, colOwn,
    plainBill, phasePow, phaseWeight, phaseWord, blocksBill, blocksUnit, loopSeg, pairBill, eqBill, cmpBill, xorBill, plainWordBill, blocksEnd, roundEnd, splitBill, scale, sumB, u, qB, aB, gB, lB, entryQuote, Quote.price,
    Quote.known, Pair.le_def, Pair.add_W, Pair.add_C, Nat.sub_zero, Nat.pow_zero]
  generalize bits (4 * B + 4) = c at *
  obtain ⟨r, hr⟩ : ∃ r, 2 ^ m = m + 1 + r := ⟨2 ^ m - (m + 1), by have := @Nat.lt_two_pow_self m; omega⟩
  obtain ⟨b, rfl⟩ : ∃ b, B = b + 3 := ⟨B - 3, by omega⟩
  obtain ⟨e, rfl⟩ : ∃ e, c = e + 5 := ⟨c - 5, by omega⟩
  rw [hr, show m + 1 + r - 1 = m + r by omega]
  -- what the short form has over
  constructor
  · exact Nat.le.intro (k := 16*b*m*n + 36*b*m + 59*b*n + 13*b*r + 55*b + 12*e*m*n + 24*e*m + 44*e*n + 8*e*r + 40*e + 143*m*n + 323*m + 565*n + 98*r + 381) (by grind)
  · exact Nat.le.intro (k := 2*b*m*n + 4*b*n + b*r + 11*m*n + 12*m + n*r + 31*n + 5*r) (by grind)

/-- Whatever the evidence of the right form says: with this much, a run that nobody interrupts returns an answer. -/
theorem enough {n m d : Nat} {G W : List (List Nat)} {c w : List Nat} (h : Formed n m G W c w) {k : Pair} (hk : allowance n m d ≤ k) :
    ∃ o v, Runs program none (mainInput n d G c w W) k o ∧ (∀ o', Runs program none (mainInput n d G c w W) k o' → o' = o) ∧
      o.result = .returned v ∧ total o.trace ≤ allowance n m d :=
  let ⟨o, v, _, h1, h2, h3, h4, h5⟩ := sharp_enough n m d G W c w h k (leT (sharp_le n m d) hk)
  ⟨o, v, h1, h2, h3, h4 ▸ leT h5 (sharp_le n m d)⟩
end LoomE3.CodeAllowance
