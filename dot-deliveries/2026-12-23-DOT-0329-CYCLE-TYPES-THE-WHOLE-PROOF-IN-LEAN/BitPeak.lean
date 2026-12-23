import WordLength
import WordRange
namespace Construct
-- Inverse-complement construction on reversed time bits, with its own list recursion.
def bitPeak : List Bool → List Nat
  | [] => []
  | b::bs => let p := bitPeak bs
    if b then p.map Nat.succ ++ [1] else 1 :: p.map Nat.succ

theorem bitPeak_length (bs:List Bool) : (bitPeak bs).length=bs.length := by
  induction bs with
  | nil => rfl
  | cons b bs ih => cases b <;> simp [bitPeak,ih]

theorem old_word_bounds (bs:List Bool) (i:Nat) (hi:i<(intervalWord bs).length) :
    1≤(intervalWord bs)[i]?.getD 0 ∧ (intervalWord bs)[i]?.getD 0≤(intervalWord bs).length := by
  rw [List.getElem?_eq_getElem hi]
  exact interval_range bs _ (List.getElem_mem hi)

def BitConjugate (w p:List Nat) : Prop :=
  ∀ i, i<w.length → p[w.length - w[i]?.getD 0]?=some (w.length-i)
#print axioms bitPeak_length
#print axioms old_word_bounds
end Construct
