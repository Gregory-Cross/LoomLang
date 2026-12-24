import Mine.Distance
import Mine.Program13
import Shelf.Code.CodeDistance
/- The frozen sentence on program 13, derived from the worker's theorem `code13_exactPairDistance`; and the worker's program is that of my own reader. -/
namespace Statement13
open LoomE3 MineCode

theorem same_program : MineCode.program = ShelfCode.program := rfl

theorem encodes (G : List (List Nat)) : ShelfCode.encMat G = rows G := rfl

/-- The worker's words are the sums over all choices of rows. -/
theorem span_iff {n : Nat} {G : List (List Nat)} (hG : ∀ r ∈ G, CodeMath.Good n r) (j : Nat) (hj : j ≤ G.length) (w : List Nat) :
    CodeMath.Span n G j w ↔ ∃ S : Nat → Bool, w = (List.range n).map fun i => part G S i j := by
  have bits : ∀ a b, a < 2 → b < 2 → CodeMath.bitXor a b = (a + b) % 2 := by intro a b ha hb; unfold CodeMath.bitXor; split <;> omega
  have addRow : ∀ (j : Nat) (S : Nat → Bool) (r : List Nat), G[j]? = some r → j < G.length → ∀ (k : Nat), k = j →
      CodeMath.wordXor ((List.range n).map fun i => part G S i k) r = (List.range n).map fun i => (part G S i k + at_ r i) % 2 := by
    intro j S r hr _ k hk
    have hg := hG r (List.mem_of_getElem? hr)
    refine List.ext_getElem (by simp [CodeMath.wordXor, hg.1]) fun i h₁ h₂ => ?_
    simp only [CodeMath.wordXor, List.length_zipWith, List.length_map, List.length_range] at h₁
    have hi : i < r.length := by omega
    have hb := hg.2 r[i] (List.getElem_mem hi)
    simp only [CodeMath.Bit] at hb
    simp only [CodeMath.wordXor, List.getElem_zipWith, List.getElem_map, List.getElem_range, at_, List.getElem?_eq_getElem hi, Option.getD_some]
    exact bits _ _ part_lt (by omega)
  induction j generalizing w with
  | zero =>
    have hz : ∀ S : Nat → Bool, ((List.range n).map fun i => part G S i 0) = CodeMath.zero n := fun S =>
      List.ext_getElem (by simp [CodeMath.zero]) fun i _ _ => by simp [part, sumTo_zero, CodeMath.zero]
    exact ⟨fun h => by cases h; exact ⟨fun _ => false, (hz _).symm⟩, fun ⟨S, h⟩ => by rw [h, hz]; exact .zero⟩
  | succ j ih =>
    have same : ∀ (S S' : Nat → Bool) i, (∀ r, r < j → S r = S' r) → part G S i j = part G S' i j := fun S S' i h => by
      unfold part; rw [sumTo_congr fun r hr => by rw [h r hr]]
    have hr : G[j]? = some G[j] := List.getElem?_eq_getElem (by omega)
    constructor
    · intro h
      cases h with
      | skip h =>
        obtain ⟨S, rfl⟩ := (ih (by omega) w).1 h
        refine ⟨fun r => if r = j then false else S r, List.map_congr_left fun i _ => ?_⟩
        rw [part_succ, same (fun r => if r = j then false else S r) S i fun r h => by simp [Nat.ne_of_lt h]]
        simp [Nat.mod_eq_of_lt part_lt]
      | @add _ r w' hr' h =>
        obtain ⟨S, rfl⟩ := (ih (by omega) w').1 h
        refine ⟨fun r => if r = j then true else S r, ?_⟩
        rw [addRow j S r hr' (by omega) j rfl]
        refine List.map_congr_left fun i _ => ?_
        rw [part_succ, same (fun r => if r = j then true else S r) S i fun r h => by simp [Nat.ne_of_lt h]]
        simp [hr']
    · rintro ⟨S, rfl⟩
      have h := (ih (by omega) _).2 ⟨S, rfl⟩
      cases hS : S j with
      | false => rw [show ((List.range n).map fun i => part G S i (j + 1)) = (List.range n).map fun i => part G S i j from
          List.map_congr_left fun i _ => by rw [part_succ]; simp [hS, Nat.mod_eq_of_lt part_lt]]; exact .skip h
      | true => rw [show ((List.range n).map fun i => part G S i (j + 1)) = (List.range n).map fun i => (part G S i j + at_ G[j] i) % 2 from
          List.map_congr_left fun i _ => by rw [part_succ]; simp [hS, hr], ← addRow j S _ hr (by omega) j rfl]; exact .add hr h

/-- The ones in the sum of two binary words are the places where they differ. -/
theorem weight_eq : ∀ {x y : List Nat}, x.length = y.length → CodeMath.weight (CodeMath.wordXor x y) = distance x y := by
  intro x y h
  have shift : ∀ (g : Nat → Nat) m, sumTo g (m + 1) = g 0 + sumTo (fun k => g (k + 1)) m := by
    intro g m; induction m with
    | zero => simp [sumTo_succ, sumTo_zero]
    | succ m ih => rw [sumTo_succ, ih, sumTo_succ]; omega
  induction x generalizing y with
  | nil => cases y with | nil => rfl | cons => simp at h
  | cons a x ih =>
    cases y with
    | nil => simp at h
    | cons b y =>
      have := ih (y := y) (by simpa using h)
      simp only [CodeMath.weight, CodeMath.wordXor, List.zipWith_cons_cons, List.sum_cons] at this ⊢
      rw [this, distance, distance, ← sumTo_count, ← sumTo_count, List.length_cons, shift]
      simp only [at_, CodeMath.bitXor, List.getElem?_cons_zero, List.getElem?_cons_succ, Option.getD_some]
      congr 1
      by_cases h : a = b <;> simp [h]

/-- **The frozen sentence.** -/
theorem frozen13 {v : Value} {σ : Schedule} {k : Pair} {o : Outcome} (h : Runs MineCode.program σ v k o)
    (hy : o.result = .returned (.case ⟨"code", 4⟩ 0 (.tuple []))) :
    ∃ (n : Nat) (G : List (List Nat)) (d : Nat) (w l : Value), v = .tuple [.nat n, rows G, .nat d, .nat 0, w, l] ∧
      (∀ r ∈ G, r.length = n ∧ ∀ b ∈ r, b = 0 ∨ b = 1) ∧ Least n G d := by
  obtain ⟨n, G, d, w, l, hv, _, hG, ⟨a, b, ha, hb, hne, hab⟩, hall⟩ := ShelfCode.code13_exactPairDistance (same_program ▸ h) hy
  have words : ∀ w, CodeMath.rowSpan n G w ↔ ∃ S, w = word n G S := fun w => span_iff hG _ (Nat.le_refl _) w
  refine ⟨n, G, d, w, l, hv, fun r hr => ⟨(hG r hr).1, fun b hb => by have := (hG r hr).2 b hb; simp only [CodeMath.Bit] at this; omega⟩, ?_, ?_⟩
  · obtain ⟨S, rfl⟩ := (words _).1 ha
    obtain ⟨T, rfl⟩ := (words _).1 hb
    exact ⟨S, T, hne, by rw [← weight_eq (by simp [word])]; exact hab⟩
  · intro S T hST
    rw [← weight_eq (by simp [word])]
    exact hall _ _ ((words _).2 ⟨S, rfl⟩) ((words _).2 ⟨T, rfl⟩) hST
#print axioms frozen13

end Statement13
