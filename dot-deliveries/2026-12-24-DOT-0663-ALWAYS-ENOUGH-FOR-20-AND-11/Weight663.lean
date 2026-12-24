import Common663
import Weight646
/- `weight` of program 13 once more, with `Rounds.lean`. It says what the whole run needs: the call from place 0. -/
set_option linter.unusedSimpArgs false
namespace LoomE3.Code646
open Common646 ShelfCode
/-- The ones among the first i places. -/
def ones (w : List Nat) : Nat → Nat
  | 0 => 0
  | i + 1 => ones w i + atN w i

theorem weight_again (B n : Nat) (w : List Nat) (hw : w.length = n) (hbits : ∀ b ∈ w, b ≤ 1) (hn : bits n ≤ B) (hB : 1 ≤ B) :
    ones w n ≤ n ∧ BCall program 9 [rowV w, .nat n, .nat 0, .nat 0] (.nat (ones w n)) (sumB (n + 1) (phaseWeight B)) := by
  have small : ∀ i, i ≤ n → ones w i ≤ i := fun i => by
    induction i with
    | zero => intro _; exact Nat.le_refl 0
    | succ i ih =>
      intro hi
      have : atN w i ≤ 1 := by rw [atN, List.getElem?_eq_getElem (by omega)]; exact hbits _ (List.getElem_mem _)
      simp only [ones]; have := ih (by omega); omega
  have wide : ∀ x, x ≤ n → bits x ≤ B := fun x hx => Nat.le_trans (bits_mono hx) hn
  refine ⟨small n (Nat.le_refl n), BCall.weaken (rounds (n := n) (step := phaseWeight B) (last := phaseWeight B) (st := fun i => [rowV w, .nat n, .nat i, .nat (ones w i)]) ?_ ?_ n 0 (by omega)) ?_⟩
  · refine BCall.plain rfl rfl ?_
    have h1 := cmpQ_bound hn hn
    refine no_call (by simp [sums, weightBody, eval, primEvent, orderOf, analyse, findArm, order, fixed, emit, cons, outArgs]; exact ⟨rfl, rfl⟩) ?_
    simp [seq, app, exactTariff, phaseWeight, sumB, u, localQuote, literalQuote, callQuote, Quote.known, gB, Pair.le_def, show ∀ q : Quote, q.price = ⟨q.work, q.cons⟩ from fun _ => rfl] at *
    omega
  · intro i b hi h
    refine BCall.plain rfl rfl ?_
    have h1 := cmpQ_bound (wide i (by omega)) hn; have h2 := add_bound (y := 1) (wide i (by omega)) hB (wide (i + 1) hi)
    have h3 := add_bound (wide _ (Nat.le_trans (small i (by omega)) (by omega))) (Nat.le_trans (bits_mono (by have := small (i+1) hi; simp only [ones] at this; omega)) hn) (wide (ones w (i + 1)) (Nat.le_trans (small _ hi) hi))
    have h4 := wide i (by omega)
    refine one_call h (by simp [sums, weightBody, eval, args, primEvent, orderOf, analyse, findArm, order, only, get_row w i (hw ▸ hi), hi, ones, fixed, emit, cons, outArgs, nil]; exact ⟨rfl, rfl⟩) ?_
    simp [seq, app, exactTariff, phaseWeight, sumB, u, localQuote, literalQuote, callQuote, Quote.known, gB, Pair.le_def, show ∀ q : Quote, q.price = ⟨q.work, q.cons⟩ from fun _ => rfl] at *
    omega
  · simp [sumB, Pair.le_def, Nat.add_mul]; omega
#print axioms weight_again
end LoomE3.Code646
