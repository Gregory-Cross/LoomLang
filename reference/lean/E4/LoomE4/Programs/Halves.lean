import LoomE4.Rules
/-
A program with two of the later operations: on n it returns ⟨⌊n/2⌋, n mod 2⟩, by a right shift and a bitwise and. `Parity.lean`
finds the same remainder by subtraction, at a price that grows with n; here it grows with the digits of n.
-/
namespace LoomE4.Halves

def at_ (o : String) : Site := ⟨"halves", o⟩
def n : Expr := .loc (at_ "n") 0

/-- halves(n) = ⟨n shr 1, n and 1⟩ -/
def program : Program :=
  ⟨[], [⟨"halves", 1, .plain (.tup (at_ "pair")
    [.prim (at_ "half") .shr (.loc (at_ "n") 0) (.lit (at_ "one") (.nat 1)),
     .prim (at_ "last") .band (.loc (at_ "m") 0) (.lit (at_ "unit") (.nat 1))])⟩], 0⟩

/-- The price in closed form, with a the number of digits of n. -/
def fullPrice (n : Nat) : Pair :=
  let a := bits n
  ⟨4 * a + max 1 (a - 1) + 4 * (bits (2 * a + 4) + bits (2 * a + 6)) + 15, max 1 (a - 1) + 4⟩

/-- THEOREM. On every natural the program returns the half and the remainder, at exactly this price. -/
theorem solves : Solves program .nat (fun n => .tuple [.nat (n / 2), .nat (n % 2)]) fullPrice := by
  refine ⟨⟨0⟩, fun n => ⟨?_, ?_⟩⟩
  · simp [Program.enters, Value.ok, Program.scheduleOk, show program.admitted = true by decide, show program.screened = true by decide]
  · have h := program_returns_whole (P := program) (x := .nat n) rfl rfl (computes_tup (s := at_ "pair") (obtains_two
      (computes_shr (s := at_ "half") (computes_loc (s := at_ "n") rfl) (computes_lit (s := at_ "one")))
      (computes_and (s := at_ "last") (computes_loc (s := at_ "m") rfl) (computes_lit (s := at_ "unit")))))
    rw [show n >>> 1 = n / 2 from Nat.shiftRight_eq_div_pow n 1, Nat.and_one_is_mod] at h
    refine cast (congrArg (Returns program (.nat n) _) ?_) h
    have p := bits_pos n
    have b1 : bits 1 = 1 := by decide
    have l1 : leastOf 1 = 0 := by decide
    have near : 1 ≤ bits (bits n) := bits_pos _
    have low : bits (n &&& 1) = 1 := by rw [Nat.and_one_is_mod]; have := Nat.mod_lt n (show 0 < 2 by decide)
                                        rcases (show n % 2 = 0 ∨ n % 2 = 1 by omega) with e | e <;> rw [e] <;> decide
    have e₁ : bits (2 * (bits n + 2)) = bits (2 * bits n + 4) := by congr 1
    have e₂ : bits (2 * (bits n + 1 + 2)) = bits (2 * bits n + 6) := by congr 1
    have half : (Value.nat (n / 2)).h = max 1 (bits n - 1) := by
      rw [← Nat.shiftRight_eq_div_pow n 1]; exact shr_width n 1
    have last : (Value.nat (n % 2)).h = 1 := by rw [← Nat.and_one_is_mod]; exact low
    apply Pair.ext' <;>
      simp only [fullPrice, Pair.add_W, Pair.add_C, Quote.price, entryQuote, localQuote, literalQuote, Quote.known, shrQuote, andQuote,
        tupleQuote, pw, bitSteps, b1, l1, near, ite_true, low, e₁, e₂, List.map_cons, List.map_nil, List.sum_cons, List.sum_nil,
        List.length_cons, List.length_nil, half, last] <;> omega

end LoomE4.Halves
