import Shelf4.Squares.Cap.Main
import Shelf4.Squares.Cap.SquareBudget
import Shelf4.Cap.Runs
/-
Program 25: a cap for the price of every question of the form that run.py hands over, whether the squares are right or not.
-/
namespace LoomE4.SquaresCap
open Caps Squares ExactBody
set_option maxRecDepth 30000
set_option maxHeartbeats 20000000

def terms (p : Poly25) : Value := .tuple (p.map fun u => .tuple [.nat u.1, .nat u.2.1, .tuple (u.2.2.map .nat)])
/-- The input that run.py hands over: h and s, the polynomial, and each square with its weight, a number and what is below 0 of it. -/
def input (h s : Nat) (P : Poly25) (W : List Weight25) : Value := .tuple [.nat h, .nat s, terms P, .tuple (W.map fun w => .tuple [.nat w.1, .nat w.2.1, terms w.2.2])]

/-- The most variables that a term has. -/
def longest (P : Poly25) (W : List Weight25) : Nat := maxOf ((P ++ W.flatMap fun w => w.2.2).map fun u => u.2.2.length)
/-- The farthest that a coefficient of P is moved: s times the greatest number that the exponents can make. With t = 2h - 1 it is s(tⁿ - 1). -/
def reach (h s : Nat) (P : Poly25) (W : List Weight25) : Nat := s * ((h + h - 1) ^ longest P W - 1)
/-- What the coefficients can add up to; for a weight 0 also what stands under it. -/
def mass (P : Poly25) (W : List Weight25) : Nat := maxOf ((coeffSum P + weightMass W) :: W.flatMap fun w => [(coeffSum w.2.2) ^ 2, w.1 + w.2.1])
/-- The digits of the largest of the small numbers. -/
def small (h s : Nat) (P : Poly25) (W : List Weight25) : Nat :=
  bits (maxOf ([4, h + h, s, reach h s P W, (h + h - 1) ^ longest P W - 1, longest P W, mass P W, P.length, W.length] ++ W.map fun w => w.2.2.length))

/-- The cap. In a square the exponents are below h, so a coefficient is moved half as far. -/
def cap (h s : Nat) (P : Poly25) (W : List Weight25) : Pair :=
  wholeCap (small h s P W) (reach h s P W / 2) (reach h s P W) P.length (termCount W) W.length (expSum P + weightExpSum W)

/-- Every question with its exponents within the size h: work and construction never go above the cap, and with as much as the cap there is an answer.
Nothing is assumed of the coefficients, the weights, their signs and s, and not that the sum is right. -/
theorem capped (h s : Nat) (P : Poly25) (W : List Weight25) (hh : 0 < h) (hP : ∀ u ∈ P, ∀ d ∈ u.2.2, d < h + h - 1)
    (hW : ∀ w ∈ W, ∀ u ∈ w.2.2, ∀ d ∈ u.2.2, d < h) : Capped program (input h s P W) (cap h s P W) := by
  let t := h + h - 1
  let N := longest P W
  let E := reach h s P W
  let K := mass P W
  let b := small h s P W
  have ht : 1 ≤ t := by omega
  have near : ∀ x, x ∈ [4, h + h, s, E, t ^ N - 1, N, K, P.length, W.length] ++ W.map (fun w => w.2.2.length) → bits x ≤ b := fun x hx => bits_mono (le_maxOf hx)
  have h4 : bits 4 ≤ b := near 4 (by simp)
  have hb : 3 ≤ b := h4
  have h2h : bits (h + h) ≤ b := near _ (by simp)
  have hs : bits s ≤ b := near _ (by simp)
  have hE : bits E ≤ b := near _ (by simp)
  have hI : bits (t ^ N - 1) ≤ b := near _ (by simp)
  have hN : bits N ≤ b := near _ (by simp)
  have hK : bits K ≤ b := near _ (by simp)
  have hPl : bits P.length ≤ b := near _ (by simp)
  have hWl : bits W.length ≤ b := near _ (by simp)
  have hhb : bits h ≤ b := Nat.le_trans (bits_mono (by omega)) h2h
  have htb : bits t ≤ b := Nat.le_trans (bits_mono (by omega)) h2h
  have hSE : 2 * (E / 2) ≤ E := by omega
  have hSb : bits (E / 2) ≤ b := Nat.le_trans (bits_mono (Nat.div_le_self _ _)) hE
  have hS1 : ∀ z, 1 * z + 1 ≤ t ^ N → s * z ≤ E := fun z hz => Nat.mul_le_mul_left s (by have hz : 1 * z + 1 ≤ (h + h - 1) ^ longest P W := hz; omega)
  have hS2 : ∀ z, 2 * z + 1 ≤ t ^ N → s * z ≤ E / 2 := by
    intro z hz
    have hz : 2 * z + 1 ≤ (h + h - 1) ^ longest P W := hz
    have hm : s * (2 * z) ≤ E := Nat.mul_le_mul_left s (by omega)
    rw [Nat.mul_left_comm] at hm
    omega
  have hterm : ∀ u, u ∈ P ++ W.flatMap (fun w => w.2.2) → u.2.2.length ≤ N := fun u hu => le_maxOf (List.mem_map_of_mem hu)
  have hmass : coeffSum P + weightMass W ≤ K := le_maxOf (by simp)
  have hPt : ∀ u ∈ P, u.2.2.length ≤ N ∧ ∀ d ∈ u.2.2, d < t ∧ 1 * d + 1 ≤ t := fun u hu =>
    ⟨hterm u (by simp [hu]), fun d hd => ⟨hP u hu d hd, by have := hP u hu d hd; omega⟩⟩
  have hWt : ∀ w ∈ W, bits w.2.2.length ≤ b ∧ (coeffSum w.2.2) ^ 2 ≤ K ∧ w.1 + w.2.1 ≤ K ∧
      (∀ u ∈ w.2.2, u.2.2.length ≤ N ∧ ∀ d ∈ u.2.2, d < h ∧ 2 * d + 1 ≤ t) := by
    intro w hw
    refine ⟨near _ (List.mem_append_right _ (List.mem_map_of_mem hw)), ?_, ?_, fun u hu => ⟨hterm u ?_, fun d hd => ⟨hW w hw u hu d hd, ?_⟩⟩⟩
    · exact le_maxOf (List.mem_cons_of_mem _ (List.mem_flatMap.2 ⟨w, hw, by simp⟩))
    · exact le_maxOf (List.mem_cons_of_mem _ (List.mem_flatMap.2 ⟨w, hw, by simp⟩))
    · exact List.mem_append_right _ (List.mem_flatMap.2 ⟨w, hw, hu⟩)
    · have := hW w hw u hu d hd; omega
  obtain ⟨A, D, C, p, hp, hAD, hC, hpc⟩ := poly_budget P P.length t t s 0 0 0 K E b N 1 hb (Nat.le_refl _) ht (Nat.le_refl _) hK hI hS1 hE hPl hN htb htb hs hPt
    (by simpa using Nat.mul_le_mul_right (2 ^ E) (show coeffSum P ≤ K by omega)) (by simpa using (show coeffSum P ≤ K by omega))
  simp only [Nat.zero_add, List.take_length] at hAD hC
  have hm := Nat.mul_le_mul_right (2 ^ E) hmass
  rw [Nat.add_mul] at hm
  obtain ⟨v, r, hr, hrc⟩ := squares_budget W W.length h t s A D C K (E / 2) E b N hb hSE ht (Nat.le_refl _) hK hI hS2 hSb hN hWl hhb htb hs hWt
    (by rw [List.take_length]; omega) (by rw [List.take_length]; omega)
  refine capped_of_returns (x := inputV h s P W) (main_actual h s P W A D C (.nat v) p r hh hp hr) ?_
  have hcap := main_price_cap b h P.length W.length p r hb hhb h2h hPl hWl
  show _ ≤ wholeCap b (E / 2) E P.length (termCount W) W.length (expSum P + weightExpSum W)
  simp only [wholeCap, polyCap, squareCap, List.take_length, scale, Pair.le_def, Pair.add_W, Pair.add_C, Nat.add_mul, Nat.mul_add] at *
  omega
end LoomE4.SquaresCap
